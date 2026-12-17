# Grafo da BaseRemix

25 nós e 36 ligações rastreáveis ao procedimento, ao comando e à skill.
A extração semântica foi anotada no script com apoio das fontes locais. O Graphify construiu, agrupou e exportou o grafo.

## Caminho do comando

Comando → referência → BPM e marcos → decodificação → HTDemucs → instrumental residual → pistas → WAV e Synkopa → conferência.

## Decisões e conexões

- **BaseRemix / tira a base dessa música** → seleciona → **Seleção do arquivo de referência**
- **Seleção do arquivo de referência** → mede → **BPM, grade e marcos do arranjo**
- **Seleção do arquivo de referência** → decodifica → **FFmpeg: áudio estéreo a 44.100 Hz**
- **FFmpeg: áudio estéreo a 44.100 Hz** → alimenta → **HTDemucs: quatro fontes estimadas**
- **HTDemucs: quatro fontes estimadas** → estima → **Voz da referência isolada**
- **Voz da referência isolada** → subtrai → **Instrumental = gravação − voz**
- **HTDemucs: quatro fontes estimadas** → separa → **Pista 01 · bateria e percussão**
- **HTDemucs: quatro fontes estimadas** → separa → **Pista 02 · baixo**
- **Instrumental = gravação − voz** → separada após retirar bateria e baixo → **Pista 03 · toque, melodia e efeitos**
- **Pista 01 · bateria e percussão** → alinha no zero → **Synkopa com as pistas alinhadas**
- **Pista 02 · baixo** → alinha no zero → **Synkopa com as pistas alinhadas**
- **Pista 03 · toque, melodia e efeitos** → alinha no zero → **Synkopa com as pistas alinhadas**
- **Pista 03 · toque, melodia e efeitos** → isola tons → **Máscara do conteúdo tonal sustentado**
- **Máscara do conteúdo tonal sustentado** → alimenta → **Abertura com atrasos de 14 e 26 ms**
- **Máscara do conteúdo tonal sustentado** → alimenta → **Eco filtrado em 0,75 / 1,5 / 2,25 tempos**
- **Abertura com atrasos de 14 e 26 ms** → mistura → **Pista 04 · abertura estéreo e eco**
- **Eco filtrado em 0,75 / 1,5 / 2,25 tempos** → mistura → **Pista 04 · abertura estéreo e eco**
- **Pausa e viradas protegidas** → automatiza → **Pista 04 · abertura estéreo e eco**
- **Pista 04 · abertura estéreo e eco** → adiciona quando solicitado → **Synkopa com as pistas alinhadas**
- **BPM, grade e marcos do arranjo** → define andamento → **Synkopa com as pistas alinhadas**
- **BPM, grade e marcos do arranjo** → localiza → **Pausa e viradas protegidas**
- **Synkopa com as pistas alinhadas** → entrega áudio e sessão → **WAV estéreo da base**
- **Instrumental = gravação − voz** → preserva mix → **WAV estéreo da base**
- **WAV estéreo da base** → valida → **Conferir duração, alinhamento e picos**
- **Synkopa com as pistas alinhadas** → valida → **Conferir duração, alinhamento e picos**
- **Conferir duração, alinhamento e picos** → registra → **Ficha da base com fonte e BPM**
- **WAV estéreo da base** → salva → **Pasta da música em Arquivos de trabalho**
- **Synkopa com as pistas alinhadas** → salva → **Pasta da música em Arquivos de trabalho**
- **Caso real · Base Emilio 140 BPM** → serviu de base → **Refrão da Cascada e V2 aprovada**
- **Refrão da Cascada e V2 aprovada** → aprovou tratamento → **Pista 04 · abertura estéreo e eco**
- **Caso real · Base Emilio 140 BPM** → exemplifica → **Synkopa com as pistas alinhadas**
- **WAV estéreo da base** → recebe voz nova → **Encaixar novo refrão na base salva**
- **Encaixar novo refrão na base salva** → gera → **Prévia de remix em Em teste**
- **BPM, grade e marcos do arranjo** → guia a recriação → **Recriação com timbres próprios**
- **BaseRemix / tira a base dessa música** → rota se pedida → **Encaixar novo refrão na base salva**
- **BaseRemix / tira a base dessa música** → rota se pedida → **Recriação com timbres próprios**

## Fontes

- [Skill](../SKILL.md)
- [Procedimento](../references/procedimento.md)
- [Comando Python](../scripts/extrair_base.py)
- [Grafo interativo](graph.html)
