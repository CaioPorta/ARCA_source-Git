# Guia de testes do ARCA — como trabalhar nos testes

Este documento resume o padrão de trabalho nos testes do ARCA: o que um teste
deve verificar, como ele deve ser escrito, como interpretar falhas e como a CI
deve ser tratada. Ele existe para facilitar as reviews: quem escreve ou revisa
um teste deve conseguir conferir, ponto a ponto, se o padrão foi seguido.

Regra de ouro: **um teste que falha deve apontar um caso exato, com nome, sem
ambiguidade.** Se a falha não diz exatamente o que quebrou, o teste está mal
escrito — mesmo que ele "passe".

---

## 1. Princípios gerais

- **HMI verdadeira, sem mock da interface.** Testes de UI usam a janela real do
  app. Mock é para o que está fora do app: rede, e-mail, cotações ao vivo,
  coletores de dados externos. Um mock da HMI pode passar enquanto a
  navegação, o popup ou o modal reais estão quebrados.
- **Determinístico.** O mesmo teste, no mesmo estado, produz sempre o mesmo
  resultado. Nada de depender de rede, de cotação do dia, de ordem de execução
  ou de estado deixado por outro teste.
- **Modular.** Um arquivo de teste por conjunto de páginas/assunto (ex.:
  home/parâmetros, mercado/desempenho, trades bolsa/bancos, trades
  cripto/tributação). Arquivos grandes demais escondem onde está o problema.
- **Escopo separado por PR.** Cobertura de navegação (clicar e verificar
  destino) é uma coisa; casos funcionais (inserir, alterar, remover dados das
  tabelas de trade) são outra, em PR própria. Não misturar os dois escopos na
  mesma PR.

## 2. Como escrever um teste

### 2.1 Sem `if` dentro do teste

- **Nenhum `if`/`elif` no corpo do teste.** Cada ramo de uma condição vira um
  teste próprio, com sufixo de caso:

  ```python
  def test_cripto_subpaginas_case_1(...):  # caso A da condição
  def test_cripto_subpaginas_case_2(...):  # caso B da condição
  ```

- Se há duas condições independentes, são quatro testes (combinações), cada um
  nomeando o seu caso. Assim, quando um falha, a falha aponta o caso exato.
- Uma guarda do tipo `if is_clickable(botao): clica` é proibida: ela pula o
  passo silenciosamente. O correto é `assert is_clickable(botao)` **nomeando o
  elemento**, depois clicar e verificar o destino. Elemento que deveria ser
  clicável e não é, é um achado — não um motivo para passar em silêncio.
- Estados exatos em vez de branch: se a página sem corretora tem o combo vazio
  e 5 botões desabilitados, o teste afirma exatamente isso; o estado com
  corretora é outro teste.

### 2.2 Comentários precisos, funcionais, sem ambiguidade

- Comentários em alto nível de abstração (funcional), mas **precisos no
  verbo**. Nada de conceitos ambíguos com barra, do tipo "adicionar/alterar",
  "inserir/alterar/remover", "adicionar/renomear".
- Ou é adicionar, ou é alterar. Se os dois precisam ser testados, é um passo
  para cada um — ou um teste para cada um. Um passo por verbo e por elemento.
- As únicas barras aceitáveis nos comentários são as das tags
  `</Action>`/`</Result>`.

### 2.3 Action → Result em alternância estrita

- Antes de cada ação principal, comentar a ação e o resultado esperado:

  ```python
  # <Action> Clicar em "Adicionar corretora". </Action>
  # <Result> O popup de adicionar corretora abre. </Result>
  ```

- **Alternância estrita:** todo `Result` tem um `Action` imediatamente antes;
  nenhum `Result` sem ação anterior. Auditar o arquivo inteiro, não só a
  linha apontada na review.
- Manter o mesmo padrão entre os diferentes testes.

### 2.4 Docstring

- Cada teste tem docstring com o **objetivo** e os **passos principais** do
  teste ("Main test steps"), em alto nível funcional.

### 2.5 Helpers escondem o Qt

