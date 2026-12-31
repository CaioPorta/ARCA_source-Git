# -*- coding: utf-8 -*-
from os.path import exists
from tests.libs.logger_setup import logger
import gc
import os
import time
import sys
import types
import pytest
import toml


def _stub_module(name, **attrs):
    """Registra um stub mínimo se o pacote real não estiver instalado.

    winshell/playsound/yahoo-fin são pacotes antigos e frágeis de instalar
    (só sdist ou dependências quebradas) e não são exercitados pelos testes:
    winshell.desktop() só é usado pelo atualizador, playsound só toca um som
    e yahoo_fin só busca cotações. Na máquina de desenvolvimento, com os
    pacotes reais instalados, nenhum stub é registrado.
    """
    try:
        __import__(name)
        return
    except ImportError:
        pass
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module


_stub_module("winshell", desktop=lambda: os.path.expanduser("~/Desktop"))
_stub_module("playsound", playsound=lambda *args, **kwargs: None)
_stub_module("yahoo_fin")
_stub_module("yahoo_fin.stock_info")
sys.modules["yahoo_fin"].stock_info = sys.modules["yahoo_fin.stock_info"]
from PyQt5.QtCore import QEvent, QEventLoop, QTimer, Qt, qInstallMessageHandler
from PyQt5.QtWidgets import QApplication, QMessageBox

from ui.HMI import IHMmain
import tests.libs.ui_helpers as ui
from ui.pages import PAGE_BY_ID
from tests.libs.erro_log import (
    CapturaErrosLog, CapturaLog, consumir_esperados, erros_inesperados)
from tests.libs.custom_status import (  # noqa: F401  (hooks do status Defect)
    pytest_html_results_table_header,
    pytest_html_results_table_row,
    pytest_runtest_makereport,
    separate_defect_stats,
)

def _suppress_font_database_warning():
    # Headless (offscreen) Qt has no font directory, so it prints a spurious QFontDatabase warning.
    # Filter only that message; forward everything else to stderr so real warnings are not hidden.
    def _handler(message_type, context, message):
        if "QFontDatabase" in message or "Qt no longer ships fonts" in message:
            return
        sys.stderr.write(f"{message}\n")
        sys.stderr.flush()

    qInstallMessageHandler(_handler)

def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "cotacao_sem_stub: teste exercita GetCotacao/GetAllTickers de verdade "
        "(fontes simuladas no próprio teste); a fixture _sem_cotacao_ao_vivo "
        "não substitui os métodos nesses testes",
    )
    # Na CI, DEBUG (cada SQL) no console vira centenas de milhares de linhas
    # no log do step e a suíte não termina no timeout do job. Só os handlers
    # de console sobem pra WARNING; o arquivo em tests/test_output/logs/
    # continua DEBUG completo, pra ir no artefato junto dos relatórios.
    if os.environ.get("GITHUB_ACTIONS") == "true":
        import logging

        for _nome in ("APP", "Test"):
            _logger = logging.getLogger(_nome)
            _logger.setLevel(logging.DEBUG)
            for _handler in _logger.handlers:
                # Só o console: FileHandler e o forwarder APP->arquivo de
                # teste continuam DEBUG.
                if type(_handler) is logging.StreamHandler:
                    _handler.setLevel(logging.WARNING)
    # Hide the GUI during normal test runs; reveal it on screen only when --visual-check is passed.
    if not config.getoption("--visual-check", default=False):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # Run Qt headless unless visually checking.
        _suppress_font_database_warning()

    # pytest-html resolves --html relative to the current directory, but this project chdir's into
    # src/assets so the app can find its images. Force html output under tests/test_output/ instead.
    htmlpath = getattr(config.option, "htmlpath", None)
    if htmlpath:
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out_dir = os.path.join(repo_root, "tests", "test_output")
        os.makedirs(out_dir, exist_ok=True)
        config.option.htmlpath = os.path.join(out_dir, os.path.basename(htmlpath))

def _wait_until_window_closed(window):
    """Block the event loop, keeping the window visible and responsive until the user closes it."""
    loop = QEventLoop()
    timer = QTimer()
    timer.timeout.connect(lambda: (loop.quit() if not window.isVisible() else None))
    timer.start(200)
    window.show()
    window.raise_()
    window.activateWindow()
    loop.exec_()


