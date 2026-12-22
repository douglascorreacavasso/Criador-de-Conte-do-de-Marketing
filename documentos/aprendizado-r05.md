# Criador-de-Conte-do-de-Marketing — aprendizado técnico R05

Módulo opt-in em laboratório. Instancie `MemoriaR05` com uma `Rede` de laboratório separada. Não há mudança de interface ou produção. Use só feedback sintético autorizado neste candidato; a persistência usa o grafo SQLite de experiências existente, com serviços próprios desta rodada.

O candidato chama o criador de rascunhos existente para obter receitas válidas e desempata opções pela adequação técnica ao formato. Não muda a receita escolhida, não produz aprovação, não gera oferta/comparação bloqueada, não aprende persuasão e não envia. Testes verificaram opt-out, perfil desconhecido, reserva sem alteração no grafo, imutabilidade, restrição de oferta e retenção do estado de rascunho.

Na reserva, top-1 de preferência técnica sintética: **12/18** na ordenação determinística por comprimento, **18/18** no candidato, **18/18** na regra informada pela mesma preferência contextual. Doze abstenções. Penalidade de formato 333 nos dois braços (soma de caracteres excedentes; menor é melhor). Os três testes originais de briefing passaram.

## Prova reproduzível

Na raiz do repositório, execute `python -m tests.bancada_r05`. A bancada usa o motor de validação original e a classe `Rede` original com conexão SQLite compartilhada em memória; não grava arquivos, não toca a rede de produção e não usa credenciais. Há 18 contextos de treino com feedback parametrizado, 54 experiências avaliadas e 117 arestas. A reserva tem 18 casos sintéticos de texto e identificadores novos, sem reuso de experiência nem atualização durante a medição. A preferência informada é um controle forte, não um oráculo de marketing; mostra que a aprendizagem **não** foi superior à simples regra equivalente. As famílias de perfis técnicos são conhecidas, enquanto identificadores e conteúdo de reserva são inéditos. Não validamos vídeos ou conteúdo de usuários, outras famílias, GUI, Windows, instaladores, conversão ou publicação externa.

Decisão: manter apenas como candidato, sem promoção. Ver [evidência numérica](aprendizado-r05.json) e [log focal](aprendizado-r05-testes.txt).
