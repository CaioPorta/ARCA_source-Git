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
- **Unitário × funcional por pasta.** `tests/unit/` é teste unitário
  (sem HMI, fontes/rede simuladas); `tests/functional/db/` e
  `tests/functional/ui/` são testes funcionais (conta/banco reais,
  HMI verdadeira). O marker `unit`/`functional` é aplicado pela pasta
  (`tests/conftest.py`), então `-m unit` e `-m functional` selecionam
  cada tipo sem decorar teste nenhum. Teste novo nasce na pasta do
  seu tipo; as partições da CI (`scripts/ci_partitions.py`) derivam
  dessas pastas.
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
- `pytest.mark.parametrize` é aceitável quando cada parâmetro é um caso nomeado e determinístico (ex.: uma página por caso, com `id` legível); não é aceitável para esconder branch dentro do corpo. Na dúvida, testes `_case_N` separados.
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
  `</ACTION>`/`</RESULT>`.

### 2.3 Action → Result em alternância estrita

- Antes de cada ação principal, comentar a ação e o resultado esperado:

  ```python
  # <ACTION> Clicar em "Adicionar corretora". </ACTION>
  # <RESULT> O popup de adicionar corretora abre. </RESULT>
  ```

- **Alternância estrita:** todo `Result` tem um `Action` imediatamente antes;
  nenhum `Result` sem ação anterior. Auditar o arquivo inteiro, não só a
  linha apontada na review.
- **Log de rastreabilidade por passo (testes funcionais).** Depois do código
  que verifica o `Result` de cada passo, logar o resultado confirmado em
  alto nível: `logger.info("[OK] <resultado>.")`, com o texto do próprio
  `Result`. Assim, num defeito, o último `[OK]` do log diz exatamente até
  onde o teste chegou. Vale para `tests/functional/` (db e ui); teste
  unitário não precisa. Passo que já termina com um `[OK]` equivalente não
  ganha um segundo log.
- Manter o mesmo padrão entre os diferentes testes.

### 2.4 Docstring

- Cada teste tem docstring com o **objetivo**, as **condições iniciais** e
  os **passos principais** do teste ("Main test steps"), em alto nível
  funcional. A seção de condições iniciais fica entre o objetivo e os
  passos principais, com o título `Condições iniciais:`.
- **Resumir, em alto nível de abstração, do ponto de vista do usuário
  do app:** 1 a 3 itens curtos com a situação simulada — por exemplo
  usuário logado ou deslogado e página inicial, dados registrados ou
  ausentes (com quantidade quando o teste depende dela) e se é
  necessária internet de verdade, se ela está simulada ou se nenhuma
  internet é necessária. Sem nome de fixture, caminho, flag ou mock
  nesses itens. **Um tópico por item**: duas condições não dividem a
  mesma linha separadas por ponto e vírgula.
- **Aspectos técnicos, só se houver:** no fim das condições iniciais,
  subseção `Aspectos técnicos:` com 1 ou 2 itens curtos para o que só
  interessa à implementação — fixture, seed ou mock responsável;
  banco tester descartável ou oficial, banco ainda inexistente ou
  temporário; asset ou arquivo temporário, cache, token, diálogo
  substituído e origem das credenciais. Se não houver detalhe
  técnico relevante, omitir a subseção.
- **Flags, um tópico para cada uma:** depois dos aspectos técnicos,
  subseção `Flags:` com um item para `--visual-check`, um para
  `--use-official-db` e um para `--no-teardown`. Cada item diz só
  **compatível** ou **não compatível**; qualquer outra informação
  **neste** teste vai num subtópico — janela/pausas ou nenhuma
  janela (lembrar que `--visual-check` também desliga a supressão de
  modal e o stub de cotações), somente leitura ou escrita/seed sem
  limpeza no banco oficial, janela mantida aberta ou sem efeito
  (`--no-teardown` só pula o fechamento da janela; os demais
  teardowns rodam). Omitir o óbvio da própria flag (ex.: que
  `--use-official-db` exige a conta oficial existente, que
  `--no-teardown` só roda com `--visual-check`). Nenhum teste deve
  alterar o banco oficial: teste que altera é **não compatível** com
  `--use-official-db` e deve ser skipped nessa flag.
- As condições são derivadas das fixtures, do setup, dos seeds e dos
  mocks reais do teste — nunca inventadas. Quando a fixture reutiliza
  um banco tester preexistente como ele estiver, dizer isso nos
  aspectos técnicos em vez de afirmar um banco fresco.