@pytest.fixture(scope="function", autouse=True)
def _log_nome_do_teste(request):
    """Setup comum: loga o nome do teste no logger Test antes de executar.

    Quem provoca o log é o teste, não o app: a linha sai como
    ``| INFO | Test | tests/...::test_...``, separada dos logs APP.
    Definida antes das outras fixtures autouse para ser a mais externa
    e o nome aparecer antes de qualquer log de setup.

    Com ``-v`` o próprio pytest já imprime o nodeid (e o wrapper de
    stdout o loga como Test); logar aqui também duplicaria a linha.
    """
    if request.config.option.verbose < 1:
        logger.info(request.node.nodeid)
    yield


@pytest.fixture(scope="function", autouse=True)
def _erro_log_inesperado_falha_teste(request):
    """ERROR+ logado pelo app (logger APP) falha o teste no teardown.

    O app engole exceções e só loga; sem isto, teste passa com o app
    quebrado por dentro (ex.: traceback de GetPasswdByUser no log de
    uma suíte verde). Definida antes das outras fixtures autouse para
    ser a mais externa: captura também setup/teardown das demais.

    Não há marker de opt-out: todo ERROR+ falha o teste. Se algo
    parecido for necessário, usa-se o marker defect — e quem decide
    se é defect (bug do app) ou fail (teste mal implementado) é o
    Caio; nenhum marker é aplicado automaticamente. Em teste já
    marcado defect, esta falha de teardown vira Defect
    (tests/libs/custom_status.py).
    """
    import logging

    captura = CapturaErrosLog()
    request.node._captura_erros_log = captura
    logger_app = logging.getLogger("APP")
    logger_app.addHandler(captura)
    try:
        yield
    finally:
        logger_app.removeHandler(captura)
    inesperados = erros_inesperados(captura.registros)
    assert not inesperados, (
        "App logou ERROR inesperado durante o teste:\n"
        + "\n---\n".join(inesperados))


@pytest.fixture(scope="function")
def erro_esperado(request):
    """Declara um ERROR esperado do caso e afirma que ele ocorreu.

    Uso: ``erro_esperado("Erro ModifyDB")`` depois da ação. Só os
    registros contendo o trecho saem da captura do teardown;
    qualquer outro ERROR continua falhando o teste. Se o ERROR
    esperado não ocorrer, o próprio assert aqui falha — o caso de
    erro fica verificado, não apenas tolerado.
    """
    def _declarar(trecho):
        captura = request.node._captura_erros_log
        consumidas = consumir_esperados(captura.registros, trecho)
        assert consumidas, (
            f"ERROR esperado contendo {trecho!r} não foi logado")
        return consumidas
    return _declarar


@pytest.fixture(scope="function")
def captura_log_app():
    """Mensagens WARNING+ do logger APP durante o teste.

    Para casos de erro esperado tratados sem ERROR (WARNING na tela
    ou no log): o teste afirma a mensagem exata em vez de só passar
    porque nada quebrou.
    """
    import logging

    captura = CapturaLog(logging.WARNING)
    logger_app = logging.getLogger("APP")
    logger_app.addHandler(captura)
    try:
        yield captura
    finally:
        logger_app.removeHandler(captura)


