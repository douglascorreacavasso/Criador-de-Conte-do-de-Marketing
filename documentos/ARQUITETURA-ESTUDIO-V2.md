# Criador de Conteúdo de Marketing — arquitetura ampliada V2.1
Autor: Douglas Corrêa Cavasso. Revisão: 17/12/2026. Estado: desenvolvimento experimental, não homologado.
Repositório oficial: https://github.com/douglascorreacavasso/Criador-de-Conte-do-de-Marketing
Branch de desenvolvimento: https://github.com/douglascorreacavasso/Criador-de-Conte-do-de-Marketing/tree/desenvolvimento/estudio-v2-1-20261217
Preservar main e a reconstrução V2 anterior. Este documento complementa a especificação V1 e a arquitetura combinada V4, sem substituir contratos existentes.

## 1. Objetivo e limites
Estúdio desktop integrado para criar materiais originais editáveis de marketing a partir de briefing, catálogo VA, ativos autorizados, receitas ResearchPack ou modelos próprios. Design, fotografia, vídeo, áudio, copy, carrosséis, animações, páginas e campanhas. Operação local, sem IA generativa ou custo externo por padrão; serviços opcionais com autorização explícita. Publicação e análise de resultados permanecem responsabilidades do Publicador e Analista. Marketron gerencia o circuito; não alterar catálogo mestre nem prometer resultados. Não inventar preços, estoque, depoimentos ou alegações.

## 2. Baseline e entrega real
- main conserva Tkinter, redação por regras, ResearchPack/CreativePack básico, experiências, modo aula e importação/exportação.
- A branch revisao/reconstrucao-v2-20261217 já contém composição V2 e prova MoviePy/FFmpeg V3. A nova branch deriva dela, sem remover funções.
- Protótipo V2.1 em studio/estudio.html, ícone Prisma Criativo, Canvas próprio, quatro modelos, camadas, texto, formas, carrosséis, persistência JSON, PNG, fotografia não destrutiva e storyboard estático. O renderizador studio/render_video.py usa FFmpeg/FFprobe externos e gera MP4 H.264, cenas de 1–15 s, até 20, 30 fps, formatos 1080×1080/1350/1920 e 1920×1080; trilha única opcional. Preview não tem áudio.
- Reexecução local em 17/12/2026: 10 verificações de interface aprovadas, vídeo de 2 cenas, 3 s, 1080×1080, H.264, com áudio de teste (não música). Evidência anterior em studio/evidencias/testes-v21.json; CI nova, homologação Windows e instalador ainda pendentes.
- O protótipo é implementação própria inspirada na organização funcional; NÃO é fork nem fusão comprovada de Marketifyall, Tela, Fabric ou MLT. Código externo não redistribuído nesta rodada. Tentativas anteriores de clone falharam por DNS. CreativePack experimental não aprovado. Capturas e vídeos de exemplo estão no ZIP local anterior; não constam do commit de fontes.

## 3. Estratégia de mimetismo e fusão
1. Comparar Marketifyall Design Editor e Tela, fixar SHAs, licenças, ativos, transitivas, builds e 20 operações de editor; escolher uma base única licenciada. OpenDesign é reserva. Penpot e Graphite fornecem referências de interface/design procedural, não dependências obrigatórias.
2. Aplicar paleta e ícone próprios; mapear layout por função (biblioteca, canvas, camadas, propriedades, timeline) em vez de copiar marcas ou ativos não autorizados. Preservar edição e projeto, não apenas imagem achatada.
3. Integrar Fabric.js como candidato prioritário, Konva como alternativa exclusiva. miniPaint/GEGL/libvips/OpenCV para foto, Inkscape/resvg para vetor. MLT como candidato principal de timeline, libopenshot como alternativa; OTIO para intercâmbio; FFmpeg para render e MoviePy para automação. OpenCut Classic e Kdenlive como referências. Audacity/SoX e Wavesurfer para áudio; Glaxnimate/Lottie e Blender para animação.
4. Isolar ferramentas de licenças distintas por interfaces suportadas; revisar obrigações antes de redistribuir. Não presumir que subprocesso elimina GPL/LGPL/MPL ou outros requisitos. Registrar SBOM, versões fixadas, avisos e origem de ativos. Fontes oficiais e candidatos detalhados em FUSAO-OPEN-SOURCE-V2.md.
5. Um aplicativo, um banco e projeto canônico, um instalador, motores sob demanda. PySide6/Qt WebEngine + TypeScript candidatos; alternativa Electron. SQLite local e arquivos relativos. Nenhum servidor remoto obrigatório.

