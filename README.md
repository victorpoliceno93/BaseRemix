# BaseRemix

Separe o instrumental de uma música de referência e guarde a base em WAV ou em um projeto Synkopa com pistas alinhadas. O arranjo mantém o ritmo, as pausas, as viradas e os efeitos capturados na referência.

```text
tira a base dessa música
```

Para usar com uma IA, entregue esta pasta e peça que leia [SKILL.md](SKILL.md). No Claude Code, o arquivo em [commands/baseremix.md](commands/baseremix.md) pode ser usado para registrar `/baseremix`.

## Como rodar

Use Python 3.11 ou posterior em um ambiente com NumPy, SciPy, PyTorch, Demucs e safetensors. Coloque o FFmpeg no PATH e obtenha localmente os [pesos HTDemucs compatíveis](https://huggingface.co/adefossez/HTDemucs/blob/main/955717e8.safetensors). Confirme o BPM da referência antes de salvar o projeto.

```text
python scripts/extrair_base.py --entrada referencia.wav --saida "Base da referência" --pesos /caminho/955717e8.safetensors --bpm 140 --sem-projeto
```

Para gerar o projeto Synkopa, troque `--sem-projeto` por `--synkopa <executável>`. Para usar GPU automaticamente, deixe `--device auto`. O comando processa arquivos locais e escreve a saída em uma pasta nova. Confira os requisitos e as opções no [procedimento detalhado](references/procedimento.md).

## Materiais

- [Skill BaseRemix](SKILL.md)
- [Procedimento para outra IA](references/procedimento.md)
- [Relatório do grafo](graphify-out/GRAPH_REPORT.md) e [dados JSON](graphify-out/graph.json)

## Licença

O código e a documentação deste repositório são gratuitos sob a [licença MIT](LICENSE). As ferramentas, os pesos de terceiros e as gravações usadas como referência são obtidos separadamente.