@pytest.fixture(scope="function", autouse=True)
def _sem_dialogo_modal_bloqueante(qtbot, monkeypatch, request):
    """Diálogos informativos modais travam a CI para sempre (offscreen, ninguém clica).

    Ex.: DBManager emite message_requested ("nova moeda") -> QMessageBox.about.
    Na máquina do dev o banco já tem a moeda e o popup nem aparece; no runner,
    com banco fresco, ele aparece e o teste fica esperando clique até o
    timeout de 30 min do job. Aqui os diálogos informativos viram no-op
    logado, e um watchdog fecha qualquer modal de instância (exec()) que
    aparecer durante o teste. Com --visual-check, nada é interceptado.
    """
    if request.config.getoption("--visual-check", default=False):
        yield
        return
    for nome in ("about", "information", "warning", "critical", "question"):
        def _noop(parent, title, text, *args, _nome=nome, **kwargs):
            logger.warning(f"QMessageBox.{_nome} suprimido em teste: {title} - {text}")
            return QMessageBox.Ok
        monkeypatch.setattr(QMessageBox, nome, staticmethod(_noop))
    # QMessageBox de instancia (exec()) tambem nao pode abrir de verdade:
    # o loop modal aninhado processa DeferredDelete e o clique real
    # (pressed) que abriu o dialogo volta para widgets ja destruidos,
    # matando o processo Qt no meio da suite (test_perfil_subpaginas /
    # Button_EndAccount). Cancelar e o caminho seguro (nada destrutivo).
    def _exec_cancelado(self_dialog):
        logger.warning(
            f"QMessageBox.exec suprimido em teste: "
            f"{self_dialog.windowTitle()!r} - {self_dialog.text()!r}")
        botoes = self_dialog.standardButtons()
        if botoes & QMessageBox.Cancel:
            return QMessageBox.Cancel
        if botoes & QMessageBox.No:
            return QMessageBox.No
        return QMessageBox.Ok
    monkeypatch.setattr(QMessageBox, "exec", _exec_cancelado)
    watchdog = QTimer()
    watchdog.setInterval(2000)
    # Periodo de graca: so fecha modal aberto ha >= 4 s. Sem isso, o
    # tick de 2 s (fase arbitraria em relacao ao clique) fechava
    # dialogos legitimos que o teste ia interagir (QInputDialog do
    # token brapi) antes do helper agir, conforme os testes
    # anteriores deslocavam a fase. Modal esquecido continua
    # fechando, so um pouco depois.
    _modal_visto = {}
    def _fechar_modal():
        modal = QApplication.activeModalWidget()
        if modal is None:
            _modal_visto.clear()
            return
        agora = time.monotonic()
        if _modal_visto.get("id") != id(modal):
            _modal_visto.update(id=id(modal), desde=agora)
            return
        if agora - _modal_visto["desde"] >= 4:
            logger.warning(f"Fechando diálogo modal aberto durante teste: {modal.windowTitle()!r}")
            _modal_visto.clear()
            modal.close()
    watchdog.timeout.connect(_fechar_modal)
    watchdog.start()
    yield
    watchdog.stop()


@pytest.fixture(scope="function", autouse=True)
def _sem_cotacao_ao_vivo(monkeypatch, request):
    """Nenhum teste busca cotação na rede de verdade.

    Com banco fresco (runner da CI), login/AddAtivo disparam fetch online
    (Yahoo/Google/Binance, vários sem timeout) a cada teste: a suíte que
    leva ~30s na máquina do dev (banco populado, moeda já conhecida)
    estoura o timeout do job no runner. Nenhum teste assertiva cotação
    ao vivo, então o fetch vira 0 (mesmo retorno de "sem internet").
    Com --visual-check, nada é interceptado. Testes marcados com
    cotacao_sem_stub exercitam os métodos de verdade (com as fontes
    simuladas no próprio teste), então também não são interceptados:
    sem isso, o stub desta fixture substituía justamente o método sob
    teste e o mock do teste nunca era chamado.
    """
    if request.node.get_closest_marker("cotacao_sem_stub"):
        yield
        return
    if request.config.getoption("--visual-check", default=False):
        yield
        return
    import core.YahooFinance as _yf

    monkeypatch.setattr(_yf.YahooFinance, "GetCotacao", lambda self, ativo, currency: 0.)
    monkeypatch.setattr(
        _yf.YahooFinance, "GetCotacaoCripto",
        lambda self, coin, currency, date='': (0., 0.),
    )
    monkeypatch.setattr(
        _yf.YahooFinance, "isShare",
        lambda self, share: (False, 0),
    )
    monkeypatch.setattr(_yf.YahooFinance, "GetAllTickers", lambda self: None)
    monkeypatch.setattr(
        _yf.YahooFinance, "SetoresExistentes",
        lambda self: self.GetSetoresBasicos(),
    )
    yield


