"""Exporta o grafo operacional com a biblioteca Graphify."""

import os
from pathlib import Path
import sys


cache = os.environ.get("BASEREMIX_GRAPHIFY_LIB")
if cache:
    sys.path.append(cache)

from graphify.cluster import cluster
from graphify.export import to_html, to_json
import networkx as nx


ROOT = Path(__file__).resolve().parents[1]
GUIDE = "references/procedimento.md"
COMMAND = "scripts/extrair_base.py"
nodes = {
    "pedido": ("BaseRemix / tira a base dessa música", "SKILL.md", "# BaseRemix"),
    "arquivo": ("Seleção do arquivo de referência", GUIDE, "## 1."),
    "medir": ("BPM, grade e marcos do arranjo", GUIDE, "## 1."),
    "ffmpeg": ("FFmpeg: áudio estéreo a 44.100 Hz", COMMAND, "def read_audio"),
    "demucs": ("HTDemucs: quatro fontes estimadas", COMMAND, "def separate"),
    "voz": ("Voz da referência isolada", GUIDE, "## 2."),
    "residual": ("Instrumental = gravação − voz", GUIDE, "## 2."),
    "bateria": ("Pista 01 · bateria e percussão", COMMAND, '("01 Bateria'),
    "baixo": ("Pista 02 · baixo", COMMAND, '("02 Baixo'),
    "melodia": ("Pista 03 · toque, melodia e efeitos", COMMAND, '("03 Toque'),
    "opcional": ("Pista 04 · abertura estéreo e eco", GUIDE, "## 3."),
    "máscara": ("Máscara do conteúdo tonal sustentado", COMMAND, "def opening_echo"),
    "abertura": ("Abertura com atrasos de 14 e 26 ms", GUIDE, "## 3."),
    "eco": ("Eco filtrado em 0,75 / 1,5 / 2,25 tempos", GUIDE, "## 3."),
    "pausa": ("Pausa e viradas protegidas", GUIDE, "## 3."),
    "projeto": ("Synkopa com as pistas alinhadas", GUIDE, "## 4."),
    "wav": ("WAV estéreo da base", GUIDE, "## 4."),
    "ficha": ("Ficha da base com fonte e BPM", COMMAND, "info ="),
    "controle": ("Conferir duração, alinhamento e picos", GUIDE, "**Conferência mínima.**"),
    "emilio": ("Caso real · Base Emilio 140 BPM", GUIDE, "## 5."),
    "cascada": ("Refrão da Cascada e V2 aprovada", GUIDE, "## 5."),
    "reusar": ("Encaixar novo refrão na base salva", GUIDE, "## 6."),
    "sintetizar": ("Recriação com timbres próprios", GUIDE, "Se a próxima tarefa for"),
    "destino": ("Pasta da música em Arquivos de trabalho", "SKILL.md", "3. Para"),
    "previa": ("Prévia de remix em Em teste", "SKILL.md", "4. Para"),
}
connections = (
    ("pedido", "arquivo", "seleciona"), ("arquivo", "medir", "mede"),
    ("arquivo", "ffmpeg", "decodifica"), ("ffmpeg", "demucs", "alimenta"),
    ("demucs", "voz", "estima"), ("voz", "residual", "subtrai"),
    ("demucs", "bateria", "separa"), ("demucs", "baixo", "separa"),
    ("residual", "melodia", "separada após retirar bateria e baixo"),
    ("bateria", "projeto", "alinha no zero"), ("baixo", "projeto", "alinha no zero"),
    ("melodia", "projeto", "alinha no zero"), ("melodia", "máscara", "isola tons"),
    ("máscara", "abertura", "alimenta"), ("máscara", "eco", "alimenta"),
    ("abertura", "opcional", "mistura"), ("eco", "opcional", "mistura"),
    ("pausa", "opcional", "automatiza"), ("opcional", "projeto", "adiciona quando solicitado"),
    ("medir", "projeto", "define andamento"), ("medir", "pausa", "localiza"),
    ("projeto", "wav", "entrega áudio e sessão"), ("residual", "wav", "preserva mix"),
    ("wav", "controle", "valida"), ("projeto", "controle", "valida"),
    ("controle", "ficha", "registra"), ("wav", "destino", "salva"), ("projeto", "destino", "salva"),
    ("emilio", "cascada", "serviu de base"), ("cascada", "opcional", "aprovou tratamento"),
    ("emilio", "projeto", "exemplifica"), ("wav", "reusar", "recebe voz nova"),
    ("reusar", "previa", "gera"), ("medir", "sintetizar", "guia a recriação"),
    ("pedido", "reusar", "rota se pedida"), ("pedido", "sintetizar", "rota se pedida"),
)


def line_of(path, marker):
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    return next(i for i, line in enumerate(lines, 1) if marker in line)


def main():
    entities = [
        {"id": key, "label": label, "file_type": "code" if path.endswith(".py") else "document",
         "source_file": path, "source_location": f"L{line_of(path, marker)}"}
        for key, (label, path, marker) in nodes.items()
    ]
    edges = [
        {"source": a, "target": b, "relation": relationship, "confidence": "EXTRACTED",
         "confidence_score": 1.0, "source_file": nodes[a][1], "weight": 1.0}
        for a, b, relationship in connections
    ]
    graph = nx.DiGraph()
    for entity in entities:
        graph.add_node(entity["id"], **entity)
    for edge in edges:
        graph.add_edge(edge["source"], edge["target"], **edge)
    assert graph.number_of_nodes() == len(entities) and graph.number_of_edges() == len(edges)
    communities = cluster(graph)
    out = ROOT / "graphify-out"
    out.mkdir(exist_ok=True)
    if not to_json(graph, communities, str(out / "graph.json")):
        raise RuntimeError("Graphify recusou reduzir um grafo existente.")
    if not to_html(graph, communities, str(out / "graph.html")):
        raise RuntimeError("Graphify não exportou o HTML.")
    summary = [
        "# Grafo da BaseRemix", "",
        f"{graph.number_of_nodes()} nós e {graph.number_of_edges()} ligações rastreáveis ao procedimento, ao comando e à skill.",
        "A extração semântica foi anotada no script com apoio das fontes locais. O Graphify construiu, agrupou e exportou o grafo.",
        "", "## Caminho do comando", "",
        "Comando → referência → BPM e marcos → decodificação → HTDemucs → instrumental residual → pistas → WAV e Synkopa → conferência.",
        "", "## Decisões e conexões", "",
    ]
    for a, b, relationship in connections:
        summary.append(f"- **{nodes[a][0]}** → {relationship} → **{nodes[b][0]}**")
    summary += ["", "## Fontes", "", "- [Skill](../SKILL.md)", "- [Procedimento](../references/procedimento.md)",
                "- [Comando Python](../scripts/extrair_base.py)", "- [Grafo interativo](graph.html)"]
    (out / "GRAPH_REPORT.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print(f"{graph.number_of_nodes()} nós | {graph.number_of_edges()} ligações | {len(communities)} comunidades")


if __name__ == "__main__":
    main()
