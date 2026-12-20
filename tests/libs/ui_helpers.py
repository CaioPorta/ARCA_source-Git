# -*- coding: utf-8 -*-
from tests.libs.logger_setup import logger
import os

from PyQt5.QtCore import Qt, QTimer, QEventLoop
from PyQt5.QtGui import QCursor
from PyQt5.QtWidgets import QApplication, QLineEdit

from ui.HMI import IHMmain
from ui.pages import PAGE_BY_ID

TIME_TO_VISUAL_CHECK = 1 # Seconds


def _show_click(widget):
    # During visual checks (real screen) move the OS cursor to the widget center so the click is
    # visible. No-op under the headless offscreen Qt platform.
    if os.environ.get("QT_QPA_PLATFORM") == "offscreen":
        return
    QCursor.setPos(widget.mapToGlobal(widget.rect().center()))


def _count_main_windows():
    # topLevelWidgets() also returns orphaned home-page controls (parent=None), so count only the
    # real application main window(s) by class. Only visible ones: a previous test's window is
    # closed by pytest-qt but may not be destroyed yet (deleteLater() is only delivered when an
    # event loop runs), and such a closed leftover is not an "opened" window.
    return sum(
        1
        for w in QApplication.topLevelWidgets()
        if isinstance(w, IHMmain) and w.isVisible()
    )


def visual_sleep(for_visual_check=True, seconds=TIME_TO_VISUAL_CHECK):
    # Block while keeping the Qt event loop running so the window keeps repainting and stays visible
    # for the duration. time.sleep() freezes the loop, so the page blinks past instead of holding.
    if for_visual_check:
        loop = QEventLoop()
        timer = QTimer()
        timer.timeout.connect(loop.quit)
        timer.start(int(seconds * 1000))
        loop.exec_()