@pytest.fixture(scope="function")
def window(qtbot, for_visual_check,
           request: pytest.FixtureRequest) -> IHMmain:
    """
    Fixture to launch the application.

    Não é autouse: lançar o app inteiro em teste core/DB que não declara
    window/harness só custa tempo (no runner, a suíte estourava o timeout
    do job antes de chegar nos testes de UI).
    """
    QApplication.setStyle("fusion")  # ARCA.py sets self.app.setStyle("fusion") before building widgets.
    # pytest-qt closes the previous test's window and calls deleteLater() on it, but
    # processEvents() does not deliver DeferredDelete events, so closed IHMmain
    # leftovers (kept alive e.g. by a failed test's traceback) would still show up
    # in QApplication.topLevelWidgets() and pollute this test. Drain them first.
    QApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    window = IHMmain()
    window.initialize(check_version=False)  # initialize() shows the window maximized (HMI.py:113).
    QApplication.instance().processEvents()  # let showMaximized() and the maximized layout fully apply (real app runs app.exec_()).
    ui.visual_sleep(for_visual_check)  # Hold the initial Login page with --visual-check.
    if not request.config.getoption("--no-teardown", default=False):
        qtbot.addWidget(window)  # Track the window so pytest-qt closes it at end of test. Skipped with --no-teardown.
    else:
        request.addfinalizer(lambda: _wait_until_window_closed(window))
    return window


@pytest.fixture(scope="session")
def for_visual_check(request: pytest.FixtureRequest) -> bool:
    return request.config.getoption("--visual-check", default=False)


class _UIHarness:
    """Bundle of test-time dependencies exposed by the single `harness` fixture."""

    def __init__(self, window, qtbot, for_visual_check):
        self.window = window
        self.qtbot = qtbot
        self.for_visual_check = for_visual_check

@pytest.fixture(scope="function")
def harness(window, qtbot, for_visual_check) -> _UIHarness:
    """Single fixture exposing the app window, pytest-qt qtbot helper and visual-check flag.

    Tests declare only this fixture and access its members (harness.window, harness.qtbot,
    harness.for_visual_check)."""
    yield _UIHarness(window=window, qtbot=qtbot, for_visual_check=for_visual_check)

@pytest.fixture(scope="function", autouse=False)
def login(user_info, window, qtbot, for_visual_check) -> tuple[str, str]:
    """
    Fixture to log in to the application.
    Ensures the tester account exists and authenticates through the UI, landing on the logged-in
    MinaCarteira page so tests can explore the authenticated workflow.
    """
    NomeDeUsuario, Senha, _, _, _ = user_info
    
    expected_page = 'Login'
    observed_page = PAGE_BY_ID[window.PageID].name
    assert observed_page == expected_page, f"Expected {expected_page} page, but got {observed_page} page."
    logger.info(f"[OK] App started on {observed_page} page.")
    for attr in ('TextBox_NomeDeUsuario', 'TextBox_Senha', 'Button_LogIn'):
        assert getattr(window, attr, None) is not None, \
            f"'{attr}' not found; expected the home/login page."
    window.TextBox_NomeDeUsuario.setText(NomeDeUsuario)
    window.TextBox_Senha.setText(Senha)
    ui.visual_sleep(for_visual_check)
    qtbot.mouseClick(window.Button_LogIn, Qt.LeftButton)
    ui.visual_sleep(for_visual_check)  # Hold the Home page after login with --visual-check.
    yield NomeDeUsuario, Senha


def delete_account(window) -> None:
    """
    Helper function to delete the tester account from the database.
    Shall be executed only if Users.db exists.

    No Windows, apagar tester.db falha com WinError 32 se alguma conexão
    sqlite ainda estiver aberta (ex.: cursor preso num ciclo de traceback de
    exceção engolida, ou a thread de cotações usando o banco). gc.collect()
    libera esses ciclos; o retry cobre uma thread terminando de usar o arquivo.
    """
    last_error = None
    for _ in range(5):
        gc.collect()
        try:
            # Método da classe, não o atributo de instância: um teste
            # pode ter mockado DeleteUserDB na instância (ex.: para
            # falhar), e o teardown do monkeypatch ainda vai remover
            # esse atributo de instância depois deste finalizer.
            # Remover o mock aqui (pop) faz o undo do monkeypatch
            # levantar AttributeError no teardown.
            assert type(window.DBManager).DeleteUserDB(
                window.DBManager) is True
            return
        except PermissionError as e:
            last_error = e
            time.sleep(0.5)
    raise last_error