## 4. Módulos funcionais previstos (50; nomes propostos, não executáveis independentes)
| Grupo | Motores |
|---|---|
| 01–08 Design | CreativeCanvas, VectorStudio, LayerEngine, NodeDesign, TemplateEngine, BrandEngine, ColorEngine, TypographyEngine |
| 09–16 Fotografia | PhotoStudio, BackgroundEngine, MaskEngine, ProductStudio, ShadowEngine, LightEngine, TextureEngine, ImageComposer |
| 17–19 Formatos | CarouselEngine, LayoutEngine, ResizeEngine |
| 20–29 Vídeo e animação | VideoStudio, TimelineEngine, TransitionEngine, MotionEngine, Animation2D, Animation3D, SceneEngine, RenderEngine, SubtitleEngine, StoryboardEngine |
| 30–34 Áudio | AudioStudio, VoiceEngine, MusicEngine, SoundFXEngine, AudioMixer |
| 35–40 Redação | CopyEngine, HeadlineEngine, CTAEngine, SEOEngine, LandingPageEngine, EmailCreativeEngine |
| 41–44 Automação | MimetismEngine, VariationEngine, BatchCreativeEngine, PlatformEngine |
| 45–50 Controle | PreviewEngine, QualityEngine, ExperienceEngine, WorkflowEngine, CreativePackEngine, ProjectEngine |

## 5. Bancadas previstas (25)
| Nº | Bancada | Base/objetivo |
|---|---|---|
| 01 | Projetos | SQLite, revisão e recuperação |
| 02 | Produtos | VA, importação local |
| 03 | Biblioteca multimídia | ativos, metadados, licença e hash |
| 04 | Identidade visual | logotipo, fontes, paleta, templates |
| 05 | Gráfico | Fabric/Marketifyall/Tela |
| 06 | Vetorial | Inkscape/Graphite/resvg |
| 07 | Fotográfico | miniPaint/FOTON/libvips |
| 08 | Produtos e cenários | IMAGINE/Blender/VOTRA |
| 09 | Carrosséis | páginas, consistência, formatos |
| 10 | Audiovisual | MLT/FFmpeg/VID&A |
| 11 | Animações 2D | Glaxnimate/Lottie |
| 12 | Animações 3D | Blender/Studio Games |
| 13 | Áudio | ORFEU, mixer, ondas |
| 14 | Narração | ORFEU, voz autorizada |
| 15 | Redação | MRC, regras, LanguageTool/Vale |
| 16 | Páginas | HTML responsivo |
| 17 | E-mails | templates e prévia |
| 18 | Mimetismo | CIS/OTA/OCROTA, referências autorizadas |
| 19 | Montagem | composição multimídia |
| 20 | Variações | alternativas comparáveis |
| 21 | Produção em massa | lote, cancelamento, limites |
| 22 | Automação | RIP Studio |
| 23 | Simulador | perfis versionados por canal |
| 24 | Qualidade | CIS/CERBERUS, verificação objetiva e revisão |
| 25 | Exportação | CreativePack, manifesto, aprovação |

A implementação V2.1 cobre apenas subconjuntos. As bancadas não devem apresentar sucesso falso quando uma ferramenta não estiver conectada.

## 6. Interface e identidade
Prisma Criativo: prisma, lápis e brilho; proposta de ícone próprio SVG/PNG/ICO, sem substituir ícone legado até aprovação. Paleta base #11101B, painel #1B1928, violeta #B89AFF, cobre #F3C792, menta #79E8CF, texto #F2EFFA, secundário #A19BB1. Tipografia legível, foco e contraste, layout redimensionável, tema escuro/claro a avaliar.
Barra superior: novo, abrir, importar, salvar, desfazer/refazer, prévia e exportar. Esquerda: bancadas, biblioteca e ferramentas. Centro: canvas/monitor. Direita: camadas, propriedades, efeitos, guias, zonas seguras. Inferior: páginas/timeline/ondas/histórico. Rodapé: progresso, diagnóstico, CPU/RAM/GPU reais quando suportados. Modo aula com dados fictícios, sem rede e sem contaminar experiências reais.

## 7. Fluxograma
```mermaid
flowchart TD
  P[Pesquisador / ResearchPack] --> B[Briefing e fatos]
  VA[VA / catálogo autorizado] --> B
  A[Ativos e identidade] --> B
  B --> T[Receitas, modelos e variantes]
  T --> E[Design / foto / vídeo / áudio / copy / animação]
  E --> F[Adaptação por perfil e formato]
  F --> R[Render local]
  R --> Q[QA: CIS e verificadores]
  Q -->|falha| E
  Q -->|revisão humana| AP[Aprovação vinculada ao hash]
  AP --> CP[CreativePack]
  CP --> PUB[Publicador / Marketron]
  PUB --> AN[Analista]
  AN --> M[MRC / Nerael: experiências verificadas]
  M --> T
```
Nenhuma aprovação automática ou envio externo neste estúdio.

