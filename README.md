# Criador de Conteúdo de Marketing

Fundação local V0.1.0: primeira bancada de redação por regras, sem IA. Python 3.10+ com Tkinter. `python -m app` abre janela, `python -m app --autoteste` executa exemplo; `python -m unittest discover -s tests -v` testa. Modo aula sem gravação; histórico local opcional. Imagem, vídeo, editor, contratos e instalador ainda pendentes. [Especificação](documentos/ESPECIFICACAO.md). Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais da bancada e CLI `python -m app --entrada arquivo.json --chamada-id ID` registram experiências e falhas. Modo aula/autoteste isolados. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1), `--exportar-experiencias pacote.json`. Feedback humano modifica peso; não prova eficácia, aprovação de campanha ou entrega remota. ID externo deduplica registro, não execução. Exportação proposta SkillExperiencePack sem conteúdo bruto; importação Nerael e seleção contextual pendentes.

## Rodada V5 — prova de integração
Render de storyboard MP4 por MoviePy/FFmpeg, fotos, clipes e trilha opcional. Teste de decodificação de duas cenas; timeline interativa e integração de áudio ainda pendentes.
Executar: `python -m app.video_v3 --help`. Instalar dependências de desenvolvimento conforme requirements.txt. Arquitetura: [V4 combinada](documentos/ARQUITETURA-COMBINADA-V4-20261217.md). Testes em CI vinculados ao commit; não homologação. Sem alteração da entrada legada, sem release ou instalador novo.
