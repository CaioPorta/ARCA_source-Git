# -*- coding: utf-8 -*-
import pytest
from tests.libs.logger_setup import logger
import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.navegacao_helpers import _seed_bolsa
from ui.pages import PAGE_BY_ID


def test_explore_parent_home_no_logging(harness):
    """
    Test that the app can be launched, go to the analysis page and go back to the main page.

    Condições iniciais:
    - App na página de Login, sem login.
    - Internet não é necessária.
    - Nenhuma conta é usada: só páginas acessíveis sem login.

    Aspectos técnicos:
    - Banco de teste não oficial; cotações substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: o app aponta para o banco oficial, sem exigir
      conta; o corpo do teste não escreve nele.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.
    """
    # <ACTION> Check preconditions </ACTION>
    # <RESULT> App is on "Login" page </RESULT>
    expected_page = 'Login'
    observed_page = PAGE_BY_ID[harness.window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")

    # Non-regression check: always keep 1 window opened
    amount_of_windows = ui._count_main_windows()
    assert amount_of_windows == 1, f"Expected 1 window opened, but got {amount_of_windows}."

    # <ACTION> Click "Análise do Mercado" button </ACTION>
    # <RESULT> "AnaliseMercado" page shows up </RESULT>
    expected_page = 'AnaliseMercado'
    ui.go_Analise_without_login_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"AnaliseMercado\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Login" page shows up </RESULT>
    expected_page = 'Login'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Login\" page shows up.")

    # <ACTION> Click "Esqueci a senha" button </ACTION>
    # <RESULT> "AuxilioSenha" page shows up </RESULT>
    expected_page = 'AuxilioSenha'
    ui.go_Esqueci_senha_without_login_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"AuxilioSenha\" page shows up.")
    
    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Login" page shows up </RESULT>
    expected_page = 'Login'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Login\" page shows up.")
    
    # <ACTION> Click "Importar usuario" button </ACTION>
    # <RESULT> "ImportarUsuario" page shows up </RESULT>
    expected_page = 'ImportarUsuario'
    ui.go_Importar_usuario_without_login_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"ImportarUsuario\" page shows up.")
    
    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Login" page shows up </RESULT>
    expected_page = 'Login'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Login\" page shows up.")
    
    # <ACTION> Click "Criar novo usuario" button </ACTION>
    # <RESULT> "CriarUsuario" page shows up </RESULT>
    expected_page = 'CriarUsuario'
    ui.go_Criar_usuario_without_login_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"CriarUsuario\" page shows up.")
    
    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Login" page shows up </RESULT>
    expected_page = 'Login'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    
    # Non-regression check: always keep 1 window opened
    amount_of_windows = ui._count_main_windows()
    assert amount_of_windows == 1, f"Expected 1 window opened, but got {amount_of_windows}."
    logger.info("[OK] \"Login\" page shows up.")

