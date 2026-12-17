# Criador de Conteúdo de Marketing V2.1 — rodada local

Abra `estudio.html` no Chrome/Edge/Chromium. Não requer conexão, IA ou instalação para a interface. Preserve a V2 anterior. Ícone e paleta Prisma Criativo mantidos. Esta é uma evolução do protótipo, não uma fusão efetiva dos projetos externos.

## Fotografia
Abra Fotos, importe uma imagem e selecione a camada. Brilho (rotulado exposição), contraste, saturação, escala de cinza, recorte central e espelhamento são não destrutivos. Comparação e restauração na composição, desfazer/refazer, persistência em JSON. Imagem de teste usa a peça ilustrativa atual.

## Vídeo
Abra Vídeo; cada página representa uma cena estática, com duração inteira de 1 a 15 s. Duplique, altere a ordem e reproduza; a prévia não contém áudio. Exporte o roteiro JSON (até 20 cenas). Para criar MP4, instale Python 3 e FFmpeg/FFprobe no PATH, com libx264 e AAC quando usar trilha. A partir da pasta de extração:

```
python render_video.py roteiro-video.json campanha.mp4
python render_video.py roteiro-video.json campanha-com-audio.mp4 --audio trilha.wav
```

O destino não pode existir. O script renderiza cortes secos, 30 fps, H.264, com dimensão da primeira cena, ajustando as demais sem distorção mediante barras. Trilha opcional local é cortada ou completada com silêncio. Não há edição de clipes, áudio multipista, transições ou instalação automática. FFmpeg não está redistribuído no ZIP; o adaptador foi executado com a versão disponível no ambiente de teste Linux.

## Evidências
`evidencias/` contém capturas reais de Chromium executando o HTML, projeto de teste, roteiro, PNG e dois MP4 produzidos a partir das duas cenas (um silencioso, outro com tom de teste, não música). `testes.json` registra 10 verificações de interface; `render*.json` registra conferência via FFprobe. Os testes de interface usaram `set_content` por bloqueio de navegação file:// no ambiente de teste; instalação e execução em Windows ainda não homologadas. Para repetir, instalar Playwright Python e Chromium, adaptar o caminho do navegador em `testar_interface.py` caso necessário e executá-lo. O roteiro e projeto demonstrativos são fictícios e não constituem campanha aprovada.

## Seleção de base
Marketifyall continua candidato principal pela cobertura gráfica e timeline descrita; Tela é alternativa local-first para design; Fabric.js é biblioteca candidata. Ambos os primeiros declaram MIT, porém a análise de dependências e ativos, build e execução comparativa ainda são necessários. Tentativas locais de `git ls-remote` em ambos falharam por resolução DNS. Nenhuma gravação no GitHub. Mantido o Canvas próprio enquanto não é possível obter e compilar o código-base. Nenhum motor próprio externo foi conectado nesta rodada. CreativePack ainda experimental; não utilizar como pacote aprovado para o Publicador.

## V2.2 — mixer multipista (rodada de desenvolvimento)
Mantenha `audio.js` ao lado de `estudio.html`. Na aba Áudio, importe até seis WAV PCM 16-bit mono/estéreo (8–48 kHz), total de 12 MiB. Cada faixa tem posição, recorte, ganho, mute e forma de onda; o projeto JSON guarda as fontes. Mix estéreo PCM 16-bit a 24 kHz, com duração das cenas, normalização de pico somente quando excede 0,98 e silêncio onde necessário. Ouvir mix e exportar WAV não modificam originais. A prévia de vídeo continua silenciosa; o roteiro exportado com áudio usa CreativeVideo.v2 e o mesmo comando de render V1, sem --audio. A saída permanece rascunho. Não há MLT, ORFEU, edição de vídeo em camadas ou sincronismo de prévia em tempo real. Não redistribui FFmpeg. Ensaio automatizado: `python -m studio.testar_multipista` com Chromium via Playwright e FFmpeg/FFprobe. O resultado da nova CI deve ser verificado antes de aprovar. As capturas do pacote local V2.1 não foram todas incluídas no GitHub; o workflow novo gera suas próprias evidências.

## Pacote multimídia de revisão
A partir da raiz do repositório, exporte o projeto JSON e o roteiro de vídeo no estúdio, então execute `python -m studio.creativepack build projeto-criativo.json roteiro-video-v2.json campanha.zip --video` (omita --video para somente PNGs e mix, quando presente). Verifique com `python -m studio.creativepack verify campanha.zip`. Pillow necessário; FFmpeg/FFprobe só para MP4. ZIP contém projeto editável, PNGs, WAV/MP4 quando aplicável, tamanhos, dimensões e SHA-256. A verificação comprova integridade, não autoria/autenticidade, licença, alegações ou equivalência visual. Schema CreativeMediaPack.v1 deliberadamente distinto do CreativePack textual V1; sempre rascunho e ainda incompatível com o Publicador. Nenhum envio externo.
