# Criador de Conteúdo de Marketing — especificação V1

**Estado:** desenho para desenvolvimento, 16/12/2026. Nome funcional provisório. Especialista independente; reaproveitar o estúdio Marketron M04/M05/M06 como bibliotecas compatíveis, sem remover funções existentes antes de equivalência comprovada.

## 1. Missão
Transformar briefing, fatos do produto e receitas de marketing em materiais publicitários originais e editáveis: texto, imagens, carrosséis, vídeo, áudio e páginas promocionais. Não faz pesquisa ampla de técnicas (Pesquisador), não dispara anúncios (Publicador/CMP), não altera catálogo mestre VA. Funciona também sem receita externa, por modelos locais.

## 2. Bancadas
| Mesa | Recursos |
|---|---|
| Briefing | Seleção/importação de produto e revisão, público, objetivo, tom, mensagem, benefícios verificados, CTA, restrições, receita e fonte |
| Biblioteca de ativos | Fotos, logos próprios, fontes, licenças, identidade visual, paletas, música e narração; tags e versões |
| Redação | Título, descrição, legenda, hashtags, FAQ, e-mail, CTA e SEO; edição por trecho, alternativas, checagem de fatos e repetição |
| Imagem | Recorte, máscara/fundo, ajuste de cor, enquadramento, logo, selos com dados confirmados, texto, camadas móveis, ordem, alinhamento, guias, desfazer/refazer |
| Carrossel | Cartões, sequência, consistência, edição por cartão, reutilização de layout |
| Vídeo | Storyboard, timeline, duração por cena, foto/vídeo, zoom, transição, corte, legenda/SRT, CTA final e áudio sincronizado |
| Áudio | Importação de voz/trilha autorizada, recorte, fade, volume, mixer, ducking, equalização, normalização, auditoria de pico e silêncio |
| Páginas e formatos | Página promocional com link comercial, perfis versionados por formato/canal, exportação responsiva |
| Mesa de mimetismo | Receita estrutural recebida, referência autorizada e material próprio lado a lado; não replicar expressão protegida |
| Comparador / QA | Três propostas lado a lado, contraste, legibilidade, cortes, zonas seguras, arquivos, áudio, links, marca e alegações |
| Exportação | Projeto editável e mídia final, manifesto e hash, pedido de revisão/aprovação; sem marcar como publicado |
| Modo aula | Produto fictício, produção de texto, arte, vídeo, revisão e exportação |

## 3. Fluxo e motor
Briefing → validação de fatos e ativos → seleção de receita/modelo → geração de propostas → edição não destrutiva → adaptação aos perfis → renderização → auditoria → revisão humana → exportação. Arquivos originais ficam intactos; cada revisão tem identificador e hash. Alterar peça aprovada invalida aprovação daquela revisão. Preservar preço/estoque com origem e timestamp; preço desconhecido pode ser omitido. Não inventar promoção, depoimento, selo, especificação ou disponibilidade. Usar CTA com link comercial autorizado e não impor GitHub.

Renderização local clássica por Pillow, HTML/CSS e FFmpeg quando disponível. Ausência de FFmpeg entrega storyboard e aviso, não MP4 fictício. IMAGINE, VID&A e ORFEU opcionais para funções especializadas; CIS/OCROTA podem auditar, desde que contratos e modos de custo/IA sejam verificados. Não depender de modelos externos.

## 4. Perfis e formatos
PNG/JPEG, TXT/HTML, MP4, WAV, MP3 quando codec disponível, SRT, JSON, projeto editável. Presets 1:1, 4:5, 9:16, 16:9, 2:3, banner e foto de loja. São presets de criação; requisitos do canal devem ser validados por perfil versionado antes de exportação ao Publicador. A tela diferencia prévia de saída final. Auditoria mínima: dimensões, margens, contraste nominal, ausência de texto cortado, duração, pico de áudio, presença de ativos, links e hashes. Resultados subjetivos exigem revisão humana.