def test_login(harness, assure_account_exists, login):
    """
    Test that all pages are correctly loaded.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - A conta de teste existe e suas credenciais são válidas.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.
    """
    # <ACTION> Check preconditions </ACTION>
    # <RESULT> App is on "Home" page </RESULT>
    expected_page = 'Home'
    observed_page = PAGE_BY_ID[harness.window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")

def test_explore_parent_minha_carteira(harness, assure_account_exists, login):
    """
    Test that all pages directly under Home are correctly loaded.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Nenhum dado garantido: páginas abrem com a conta como estiver.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.
    """
    # <ACTION> Check preconditions </ACTION>
    # <RESULT> App is on "Home" page </RESULT>
    expected_page = 'Home'
    observed_page = PAGE_BY_ID[harness.window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")

    # <ACTION> Click "Negociações" button </ACTION>
    # <RESULT> "EdicaoNegociacoes" page shows up </RESULT>
    ui.go_Negociacoes_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"EdicaoNegociacoes\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

    # <ACTION> Click "ARCA" button </ACTION>
    # <RESULT> "ARCA" page shows up </RESULT>
    ui.go_ARCA_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"ARCA\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

    # <ACTION> Click "Tributacao" button </ACTION>
    # <RESULT> "Tributacao" page shows up </RESULT>
    ui.go_Tributacao_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"Tributacao\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

    # <ACTION> Click "Desempenho" button </ACTION>
    # <RESULT> "Desempenho" page shows up </RESULT>
    ui.go_Desempenho_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"Desempenho\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

    # <ACTION> Click "Análise do Mercado" button </ACTION>
    # <RESULT> "AnaliseMercadoDup" page shows up </RESULT>
    ui.go_MercadoDup_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"AnaliseMercadoDup\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

    # <ACTION> Click "Perfil" header button </ACTION>
    # <RESULT> "Perfil" (aux) page shows up </RESULT>
    ui.go_Perfil_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"Perfil\" (aux) page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" page shows up.")

def test_trades_bolsa(harness, assure_account_exists, login):
    """
    Test that the Trades -> Bolsa page is correctly loaded.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Nenhum dado garantido: a página Bolsa abre com a conta como
      estiver.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.
    """
    # <ACTION> Check preconditions </ACTION>
    # <RESULT> App is on "Home" page </RESULT>
    expected_page = 'Home'
    observed_page = PAGE_BY_ID[harness.window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")

    # <ACTION> Click "Negociações" button (via the Trades page) </ACTION>
    # <RESULT> "EdicaoNegociacoes" page shows up </RESULT>
    expected_page = 'EdicaoNegociacoes'
    ui.go_Trades_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"EdicaoNegociacoes\" page shows up.")

    # <ACTION> Click "Bolsa" button (via the Trades page) </ACTION>
    # <RESULT> "EdicaoNegociacoesBolsa" page shows up </RESULT>
    expected_page = 'EdicaoNegociacoesBolsa'
    ui.go_Trades_Bolsa_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"EdicaoNegociacoesBolsa\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "EdicaoNegociacoes" (Trades) page shows up </RESULT>
    expected_page = 'EdicaoNegociacoes'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"EdicaoNegociacoes\" (Trades) page shows up.")

def test_trades_criptomoedas(harness, assure_account_exists, login):
    """
    Test that the Trades -> Criptomoedas page is correctly loaded.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Nenhum dado garantido: a página Criptomoedas abre com a conta como
      estiver.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.
    """
    # <ACTION> Check preconditions </ACTION>
    # <RESULT> App is on "Home" page </RESULT>
    expected_page = 'Home'
    observed_page = PAGE_BY_ID[harness.window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")

    # <ACTION> Click "EdicaoNegociacoes" button </ACTION>
    # <RESULT> "EdicaoNegociacoes" (Trades) page shows up </RESULT>
    expected_page = 'EdicaoNegociacoes'
    ui.go_Negociacoes_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"EdicaoNegociacoes\" (Trades) page shows up.")

    # <ACTION> Click "Criptomoedas" button (via the Trades page) </ACTION>
    # <RESULT> "EdicaoNegociacoesCripto" page shows up </RESULT>
    ui.go_Trades_Criptomoedas_page(harness.window, harness.qtbot, harness.for_visual_check)
    logger.info("[OK] \"EdicaoNegociacoesCripto\" page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "EdicaoNegociacoes" (Trades) page shows up </RESULT>
    expected_page = 'EdicaoNegociacoes'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"EdicaoNegociacoes\" (Trades) page shows up.")

    # <ACTION> Click "Return" button </ACTION>
    # <RESULT> "Home" (Trades) page shows up </RESULT>
    expected_page = 'Home'
    ui.go_previous_page(harness.window, harness.qtbot, harness.for_visual_check, expected_page)
    logger.info("[OK] \"Home\" (Trades) page shows up.")


@pytest.mark.official_db_risks_to_be_modified
def test_registros_bolsa_apos_arca_e_tributacao(
        harness, assure_account_exists, login):
    """
    Objetivo: passar por ARCA e Tributação e depois abrir
    Registros da Bolsa não crasha, mesmo com o combo de ativos
    criado no detalhe do ARCA já deletado.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - Após ARCA e Tributação: XP de Bolsa e PETR4 registrados, sem
      operação.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial e cadastra XP/PETR4
      nela, sem limpeza; não usar (skip fica pra PR seguinte).
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

    Main test steps:
    1. Abrir o hub ARCA e o detalhe de Ações e Negócios.
    2. Voltar ao hub ARCA e depois à Home.
    3. Abrir Tributação e voltar à Home.
    4. Seed de corretora e seed de ativo.
    5. Home, depois Negociações, depois Bolsa.
    6. Abrir Registros.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o hub ARCA </ACTION>
    # <RESULT> Página ARCA </RESULT>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA.")

    # <ACTION> Clicar no gráfico de Ações e Negócios </ACTION>
    # <RESULT> Página ARCA com o gráfico específico </RESULT>
    assert nav.is_clickable(window, "Button_AcoesENegociosInvisivel"), "Button_AcoesENegociosInvisivel"
    nav.click(window, qtbot, "Button_AcoesENegociosInvisivel", harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA com o gráfico específico.")

    # <ACTION> Abrir o detalhe de Ações e Negócios </ACTION>
    # <RESULT> Página AcoesNegocios com ComboBox_Ativos </RESULT>
    assert nav.is_clickable(window, "Button_EspecificaInvisivel"), "Button_EspecificaInvisivel"
    nav.click(window, qtbot, "Button_EspecificaInvisivel", harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "AcoesNegocios"
    assert nav.widget(window, "ComboBox_Ativos") is not None, "ComboBox_Ativos"
    logger.info("[OK] Página AcoesNegocios com ComboBox_Ativos.")

    # <ACTION> Voltar ao hub ARCA </ACTION>
    # <RESULT> Página ARCA </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA.")

    # <ACTION> Voltar à Home </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home.")

    # <ACTION> Abrir Tributação </ACTION>
    # <RESULT> Página Tributacao </RESULT>
    ui.go_Tributacao_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Página Tributacao.")

    # <ACTION> Voltar à Home </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home.")

    # <ACTION> Seed de corretora e seed de ativo </ACTION>
    # <RESULT> Corretora XP e ativo PETR4 existem no banco </RESULT>
    _seed_bolsa(window)
    logger.info("[OK] Corretora XP e ativo PETR4 existem no banco.")

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa com corretora </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa com corretora.")

    # <ACTION> Abrir Registros </ACTION>
    # <RESULT> Página RegistrosBolsa sem crash </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa sem crash.")
