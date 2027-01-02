# Criador de Conteúdo de Marketing — seleção para fusão V2
Pesquisa documental: 17/12/2026. Status: candidatos, não integrados. As funcionalidades descritas pelos autores não foram homologadas localmente. Não foram clonados ou compilados os projetos de terceiros. A interface entregue é implementação própria baseada no padrão funcional observado nas descrições dos editores; não é um fork deles.

## GitHub — base e módulos
| Projeto e fonte | Aproveitamento | Prioridade / forma |
|---|---|---|
| [Marketifyall Design Editor](https://github.com/Aadilhassan/Marketifyall-design-Editor) | React/TS/Fabric, modelos, redimensionamento, marca, timeline e exportação | A — candidato a base única. MIT declarada; conferir SDKs, patches e ativos antes de copiar |
| [Tela](https://github.com/heyimjames/tela) | Camadas, formatos publicitários, temas, auto layout, operação local | A — segunda base se a primeira falhar; MIT declarada; projeto sem compromisso de roadmap |
| [OpenDesign](https://github.com/clawnify/OpenDesign) | Preact/Fabric, modelos sociais e SQLite | B — aproveitar ideias e módulos após auditoria de licença e dependências |
| [Fabric.js](https://github.com/fabricjs/fabric.js) | Editor de objetos e SVG | A — biblioteca MIT |
| [Konva](https://github.com/konvajs/konva) | Alternativa ao Fabric | C — não manter dois canvases principais |
| [Penpot](https://github.com/penpot/penpot) | Componentes, guias, interface, SVG | B — referência e componentes MPL-2.0 após análise |
| [Graphite](https://github.com/GraphiteEditor/Graphite) | Design procedural por nós | B — MIT/Apache-2.0, exceções e marca; alpha, não base |
| [miniPaint](https://github.com/viliusle/miniPaint) | Editor de imagens com camadas | A — MIT, módulos fotográficos |
| [React Image Editor](https://github.com/ascentspark/react-image-editor) | Filtros, recorte e componentes fotográficos | A — MIT declarada; modelos opcionais exigem licença própria |
| [OpenCut](https://github.com/OpenCut-app/OpenCut) | Interface de vídeo e timeline | B — MIT; reescrita em curso, avaliar classic antes |
| [OpenCut classic](https://github.com/OpenCut-app/opencut-classic) | Versão anterior indicada pelo projeto | B — avaliar dependências e edição offline |
| [MLT](https://github.com/mltframework/mlt) | Composição audiovisual multipista | A — biblioteca LGPL, módulos e build precisam revisão |
| [libopenshot](https://github.com/OpenShot/libopenshot) | Edição e keyframes | B — LGPL-3.0 ou comercial; alternativa a MLT |
| [OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO) | Intercâmbio de timeline | A — adaptador; não renderiza |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | Render e validação via ffprobe | A — revisar LGPL/GPL conforme build |
| [MoviePy](https://github.com/Zulko/moviepy) | Vídeos em lote | B — automação; candidato complementar |
| [Audacity](https://github.com/audacity/audacity) | Edição sonora | B — GPLv3; ferramenta externa |
| [Wavesurfer.js](https://github.com/katspaugh/wavesurfer.js) | Forma de onda | A — componente; verificar versão/licença |
| [libvips](https://github.com/libvips/libvips) | Imagem em lote | A — biblioteca; verificar redistribuição |
| [OpenCV](https://github.com/opencv/opencv) | Visão clássica e geometria | A — via adaptador OTA/CIS |
| [resvg](https://github.com/linebender/resvg) | Renderização SVG | A — teste de fontes e SVG |
| [darktable](https://github.com/darktable-org/darktable) | Fotografia RAW | B — ferramenta externa |
| [RawTherapee](https://github.com/RawTherapee/RawTherapee) | Revelação RAW | C — alternativa |
| [LanguageTool](https://github.com/languagetool-org/languagetool) | Revisão de português | B — serviço local; licença por componente |
| [Vale](https://github.com/errata-ai/vale) | Regras de marca e estilo | B — CLI |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) | OCR de peças | B — validação |
| [Hypothesis](https://github.com/HypothesisWorks/hypothesis) | Testes por propriedades | A — desenvolvimento |
| [Playwright](https://github.com/microsoft/playwright) | Regressão visual e funcional | A — desenvolvimento |

A = avaliação prioritária; B = expansão; C = alternativa. As últimas bibliotecas complementares constam como candidatas conhecidas e requerem auditoria individual. Não somar as duas bases principais ou os dois motores de vídeo.

## Fora do GitHub — fontes oficiais e downloads
| Projeto | Fonte | Integração proposta |
|---|---|---|
| GIMP | https://developer.gimp.org/core/setup/git/ | edição raster por procedimento suportado, exportação |
| GEGL | https://www.gegl.org/ | filtros e grafos de processamento |
| Inkscape | https://gitlab.com/inkscape/inkscape | vetores e CLI |
| Kdenlive | https://invent.kde.org/multimedia/kdenlive | referência de timeline; MLT como backend |
| Krita | https://invent.kde.org/graphics/krita | pintura digital, importação/exportação |
| Glaxnimate | https://glaxnimate.org/download/ | animação vetorial |
| Blender | https://projects.blender.org/blender/blender | cena 3D e render via processo local |
| FFmpeg | https://ffmpeg.org/legal.html | fontes, build e licenças |
| darktable | https://www.darktable.org/install/ | tratamento RAW e processamento |
| RawTherapee | https://www.rawtherapee.com/ | alternativa RAW |

## Método de fusão
1. Fixar commit e inventariar licenças de Marketifyall e Tela, construir ambos sem rede em execução, medir 20 operações básicas. Escolher somente uma base.
2. Criar ramo local da base escolhida com avisos de atribuição; retirar marca e ativos de terceiros que não estejam licenciados para redistribuição. Portar paleta e ícone próprios.
3. Adaptar o núcleo atual Python (redação, ResearchPack, CreativePack, experiências) por API local autenticada, preservando CLI e regressão; migrar projetos por esquema versionado.
4. Usar uma representação de projeto para camadas, ativos, páginas e timeline. Importar módulos de miniPaint/React Image Editor apenas se a base não entregar a capacidade equivalente. MLT/FFmpeg em processos locais; OpenTimelineIO para intercâmbio. Ferramentas GPL/MPL e modelos exigem análise de compatibilidade e distribuição antes da inclusão, mesmo se executados separadamente.
5. Adaptadores FOTON, IMAGINE, ORFEU, VID&A, CIS/OTA/OCROTA, MRC, RIP, VA, MARKETRON, Publicador e Analista: handshake de versão, capacidades, execução, cancelamento, progresso, arquivo de entrada/saída, hash, logs, rollback. Nunca simular sucesso.
6. Validar modo offline, 3 campanhas reais/fictícias, 6 formatos, persistência, 100 ativos, 10 páginas, falhas de render e revisão humana. Somente então empacotar Windows (MSI/EXE), atualizar index e aprovar via PTSA.

## Visual
Prisma Criativo: símbolo de prisma com lápis e brilho, sem marca de terceiros; arquivos SVG, PNG, ICO. Paleta própria: base #11101B; painéis #1B1928; violeta #B89AFF; cobre #F3C792; menta #79E8CF; texto #F2EFFA. Interface: barra de ações, bancadas, biblioteca, composição, propriedades, camadas, páginas e status de motores. A identidade é proposta para aprovação, não substitui a marca atual no GitHub.