- Ao mudar fixture, seed, mock ou setup de um teste, atualizar as
  condições iniciais na mesma PR: docstring que descreve um estado que o
  teste não tem mais é defeito de documentação.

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
- **Pausa visual depois de cada transição.** Com `--visual-check`, a
  página resultante de cada clique/tecla fica na tela por
  `ui.visual_sleep(for_visual_check)`. Isso é centralizado nas helpers:
  `go_*_page`, `nav.click`/`nav.click_return`/`nav.close_popup_button`,
  `interagir_*`, `recalcular_*`/`atualizar_*` recebem
  `harness.for_visual_check` (parâmetro obrigatório) e dormem depois da
  transição; a página inicial e a Home pós-login dormem nas fixtures
  `window`/`login`. Clique ou tecla novo fora dessas helpers deve passar
  por uma helper ou chamar `ui.visual_sleep(harness.for_visual_check)`
  logo depois da transição. Sem `--visual-check`, a pausa é no-op.

- **Arquivo de teste só define testes.** Nenhuma helper, fixture, classe
  falsa ou constante de apoio é definida num `test_*.py` (nem aninhada
  dentro do teste): helper/classe/constante vai para `tests/libs/`
  (módulo temático: `core_helpers`, `db_helpers`,
  `recomendacoes_helpers`, `navegacao_helpers`,
  `confirmacao_email_helpers`, `import_export_helpers`,
  `cabrero_ui_helpers`), fixture vai para o `conftest.py` mais próximo
  (`tests/conftest.py`, `tests/unit/`, `tests/functional/db/` ou
  `tests/functional/ui/workflow/`) e dado de entrada versionado vai para
  `tests/assets/`. Fixture que antes era `autouse` num arquivo só não
  vira `autouse` da pasta: o arquivo opta por ela com
  `pytestmark = pytest.mark.usefixtures(...)`. Dado que é o próprio
  caso (parâmetro de `parametrize`, payload/assert do cenário) fica no
  teste, inline ou no decorador.
- **Constante de apoio vai para `tests/libs/constants.py`** (mapas de
  botão/tipo, colunas de tabela, listas fixas compartilhadas), não
  inline dentro de helper nem solta no módulo do helper. Helper de uso
  comum a Bolsa e Cripto (ex.: selecionar data e hora nos popups) vai
  para `tests/libs/crud_helpers.py`; `crud_bolsa_helpers.py` e
  `crud_cripto_helpers.py` guardam só o específico de cada página.
  Imports sempre no topo do arquivo, nunca dentro de função.
- **Split UI/DB nas sequências específicas.** Data, Par, Tipo, Preço,
  Qqt, Taxa, Moeda da taxa e Conversão vêm da UI
  (`operacoes_bruto_ui`, valores numéricos com até 8 casas depois
  da vírgula em Cripto); o resto (resultado, cotação, volume,
  custo, preço médio) vem do DB. Nunca completar um valor da UI a
  partir do DB, nem o contrário; estoque vem da UI. Escrita dos
  passos, no Test Plan e no Test Case:
  `1. Ação: Registrar RECEIVE 50.55 BRL, preço à 1 BRL, taxa 0 BRL, em 2021-02-07 16:14:16:` /
  `Check: resultado 0, cotação BRL à 1 BRL, volume 50.55 BRL; estoque 50.55 BRL, custo 50.55 BRL, preço médio 1 BRL.` e
  `# <ACTION> Registrar RECEIVE 50.55 BRL, preço à 1 BRL, taxa 0 BRL, em 2021-02-07 16:14:16 </ACTION>` /
  `# <RESULT> Resultado 0, cotação BRL à 1 BRL, volume 50.55 BRL; estoque BRL 50.55 BRL, custo 50.55 BRL, preço médio BRL à 1 BRL </RESULT>`.
- **Preferência UI × DB.** Quando uma informação pode ser recuperada da
  UI ou da DB, a preferência é recuperá-la da UI se o teste estiver
  dentro do contexto UI; senão, recuperá-la da DB. A preferência não
  autoriza misturar as fontes: valor conferido como UI vem só da UI,
  valor conferido como DB vem só da DB, sem completar um a partir do
  outro.