## 5. Dados e interface
ProjetoCriativo, briefing_snapshot, ativo/licenca, camada, cartao, cena, faixa_audio, perfil_versao, revisao, auditoria, aprovacao. Entrada CreativeRequest: fatos verificados, receita/revisão, público, CTA, ativos, canais. Saída CreativePack: variantes, projeto editável, arquivos relativos e SHA-256, dimensões/duração, licenças, claims_review, quality_report, approval_state. Nenhuma credencial. Salvar e reabrir projeto sem perdas.

## 6. Desenvolvimento
C1: extrair núcleo reutilizável de redator/designer/vídeo atual com testes de equivalência. C2: biblioteca de ativos e editor de camadas, logos e carrossel. C3: timeline e legendas, áudio avançado. C4: perfis, páginas, comparador, exportação e contrato com Pesquisador/Marketron. C5: auditoria, modo aula, instalação e testes isolados. Manter versão anterior funcional durante transição.

## 7. Aceite
- Gerar 3 variantes originais para produto físico, digital e serviço; 6 formatos por produto com inspeção de arquivos e leitura visual.
- Editar camadas, trocar logo, mover e desfazer; salvar/reabrir preservando projeto e original.
- Vídeo de 2–6 cenas com legenda e trilha; conferir duração, sincronismo e quadros, testar sem FFmpeg e sem áudio.
- Injetar foto ausente, texto longo, fonte ausente, preço desconhecido e alegação sem fonte; alertar ou bloquear conforme criticidade.
- Importar ResearchPack e exportar CreativePack; confirmar hashes, revisão e ausência de envio externo. Testar formatos Windows e interoperabilidade.
 
## Requisitos transversais
Aplicação desktop Windows utilizável isoladamente, com banco SQLite próprio, interface e identidade próprias, documentação e modo aula com dados fictícios, instalador único, atualização e rollback conforme protocolo universal/PTSA. Reutilizar bibliotecas e ferramentas existentes mediante contrato versionado, sem copiar integralmente outros programas nem exigir suas instalações para o núcleo local. Cada especialista tem histórico, diagnóstico, exportação e importação manual; integração com Marketron por arquivo ou API local autenticada, opcional. Modo sem IA e custo zero por padrão; conectores com IA/custo só mediante autorização e verificação de capacidades. Respeitar licenças, termos de acesso, consentimento, privacidade e limites de plataformas. Não copiar marcas, artes ou textos de terceiros; não inventar especificações, resultados ou provas. Sem chamadas externas no modo aula.

Contratos comuns em ARQUITETURA-ESPECIALISTAS.md. Evidências reais, testes unitários, integrados, regressão e homologação Windows são exigidos antes de anunciar conclusão. Não há código nem instalador aprovado por esta especificação.

## 8. Estrutura técnica V1.1 — implementação prevista
| Módulo | Entrada → saída |
|---|---|
| briefing | ResearchPack + catálogo autorizado → briefing imutável |
| assets | Ativos, licença e hash → biblioteca versionada |
| copywriter | Briefing + receita → textos editáveis e revisão de fatos |
| canvas | Camadas, máscaras, textos, guias → projeto gráfico editável |
| carousel | Layout/cartões → sequência de peças |
| timeline | Cenas, clipes, legenda, transições → roteiro editável |
| audio | Faixas, recortes, volume, efeitos → mixagem e auditoria |
| render | Projeto + perfil → PNG/JPEG/MP4/WAV/SRT ou fallback declarado |
| quality | Artefatos + regras → diagnóstico e bloqueios |
| approval_export | Revisão aprovada → CreativePack com manifesto |