## 8. Contratos, dados e execução
CreativeRequest/ResearchPack: ID, revisão, produto, fatos com fonte e data, ativos, direitos, público, canal, receita e versão. ProjetoCriativo: schema, ID, briefing snapshot, assets SHA-256, camadas com transformações, páginas, cenas, tracks/clips, efeitos, perfil, revisão pai, histórico. Timeline canônica em milissegundos ou frames racionais, sem sobreposição ambígua, áudio com ganho, recorte, fade, waveform; export OTIO opcional. SQLite: projects, assets, revisions, layers, scenes, audio_tracks, profiles, renders, approvals, jobs, experiences. Originais imutáveis; undo/redo; revisão e migração versionadas; salvar/reabrir sem perdas.
CreativePack definitivo: manifest, IDs, revision/hash, variantes, mídias finais + projeto editável, formatos/dimensões/duração, fontes/licenças, QA, revisão de alegações e estado de aprovação. Sem credenciais. Alteração invalida aprovação. Validação do manifesto e hashes antes de exportar ao Publicador. Não rotular exported como published.
API local opcional autenticada e restrita a loopback: projetos, ativos, revisões, preview/render, jobs/progresso/cancelamento, QA, aprovação e export. Adaptadores: handshake, versão, capacidades, timeout, erro explícito, idempotência, logs e rollback. FOTON, IMAGINE, ORFEU, VID&A, CIS, OTA, OCROTA, VOTRA, MRC/MRCF, RIP Studio, VA, CMP, MARKETRON, NERAEL, Studio Games/PLAYER, Arquiteto Infinity opcional, Pesquisador/Publicador/Analista. Manter alternativas locais quando possível, não inventar integrações.

## 9. Qualidade, formatos e desempenho
Presets 1:1, 4:5, 9:16, 16:9, 2:3, banners e foto de loja. Perfis de canais versionados com fonte/data, não assumir regras imutáveis. PNG/JPEG, SVG, TXT/HTML, MP4, WAV/MP3 se disponível, SRT, JSON e projeto editável. Detectar dimensões, cortes, margens, contraste, áudio, links, ativos ausentes, preço e alegações. Verificar a mídia real com FFprobe, leitura de pixels e inspeção humana. Sem renderizador, estado parcial, jamais MP4 fictício.
N1 rascunho, N2 básico, N3 comercial, N4 profissional, N5 avançado, N6 premium, N7 cinematográfico, N8 alta resolução, N9 3D realista, N10 máxima qualidade disponível; metas, não garantias. Orçamento inicial de máquina: 32 GB RAM, 12 GB VRAM; proxies, cache, limites de paralelismo, carregamento sob demanda.
Lote exemplificativo: até 56 peças variadas por produto, 100 produtos = 5600 potenciais; verificar recursos, direitos e qualidade, permitir pausa/cancelamento, não disparar automaticamente.

## 10. Roadmap e critérios de aceite
| Rodada | Entrega/aceite |
|---|---|
| 01 | Baseline, preservar núcleo anterior |
| 02 | Auditoria de licenças e dependências, build de 2 candidatos |
| 03 | Interface base, comparação de telas reais |
| 04 | Biblioteca, persistência e revisão |
| 05 | Canvas editável e regressão |
| 06 | Fotografia não destrutiva e antes/depois |
| 07 | Templates e marcas |
| 08 | Carrosséis editáveis e exportação |
| 09 | Timeline multipista, clipes/legendas/sincronismo |
| 10 | Áudio com mixer e ondas |
| 11 | Animações 2D/3D e render real |
| 12 | Redação e verificação de fatos |
| 13 | Mimetismo estrutural com material autorizado |
| 14 | Adaptadores próprios com testes de contrato |
| 15 | Lote com recuperação e cancelamento |
| 16 | Perfis e equivalência preview/export |
| 17 | QA, CreativePack e aprovação persistente |
| 18 | Estresse, regressão e falhas injetadas |
| 19 | Instalador único Windows MSI/EXE, atualização/rollback |
| 20 | Homologação final e publicação aprovada |

Testar 3 produtos (físico, digital, serviço), 6 formatos, 100 ativos, 10 páginas, clipes e áudio sincronizado, falhas de ativo, fonte, FFmpeg, licença e revisão. Sem sobrescrever originais. Usar testes unitários, integração, visual, estresse e regressão. Registrar logs, evidências e métricas reais; seguir Protocolo Universal e PTSA (branch/PR, sem auto-merge, sem inventar ciclos). Windows limpo, instalador único e index raiz apenas para download/aviso de programa de computador. Não anunciar release antes de homologação.
