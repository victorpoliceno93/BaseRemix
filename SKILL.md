---
name: baseremix
description: "BaseRemix. Quando pedirem ‘tira a base dessa música’, ‘tira a base da música de referência’ ou /baseremix, isole o instrumental e salve WAV e pistas alinhadas para remixes. Também orienta a reutilização de uma base salva quando pedida. Para recriação com sons próprios, analise a referência e produza uma base nova."
---

# BaseRemix

1. Use o arquivo de áudio anexado ou indicado. Se o usuário apontar uma pasta com uma só referência, use esse arquivo. Com várias opções e nenhuma indicação, pergunte qual faixa usar.
2. Confira o BPM, a grade e os marcos do áudio em pelo menos duas seções. Preserve o andamento, o encaixe das pistas, as pausas, as viradas e os efeitos.
3. Para **tirar a base**, siga o [procedimento](references/procedimento.md). Use `scripts/extrair_base.py` com HTDemucs, FFmpeg e, quando estiver disponível, Synkopa. Salve em uma pasta nova, com WAV e pistas alinhadas. Informe as limitações da separação observadas no teste.
4. Para **usar uma base salva**, faça uma cópia da base ou do trecho necessário. Ajuste o novo vocal ao pulso, ao tom e ao ponto de entrada, preservando a base.
5. Para **recriar com sons próprios**, use a referência para medir o ritmo, as notas, a estrutura e os efeitos. Depois programe a base com timbres próprios.

Se o pedido for alterar apenas um detalhe, mantenha a revisão em uma pista separada e compare os trechos protegidos com o WAV anterior. Use o [grafo](graphify-out/GRAPH_REPORT.md) para localizar as entradas, decisões e saídas.