def go_home(window, qtbot, for_visual_check, assure=False):
    """
    Ensure the window is on the not-logged-in Login page.

    Called during teardown so each test starts from a known state. If the
    window ended up logged in somewhere else, log out to reach the home page.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    if not assure: assert observed_page != 'Login', "You are already in Login page!"
    for _ in range(5):
        logout = getattr(window, 'Button_Sair', None)
        if logout is not None:
            qtbot.mouseClick(logout, Qt.LeftButton)
            window.Button_Sair.pressed.emit()
            logger.info("Pressed Button_Sair")
            visual_sleep(for_visual_check)
        else:
            qtbot.keyClick(window, Qt.Key_Escape)
            observed_page = PAGE_BY_ID[window.PageID].name
            visual_sleep(for_visual_check)
            if observed_page == 'Home' or observed_page == 'Login':
                break
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == 'Login', f"Expected Login page, but got {observed_page} page."
    logger.info("[OK] Navigated to Login.")

def go_ARCA_page(window, qtbot, for_visual_check, expected_page='ARCA'):
    """
    Navigate to the ARCA page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'ARCA' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_ARCA', None) is not None, \
        "'ARCA' button not found; expected to be on the Home page."
    _show_click(window.Button_ARCA)
    window.Button_ARCA.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Desempenho_page(window, qtbot, for_visual_check, expected_page='Desempenho'):
    """
    Navigate to the Desempenho page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'Desempenho' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_Desempenho', None) is not None, \
        "'Desempenho' button not found; expected to be on the Home page."
    _show_click(window.Button_Desempenho)
    window.Button_Desempenho.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Mercado_page(window, qtbot, for_visual_check, expected_page='AnaliseMercado'):
    """
    Navigate to the Análise do Mercado page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'Análise do Mercado' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_Mercado', None) is not None, \
        "'Análise do Mercado' button not found; expected to be on the Home page."
    _show_click(window.Button_Mercado)
    window.Button_Mercado.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_MercadoDup_page(window, qtbot, for_visual_check, expected_page='AnaliseMercadoDup'):
    """
    Navigate to the Análise do Mercado page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'Análise do Mercado' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_Mercado', None) is not None, \
        "'Análise do Mercado' button not found; expected to be on the Home page."
    _show_click(window.Button_Mercado)
    window.Button_Mercado.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Trades_page(window, qtbot, for_visual_check, expected_page = 'EdicaoNegociacoes'):
    """
    Navigate to the EdicaoNegociacoes page (Trades) from the Home page.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_Negociações', None) is not None, \
        "'Trades' button not found; expected to be on the Home page."
    _show_click(window.Button_Negociações)
    window.Button_Negociações.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Trades_Bolsa_page(window, qtbot, for_visual_check, expected_page = 'EdicaoNegociacoesBolsa'):
    """
    Navigate to the EdicaoNegociacoesBolsa page (Trades -> Bolsa) from the EdicaoNegociacoes page.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_TradesBolsa', None) is not None, \
        "'Bolsa' button not found; expected to be on the Trades page."
    _show_click(window.Button_TradesBolsa)
    window.Button_TradesBolsa.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Trades_Criptomoedas_page(window, qtbot, for_visual_check, expected_page='EdicaoNegociacoesCripto'):
    """
    Navigate to the EdicaoNegociacoesCripto page (Trades -> Criptomoedas) from the Home page.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_TradesCriptomoedas', None) is not None, \
        "'Criptomoedas' button not found; expected to be on the Trades page."
    _show_click(window.Button_TradesCriptomoedas)
    window.Button_TradesCriptomoedas.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Tributacao_page(window, qtbot, for_visual_check, expected_page='Tributacao'):
    """
    Navigate to the Tributacao page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'Tributacao' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_Tributacao', None) is not None, \
        "'Tributacao' button not found; expected to be on the Home page."
    _show_click(window.Button_Tributacao)
    window.Button_Tributacao.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Negociacoes_page(window, qtbot, for_visual_check, expected_page='EdicaoNegociacoes'):
    """
    Navigate to the EdicaoNegociacoes page from the Home page (PageID '1').

    Pre-requisite: be on the Home page, where the 'Negociações' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_Negociações', None) is not None, \
        "'Negociações' button not found; expected to be on the Home page."
    _show_click(window.Button_Negociações)
    window.Button_Negociações.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Perfil_page(window, qtbot, for_visual_check, expected_page='Perfil'):
    """
    Navigate to the Perfil (auxiliary) page from any logged-in page via the header button.

    Pre-requisite: be on a logged-in page that shows the header, where the 'Perfil' button lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    if window.PageIDAux:
        observed_page = PAGE_BY_ID[window.PageIDAux].name
        assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_Perfil', None) is not None, \
        "Perfil header button not found."
    _show_click(window.Button_Perfil)
    window.Button_Perfil.pressed.emit()
    
    observed_page = PAGE_BY_ID[window.PageIDAux].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Analise_without_login_page(window, qtbot, for_visual_check, expected_page='AnaliseMercado'):
    """
    From the not-logged-in home page (PageID '0'), open the "Análise do Mercado" tab.

    Pre-requisite: be on the not-logged-in home page (PageID '0').
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_Mercado', None) is not None, \
        "'Análise do Mercado' button not found; expected to be on the page 0."
    _show_click(window.Button_Mercado)
    qtbot.mouseClick(window.Button_Mercado, Qt.LeftButton)
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Esqueci_senha_without_login_page(window, qtbot, for_visual_check, expected_page='AuxilioSenha'):
    """
    From the not-logged-in home page (PageID '0'), open the "Esqueci a senha" tab.

    Pre-requisite: be on the not-logged-in home page (PageID '0').
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_EsqueciASenha', None) is not None, \
        "'Esqueci a senha' button not found; expected to be on the page 0."
    _show_click(window.Button_EsqueciASenha)
    qtbot.mouseClick(window.Button_EsqueciASenha, Qt.LeftButton)
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Importar_usuario_without_login_page(window, qtbot, for_visual_check, expected_page='ImportarUsuario'):
    """
    From the not-logged-in home page (PageID '0'), open the "Importar usuário" tab.

    Pre-requisite: be on the not-logged-in home page (PageID '0').
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_ImportarUsuario', None) is not None, \
        "'Importar usuário' button not found; expected to be on the page 0."
    _show_click(window.Button_ImportarUsuario)
    qtbot.mouseClick(window.Button_ImportarUsuario, Qt.LeftButton)
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_Criar_usuario_without_login_page(window, qtbot, for_visual_check, expected_page='CriarUsuario'):
    """
    From the not-logged-in home page (PageID '0'), open the "Criar novo usuário" tab.

    Pre-requisite: be on the not-logged-in home page (PageID '0').
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    
    assert getattr(window, 'Button_CriarUsuario', None) is not None, \
        "'Criar novo usuário' button not found; expected to be on the page 0."
    _show_click(window.Button_CriarUsuario)
    qtbot.mouseClick(window.Button_CriarUsuario, Qt.LeftButton)
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")

def go_previous_page(window, qtbot, for_visual_check, expected_page: str):
    """
    Click the header return button to go back to the previous page.

    Pre-requisite: be on a page that shows the header (any page except the home page).
    """
    assert getattr(window, 'Button_Return', None) is not None, \
        "No return button available for this page."
    _show_click(window.Button_Return)
    qtbot.mouseClick(window.Button_Return, Qt.LeftButton)
    
    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")


def go_ModeloCabrero_page(window, qtbot, for_visual_check,
                          expected_page='AnaliseMercadoCaio'):
    """
    Navigate to the Modelo Cabrero page from Análise do Mercado.

    Pre-requisite: be on the Análise do Mercado page, where the
    'Modelo Cabrero' button (Button_Mercado3) lives.
    """
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page != expected_page, f"Expected {expected_page} page, but got {observed_page} page."

    assert getattr(window, 'Button_Mercado3', None) is not None, \
        "'Modelo Cabrero' button not found; expected to be on the Análise do Mercado page."
    _show_click(window.Button_Mercado3)
    qtbot.mouseClick(window.Button_Mercado3, Qt.LeftButton)

    observed_page = PAGE_BY_ID[window.PageID].name
    visual_sleep(for_visual_check)
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] Navigated to {expected_page}.")


def recomendacoes_textos(window, fonte):
    """Textos da lista Top 10 da fonte no painel de recomendações."""
    lista = window.HMI_Mercado.Listas_Recomendacoes53[fonte]
    return [lista.item(i).text() for i in range(lista.count())]


def _agendar_interacao_modal(interagir, tentativas=100):
    """Chamar `interagir(modal)` assim que um modal estiver aberto.

    Polling de 100 ms em vez de singleShot fixo: com singleShot(500) o
    watchdog anti-modal do conftest (tick de 2 s em fase arbitraria)
    podia fechar o dialogo antes da interacao, e o resultado voltava
    vazio (KeyError no teste do token brapi, deterministico conforme
    os testes anteriores deslocam a fase). Devolve o timer para o
    chamador parar apos o clique (que bloqueia ate o modal fechar).
    """
    timer = QTimer()
    restantes = [tentativas]

    def _tentar():
        modal = QApplication.activeModalWidget()
        if modal is not None:
            timer.stop()
            interagir(modal)
            return
        restantes[0] -= 1
        if restantes[0] <= 0:
            timer.stop()

    timer.timeout.connect(_tentar)
    timer.start(100)
    return timer


def interagir_popup_lista_completa(window, qtbot, acao,
                                   for_visual_check):
    """
    Clicar 'Ver lista completa' e interagir com o popup real (modal).

    `acao(popup)` roda com o popup aberto e devolve o que o teste quer
    conferir; o popup é fechado em seguida. Sem asserts aqui: quem
    confere o resultado é o teste.
    """
    resultado = {}

    def _interagir(popup):
        resultado['valor'] = acao(popup)
        visual_sleep(for_visual_check)
        popup.close()

    timer = _agendar_interacao_modal(_interagir)
    _show_click(window.Button_ListaCompleta53)
    qtbot.mouseClick(window.Button_ListaCompleta53, Qt.LeftButton)
    timer.stop()
    visual_sleep(for_visual_check)
    return resultado.get('valor')


def interagir_dialogo_token_brapi(window, qtbot, token,
                                  for_visual_check):
    """
    Clicar 'Token brapi' e confirmar o diálogo real com `token`.

    Devolve o echo mode do campo (teste confere que é Password).
    Sem asserts aqui: quem confere o resultado é o teste.
    """
    resultado = {}

    def _interagir(dialogo):
        campo = dialogo.findChild(QLineEdit)
        resultado['echo'] = campo.echoMode()
        resultado['preenchido'] = campo.text()
        campo.setText(token)
        visual_sleep(for_visual_check)
        dialogo.accept()

    timer = _agendar_interacao_modal(_interagir)
    _show_click(window.Button_TokenBrapi53)
    qtbot.mouseClick(window.Button_TokenBrapi53, Qt.LeftButton)
    timer.stop()
    visual_sleep(for_visual_check)
    return resultado

def recalcular_modelo_cabrero(window, qtbot, defasagem,
                              for_visual_check):
    """Mudar a defasagem desejada e clicar 'Recalcular' no Modelo Cabrero."""
    window.SpinBox_Defasagem_Mercado53.setValue(defasagem)
    _show_click(window.Button_Recalcular_Mercado53)
    qtbot.mouseClick(window.Button_Recalcular_Mercado53, Qt.LeftButton)
    visual_sleep(for_visual_check)


def atualizar_dados_modelo_cabrero(window, qtbot, for_visual_check):
    """Clicar 'Atualizar dados' no Modelo Cabrero."""
    _show_click(window.Button_Atualizar_Mercado53)
    qtbot.mouseClick(window.Button_Atualizar_Mercado53, Qt.LeftButton)
    visual_sleep(for_visual_check)


def header_widgets(window):
    """Widgets currently in the navigation header layout, in order."""
    layout = window.HBoxLayout_Header
    return [layout.itemAt(i).widget() for i in range(layout.count())]