- Interações de UI/clique (`qtbot.mouseClick`, `_show_click`, etc.) ficam em
  funções auxiliares em `tests/libs/` (ex.: `ui_helpers.py`,
  `ui_nav_helpers.py`). A camada de teste chama as helpers e **não executa Qt
  inline**.
- Seguir a convenção existente ao adicionar helpers: nomear no padrão dos já
  existentes (ex.: `go_<nome>_page`), mantendo a estrutura (assertiva de botão
  presente, clique, assertiva do `PageID`).
- **Evitar asserts dentro de `tests/libs/ui_helpers.py`** — helper executa e
  devolve estado; quem afirma é o teste. (Helpers de navegação que já afirmam
  presença/`PageID` seguem o padrão existente; não criar asserts novos
  escondidos.)
- Evitar usar `PAGE_BY_NAME` nos testes; usar apenas no helper, se realmente
  necessário. O mapeamento de IDs e nomes das páginas fica em
  `src/app/ui/pages.py`.
- **Preferir `qtbot.mouseClick`. Não usar `pressed.emit()`** — clique real
  exercita o caminho real do usuário.

## 3. Cobertura de navegação da UI

- Inventariar páginas e elementos a partir do código antes de escrever
  (sinais/conexões dizem o destino esperado; não chutar).
- Objetivo: **todo elemento habilitado é clicável, não crasha o app, e leva à
  página correta ou abre o popup correto.** Cada clique verifica o destino
  (página ou popup), não só "não crashou".
- **Ações destrutivas** (encerrar conta, deletar, etc.): abrir só até verificar
  que o popup certo apareceu, depois **cancelar**. Nunca confirmar destruição
  num teste de navegação.
- Seed mínimo via `DBManager` só para habilitar botões quando necessário; isso
  não transforma o teste em caso funcional.
- Elemento criado mas nunca adicionado a layout nenhum, botão habilitado que
  não responde, página que abre com exceção: são achados para review (ver
  seção 5), não coisas para contornar no teste.

## 4. Isolamento: rede, banco e estado

- **Sem rede ao vivo nos testes.** Cotações, coletores e e-mail são mockados.
  Com banco fresco, login e "adicionar ativo" não podem disparar fetch online
  (Yahoo/Google/Binance etc.) — fetch retorna o equivalente a "sem internet".
- **Banco fresco no runner ≠ banco populado na máquina local.** Teste que
  passa local e trava/falha na CI geralmente depende de estado que só existe
  localmente (ex.: diálogo de "nova moeda" que só aparece com banco fresco).
  Pensar no estado inicial do runner ao escrever.
- Fixtures não vazam estado entre testes: janelas residuais, conexões de
  banco abertas e coletores reais vazando de um teste para outro já causaram
  falhas falsas. Só lança o app inteiro quem declara `window`/harness —
  fixture `window` não é autouse.
- Arquivos gerados por teste (export, foto, etc.) são apagados no teardown do
  próprio teste. Arquivos de entrada de teste ficam em `tests/assets/`.
  Arquivo local pessoal (ex.: `login_official.toml`) **não é commitado**.

## 5. Falhas: achado do app × regressão do harness

Esta é a distinção mais importante do processo.

- **Baseline antes de tudo.** Registrar as contagens (passed/failed/error) da
  base ou do head anterior antes de mudar qualquer coisa. Contagem nova só
  significa algo contra essa baseline.
- **Achado do app:** o app atual pode ter crashes ainda não descobertos.
  Teste novo que expõe um crash **fica falhando e documentado** para review
  manual antes de qualquer correção. Não corrigir o app nesses casos sem
  review, e não enfraquecer o assert para passar.
- **Regressão do harness:** se a suíte estava majoritariamente verde e
  colapsa depois de mudanças nos testes (ex.: 53 verdes virando 3), é
  regressão nossa até prova em contrário. Investigar e corrigir o harness —
  isso não é "achado", é bug nosso.
- Causas clássicas de harness para checar antes de culpar o app:
  - modal interceptado numa forma e não na outra (ver seção 6);
  - watchdog fechando diálogo antes de a helper preencher;
  - regra de visibilidade diferente em offscreen (`isVisible` mente; usar
    janela/geometria/enabled);
  - fixtures vazando janelas/conexões entre testes;
  - rede/cotação ao vivo disparada por banco fresco;
  - volume de log DEBUG inundando o passo da CI.
