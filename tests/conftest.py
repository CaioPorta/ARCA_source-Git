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
from PyQt5.QtWidgets import QApplication

from ui.HMI import IHMmain
import tests.libs.ui_helpers as ui
from ui.pages import PAGE_BY_ID
from tests.libs.custom_status import (  # noqa: F401  (hooks do status Defect)
    pytest_html_results_table_header,
    pytest_html_results_table_row,
    pytest_runtest_makereport,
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
def window(qtbot, request: pytest.FixtureRequest) -> IHMmain:
    """
    Fixture to launch the application.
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
    if not request.config.getoption("--no-teardown", default=False):
        qtbot.addWidget(window)  # Track the window so pytest-qt closes it at end of test. Skipped with --no-teardown.
    return window

@pytest.fixture(scope="function", autouse=True)
def teardown(window, qtbot, request) -> None:
    """
    Teardown function to clean up after tests: reset the window to the home page.
    With --no-teardown (only allowed with --visual-check for a single test), keep the window open
    on screen until it is closed manually instead of resetting it.

    Both branches must yield so pytest runs this fixture's body during setup and the code below
    during finalization (after the test). Without the yields pytest would run this body before the
    test, blocking on page 0 before the test body ever executes.
    """
    if request.config.getoption("--no-teardown", default=False):
        yield
        _wait_until_window_closed(window)
        return
    yield

@pytest.fixture(scope="session", autouse=True)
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
    harness.for_visual_check). window/for_visual_check remain autouse so their setup still runs."""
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
    yield NomeDeUsuario, Senha

@pytest.fixture(scope="function", autouse=False)
def delete_users_db() -> None:
    """
    Helper function to delete the users.db file.
    """
    pass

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
            assert window.DBManager.DeleteUserDB() is True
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

    When this fixture creates the account it registers a finalizer that deletes it at teardown, so no
    leftover test account is left behind. Accounts that already existed before the test are kept.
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
        if not exists(account_db_path):
            logger.info(f"currdir: {userpath}")
            test_result = window.DBManager.CriarNovoPerfil(user, password, email, moedacorrente, userpath)
            assert test_result == True, f"Expected True, but got {test_result}"
            # The account was created for this test; remove it once the test finishes.
            request.addfinalizer(lambda: delete_account(window))
        else:
            logger.info(f"User {user} already exists; leaving it in place.")
        yield

@pytest.fixture(scope="function", autouse=False)
def user_info(window, request: pytest.FixtureRequest) -> tuple[str, str, str, str]:
    """
    A fixture to get from tests/login_tester.toml or from tests/login_official.toml the user, password and email.
    Depends on --use-official-db.
    """
    if request.config.getoption("--use-official-db", default=False):
        # Load official user info from tests/login_official.toml.
        login_file = os.path.join(os.path.dirname(__file__), "login_official.toml")
        with open(login_file, "r") as f:
            login_data = toml.load(f)
        NomeDeUsuario = login_data["USER"]
        Senha = login_data["PASSWORD"]
        Email = window.DBManager.GetEmailByUser(NomeDeUsuario)
        Currency = window.DBManager.GetUserCoinCurrency()
        userpath = window.DBManager.GetUserPathByUserName(NomeDeUsuario)
    else:
        # Load tester user info from tests/login_tester.toml.
        login_file = os.path.join(os.path.dirname(__file__), "login_tester.toml")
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
    Fora do CI, nada muda. (Markers defect nos testes: ainda não —
    decisão do Caio, cedo demais pra classificar as falhas.)
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    reports = terminalreporter.stats.get("failed", []) + terminalreporter.stats.get("error", [])
    if not reports:
        return
    lines = []
    for report in reports:
        detail = ""
        crash = getattr(getattr(report, "longrepr", None), "reprcrash", None)
        if crash is not None and getattr(crash, "message", ""):
            detail = crash.message.strip().splitlines()[0]
        lines.append(f"{report.nodeid} :: {detail}" if detail else report.nodeid)
    # Workflow commands: escapar %, CR e LF (nessa ordem).
    for start in range(0, len(lines), 20):
        chunk = lines[start:start + 20]
        message = "\n".join(chunk).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::error title=Testes falhando ({len(lines)})::{message}")
