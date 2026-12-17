"""Extrai uma base de remix de um arquivo de áudio local."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy import ndimage, signal
from scipy.io.wavfile import write


RATE = 44100
AUDIO = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".aiff", ".aif"}


def source_from(args, parser):
    if args.entrada:
        source = args.entrada.resolve(strict=True)
        if not source.is_file():
            parser.error("--entrada precisa apontar para um arquivo de áudio")
        return source
    candidates = sorted(p for p in args.referencias.iterdir() if p.is_file() and p.suffix.lower() in AUDIO)
    if len(candidates) != 1:
        names = ", ".join(p.name for p in candidates)
        parser.error(f"Indique a referência com --entrada. Áudios encontrados: {names or 'nenhum'}")
    return candidates[0].resolve()


def run(argv):
    return subprocess.run([str(arg) for arg in argv], capture_output=True, check=True).stdout


def read_audio(path):
    decoded = run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0",
                   "-ac", "2", "-ar", RATE, "-f", "f32le", "-"])
    audio = np.frombuffer(decoded, dtype="<f4").reshape(-1, 2)
    if len(audio) < RATE or not np.isfinite(audio).all():
        raise ValueError("O áudio precisa ter pelo menos um segundo de sinal válido.")
    return audio


def separate(audio, weights, passes, device, demucs_path):
    if demucs_path:
        sys.path.append(str(demucs_path.resolve(strict=True)))
    import torch
    from demucs.apply import apply_model
    from demucs.htdemucs import HTDemucs
    from safetensors import safe_open
    from safetensors.torch import load_file

    with safe_open(weights, framework="pt") as model_file:
        metadata = model_file.metadata()
    if not metadata or metadata.get("klass") != "demucs.htdemucs.HTDemucs":
        raise ValueError("Use os pesos safetensors HTDemucs com metadados oficiais de construção.")
    kwargs = json.loads(metadata["kwargs"])
    segment = kwargs.get("segment")
    if isinstance(segment, dict):
        kwargs["segment"] = Fraction(segment["numerator"], segment["denominator"])
    model = HTDemucs(**kwargs).eval()
    if model.samplerate != RATE or model.audio_channels != 2:
        raise ValueError("O modelo esperado usa 44.100 Hz e dois canais.")
    model.load_state_dict(load_file(weights))
    x = torch.from_numpy(audio.T.copy())
    mono = x.mean(0)
    mean, std = mono.mean(), mono.std()
    if std < 1e-7:
        std = x.std()
    if std < 1e-7:
        raise ValueError("A referência está silenciosa.")
    torch.manual_seed(140)
    device = ("cuda" if torch.cuda.is_available() else "cpu") if device == "auto" else device
    print(f"Separando em {device}. Passagens de inferência: {passes}.", flush=True)
    with torch.inference_mode():
        result = apply_model(model, ((x - mean) / std)[None], shifts=passes, split=True,
                             overlap=.25, device=device)[0]
    stems = result.cpu().numpy().transpose(0, 2, 1) * float(std)
    return {key: stems[i] for i, key in enumerate(model.sources)}


def delayed(audio, seconds):
    frames = round(seconds * RATE)
    result = np.zeros_like(audio)
    if frames < len(audio):
        result[frames:] = audio[:-frames]
    return result


def opening_echo(melody, bpm, protected):
    freq, _, spectrum = signal.stft(melody.mean(1), RATE, nperseg=2048, noverlap=1536)
    magnitude = abs(spectrum)
    horizontal = ndimage.median_filter(magnitude, size=(1, 15))
    vertical = ndimage.median_filter(magnitude, size=(19, 1))
    mask = horizontal ** 2 / (horizontal ** 2 + (1.6 * vertical) ** 2 + 1e-12)
    band = np.clip((freq - 175) / 180, 0, 1) * np.clip((5750 - freq) / 2300, 0, 1)
    _, touch = signal.istft(spectrum * mask * band[:, None], RATE, nperseg=2048, noverlap=1536)
    t = np.arange(len(melody)) / RATE
    gate = np.clip(t / .18, 0, 1) * np.clip((t[-1] - t) / .18, 0, 1)
    for a, b in protected:
        gate *= np.clip(np.maximum(a - t, t - b) / .18, 0, 1)
    gate = (.5 - .5 * np.cos(np.pi * gate)).astype(np.float32)
    send = touch[:len(gate)].astype(np.float32) * gate
    filtered = signal.sosfilt(
        signal.butter(2, [335, 4250], fs=RATE, btype="bandpass", output="sos"), send
    ).astype(np.float32)
    side = .29 * (delayed(send, .014) - delayed(send, .026))
    result = np.column_stack((side, -side))
    for beats, left, right in ((.75, .22, .063), (1.5, .052, .150), (2.25, .073, .019)):
        result += delayed(filtered, beats * 60 / bpm)[:, None] * np.array([left, right], np.float32)
    return result * gate[:, None]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--entrada", type=Path)
    source.add_argument("--referencias", type=Path)
    parser.add_argument("--saida", required=True, type=Path, help="Nova pasta com o nome da referência")
    parser.add_argument("--pesos", required=True, type=Path, help="Arquivo HTDemucs safetensors local")
    parser.add_argument("--bpm", required=True, type=float, help="BPM previamente conferido")
    parser.add_argument("--demucs-site", type=Path, help="Pasta site-packages quando Demucs está em outro ambiente")
    parser.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto")
    parser.add_argument("--passagens", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--abrir-toque", action="store_true", help="Aplica o efeito usado na Base Emilio V2")
    parser.add_argument("--proteger", nargs=2, type=float, action="append", default=[], metavar=("INÍCIO", "FIM"))
    project = parser.add_mutually_exclusive_group(required=True)
    project.add_argument("--synkopa", type=Path, help="Executável Synkopa")
    project.add_argument("--sem-projeto", action="store_true", help="Exporta as pistas e o WAV para outra DAW")
    args = parser.parse_args()
    if not 30 <= args.bpm <= 300:
        parser.error("Informe o BPM musical entre 30 e 300.")
    if args.proteger and not args.abrir_toque:
        parser.error("--proteger é usado com --abrir-toque.")
    if any(a < 0 or b <= a for a, b in args.proteger):
        parser.error("Cada região protegida precisa de início e fim crescentes.")
    if args.abrir_toque and not args.proteger:
        parser.error("Indique pelo menos uma região protegida para o novo efeito.")
    path = source_from(args, parser)
    weights = args.pesos.resolve(strict=True)
    exe = args.synkopa.resolve(strict=True) if args.synkopa else None
    out = args.saida.resolve()
    if out.exists():
        parser.error(f"A pasta já existe: {out}")
    audio = read_audio(path)
    if any(b > len(audio) / RATE for _, b in args.proteger):
        parser.error("Uma região protegida passa do fim da faixa.")
    stems = separate(audio, weights, args.passagens, args.device, args.demucs_site)
    instrumental = audio - stems["vocals"]
    melody = instrumental - stems["drums"] - stems["bass"]
    parts = [
        ("01 Bateria e percussão", stems["drums"]),
        ("02 Baixo", stems["bass"]),
        ("03 Toque, melodia e efeitos", melody),
    ]
    if args.abrir_toque:
        effect = opening_echo(melody, args.bpm, args.proteger)
        for a, b in args.proteger:
            assert not np.any(effect[round(a * RATE) + 1:round(b * RATE)])
        parts.append(("04 Abertura e eco do toque", effect))

    mix = sum(data for _, data in parts)
    if not args.abrir_toque:
        assert np.max(abs(mix - instrumental)) < 2e-6
    gain = min(1, .89 / max(.001, float(np.max(abs(mix)))))
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="baseremix-", dir=out.parent) as staging:
        ready = Path(staging) / "base"
        tracks = ready / "Pistas"
        tracks.mkdir(parents=True)
        for label, data in parts:
            write(tracks / f"{label}.wav", RATE, (data * gain).astype(np.float32))
        write(ready / f"{out.name}.wav", RATE, (mix * gain).astype(np.float32))
        ready.rename(out)

    with path.open("rb") as original:
        source_hash = hashlib.file_digest(original, "sha256").hexdigest()
    info = {"fonte": path.name, "bpm": args.bpm, "duração": len(mix) / RATE, "amostragem": RATE,
            "ganho": gain, "abertura_e_eco": args.abrir_toque, "pausas_protegidas": args.proteger,
            "sha256_da_fonte": source_hash}
    (out / "Ficha da base.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    if exe:
        session = out / f"{out.name}.synkopa"
        run([exe, "--cli", "new", session, "--template", "empty", "--bpm", args.bpm])
        for index, stem in enumerate(sorted((out / "Pistas").glob("*.wav"))):
            run([exe, "--cli", "-p", session, "import", stem, "--track", index, "--beat", 0])
        context = json.loads(run([exe, "--cli", "-p", session, "context"]))
        if context["clips"] != len(parts) or context["bpm"] != args.bpm:
            raise ValueError("O Synkopa não confirmou todas as pistas e o andamento.")
    print(f"{out} · {len(parts)} pistas · {len(mix) / RATE:.3f}s · {args.bpm:g} BPM")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.stderr.decode("utf-8", "replace").strip() or str(error)) from error