- **Marker `defect`:** depois da review manual, um achado confirmado pode ser
  marcado com `@pytest.mark.defect("DEFECT-TODO: To be investigated")` (ou
  descrição do defeito). Teste marcado que falha é reportado como Defect
  (skip) sem deixar a CI vermelha; se passar, entra em "Defects not
  observed". Marker não é atalho para esconder falha não investigada — ele
  registra um defeito já revisado e aguardando investigação/correção.
  Marker `flaky` não é usado.
- Reproduzir um achado suspeito com o **teste nomeado sozinho** antes de
  ampliar a mudança: o relatório deve apontar um caso exato.

## 6. Modais e diálogos Qt

- `QMessageBox` tem duas formas: **estática** (`QMessageBox.about(...)`,
  `warning(...)` etc.) e **de instância** (`QMessageBox().exec()`).
  Interceptar só as estáticas deixa o modal de instância abrir de verdade no
  meio do clique — já matou o processo Qt e a suíte inteira parou de rodar.
  As duas formas são interceptadas no harness: viram no-op logado retornando
  Cancel/No/Ok conforme os botões (nada destrutivo é confirmado), e a helper
  de captura registra título/texto para o teste continuar verificando que o
  popup certo abriu e foi cancelado.
- **Watchdog anti-modal com período de graça:** só fecha modal aberto há
  alguns segundos (modal esquecido continua fechando, só depois). Watchdog
  sem graça já fechou o diálogo de token antes de a helper preencher —
  corrida de timers que virou falha determinística.
- Helpers que interagem com diálogo fazem **polling** até o modal abrir, em
  vez de `QTimer.singleShot` com tempo fixo.
- Watchdog fecha com `close()`, não `accept()` (`accept()` retorna 1, que não
  é nem Yes nem Cancel e pode ser interpretado como confirmação).

## 7. Revisar código e testes que passam

- **Checar todos os chamadores antes de mudar o que uma função retorna** ou
  quando ela se recusa a agir. Um retorno que parece errado isolado pode ser
  usado pelo chamador como estado (ex.: retorno de deletar conta usado como
  estado de login) — "corrigir" só a função inverte o comportamento.
- **Auditar os testes que passam**, não só os que falham: corpo vazio
  (`pass`), testes duplicados/idênticos, asserts fracos, teste passando pelo
  motivo errado, rede real vazando entre testes.
- Mapear o diff da mudança contra a cobertura e nomear o que mudou sem
  teste, ordenado por risco. Adicionar teste para o caminho arriscado sem
  cobertura antes de polir teste que já existe.
- Comentário de review é **intenção a implementar com segurança**, não sempre
  patch literal. Se a sugestão literal quebra um chamador, implementar a
  intenção e explicar a adaptação.

## 8. CI (GitHub Actions)

- A CI roda em PRs para `main` e `develop` (e push nessas branches) — PR
  empilhada com base em outra branch de feature pode não rodar CI nenhuma até
  ser retargetada; ausência de run não é run bloqueada.
- **Concorrência e timeout no workflow:** `concurrency` com
  `cancel-in-progress: true` (push novo cancela a run anterior em vez de
  empilhar) e `timeout-minutes` curto no job (a suíte normal leva ~1 min;
  travar 30 min é desperdício e esconde o problema).
- Run que nunca começou ≠ run que começou e trava. Suíte que passa local pode
  travar no runner por modal esperando clique, rede ao vivo com banco fresco,
  volume de log DEBUG ou fixture lançando o app sem necessidade — checar
  essas causas antes de concluir que "um teste travou".
- **Log:** arquivo de log completo em DEBUG (igual ao local) vai para o
  artefato; o console do passo da CI fica em WARNING para não inundar o log
  do step (cada SQL em DEBUG já gerou centenas de milhares de linhas e
  deixou a suíte lenta demais no runner).