### 2.6 Template de Test Plan
O Test Plan é a primeira coisa a se fazer quando devemos começar a testar uma nova feature.
O Test Plan é a ideia do teste, ele apresenta o que deve ser testado é a ideia geral do teste. é a parte mais facil para revisar (pois tudo é escrito em linguagem natural, não ha ainda a implementação de python) e a mais importante pois evita erros em cascada.
O Test Plan detalha a ação do usuario e o que ele quer fazer, também detalha no objetivo o que se espera do teste globalmente. Alto nivel de abstração.
Toda PR que cria testes de uma feature nova deve ter pelo menos um commit contendo apenas o Test Plan e não deve ir para a próxima etapa (Test Case) antes de receber pelo menos uma revisão. Correção de teste existente, de harness ou de documentação não precisa passar pelas três etapas; se o escopo mudar no meio, volta-se ao Test Plan.

Enquanto está em Test Plan ou Test Case, o teste fica com `@pytest.mark.skip(...)` e corpo `pass`: ele conta como skipped na CI, não como passed, e não deve ser confundido com defeito do app (seção 5).
O Test Plan é a fase onde o testador decide a estrategia de teste sobre uma feature e decide como organizar os arquivos de teste.
O Test Plan deve conter na ultima linha um "pass".
O Test Plan é escrito na docstring de cada teste. Segue o exemplo:
```python
@pytest.mark.skip("Test under development: only Test Plan written")
def test_perfil_subpaginas():
    """
    Objetivo: cada subpágina do Perfil abre na página auxiliar
    certa e o botão voltar retorna ao Perfil, sem crashar e sem
    destruir a conta.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`), via
      `assure_account_exists` e `login`; cotações simuladas por
      `_sem_cotacao_ao_vivo`.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - A troca de moeda no combo pode ficar gravada nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam.

    Main test steps:
    1. Abrir o Perfil a partir da Home: página auxiliar Perfil.
    2. Clicar em mudar e-mail: página auxiliar MudarEmail abre.
    3. Voltar: página auxiliar Perfil.
    4. Clicar em mudar senha: página auxiliar MudarSenha abre.
    5. Clicar em alterar com os campos vazios: continua em
       MudarSenha.
    6. Voltar: página auxiliar Perfil.
    7. Clicar em moeda corrente no header: página auxiliar
       EscolhaMoeda abre.
    8. Selecionar a segunda moeda do combo: seleção muda e
       continua em EscolhaMoeda.
    9. Voltar: página auxiliar Perfil.
    10. Clicar em encerrar conta: diálogo de confirmação abre,
        é cancelado, continua no Perfil e a conta segue logada.
    11. Clicar na versão: popup de versão abre e continua no
        Perfil.
    12. Voltar: página Home.
    13. Clicar em sair: página Login abre.
    """
    pass
```

### 2.7 Template de Test Case
O Test Case é a segunda etapa dos testes. Uma vez que o Test Plan foi aceito, podemos continuar escrevendo o corpo do teste.
Aqui, comentarios apenas, nada de python.
O objetivo é deixar explicito em linguagem natural o que cada Test Step procura fazer. Ainda alto nivel de abstração, mas mais baixo nivel que no Test Plan.
Cada Test Step deve ter o seguinte formato:
```python
# <ACTION> Detailed user action </ACTION>
# <RESULT> Detailed expected result </RESULT>

```
O Test Case vai detalhar o Test Plan em passos mais precisos. Para um mesmo step no Test Plan, pode haver varios Steps no Test Case.
O Test Case deve conter na ultima linha um "pass". Segue o exemplo:
```python
@pytest.mark.skip("Test under development: only Test Case written")
def test_perfil_subpaginas():
    """
    Objetivo: cada subpágina do Perfil abre na página auxiliar
    certa e o botão voltar retorna ao Perfil, sem crashar e sem
    destruir a conta.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`), via
      `assure_account_exists` e `login`; cotações simuladas por
      `_sem_cotacao_ao_vivo`.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - A troca de moeda no combo pode ficar gravada nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam.

    Main test steps:
    1. Abrir o Perfil a partir da Home: página auxiliar Perfil.
    2. Clicar em mudar e-mail: página auxiliar MudarEmail abre.
    3. Voltar: página auxiliar Perfil.
    4. Clicar em mudar senha: página auxiliar MudarSenha abre.
    5. Clicar em alterar com os campos vazios: continua em
       MudarSenha.
    6. Voltar: página auxiliar Perfil.
    7. Clicar em moeda corrente no header: página auxiliar
       EscolhaMoeda abre.
    8. Selecionar a segunda moeda do combo: seleção muda e
       continua em EscolhaMoeda.
    9. Voltar: página auxiliar Perfil.
    10. Clicar em encerrar conta: diálogo de confirmação abre,
        é cancelado, continua no Perfil e a conta segue logada.
    11. Clicar na versão: popup de versão abre e continua no
        Perfil.
    12. Voltar: página Home.
    13. Clicar em sair: página Login abre.
    """

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>

    # <ACTION> Clicar em mudar e-mail </ACTION>
    # <RESULT> Página auxiliar MudarEmail abre </RESULT>

    # <ACTION> Clicar em voltar em MudarEmail </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>

    # <ACTION> Clicar em mudar senha </ACTION>
    # <RESULT> Página auxiliar MudarSenha abre </RESULT>

    # <ACTION> Clicar em alterar com os campos de senha vazios
    # </ACTION>
    # <RESULT> Continua em MudarSenha, sem crash </RESULT>

    # <ACTION> Clicar em voltar em MudarSenha </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>

    # <ACTION> Clicar em moeda corrente no header </ACTION>
    # <RESULT> Página auxiliar EscolhaMoeda abre </RESULT>

    # <ACTION> Selecionar a segunda moeda do combo </ACTION>
    # <RESULT> Combo mostra a segunda moeda selecionada e continua
    # em EscolhaMoeda </RESULT>

    # <ACTION> Clicar em voltar em EscolhaMoeda </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>

    # <ACTION> Clicar em encerrar conta </ACTION>
    # <RESULT> Diálogo de confirmação abre e é cancelado, continua
    # no Perfil e a conta segue logada </RESULT>

    # <ACTION> Clicar no botão de versão do Perfil </ACTION>
    # <RESULT> Popup de versão abre e continua no Perfil </RESULT>

    # <ACTION> Clicar em voltar no Perfil </ACTION>
    # <RESULT> Página Home abre </RESULT>

    # <ACTION> Clicar em sair na Home </ACTION>
    # <RESULT> Página Login abre </RESULT>
    pass
```

