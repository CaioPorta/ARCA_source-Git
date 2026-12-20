# -*- coding: utf-8 -*-
from tests.libs.logger_setup import logger
import tests.libs.ui_helpers as ui
from ui.pages import PAGE_BY_ID


def test_explore_parent_home_no_logging(harness):
    """
    Test that the app can be launched, go to the analysis page and go back to the main page.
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