- **Artefato `test-results`** (ZIP para baixar e abrir local; o GitHub não
  renderiza HTML): relatório `test_results.html`, dashboard
  `report_charts.html` e o log `test_run_*.log` completo. Passos de
  dashboard/upload usam `if: ${{ !cancelled() }}` — rodam mesmo com teste
  falhando, mas pulam quando a run foi cancelada (quando não existe
  relatório).
- **Annotations diagnósticas são temporárias e com nível honesto:** quando o
  log completo não é legível, um hook só-CI resume cada falha (nome do teste
  + erro) em annotation. Marker de "teste iniciado" ou rotação de nível para
  furar o limite de annotations lê como Warning/Error numa run verde —
  remover ou baixar para notice quando a run estiver saudável; nível `error`
  é só para falha de verdade.
- **Arquivos de workflow** (`.github/workflows/`) podem não ser pusháveis pela
  integração (permissão `workflows` é definida pelo desenvolvedor do app, o
  dono da conta não adiciona o que o app não pede). Nesse caso, fazer todo o
  resto pela integração e deixar um passo manual único, com o YAML completo
  no corpo da PR. Agrupar mudanças de workflow, porque cada edição futura
  também é manual.

## 9. Reportar resultados

- **Contagens exatas da run**: passed/failed/error/skipped lidos da própria
  run — nunca inferidos de tamanho de artefato ou de run antiga. Se a
  contagem não é legível, dizer isso.
- **Separar error de teardown de falha no corpo**: um teste pode ter os dois.
  Reportar também testes distintos (ex.: "62 passed, 8 failed, 7 error" =
  60 totalmente verdes, 9 não-verdes, quando os errors são teardown sobre
  testes que já falharam).
- Nomear os testes que falham e o elemento/caso de cada um. "Alguns testes
  falham" não é relatório.
- Dizer o que é novo e o que já existia na baseline; falha pré-existente que
  aparece na presença de testes novos é suspeita de regressão do harness
  (poluição de estado/ordem), não flaky, até prova em contrário.

## 10. Branches e PRs

- Resolver a branch e o head exatos antes de escrever; o usuário pode ter
  commitado, rebaseado ou force-pushado entre rodadas — esses commits fazem
  parte do trabalho a preservar. Rechecar o head antes de cada rodada nova.
- Branch nova parte do head resolvido (ex.: último commit da `develop`), não
  de `main` por padrão.
- **Stack curto, um arquivo/assunto por feature**, rebase/sync logo depois que
  a PR de baixo muda. Stack longa com as duas camadas reescrevendo a mesma
  função/página gera conflito sempre.
- Pushes pela integração são snapshots de pai único, sem force-push: conflito
  resolvido na árvore pode continuar `dirty` no GitHub. Verificar o estado
  mergeável lendo a PR de volta; nunca reportar "limpo" só pela árvore local.
- Não mergear PR sem pedido explícito. Corpo da PR atualizado sempre que o
  estado que ele descreve muda (passo manual feito, trigger mudado, checklist
  do não coberto).

---

## Checklist rápido de review

- [ ] HMI verdadeira; mock só de rede/e-mail/cotação externa
- [ ] Nenhum `if`/`elif` no corpo do teste; cada ramo é um `_case_N`
- [ ] Nenhuma guarda que pula passo em silêncio; assert nomeia o elemento
- [ ] Comentários funcionais precisos, sem verbo ambíguo com barra
- [ ] Action → Result em alternância estrita, sem Result órfão
- [ ] Docstring com objetivo e passos principais
- [ ] Qt só nas helpers de `tests/libs/`; clique real, sem `pressed.emit()`
- [ ] Um arquivo por conjunto de páginas/assunto; escopo da PR respeitado
- [ ] Destrutivo aberto, verificado e cancelado — nunca confirmado
- [ ] Sem rede ao vivo; banco fresco pensado; sem vazamento entre testes
- [ ] Baseline registrada; contagens exatas, teardown separado do corpo
- [ ] Achado do app falhando e documentado (ou `defect` pós-review);
      regressão do harness corrigida, não marcada
- [ ] Chamadores checados antes de mudar retorno/comportamento de função
- [ ] Testes que passam auditados (vazio, duplicado, assert fraco)
- [ ] PR com base/head corretos, corpo atualizado, sem merge sem pedido