### Persistência
projects(id, product_id, product_revision, brief_json, current_revision); assets(id, sha256, relative_path, license, source); revisions(id, project_id, parent_id, manifest_json, status); layers(id, revision_id, z_order, kind, transform_json, asset_id, style_json); scenes(id, revision_id, position, duration_ms, scene_json); audio_tracks(id, revision_id, asset_id, offset_ms, trim_json, gain); profiles(id, version, channel, constraints_json, source); renders(id, revision_id, profile_id, path, sha256, status); approvals(id, revision_id, manifest_hash, approved_at, actor). Originais imutáveis; ações desfazer/refazer versionam projeto, não destroem a fonte.
### API local proposta
POST /projects, POST /projects/{id}/assets/import, POST /projects/{id}/revisions, POST /projects/{id}/preview, POST /projects/{id}/render, GET /jobs/{id}, POST /jobs/{id}/cancel, GET /revisions/{id}/quality, POST /revisions/{id}/approve, GET /revisions/{id}/export. Aprovação vinculada ao hash; editar a revisão exige nova aprovação. Arquivo ausente ou renderizador indisponível resulta em estado parcial explícito.
### Interface e estados
Mesa gráfica: biblioteca à esquerda, tela central com zoom e área segura, propriedades/camadas à direita, histórico inferior. Vídeo: monitor, cenas, timeline, waveform, legendas, controles; preview sem gravação. Comparador apresenta 3 variantes e seus diagnósticos. Estados draft, rendering, partial, review, approved, exported, failed; nunca published. Layout responsivo, foco teclado, atalhos e contraste.
### Ordem de entrega
C1 biblioteca dos motores atuais com golden tests; C2 projeto/camadas e logos; C3 áudio e timeline/legendas; C4 perfis, página promocional, CreativePack; C5 auditoria, modo aula e instalador. Não remover M04–M06 do Marketron durante esta migração.
### Ensaios adicionais
Abrir projeto, mover camada, desfazer, salvar e reabrir; checar pixel/dimensão e fontes; comparar prévia/exportação; validar duração e sincronismo, texto longo, contraste, foto corrompida, ausência de FFmpeg, licença e aprovação invalidada. Testar exportação com 3 produtos e 6 formatos, inspeção visual e regressão.

## Identidade visual e distribuição
Nome de repositório recomendado: `Criador-de-Conteudo-de-Marketing`. Nome de aplicativo: **Criador de Conteúdo de Marketing**. Identidade gráfica: quadro de imagem, lápis e brilho, representando composição criativa. Paleta principal #C084FC, destaque #F0ABFC, fundo azul-noite. Ícone vetorial original em [identidade/criador-marketing/icone.svg](identidade/criador-marketing/icone.svg); formatos de distribuição e vínculo ao programa definidos em ESTRUTURA-REPOSITORIOS.md. A marca e os nomes finais ficam sujeitos à aprovação do autor.

## Revisão V1.2 — posicionamento de controles e integração opcional FOTON
Repositório real: https://github.com/douglascorreacavasso/Criador-de-Conte-do-de-Marketing. Fundação V0.1 existente; layout abaixo é alvo de desenvolvimento, não captura real.

Barra superior Novo, Abrir, Importar briefing, Salvar, Desfazer, Refazer, Prévia, Exportar; esquerda ativos e ferramentas; centro canvas e abas texto/imagem/carrossel/vídeo/áudio; direita camadas, propriedades, perfis, efeitos; rodapé timeline, histórico e progresso. Botão Abrir no FOTON / Aplicar receita FOTON no painel de efeitos, se instalado; versão e hash de origem/saída, retorno não destrutivo. Sem FOTON, manter editor interno. Grafo local de ativos, receitas, revisões e avaliações; aprender apenas de experiências registradas.

O editor FOTON não substitui a responsabilidade do especialista. Para aprendizado, aproveitar princípios de grafo ponderado do LAB_Arch-Neural-v15, com adaptador próprio e histórico privado; não importar memória de conversas ou executar código arbitrário. O aprendizado precisa de evidência, validação, versão e rollback. Ícone da aplicação permanece próprio. Nenhuma integração automaticamente operacional nesta revisão.


## Revisão V4 — combinação de motores (17/12/2026)
A especificação mais recente é complementada por [ARQUITETURA-COMBINADA-V4-20261217.md](ARQUITETURA-COMBINADA-V4-20261217.md), matriz operação→motor→contrato, integração própria/externa, bancadas e critérios de aceite. A correção de escopo de 17/12 prevalece; as funcionalidades históricas e testes anteriores permanecem. Este incremento é documental e não declara integrações implementadas.