### 2.8 Template de Python Test
Aqui é a etapa final do desenvolvimento do teste. Depois que o Test Plan e o Test Case foram revisados, podemos passar para essa etapa.
O Python Test acontece em paralelo ao desenvolvimento dos helpers e bibliotecas.
Nesse nivel, a abstração é media, não devemos mais alterar o Test Plan nem o Test Case, apenas implementar o que foi previsto pelas etapas anteriores.
Se houver alguma incoerencia no Test Case ou Test Plan que for visto nessa etapa, podemos modifica-los, mas devem ser casos raros.
Dar preferencia para usar ferramentas ou fixtures ja existentes.
Dar preferencia para seguir o estilo de desenvolvimento ja presente nos outros testes.
Se alguma ferramenta ou fixture deve ser criada para o teste, comitar essa ferramenta ou fixture separadamente.
O que sempre deve ser feito no processo:
1 - Implementar o teste
2 - Remover o "@pytest.mark.skip"
3 - Executar o teste se possivel:
  3.1 - Se "Pass", Revisar código (seção 7).
  3.2 - Se "Fail", investigar se o defeito vem de alguma fixture ou ferramenta (seção 5: achado do app × regressão do harness).
    3.2.1 - Se o defeito vier de alguma fixture ou ferramenta, executar todos os testes que usem essa fixture ou ferramenta, corrigir a fixture ou a ferramenta e executar todos os testes que usem essa fixture ou ferramenta novamente. Comparar o resultado do antes e depois. O depois não pode ser pior que antes, se for o caso, houve uma regressao, é necessario uma investigação mais detalhada.
    3.2.2 - Se o defeito vier se algum assert, verificar que a implementação python està coerente com o previsto no Test Case e Test Plan.
      3.2.2.1 - Se estiver coerente, marcar o teste com "@pytest.mark.defect("DEFECT-TODO: To be investigated. Assert failing when Python Test is coherent to Test Case")
      3.2.2.2 - Se não estiver coerente, alterar o Python Test para ficar coerente, e reexecutar o teste (voltando assim à etapa 3).