@pytest.fixture(scope="function", autouse=False)
def assure_account_exists(window, user_info, request: pytest.FixtureRequest) -> None:
    """
    Helper function to assure that the tester account exists in the database.
    Shall be called when argument "--assure-account-exists" is passed to pytest.

    Create a minimal tester account (Users.db + per-user db) when it does not already exist, so the
    app can authenticate during tests. Uses os.getcwd() -- redirected to tests/test_output by the
    session fixture -- as both the Users.db location and the user's Path, which keeps logout's
    Disconnect() from deleting the account (it only removes the db when Path differs from cwd).

    Setup/teardown guarantee an empty tester DB: a leftover tester account from a previous run is
    deleted and recreated empty at setup, and the account created for the test is deleted at
    teardown. The official DB (--use-official-db) is never touched.
    """
    user, password, email, moedacorrente, userpath = user_info

    if request.config.getoption("--use-official-db", default=False):
        # if file at userpath exists, continue
        if email is not None and userpath is not None and exists(userpath+"\\"+user+".db"):
            logger.info(f"Using user {user}")
            yield
        else:
            raise ValueError(f"User {user} not found")
    else:
        account_db_path = os.path.join(userpath, f"{user}.db")
        if exists(account_db_path):
            # Resíduo de execução anterior: apagar para o setup
            # garantir DB vazia (rerun local determinístico).
            logger.info(f"User {user} already exists; recreating it empty.")
            window.DBManager.User = user
            window.DBManager.UserPath = userpath
            delete_account(window)
        logger.info(f"currdir: {userpath}")
        test_result = window.DBManager.CriarNovoPerfil(user, password, email, moedacorrente, userpath)
        assert test_result == True, f"Expected True, but got {test_result}"
        # Teardown: apagar a conta criada, sem deixar resíduo.
        # Voltar ao Login troca window.DBManager por um novo
        # (User/UserPath None): religar a identidade criada
        # antes de apagar, senao DeleteUserDB quebra None+str.
        def _apagar_conta_criada():
            # O proprio teste pode ter encerrado a conta.
            if not exists(account_db_path):
                return
            # delete_account chama o método da classe, então um
            # mock de instância do teste não vaza para cá.
            window.DBManager.User = user
            window.DBManager.UserPath = userpath
            delete_account(window)
        request.addfinalizer(_apagar_conta_criada)
        yield

@pytest.fixture(scope="function", autouse=False)
def user_info(window, request: pytest.FixtureRequest) -> tuple[str, str, str, str]:
    """
    A fixture to get from tests/assets/login_tester.toml or from tests/assets/login_official.toml the user, password and email.
    Depends on --use-official-db.
    """
    if request.config.getoption("--use-official-db", default=False):
        # Load official user info from tests/assets/login_official.toml.
        login_file = os.path.join(os.path.dirname(__file__), "assets", "login_official.toml")
        with open(login_file, "r") as f:
            login_data = toml.load(f)
        NomeDeUsuario = login_data["USER"]
        Senha = login_data["PASSWORD"]
        Email = window.DBManager.GetEmailByUser(NomeDeUsuario)
        Currency = window.DBManager.GetUserCoinCurrency()
        userpath = window.DBManager.GetUserPathByUserName(NomeDeUsuario)
    else:
        # Load tester user info from tests/assets/login_tester.toml.
        login_file = os.path.join(os.path.dirname(__file__), "assets", "login_tester.toml")
        with open(login_file, "r") as f:
            login_data = toml.load(f)
        NomeDeUsuario = login_data["USER"]
        Senha = login_data["PASSWORD"]
        Email = login_data["EMAIL"]
        Currency = login_data["CURRENCY"]
        userpath = os.getcwd()
    logger.info(f"Using user {NomeDeUsuario}")
    return NomeDeUsuario, Senha, Email, Currency, userpath


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """No GitHub Actions, resume as falhas numa annotation legível via API.

    Os logs completos do runner não são acessíveis pela integração do
    Muse; annotations do check-run são. Assim dá pra identificar os
    testes que falham sem ninguém precisar colar o log manualmente.
    Defect é categoria própria, separada de Skipped, no resumo local e
    na annotation (sem dupla contagem).
    """
    separate_defect_stats(terminalreporter)
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    # Contagens exatas numa annotation propria (passed/failed/error/
    # skipped/defect nao sao legiveis pela API de annotations sem isso).
    stats = terminalreporter.stats
    contagens = " ".join(
        f"{chave}={len(stats.get(chave, []))}"
        for chave in ("passed", "failed", "error", "skipped", "defect",
                      "xfailed", "xpassed", "deselected"))
    os.write(1, f"::notice title=Resumo testes::{contagens}\n".encode(
        "ascii", "replace"))
    reports = terminalreporter.stats.get("failed", []) + terminalreporter.stats.get("error", [])
    if not reports:
        return
    lines = []
    for report in reports:
        detail = ""
        crash = getattr(getattr(report, "longrepr", None), "reprcrash", None)
        if crash is not None and getattr(crash, "message", ""):
            detail = crash.message.strip().splitlines()[0]
            if getattr(crash, "path", None):
                detail = f"{crash.path}:{crash.lineno} {detail}"
        lines.append(f"{report.nodeid} :: {detail}" if detail else report.nodeid)
    # Workflow commands: escapar %, CR e LF (nessa ordem).
    for start in range(0, len(lines), 20):
        chunk = lines[start:start + 20]
        message = "\n".join(chunk).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::error title=Testes falhando ({len(lines)})::{message}")


