# Procedimento da BaseRemix

| Pedido | Ação |
|---|---|
| Tirar a base da referência | Separar a voz e guardar o instrumental e suas pistas. |
| Usar a mesma base | Preservar o arranjo e encaixar outro vocal. |
| Recriar com timbres próprios | Medir o arranjo e programar suas partes com sons novos. |

## 1. Selecione e meça a referência

Identifique o áudio indicado. Confira duração e canais com FFprobe. Meça o pulso em dois trechos com bateria e confirme o BPM nos ataques reais. Marque, em segundos, as pausas, as viradas, as entradas fortes e a saída. Se a gravação variar de tempo, mantenha o movimento original e trate o BPM da sessão como guia.

## 2. Separe e preserve a mix

1. Decodifique a entrada em estéreo a 44.100 Hz. O comando usa HTDemucs com quatro fontes estimadas: bateria, baixo, acompanhamento e voz.
2. Calcule o instrumental subtraindo a voz estimada da gravação. Calcule a pista de acompanhamento subtraindo bateria e baixo do instrumental. Essa soma preserva o toque, os efeitos e as vinhetas que já estavam juntos na gravação.
3. Exporte todas as pistas a partir do tempo zero. Preserve os ganhos relativos. Use o mesmo ganho para o WAV completo e para as pistas quando precisar de folga.
4. A separação é uma estimativa. Confira possíveis restos de voz e efeitos colados ao acompanhamento antes de aprovar a base.

## 3. Adicione abertura e eco só quando forem pedidos

A pista opcional de efeito usa o conteúdo tonal sustentado do acompanhamento. O comando calcula uma máscara harmônica e separa esse envio da bateria. A abertura estéreo usa atrasos de **14 ms** e **26 ms** em lados opostos. O eco filtrado usa três repetições em **0,75**, **1,5** e **2,25 tempos**. Proteja as pausas e viradas com `--proteger INICIO FIM`, em segundos. O efeito fica inaudível nessas janelas, com transição suave nos limites.

Para uma edição localizada, preserve a mix anterior, deixe o efeito em pista separada e compare os WAVs. A diferença deve corresponder à edição autorizada.

## 4. Rode e confira os arquivos

```text
python scripts/extrair_base.py --entrada referencia.wav --saida Base --pesos 955717e8.safetensors --bpm 140 --sem-projeto
```

- `--referencias <pasta>`: escolha automática quando só houver um áudio elegível.
- `--synkopa <executável>`: cria um projeto com as pistas em zero. Use no lugar de `--sem-projeto`.
- `--abrir-toque --proteger 40.20 42.52`: exemplo de efeito com uma janela protegida. Meça os segundos na sua própria referência.
- `--demucs-site <diretório>`: caminho do Demucs quando ele estiver em outro ambiente Python.
- `--device auto|cpu|cuda` e `--passagens 1–4`: controles da separação local.

**Conferência mínima.** Compare a soma das pistas com o WAV, confira duração, estéreo e picos, verifique o BPM e a presença de todas as pistas no projeto. Audite as transições e qualquer vazamento de voz. Guarde a ficha da base junto aos arquivos exportados.

## 5. Caso que originou a BaseRemix

A Base Emilio foi montada a 140 BPM, com subidas, uma pausa antes de cada drop e caudas de efeito. Na prévia de teste com a voz da Cascada, o toque recebeu abertura estéreo e eco numa pista separada. As pausas e viradas foram protegidas. A parte central da prévia aprovada pôde ser conferida amostra por amostra no WAV completo. O caso documenta o método; cada gravação nova pede medições próprias.

## 6. Encaixe uma voz nova

Isole o vocal da faixa que vai entrar. Ajuste andamento e altura separadamente quando possível e confirme o encaixe do refrão na harmonia. Mantenha a base na grade salva. Compare o recorte utilizado com o WAV da base para detectar deslocamento ou efeito repetido.

Se a próxima tarefa for recriar a referência com sons próprios, meça as batidas, as notas do baixo e a harmonia para programar pistas novas. Registre quais timbres são aproximações e faça uma prévia para conferir a semelhança.