```python
def test_perfil_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: cada subpágina do Perfil abre na página auxiliar
    certa e o botão voltar retorna ao Perfil, sem crashar e sem
    destruir a conta.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`), via
      `assure_account_exists` e `login`; cotações simuladas por
      `_sem_cotacao_ao_vivo`.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - A troca de moeda no combo pode ficar gravada nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam.

    Main test steps:
    1. Abrir o Perfil a partir da Home: página auxiliar Perfil.
    2. Clicar em mudar e-mail: página auxiliar MudarEmail abre.
    3. Voltar: página auxiliar Perfil.
    4. Clicar em mudar senha: página auxiliar MudarSenha abre.
    5. Clicar em alterar com os campos vazios: continua em
       MudarSenha.
    6. Voltar: página auxiliar Perfil.
    7. Clicar em moeda corrente no header: página auxiliar
       EscolhaMoeda abre.
    8. Selecionar a segunda moeda do combo: seleção muda e
       continua em EscolhaMoeda.
    9. Voltar: página auxiliar Perfil.
    10. Clicar em encerrar conta: diálogo de confirmação abre,
        é cancelado, continua no Perfil e a conta segue logada.
    11. Clicar na versão: popup de versão abre e continua no
        Perfil.
    12. Voltar: página Home.
    13. Clicar em sair: página Login abre.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"

    # <ACTION> Clicar em mudar e-mail </ACTION>
    # <RESULT> Página auxiliar MudarEmail abre </RESULT>
    assert nav.is_clickable(window, "Button_MudarEmail"), \
        "Button_MudarEmail não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarEmail", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarEmail"

    # <ACTION> Clicar em voltar em MudarEmail </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"

    # <ACTION> Clicar em mudar senha </ACTION>
    # <RESULT> Página auxiliar MudarSenha abre </RESULT>
    assert nav.is_clickable(window, "Button_MudarSenha"), \
        "Button_MudarSenha não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarSenha", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarSenha"

    # <ACTION> Clicar em alterar com os campos de senha vazios </ACTION>
    # <RESULT> Continua em MudarSenha, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_Alterar"), \
        "Button_Alterar não clicável em MudarSenha"
    nav.click(window, qtbot, "Button_Alterar", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarSenha"

    # <ACTION> Clicar em voltar em MudarSenha </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"

    # <ACTION> Clicar em moeda corrente no header </ACTION>
    # <RESULT> Página auxiliar EscolhaMoeda abre </RESULT>
    assert nav.is_clickable(window, "Button_Currency"), \
        "Button_Currency não clicável no Perfil"
    nav.click(window, qtbot, "Button_Currency", harness.for_visual_check)
    assert nav.aux_page_name(window) == "EscolhaMoeda"

    # <ACTION> Selecionar a segunda moeda do combo </ACTION>
    # <RESULT> Combo mostra a segunda moeda selecionada e continua em EscolhaMoeda </RESULT>
    combo = nav.widget(window, "ComboBox_Currency")
    assert combo is not None, \
        "ComboBox_Currency ausente em EscolhaMoeda"
    assert combo.count() > 1, \
        "ComboBox_Currency deveria ter mais de uma moeda"
    combo.setCurrentIndex(1)
    assert combo.currentIndex() == 1
    assert nav.aux_page_name(window) == "EscolhaMoeda"

    # <ACTION> Clicar em voltar em EscolhaMoeda </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"

    # <ACTION> Clicar em encerrar conta </ACTION>
    # <RESULT> Diálogo de confirmação abre e é cancelado, continua
    # no Perfil e a conta segue logada </RESULT>
    assert nav.is_clickable(window, "Button_EndAccount"), \
        "Button_EndAccount não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_EndAccount", harness.for_visual_check)
    assert len(popups) > antes, \
        "Diálogo de encerrar conta não abriu"
    assert nav.aux_page_name(window) == "Perfil"
    assert window.LoggedIn

    # <ACTION> Clicar no botão de versão do Perfil </ACTION>
    # <RESULT> Popup de versão abre e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_VersionInfo"), \
        "Button_VersionInfo não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_VersionInfo", harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    assert len(popups) > antes, "Popup de versão não abriu no Perfil"

    # <ACTION> Clicar em voltar no Perfil </ACTION>
    # <RESULT> Página Home abre </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"

    # <ACTION> Clicar em sair na Home </ACTION>
    # <RESULT> Página Login abre </RESULT>
    assert nav.is_clickable(window, "Button_Sair"), \
        "Button_Sair não clicável na Home"
    nav.click(window, qtbot, "Button_Sair", harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Perfil e subpáginas sem crash.")
    
```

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
- **Gráfico ou tabela roda com banco vazio e com banco com dados.** Teste de
  UI cuja página mostra gráfico ou tabela é parametrizado com os casos
  nomeados `banco-vazio` e `banco-com-dados` (seed do caso com dados por
  `preparar_banco_grafico_tabela`, em `tests/libs/navegacao_helpers.py`; o
  resultado esperado de cada caso vai como parâmetro, sem `if` no corpo).
  Quando o estado esperado muda com os dados a ponto de o corpo não ser o
  mesmo (ex.: botões desabilitados sem ativo e clicáveis com ativo), o caso
  que falta vira um teste novo nomeado, em vez de branch escondido. O caso
  `banco-com-dados` semeia sem limpeza: com `--use-official-db` ele é
  `official_db_risks_to_be_modified` (marker no teste ou só nesse
  parâmetro, quando o caso `banco-vazio` não escreve no banco oficial).
- Elemento criado mas nunca adicionado a layout nenhum, botão habilitado que
  não responde, página que abre com exceção: são achados para review (ver
  seção 5), não coisas para contornar no teste.

### Atalhos de teclado e header

- Atalho de teclado é elemento de navegação como um botão: cada atalho tem
  teste próprio (ou caso parametrizado nomeado) verificando a página ou o
  popup de destino, no estado em que o atalho está habilitado.
- O header aparece em todas as páginas: verificar presença e destino dos
  elementos do header página a página, incluindo o estado deslogado (só os
  elementos permitidos sem login aparecem).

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
  próprio teste — via fixture/finalizer, para apagar mesmo se o teste falhar
  no meio. Um teste por cenário de arquivo: exportar, importar, trocar foto
  e mudar path são casos separados, não um teste só com vários verbos.
- Arquivos de entrada de teste ficam em `tests/assets/`. Arquivo local
  pessoal (ex.: `tests/assets/login_official.toml`) **não é commitado**:
  fica no `.gitignore`, e quem roda localmente move a sua cópia para
  `tests/assets/`. Nunca commitar credencial, token ou banco pessoal como
  asset; asset commitado é dado de teste descartável (ex.: `login_tester.toml`).
- **Diálogos de arquivo** (`QFileDialog` etc.) são mockados na fronteira:
  o teste define o caminho retornado (ou o cancelamento) e verifica o
  resultado no app. Aceitar e cancelar são casos separados (`_case_N`).
- **E-mail é mockado**: nenhum teste envia e-mail de verdade. O mock captura
  destinatário, assunto e código/link de confirmação, e o teste usa esse
  valor capturado para completar o fluxo de confirmação de e-mail/senha.
  Código certo e código errado são casos separados.
- Cuidado com **cwd × path do usuário**: código que mistura `os.getcwd()`
  com o `UserPath` da conta quebra quando os dois diferem (import/export,
  foto, recuperação de senha). Teste de arquivo deve rodar com os dois
  diferentes, ou o defeito fica invisível.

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
- **Marker `defect`:** depois da review pelo Caio, um achado confirmado pode ser
  marcado com `@pytest.mark.defect("DEFECT-TODO: To be investigated. Assert failing when Python Test is coherent to Test Case")` (ou
  descrição do defeito). O teste marcado **executa normalmente**: se
  falhar, no report ele é **Defect, categoria própria — não é failed
  nem skipped** — e não deixa a CI vermelha; se passar, é reportado
  como **passed** e o marker ficou obsoleto. Skipped é só o skip de
  desenvolvimento (Test Plan/Test Case, seção 2.6) e outros skips
  explícitos em testes sem marker `defect`.
  Marker não é atalho para esconder falha não investigada — ele
  registra um defeito já revisado e aguardando investigação/correção.
- O assert que falha, deve mencionar o defect conhecido, por exemplo:
  - assert nav.page_name(window) == "Login", "Known defect observed (DEFECT-0): The login page is not displayed when 'event'."
  - IMPORTANTE: Todo teste que tem @pytest.mark.defect deve ter um assert com "Known defect observed (DEFECT-X): "
  - IMPORTANTE: Todo teste que tem um assert com "Known defect observed (DEFECT-X): " deve ter @pytest.mark.defect
- **Quem define o número do defeito é o Caio.** Quem escreve o teste deixa
  `DEFECT-TODO` (no marker e no assert "Known defect observed
  (DEFECT-TODO): ...") e não inventa número novo. A única exceção: se o
  defeito for **idêntico** a um defeito já numerado pelo Caio, reutilizar
  esse mesmo número — um defeito, um número; o mesmo defeito em vários
  testes cita o mesmo número em todos. Defeito apenas parecido, mas não
  idêntico, continua `DEFECT-TODO`. Quando o defeito é corrigido, remover
  marker e assert "Known defect" juntos — teste marcado que passa é sinal
  de que o marker ficou obsoleto.
- **ERROR logado pelo app falha o teste.** Fixture autouse captura
  ERROR+ do logger `APP` durante o teste inteiro (setup, corpo e
  teardown das outras fixtures) e falha no teardown se houver erro
  inesperado — o app engole exceções e só loga, então sem isso teste
  passa com o app quebrado por dentro. Não existe marker de opt-out
  para ERROR esperado: se algo parecido for necessário, usa-se o
  marker `defect`. **Nunca aplique um marker automaticamente**: quem
  decide se é defect (bug do app) ou fail (teste mal implementado) é
  o Caio. Em teste já marcado `defect`, essa falha de teardown é
  reportada como Defect, como qualquer outra falha.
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
- **Dependências de teste locais:** `pytest.ini` usa `timeout` e
  `timeout_method`, opções do `pytest-timeout`. Sem o plugin instalado
  localmente, o pytest emite `PytestConfigWarning: Unknown config
  option` — instalar as dependências de teste do `requirements.txt`
  (a CI usa `requirements-ci.txt`, que já traz o plugin).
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
- **Cinco runs em paralelo + relatório final:** a suíte é dividida por
  `scripts/ci_partitions.py` em **Testes Funcionais básicos** (só os
  arquivos de `TESTES_BASICOS`, hoje
  `tests/functional/ui/workflow/test_workflow.py` e
  `tests/functional/ui/workflow/test_registros_bolsa_crud_basicos.py` e
  `tests/functional/ui/workflow/test_registros_cripto_crud_basicos.py`; é o check obrigatório
  na branch protection — falhou, a PR não mergeia), **Testes de DB
  Funcionais completa** (`tests/functional/db`), **Testes de DB
  Unitários completa** (`tests/unit`, menos `tests/unit/ui`), **Testes
  de UI Funcionais completa** (`tests/functional/ui` menos os básicos)
  e **Testes de UI Unitários completa** (`tests/unit/ui`; ainda sem
  testes, roda com relatório vazio até o primeiro entrar).
  Todo `tests/**/test_*.py` cai em exatamente uma partição
  (`tests/unit/test_ci_partitions.py` trava isso); para pôr um arquivo
  nos básicos, acrescentar em `TESTES_BASICOS` — ele sai da partição
  onde estava. Um job final (`Relatório final`) baixa os cinco
  relatórios e gera um dashboard só com `scripts/report_charts.py`
  (aceita vários relatórios; teste duplicado entre eles é erro, não
  contagem dupla).
- **Artefatos** (ZIP para baixar e abrir local; o GitHub não renderiza
  HTML): `test-results-<partição>` com o relatório
  `test_results_<partição>.html` e o log `test_run_*.log` de cada run, e
  `test-results-final` com os cinco relatórios + o dashboard agregado
  `report_charts.html`. Passos de dashboard/upload usam
  `if: ${{ !cancelled() }}` — rodam mesmo com teste falhando, mas pulam
  quando a run foi cancelada (quando não existe relatório).
- **Annotations diagnósticas são temporárias e com nível honesto:** quando o
  log completo não é legível, um hook só-CI resume cada falha (nome do teste
  + erro) em annotation. Marker de "teste iniciado" ou rotação de nível para
  furar o limite de annotations lê como Warning/Error numa run verde —
  remover ou baixar para notice quando a run estiver saudável; nível `error`
  é só para falha de verdade.
- **Versões das actions:** usar majors que declaram Node 24
  (`actions/checkout@v7`, `actions/setup-python@v7`,
  `actions/upload-artifact@v7`). Majors antigos (checkout v4,
  setup-python v5, upload-artifact v4) declaram Node 20, já removido dos
  runners, e geram o warning de depreciação a cada run. Ao atualizar,
  conferir se os inputs usados mudaram entre majors.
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
- Dizer o que é novo e o que já existia na baseline; falha pré-existente que
  aparece na presença de testes novos é suspeita de regressão do harness
  (poluição de estado/ordem), não flaky, até provar o contrário.
- Esse APP não costumar ter defeitos Flaky.
- Para reportar o status dos testes, usar o seguinte formato:
  ```
  Total: X passed | Y failed | Z error | S skipped | T defects
  Diff from base (develop or main): -A passed | +B failed | +C error | 0 skipped | 0 defects

  Failed (+B):
  - AssertionError: Expected 1 window opened, but got 5 - test_explore_parent_home_no_logging
  - unable to open database file - test_read_db
  - ...

  Error (+C):
  - fixture 'delete_account' not found - test_create_account
  - [WinError 32] The process cannot access the file because it is being used by another process: 'D:\\a\\ARCA_source-Git\\ARCA_source-Git\\tests\\test_output\\tester.db' - test_login
  - ...
  ```
  Não detalhar os PASSED. Não detalhar seção com diff 0. Não detalhar mais
  de 5 por seção (indicar "+N outros" quando houver mais).
  `S skipped` e `T defects` são categorias **diferentes** e não se
  misturam: skipped é skip de desenvolvimento (Test Plan/Test Case) e
  outros skips explícitos; defects são os testes marcados com `defect`
  que falharam. O teste marcado executa normalmente e, ao falhar, o
  report é específico de defect (não deixa a CI vermelha) — um defect
  nunca é contado dentro de failed nem de skipped, e vice-versa. Teste
  marcado que passa é contado como passed. O diff compara com a baseline
  da base (develop/main) no mesmo formato: sinal positivo é piora em
  failed/error, e em passed o sinal é o da variação bruta.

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
- **README conferido/atualizado em todo push/PR**: se a mudança conclui um
  item da lista de TODOs do README, **remover o item** — não manter nem
  riscar (`~~...~~ Fixed:`). Se uma seção ficar vazia com a remoção, remover
  a seção também.

---

## Checklist rápido de review

- [ ] HMI verdadeira; mock só de rede/e-mail/cotação externa
- [ ] Nenhum `if`/`elif` no corpo do teste; cada ramo é um `_case_N`
- [ ] Nenhuma guarda que pula passo em silêncio; assert nomeia o elemento
- [ ] Comentários funcionais precisos, sem verbo ambíguo com barra
- [ ] Action → Result em alternância estrita, sem Result órfão
- [ ] Docstring com objetivo, condições iniciais resumidas do ponto de vista do usuário (um tópico por item; aspectos técnicos em subseção separada, se houver; `Flags:` com um tópico compatível/não compatível para `--visual-check`, `--use-official-db` e `--no-teardown`, detalhe em subtópico) e passos principais
- [ ] Qt só nas helpers de `tests/libs/`; clique real, sem `pressed.emit()`
- [ ] Um arquivo por conjunto de páginas/assunto; escopo da PR respeitado
- [ ] Destrutivo aberto, verificado e cancelado — nunca confirmado
- [ ] Sem rede ao vivo; banco fresco pensado; sem vazamento entre testes
- [ ] Baseline registrada; contagens exatas, teardown separado do corpo
- [ ] Achado do app falhando e documentado (ou `defect` pós-review);
      regressão do harness corrigida, não marcada
- [ ] Chamadores checados antes de mudar retorno/comportamento de função
- [ ] Testes que passam auditados (vazio, duplicado, assert fraco)
- [ ] Feature nova: Test Plan revisado antes do Test Case, Test Case antes
      do Python Test (seções 2.6–2.8); skip de desenvolvimento removido
- [ ] Todo `defect` tem assert "Known defect observed (DEFECT-X)" e vice-versa;
      número só definido pelo Caio (`DEFECT-TODO` até lá; reutilizar número
      existente só para defeito idêntico); defect reportado separado de skipped
- [ ] Arquivo gerado apagado no teardown; asset em `tests/assets/`;
      `login_official.toml` fora do commit
- [ ] Diálogo de arquivo e e-mail mockados; aceitar/cancelar e código
      certo/errado em casos separados
- [ ] PR com base/head corretos, corpo atualizado, sem merge sem pedido
- [ ] README conferido; TODO concluído removido (não riscado)