# --- Diagnostico CI incremental (falhas nomeadas na hora) ---
# Se um clique derrubar o processo Qt, o terminal_summary nunca
# roda; por isso cada falha vira annotation imediatamente, fora
# da captura fd do pytest, com niveis alternados (limite de 10
# annotations por nivel/step) e conteudo sanitizado ASCII.
import re as _re

_diag_config = [None]
_diag_contador = [0]
_diag_niveis = ("error", "warning", "notice")


def _diag_sanitize(texto):
    texto = str(texto).encode("ascii", "replace").decode("ascii")
    texto = _re.sub(r"[^\x20-\x7e]", " ", texto)
    return texto.replace("::", ": :")


def _diag_emit(message):
    nivel = _diag_niveis[_diag_contador[0] % len(_diag_niveis)]
    _diag_contador[0] += 1
    escaped = (message.replace("%", "%25")
                      .replace("\r", "%0D").replace("\n", "%0A"))
    dados = f"::{nivel} title=Testes falhando::{escaped}\n".encode(
        "ascii", "replace")
    capture = None
    if _diag_config[0] is not None:
        capture = _diag_config[0].pluginmanager.get_plugin(
            "capturemanager")
    if capture is not None:
        with capture.global_and_fixture_disabled():
            os.write(1, dados)
    else:
        os.write(1, dados)
    resumo = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumo:
        with open(resumo, "a", encoding="utf-8") as fh:
            fh.write(f"- {message}\n")


def pytest_collection_modifyitems(session, config, items):
    _diag_config[0] = config
    # Marker pela pasta: tests/unit/ = unitário, tests/functional/ =
    # funcional. Permite rodar só um tipo com -m unit / -m functional
    # sem decorar cada teste; a CI continua particionando por pasta
    # (scripts/ci_partitions.py).
    for item in items:
        partes = item.path.parts
        if "unit" in partes:
            item.add_marker(pytest.mark.unit)
        elif "functional" in partes:
            item.add_marker(pytest.mark.functional)
    # Com --use-official-db, teste marcado
    # official_db_risks_to_be_modified é pulado automaticamente
    # (skip, não defect): ele altera o banco oficial — dois deles
    # apagam a conta oficial e a recriam vazia. O marker fica em
    # cada teste individualmente (registrado no pytest.ini).
    if config.getoption("--use-official-db", default=False):
        for item in items:
            if item.get_closest_marker(
                    "official_db_risks_to_be_modified") is not None:
                item.add_marker(pytest.mark.skip(
                    reason="altera o banco oficial; pulado com "
                           "--use-official-db para não "
                           "modificar/apagar a conta oficial"))
    # Teste com marker defect executa normalmente; se falhar, o report
    # é Defect, separado de Failed e de Skipped
    # (tests/libs/custom_status.py).


def pytest_runtest_logreport(report):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    if report.outcome != "failed":
        return
    try:
        crash = getattr(getattr(report, "longrepr", None),
                        "reprcrash", None)
        detail = ""
        if crash is not None:
            bruto = str(getattr(crash, "message", "") or "").strip()
            if bruto:
                detail = bruto.splitlines()[0][:140]
                if getattr(crash, "path", None):
                    detail = f"{crash.path}:{crash.lineno} {detail}"
        _diag_emit(_diag_sanitize(
            f"{report.when} {report.nodeid} :: {detail}"))
    except Exception as exc:
        _diag_emit(_diag_sanitize(f"diagnostico falhou: {exc!r}"))
