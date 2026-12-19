# -*- coding: utf-8 -*-
"""Importação, exportação, foto de perfil e caminhos de armazenamento.

Objetivo: cada cenário de arquivo da HMI real (ExportToExcel,
ExportToDB, ImportFromDB, ImportFromExcel, ChangeProfilePhoto,
Change UserPath e Path Específico) produz exatamente o arquivo, a
linha de banco, a página e o popup esperados, e cancelar o diálogo
de arquivo não altera nada.

Os diálogos tkinter (filedialog.askdirectory e
filedialog.askopenfilename) são substituídos por retornos
determinísticos apontando para pastas temporárias; tkinter.Tk vira
uma janela falsa escondida. A abertura do Excel exportado via COM
(win32) e via os.startfile também é substituída por gravadores,
para nenhum programa externo abrir durante o teste. Arquivos
gerados ficam em tmp_path e são apagados no teardown das fixtures.
"""
import gc
import os
import time
from contextlib import contextmanager
import shutil
import sqlite3
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook
from PIL import Image

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger
from ui.home_and_parameters import HMI_Events as eventos

ASSETS = Path(__file__).resolve().parents[2] / "assets"
@contextmanager
def _cwd_unificado():
    """cwd real igual ao os.getcwd() mockado durante o clique.

    O conftest roda com cwd real em src/assets (imagens) e
    os.getcwd() em tests/test_output (Users.db). Handlers que
    misturam os dois (ChangeProfilePhoto copia via getcwd e
    recorta via ./images; ImportFromDB abre 'Users.db'
    relativo) so funcionam com os dois no mesmo diretorio,
    como em producao.
    """
    real = Path(__file__).resolve().parents[3] / "src" / "assets"
    os.chdir(os.getcwd())
    try:
        yield
    finally:
        os.chdir(real)


def _apagar_arquivo_temporario(caminho):
    """Apagar arquivo temporário, com retry no Windows.

    Um workbook aberto pelo app mantém o .xlsx em uso
    (WinError 32) até o objeto ser coletado; gc.collect()
    libera ciclos de traceback e o retry cobre a liberação.
    """
    ultimo_erro = None
    for _ in range(5):
        gc.collect()
        try:
            caminho.unlink(missing_ok=True)
            return
        except PermissionError as erro:
            ultimo_erro = erro
            time.sleep(0.5)
    raise ultimo_erro


USUARIO_IMPORTADO_DB = "importado_db_teste"
EMAIL_IMPORTADO_DB = "importado_db_teste@example.com"
USUARIO_IMPORTADO_EXCEL = "importado_excel_teste"
EMAIL_IMPORTADO_EXCEL = "importado_excel_teste@example.com"


class _JanelaTkFalsa:
    """Substituto de tkinter.Tk: apenas aceita withdraw()."""

    def withdraw(self):
        return None


class _PlanilhaFalsa:
    """Substituto da worksheet COM: registra o AutoFit das colunas."""

    def __init__(self, registro):
        self.Columns = self
        self._registro = registro

    def AutoFit(self):
        self._registro.append("AutoFit")


class _PastaDeTrabalhoFalsa:
    """Substituto do workbook COM aberto pelo ExportToExcel."""

    def __init__(self, registro):
        self._registro = registro

    def Worksheets(self, nome):
        self._registro.append(("Worksheets", nome))
        return _PlanilhaFalsa(self._registro)

    def Save(self):
        self._registro.append("Save")

    def Close(self, salvar):
        self._registro.append(("Close", salvar))


class _ExcelFalso:
    """Substituto de Excel.Application via win32 COM."""

    def __init__(self, registro):
        self.Workbooks = self
        self._registro = registro

    def Open(self, caminho):
        self._registro.append(("Open", caminho))
        return _PastaDeTrabalhoFalsa(self._registro)


class _Win32Falso:
    """Substituto do módulo win32com.client usado no HMI_Events."""

    def __init__(self, registro):
        self.gencache = self
        self._registro = registro

    def EnsureDispatch(self, nome):
        self._registro.append(("EnsureDispatch", nome))
        return _ExcelFalso(self._registro)


@pytest.fixture(scope="function")
def dialogos(monkeypatch):
    """Diálogos de arquivo determinísticos e abertura externa gravada.

    O teste define retorno_pasta (askdirectory) e retorno_arquivo
    (askopenfilename) antes do clique; string vazia reproduz o
    cancelamento do diálogo. chamadas registra cada diálogo aberto,
    excel_com registra o uso do Excel via COM e abertos registra os
    caminhos passados para os.startfile.
    """
    estado = {"retorno_pasta": "", "retorno_arquivo": "",
              "chamadas": [], "excel_com": [], "abertos": []}

    def _askdirectory(*args, **kwargs):
        estado["chamadas"].append("askdirectory")
        return estado["retorno_pasta"]

    def _askopenfilename(*args, **kwargs):
        estado["chamadas"].append("askopenfilename")
        return estado["retorno_arquivo"]

    monkeypatch.setattr(eventos.filedialog, "askdirectory",
                        _askdirectory)
    monkeypatch.setattr(eventos.filedialog, "askopenfilename",
                        _askopenfilename)
    monkeypatch.setattr(eventos.tkinter, "Tk", _JanelaTkFalsa)
    monkeypatch.setattr(eventos, "win32",
                        _Win32Falso(estado["excel_com"]))
    monkeypatch.setattr(os, "startfile",
                        estado["abertos"].append, raising=False)
    return estado


@pytest.fixture(scope="function")
def pasta_saida(tmp_path):
    """Pasta temporária de saída, apagada inteira no teardown."""
    pasta = tmp_path / "saida"
    pasta.mkdir()
    yield pasta
    shutil.rmtree(pasta, ignore_errors=True)


def _linha_users_db(usuario):
    """Linha (Usuário, Email, Path) do Users.db de teste, ou None."""
    conn = sqlite3.connect(os.path.join(os.getcwd(), "Users.db"))
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS Usuários "
                     "(Usuário TEXT, Email TEXT, Path TEXT)")
        return conn.execute(
            "SELECT Usuário, Email, Path FROM Usuários "
            "WHERE Usuário = (?)", [usuario]).fetchone()
    finally:
        conn.close()


def _apagar_linha_users_db(usuario):
    """Remove a linha do usuário do Users.db de teste."""
    conn = sqlite3.connect(os.path.join(os.getcwd(), "Users.db"))
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS Usuários "
                     "(Usuário TEXT, Email TEXT, Path TEXT)")
        conn.execute("DELETE FROM Usuários WHERE Usuário = (?)",
                     [usuario])
        conn.commit()
    finally:
        conn.close()


def _textos_dos_popups(popups):
    """Somente os textos dos popups capturados, na ordem aberta."""
    return [texto for _tipo, _titulo, texto in popups]


@pytest.fixture(scope="function")
def foto_destino(harness):
    """Destinos da foto de perfil limpos e restaurados no teardown.

    O ChangeProfilePhoto copia para os.getcwd() + images e recorta
    o arquivo de ./images relativo ao cwd real do processo; os dois
    destinos são guardados, removidos antes do teste e restaurados
    byte a byte depois dele.
    """
    nome = "ProfilePhoto_" + harness.window.User + ".jpg"
    destinos = [Path(os.getcwd()) / "images" / nome,
                Path.cwd() / "images" / nome]
    guardados = []
    for destino in destinos:
        try:
            guardados.append(destino.read_bytes())
        except OSError:
            guardados.append(None)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.unlink(missing_ok=True)
    yield destinos
    for destino, conteudo in zip(destinos, guardados):
        try:
            destino.write_bytes(conteudo)
        except TypeError:
            destino.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def path_original(harness):
    """Path original do usuário, restaurado no teardown.

    Declarar esta fixture depois de login faz o teardown dela rodar
    antes do encerramento da conta: o banco volta para a pasta
    original, a linha do Users.db volta ao Path original e a HMI
    reconecta no banco restaurado.
    """
    window = harness.window
    usuario = window.User
    original = window.DBManager.UserPath
    yield original
    try:
        window.DBManager.Disconnect()
    except Exception:
        pass
    try:
        shutil.move(str(Path(window.DBManager.UserPath)
                        / (usuario + ".db")),
                    str(Path(original) / (usuario + ".db")))
    except (OSError, shutil.Error):
        pass
    conn = sqlite3.connect(os.path.join(os.getcwd(), "Users.db"))
    try:
        conn.execute(
            "UPDATE Usuários SET Path = (?) WHERE Usuário = (?)",
            [original, usuario])
        conn.commit()
    finally:
        conn.close()
    window.DBManager.UserPath = original
    try:
        window.DBManager.ConnectToDB(original + "\\" + usuario
                                     + ".db")
    except Exception:
        pass


@pytest.fixture(scope="function")
def banco_residual_exportacao(harness):
    """Banco residual do ExportToExcel removido e restaurado.

    O ExportToExcel abre sqlite3.connect(usuario + '.db') relativo
    ao cwd real do processo, o que cria um .db vazio ao lado das
    imagens; o teardown apaga esse arquivo e restaura um arquivo
    anterior com o mesmo nome, byte a byte.
    """
    # Path.cwd() e o getcwd mockado (test_output, banco real
    # aberto); o residual nasce no cwd real, src/assets.
    residual = (Path(__file__).resolve().parents[3] / "src"
                / "assets" / (harness.window.User + ".db"))
    try:
        guardado = residual.read_bytes()
    except OSError:
        guardado = None
    residual.unlink(missing_ok=True)
    yield residual
    try:
        residual.write_bytes(guardado)
    except TypeError:
        residual.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def foto_asset(tmp_path):
    """Foto retangular 40x20 gerada em tmp_path.

    Gerada por código em vez de binário versionado: a integração
    de push só aceita texto UTF-8. O teardown apaga o arquivo.
    """
    caminho = tmp_path / "foto_perfil_teste.jpg"
    Image.new("RGB", (40, 20), color=(30, 90, 160)).save(
        str(caminho), quality=95)
    yield caminho
    caminho.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def planilha_asset(tmp_path):
    """Planilha mínima de importação gerada em tmp_path.

    Folhas exigidas pelo ImportFromExcel, só com cabeçalhos e
    nenhuma corretora; a folha Tickers evita a busca online de
    tickers. Gerada por código em vez de binário versionado.
    O teardown apaga o arquivo.
    """
    caminho = tmp_path / "import_excel_minimo.xlsx"
    workbook = Workbook()
    workbook.remove(workbook.active)
    folhas = {
        "Bolsa": ["Ativo", "TipoDeAtivo", "SubtipoDeAtivo", "Setor"],
        "Cotações": ["Modo", "DataDeAtualização", "Ativo", "Cotação"],
        "Corretoras": ["Corretora", "MoedaCorrente", "ContaCorrente"],
        "Bancos": ["Banco", "MoedaCorrente", "ContaCorrente"],
        "Tickers": ["Ticker"],
    }
    for nome, cabecalho in folhas.items():
        workbook.create_sheet(nome).append(cabecalho)
    workbook.save(str(caminho))
    workbook.close()
    yield caminho
    _apagar_arquivo_temporario(caminho)


@pytest.fixture(scope="function")
def banco_importavel(tmp_path):
    """Cópia temporária do banco mínimo de tests/assets.

    O asset versionado é o script import_usuario_minimo.sql; o .db
    é montado aqui porque um .db commitado cairia no "*.db" do
    .gitignore. O teardown apaga o .db montado e a linha que a
    importação tiver criado no Users.db.
    """
    _apagar_linha_users_db(USUARIO_IMPORTADO_DB)
    caminho = tmp_path / "banco_para_importar.db"
    conn = sqlite3.connect(str(caminho))
    try:
        conn.executescript(
            (ASSETS / "import_usuario_minimo.sql").read_text(
                encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()
    yield caminho
    _apagar_linha_users_db(USUARIO_IMPORTADO_DB)
    caminho.unlink(missing_ok=True)


@pytest.fixture(scope="function")
def usuario_db_existente(banco_importavel):
    """Usuário do asset já presente no Users.db, com Path conhecido.

    O teardown apaga a linha inserida aqui e o .db temporário da
    fixture banco_importavel.
    """
    conn = sqlite3.connect(os.path.join(os.getcwd(), "Users.db"))
    try:
        conn.execute(
            "INSERT INTO Usuários (Usuário, Email, Path) "
            "VALUES (?, ?, ?)",
            [USUARIO_IMPORTADO_DB, EMAIL_IMPORTADO_DB,
             "path_original_teste"])
        conn.commit()
    finally:
        conn.close()
    yield banco_importavel
    _apagar_linha_users_db(USUARIO_IMPORTADO_DB)


@pytest.fixture(scope="function")
def banco_invalido(tmp_path):
    """Arquivo .db com bytes que não são um banco SQLite."""
    caminho = tmp_path / "invalido.db"
    caminho.write_bytes(b"isto nao e um banco sqlite")
    yield caminho
    try:
        caminho.unlink(missing_ok=True)
    except PermissionError:
        pass


@pytest.fixture(scope="function")
def planilha_invalida(tmp_path):
    """Arquivo .xlsx sem nenhuma das folhas exigidas na importação."""
    caminho = tmp_path / "invalida.xlsx"
    workbook = Workbook()
    workbook.active.title = "FolhaUnica"
    workbook.save(str(caminho))
    workbook.close()
    yield caminho
    _apagar_arquivo_temporario(caminho)


@pytest.fixture(scope="function")
def usuario_excel_importavel(harness, tmp_path):
    """Usuário da importação Excel limpo antes e depois do teste.

    O teardown desconecta a HMI do banco importado, apaga a linha
    do Users.db e apaga o .db criado na pasta temporária escolhida
    como Path Específico no formulário.
    """
    _apagar_linha_users_db(USUARIO_IMPORTADO_EXCEL)
    yield USUARIO_IMPORTADO_EXCEL
    try:
        harness.window.DBManager.Disconnect()
    except Exception:
        pass
    _apagar_linha_users_db(USUARIO_IMPORTADO_EXCEL)
    (tmp_path / (USUARIO_IMPORTADO_EXCEL + ".db")).unlink(
        missing_ok=True)


def _abrir_perfil(harness):
    """Abrir a página auxiliar Perfil a partir da Home logada."""
    ui.go_Perfil_page(harness.window, harness.qtbot,
                      harness.for_visual_check)
    assert nav.aux_page_name(harness.window) == "Perfil"


def _abrir_confirmacao_email_importacao_excel(harness, dialogos,
                                              monkeypatch, pasta):
    """Preencher o formulário de importação Excel até o código.

    Passa pela página ImportacaoUsuario com usuário, email, senha
    repetida e Path Específico apontando para a pasta temporária,
    confirma e devolve o código de confirmação capturado do envio
    de email substituído, já na página ConfirmacaoEmailImportar.
    """
    window, qtbot = harness.window, harness.qtbot
    codigos = []
    monkeypatch.setattr(
        type(window), "EnviarEmailDeConfirmacao",
        lambda self, email, usuario, codigo: codigos.append(codigo))
    dialogos["retorno_pasta"] = str(pasta)

    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"
    assert nav.is_clickable(window, "Button_ImportDBToExcel"), \
        "Button_ImportDBToExcel não clicável em ImportarUsuario"
    nav.click(window, qtbot, "Button_ImportDBToExcel")
    assert nav.page_name(window) == "ImportacaoUsuario"

    window.TextBox_NomeDeUsuario.setText(USUARIO_IMPORTADO_EXCEL)
    window.TextBox_Email.setText(EMAIL_IMPORTADO_EXCEL)
    window.TextBox_Senha1.setText("senha1")
    window.TextBox_Senha2.setText("senha1")
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em ImportacaoUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico")
    assert window.TextBox_Path.text() == str(pasta)

    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em ImportacaoUsuario"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    qtbot.waitUntil(lambda: len(codigos) == 1, timeout=5000)
    return codigos[0]


def test_exportar_db_sucesso(harness, assure_account_exists, login,
                             monkeypatch, dialogos, pasta_saida):
    """
    Objetivo: exportar o banco do usuário logado para a pasta
    escolhida no diálogo gera uma cópia .db datada do banco e o
    popup de exportação bem sucedida.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em exportar para .db escolhendo a pasta temporária:
       um único arquivo .db datado aparece na pasta, contendo a
       tabela Perfil, e o popup de sucesso abre.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = str(pasta_saida)

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em exportar para .db e escolher a pasta
    # temporária no diálogo </ACTION>
    # <Result> Um arquivo .db datado do usuário é criado na pasta
    # com a tabela Perfil, o popup de sucesso abre e continua no
    # Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToDB"), \
        "Button_ExportDBToDB não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToDB")
    exportados = sorted(pasta_saida.glob("*.db"))
    assert len(exportados) == 1, \
        "ExportToDB deveria criar exatamente um .db na pasta"
    assert exportados[0].name.startswith(window.User + " Database ")
    conn = sqlite3.connect(str(exportados[0]))
    try:
        tabelas = [linha[0] for linha in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")]
    finally:
        conn.close()
    assert "Perfil" in tabelas
    assert "Exportação bem sucedida." in _textos_dos_popups(popups)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToDB criou a cópia .db datada.")


def test_exportar_db_cancelado(harness, assure_account_exists, login,
                               monkeypatch, dialogos, pasta_saida):
    """
    Objetivo: cancelar o diálogo de pasta do ExportToDB não cria
    arquivo nenhum e não abre popup de sucesso nem de falha.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em exportar para .db cancelando o diálogo: a pasta
       temporária continua vazia e continua no Perfil.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = ""

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em exportar para .db e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> Nenhum arquivo é criado, nenhum popup de exportação
    # abre e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToDB"), \
        "Button_ExportDBToDB não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToDB")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert sorted(pasta_saida.iterdir()) == []
    assert "Exportação bem sucedida." not in \
        _textos_dos_popups(popups)
    assert "Exportação mal sucedida." not in \
        _textos_dos_popups(popups)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToDB cancelado não criou arquivo.")


# DEFECT-TODO (app, nao harness): ExportToExcel trata o segundo
# retorno de GetDataDB como cursor (cursor.description), mas
# GetDataDB retorna (data, description): 'tuple' object has no
# attribute 'description'. A excecao e engolida (except: print),
# o .xlsx sai parcial e o Excel COM nunca e chamado.
@pytest.mark.defect(
    "DEFECT-TODO: ExportToExcel quebra com 'tuple' object has no "
    "attribute 'description' (GetDataDB retorna description, "
    "nao cursor); excecao engolida e COM nunca chamado")
def test_exportar_excel_sucesso(harness, assure_account_exists, login,
                                monkeypatch, dialogos, pasta_saida,
                                banco_residual_exportacao, capsys):
    """
    Objetivo: exportar o banco do usuário logado para Excel gera o
    .xlsx datado na pasta escolhida, ajusta as colunas pelo Excel
    COM substituído e pede a abertura do arquivo gerado.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em exportar para Excel escolhendo a pasta
       temporária: o aviso de salvar planilhas abertas abre, um
       único .xlsx datado com folhas é criado, o Excel COM
       substituído abre, ajusta, salva e fecha o arquivo, e a
       abertura do arquivo é pedida para o caminho gerado.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = str(pasta_saida)

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em exportar para Excel e escolher a pasta
    # temporária no diálogo </ACTION>
    # <Result> O aviso de salvar as planilhas abertas abre, um
    # .xlsx datado com folhas é criado na pasta, o Excel COM
    # substituído abre, ajusta as colunas, salva e fecha, a
    # abertura do arquivo gerado é pedida e continua no Perfil
    # </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToExcel"), \
        "Button_ExportDBToExcel não clicável no Perfil"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ExportDBToExcel")
    exportados = sorted(pasta_saida.glob("*.xlsx"))
    assert len(exportados) == 1, \
        "ExportToExcel deveria criar exatamente um .xlsx na pasta"
    assert exportados[0].name.startswith(window.User + "_database_")
    planilha = load_workbook(str(exportados[0]))
    folhas = planilha.sheetnames
    planilha.close()
    assert len(folhas) >= 1
    assert ("EnsureDispatch", "Excel.Application") in \
        dialogos["excel_com"], capsys.readouterr().out[-500:]
    assert ("Open", str(pasta_saida) + "/" + exportados[0].name) in \
        dialogos["excel_com"]
    assert "AutoFit" in dialogos["excel_com"]
    assert "Save" in dialogos["excel_com"]
    assert dialogos["abertos"] == \
        [str(pasta_saida) + "/" + exportados[0].name]
    assert any("SALVE seu trabalho" in texto
               for texto in _textos_dos_popups(popups))
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToExcel criou o .xlsx datado.")


def test_exportar_excel_cancelado(harness, assure_account_exists,
                                  login, monkeypatch, dialogos,
                                  pasta_saida):
    """
    Objetivo: cancelar o diálogo de pasta do ExportToExcel não
    cria .xlsx, não usa o Excel COM e não pede abertura de arquivo.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em exportar para Excel cancelando o diálogo: o aviso
       de salvar planilhas abertas abre, a pasta temporária
       continua vazia e continua no Perfil.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = ""

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em exportar para Excel e cancelar o diálogo
    # de pasta </ACTION>
    # <Result> O aviso de salvar as planilhas abertas abre, nenhum
    # arquivo é criado, o Excel COM não é usado, nenhuma abertura
    # é pedida e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToExcel"), \
        "Button_ExportDBToExcel não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToExcel")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert sorted(pasta_saida.iterdir()) == []
    assert dialogos["excel_com"] == []
    assert dialogos["abertos"] == []
    assert any("SALVE seu trabalho" in texto
               for texto in _textos_dos_popups(popups))
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToExcel cancelado não criou arquivo.")


def test_trocar_foto_perfil_sucesso(harness, assure_account_exists,
                                    login, dialogos, foto_destino, foto_asset):
    """
    Objetivo: escolher a foto gerada para o teste no diálogo copia a
    foto para o destino do usuário e recorta a foto exibida em um
    quadrado, voltando para a página Perfil.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar na foto de perfil e escolher foto_perfil_teste.jpg:
       a cópia do destino existe e a foto recortada mede 20x20,
       a partir da foto retangular 40x20 gerada.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(foto_asset)

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar na foto de perfil e escolher a foto retangular
    # 40x20 gerada para o teste no diálogo </ACTION>
    # <Result> A cópia da foto existe no destino do usuário, a foto
    # recortada mede 20x20 e a página Perfil é reconstruída
    # </RESULT>
    assert nav.is_clickable(window, "Button_ProfilePhoto"), \
        "Button_ProfilePhoto não clicável no Perfil"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ProfilePhoto")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert foto_destino[0].exists(), \
        "ChangeProfilePhoto não copiou a foto para o destino"
    with Image.open(str(foto_destino[1])) as foto_recortada:
        assert foto_recortada.size == (20, 20)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ChangeProfilePhoto copiou e recortou a foto.")


def test_trocar_foto_perfil_cancelado(harness, assure_account_exists,
                                      login, dialogos, foto_destino):
    """
    Objetivo: cancelar o diálogo de foto não cria foto nenhuma no
    destino do usuário e reconstrói a página Perfil.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar na foto de perfil cancelando o diálogo: os dois
       destinos continuam sem arquivo e continua no Perfil.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = ""

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar na foto de perfil e cancelar o diálogo de
    # arquivo </ACTION>
    # <Result> Nenhuma foto é criada nos destinos e a página Perfil
    # é reconstruída </RESULT>
    assert nav.is_clickable(window, "Button_ProfilePhoto"), \
        "Button_ProfilePhoto não clicável no Perfil"
    nav.click(window, qtbot, "Button_ProfilePhoto")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert foto_destino[0].exists() is False
    assert foto_destino[1].exists() is False
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ChangeProfilePhoto cancelado não criou foto.")


# DEFECT-TODO (app, nao harness): Change UserPath chama
# Disconnect() uma vez, mas Disconnect fecha so o slot ativo
# (usuario ou Users.db); com o outro slot aberto, os.remove do
# banco original falha (WinError 32), a excecao e engolida
# (except: print) e o Path do Users.db ja foi atualizado antes
# da copia: banco fica nas duas pastas e UserPath nao muda.
@pytest.mark.defect(
    "DEFECT-TODO: Change UserPath nao remove o banco original "
    "(Disconnect fecha so o slot ativo; os.remove falha e a "
    "excecao e engolida apos atualizar o Path no Users.db)")
def test_mudar_path_usuario_sucesso(harness, assure_account_exists,
                                    login, dialogos, pasta_saida,
                                    path_original):
    """
    Objetivo: mudar o caminho do usuário para uma pasta nova move o
    banco do usuário para ela, atualiza o Path no Users.db e passa
    a apontar a HMI para a pasta nova.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em mudar o caminho escolhendo a pasta temporária: o
       banco do usuário passa a existir somente na pasta nova, o
       Path do Users.db vira a pasta nova e continua no Perfil.
    """
    window, qtbot = harness.window, harness.qtbot
    destino = pasta_saida / "novo_path"
    destino.mkdir()
    dialogos["retorno_pasta"] = str(destino)

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em mudar o caminho e escolher a pasta nova no
    # diálogo </ACTION>
    # <Result> O banco do usuário existe somente na pasta nova, o
    # Path do Users.db e o UserPath da HMI apontam para a pasta
    # nova e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert (destino / (window.User + ".db")).exists()
    assert (Path(path_original) / (window.User + ".db")).exists() \
        is False
    assert window.DBManager.UserPath == str(destino)
    assert _linha_users_db(window.User)[2] == str(destino)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Change UserPath moveu o banco do usuário.")


def test_mudar_path_usuario_cancelado(harness, assure_account_exists,
                                      login, dialogos, path_original):
    """
    Objetivo: cancelar o diálogo de pasta do Change UserPath mantém
    o banco na pasta original e o Path do Users.db inalterado.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em mudar o caminho cancelando o diálogo: o banco
       continua na pasta original e continua no Perfil.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = ""

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em mudar o caminho e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> O banco continua na pasta original, o UserPath e o
    # Path do Users.db continuam originais e continua no Perfil
    # </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert (Path(path_original) / (window.User + ".db")).exists()
    assert window.DBManager.UserPath == path_original
    assert _linha_users_db(window.User)[2] == path_original
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Change UserPath cancelado manteve o banco.")


def test_mudar_path_usuario_mesma_pasta(harness,
                                        assure_account_exists, login,
                                        dialogos, path_original):
    """
    Objetivo: escolher no diálogo a pasta onde o banco do usuário
    já está não move o banco nem altera o Path do Users.db.

    Main test steps:
    1. Abrir o Perfil: página auxiliar Perfil abre.
    2. Clicar em mudar o caminho escolhendo a pasta atual do
       banco: o banco continua na mesma pasta e continua no
       Perfil.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = path_original

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    _abrir_perfil(harness)

    # <ACTION> Clicar em mudar o caminho e escolher a pasta atual do
    # banco no diálogo </ACTION>
    # <Result> O banco continua na pasta atual, o UserPath e o Path
    # do Users.db continuam os mesmos e continua no Perfil
    # </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert (Path(path_original) / (window.User + ".db")).exists()
    assert window.DBManager.UserPath == path_original
    assert _linha_users_db(window.User)[2] == path_original
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Change UserPath para a mesma pasta é no-op.")


def test_path_especifico_sucesso(harness, dialogos, pasta_saida):
    """
    Objetivo: escolher uma pasta no Path Específico do formulário
    de criar usuário preenche o campo de caminho e marca o botão
    específico como selecionado.

    Main test steps:
    1. Abrir Criar usuário a partir do Login: página CriarUsuario
       abre.
    2. Clicar em caminho específico escolhendo a pasta temporária:
       o campo de caminho mostra a pasta, o botão específico fica
       em caixa alta e o botão padrão volta para caixa baixa.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = str(pasta_saida)

    # <ACTION> Abrir Criar usuário a partir do Login </ACTION>
    # <Result> Página CriarUsuario abre </RESULT>
    ui.go_Criar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"

    # <ACTION> Clicar em caminho específico e escolher a pasta
    # temporária no diálogo </ACTION>
    # <Result> O campo de caminho mostra a pasta escolhida, o botão
    # específico fica em caixa alta, o botão padrão fica em caixa
    # baixa e continua em CriarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert window.TextBox_Path.text() == str(pasta_saida)
    assert window.Button_PathEspecifico.text() == "ESPECÍFICO"
    assert window.Button_PathPadrao.text() == "padrão"
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Path Específico preencheu o caminho.")


def test_path_especifico_cancelado(harness, dialogos):
    """
    Objetivo: cancelar o diálogo do Path Específico mantém o campo
    de caminho vazio e o botão específico sem seleção.

    Main test steps:
    1. Abrir Criar usuário a partir do Login: página CriarUsuario
       abre.
    2. Clicar em caminho específico cancelando o diálogo: o campo
       de caminho continua vazio e continua em CriarUsuario.
    """
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_pasta"] = ""

    # <ACTION> Abrir Criar usuário a partir do Login </ACTION>
    # <Result> Página CriarUsuario abre </RESULT>
    ui.go_Criar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"

    # <ACTION> Clicar em caminho específico e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> O campo de caminho continua vazio, o botão específico
    # continua em caixa baixa e continua em CriarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico")
    assert dialogos["chamadas"] == ["askdirectory"]
    assert window.TextBox_Path.text() == ""
    assert window.Button_PathEspecifico.text() == "específico"
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Path Específico cancelado manteve o padrão.")


def test_importar_db_usuario_novo_sucesso(harness, monkeypatch,
                                          dialogos, banco_importavel):
    """
    Objetivo: importar o banco mínimo de tests/assets de um usuário
    ainda ausente do Users.db cadastra o usuário com a pasta do
    arquivo como Path e volta para o Login com popup de sucesso.

    Main test steps:
    1. Abrir Importar usuário a partir do Login: página
       ImportarUsuario abre.
    2. Clicar em importar via .db escolhendo o banco temporário
       montado do asset: a linha do usuário importado aparece no
       Users.db com a pasta do arquivo, o popup de sucesso nomeia
       o usuário e a página Login abre.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(banco_importavel)

    # <ACTION> Abrir Importar usuário a partir do Login </ACTION>
    # <Result> Página ImportarUsuario abre </RESULT>
    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"

    # <ACTION> Clicar em importar via .db e escolher o banco
    # temporário montado de import_usuario_minimo.sql </ACTION>
    # <Result> O Users.db ganha a linha do usuário importado com a
    # pasta do arquivo como Path, o popup de sucesso nomeia o
    # usuário e a página Login abre </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert _linha_users_db(USUARIO_IMPORTADO_DB) == (
        USUARIO_IMPORTADO_DB, EMAIL_IMPORTADO_DB,
        str(banco_importavel.parent))
    assert any("Importação bem sucedida." in texto
               and USUARIO_IMPORTADO_DB in texto
               for texto in _textos_dos_popups(popups))
    assert nav.page_name(window) == "Login"
    logger.info("[OK] ImportFromDB cadastrou o usuário novo.")


def test_importar_db_cancelado(harness, monkeypatch, dialogos):
    """
    Objetivo: cancelar o diálogo de arquivo do ImportFromDB não
    cadastra usuário nenhum e mantém a página ImportarUsuario.

    Main test steps:
    1. Abrir Importar usuário a partir do Login: página
       ImportarUsuario abre.
    2. Clicar em importar via .db cancelando o diálogo: nenhum
       popup de importação abre e continua em ImportarUsuario.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = ""

    # <ACTION> Abrir Importar usuário a partir do Login </ACTION>
    # <Result> Página ImportarUsuario abre </RESULT>
    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"

    # <ACTION> Clicar em importar via .db e cancelar o diálogo de
    # arquivo </ACTION>
    # <Result> Nenhum popup de importação abre e continua em
    # ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert _textos_dos_popups(popups) == []
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] ImportFromDB cancelado não cadastrou ninguém.")


def test_importar_db_arquivo_invalido(harness, monkeypatch, dialogos,
                                      banco_invalido):
    """
    Objetivo: importar um arquivo .db que não é um banco SQLite
    abre o popup de importação mal sucedida e mantém a página
    ImportarUsuario, sem cadastrar usuário.

    Main test steps:
    1. Abrir Importar usuário a partir do Login: página
       ImportarUsuario abre.
    2. Clicar em importar via .db escolhendo o arquivo inválido: o
       popup de importação mal sucedida abre e continua em
       ImportarUsuario.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(banco_invalido)

    # <ACTION> Abrir Importar usuário a partir do Login </ACTION>
    # <Result> Página ImportarUsuario abre </RESULT>
    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"

    # <ACTION> Clicar em importar via .db e escolher o arquivo com
    # bytes que não são um banco SQLite </ACTION>
    # <Result> O popup de importação mal sucedida abre e continua
    # em ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert any("Importação mal sucedida." in texto
               for texto in _textos_dos_popups(popups))
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] ImportFromDB recusou o arquivo inválido.")


def test_importar_db_usuario_existente_recusado(
        harness, monkeypatch, dialogos, usuario_db_existente):
    """
    Objetivo: importar o banco de um usuário já presente no
    Users.db e recusar a substituição no diálogo de escolha mantém
    a linha original e abre o popup de importação cancelada.

    Main test steps:
    1. Abrir Importar usuário a partir do Login: página
       ImportarUsuario abre.
    2. Clicar em importar via .db escolhendo o banco do usuário já
       cadastrado e cancelar a substituição: o popup de importação
       cancelada abre, o Path original continua no Users.db e
       continua em ImportarUsuario.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(usuario_db_existente)

    # <ACTION> Abrir Importar usuário a partir do Login </ACTION>
    # <Result> Página ImportarUsuario abre </RESULT>
    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"

    # <ACTION> Clicar em importar via .db, escolher o banco do
    # usuário já cadastrado e cancelar a substituição no diálogo de
    # escolha </ACTION>
    # <Result> O popup de importação cancelada abre, a linha do
    # Users.db mantém o Path original e continua em
    # ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB")
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert any("Importação cancelada." in texto
               for texto in _textos_dos_popups(popups))
    assert _linha_users_db(USUARIO_IMPORTADO_DB) == (
        USUARIO_IMPORTADO_DB, EMAIL_IMPORTADO_DB,
        "path_original_teste")
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] ImportFromDB recusou substituir o usuário.")


# DEFECT-TODO (app, nao harness): ImportFromExcel sem as folhas
# TiposDeAtivo/SubtiposDeAtivo/Setores cai nos fallbacks, que
# leem DBManager.TiposDeAtivosBasicos/SubtiposDeAtivosBasicos/
# SetoresBasicos (inexistentes; hoje series_BasicInfo_*) e
# TiposDeAtivos != TiposDeAtivo no loop. O AttributeError vira
# importacao mal sucedida e DeleteUserDB apaga o banco criado.
@pytest.mark.defect(
    "DEFECT-TODO: ImportFromExcel sem folhas "
    "TiposDeAtivo/SubtiposDeAtivo/Setores quebra nos fallbacks "
    "(atributos *Basicos renomeados p/ series_BasicInfo_*) e "
    "DeleteUserDB apaga o banco criado")
def test_importar_excel_sucesso(harness, monkeypatch, dialogos,
                                tmp_path, usuario_excel_importavel, planilha_asset):
    """
    Objetivo: importar a planilha mínima gerada para o teste pelo
    formulário completo cria o banco do usuário novo na pasta do
    Path Específico, cadastra o usuário no Users.db e volta para o
    Login com popup de sucesso.

    Main test steps:
    1. Preencher o formulário de importação Excel com Path
       Específico temporário e confirmar: página
       ConfirmacaoEmailImportar abre e o código capturado do envio
       substituído é devolvido.
    2. Digitar o código, confirmar e escolher
       import_excel_minimo.xlsx no diálogo: o banco do usuário
       novo existe na pasta temporária com a linha de Perfil, o
       Users.db ganha a linha do usuário, o popup de sucesso abre
       e a página Login abre.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(planilha_asset)

    # <ACTION> Preencher o formulário de importação Excel com Path
    # Específico temporário e confirmar o email </ACTION>
    # <Result> Página ConfirmacaoEmailImportar abre e o código de
    # confirmação capturado é devolvido para digitação </RESULT>
    codigo = _abrir_confirmacao_email_importacao_excel(
        harness, dialogos, monkeypatch, tmp_path)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"

    # <ACTION> Digitar o código de confirmação, confirmar e escolher
    # import_excel_minimo.xlsx no diálogo de arquivo </ACTION>
    # <Result> O banco do usuário novo existe na pasta temporária
    # com a linha de Perfil, o Users.db ganha a linha do usuário
    # com a pasta temporária como Path, o popup de sucesso abre e
    # a página Login abre </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    banco_criado = tmp_path / (USUARIO_IMPORTADO_EXCEL + ".db")
    assert banco_criado.exists(), \
        "ImportFromExcel não criou o banco do usuário novo"
    conn = sqlite3.connect(str(banco_criado))
    try:
        perfil = conn.execute(
            "SELECT Usuário, Email FROM Perfil").fetchone()
    finally:
        conn.close()
    assert perfil == (USUARIO_IMPORTADO_EXCEL,
                      EMAIL_IMPORTADO_EXCEL)
    assert _linha_users_db(USUARIO_IMPORTADO_EXCEL) == (
        USUARIO_IMPORTADO_EXCEL, EMAIL_IMPORTADO_EXCEL,
        str(tmp_path))
    assert any("Importação bem sucedida." in texto
               and USUARIO_IMPORTADO_EXCEL in texto
               for texto in _textos_dos_popups(popups))
    assert nav.page_name(window) == "Login"
    logger.info("[OK] ImportFromExcel criou o usuário novo.")


def test_importar_excel_cancelado(harness, monkeypatch, dialogos,
                                  tmp_path,
                                  usuario_excel_importavel):
    """
    Objetivo: cancelar o diálogo de arquivo do ImportFromExcel
    depois do código de confirmação não cria banco nem linha no
    Users.db e mantém a página de confirmação de email.

    Main test steps:
    1. Preencher o formulário de importação Excel com Path
       Específico temporário e confirmar: página
       ConfirmacaoEmailImportar abre.
    2. Digitar o código, confirmar e cancelar o diálogo de
       arquivo: nenhum banco é criado na pasta temporária, nenhum
       popup de importação abre e continua em
       ConfirmacaoEmailImportar.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = ""

    # <ACTION> Preencher o formulário de importação Excel com Path
    # Específico temporário e confirmar o email </ACTION>
    # <Result> Página ConfirmacaoEmailImportar abre e o código de
    # confirmação capturado é devolvido para digitação </RESULT>
    codigo = _abrir_confirmacao_email_importacao_excel(
        harness, dialogos, monkeypatch, tmp_path)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"

    # <ACTION> Digitar o código de confirmação, confirmar e cancelar
    # o diálogo de arquivo </ACTION>
    # <Result> Nenhum banco é criado na pasta temporária, nenhum
    # popup de importação abre e continua em
    # ConfirmacaoEmailImportar </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert (tmp_path / (USUARIO_IMPORTADO_EXCEL + ".db")).exists() \
        is False
    assert _linha_users_db(USUARIO_IMPORTADO_EXCEL) is None
    assert _textos_dos_popups(popups) == []
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    logger.info("[OK] ImportFromExcel cancelado não criou usuário.")


def test_importar_excel_arquivo_invalido(harness, monkeypatch,
                                         dialogos, tmp_path,
                                         usuario_excel_importavel,
                                         planilha_invalida):
    """
    Objetivo: importar uma planilha sem as folhas exigidas depois
    do código de confirmação abre o popup de importação mal
    sucedida, volta para o Login e não cadastra o usuário.

    Main test steps:
    1. Preencher o formulário de importação Excel com Path
       Específico temporário e confirmar: página
       ConfirmacaoEmailImportar abre.
    2. Digitar o código, confirmar e escolher a planilha inválida
       no diálogo: o popup de importação mal sucedida abre, a
       página Login abre e o Users.db continua sem a linha do
       usuário.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    dialogos["retorno_arquivo"] = str(planilha_invalida)

    # <ACTION> Preencher o formulário de importação Excel com Path
    # Específico temporário e confirmar o email </ACTION>
    # <Result> Página ConfirmacaoEmailImportar abre e o código de
    # confirmação capturado é devolvido para digitação </RESULT>
    codigo = _abrir_confirmacao_email_importacao_excel(
        harness, dialogos, monkeypatch, tmp_path)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"

    # <ACTION> Digitar o código de confirmação, confirmar e escolher
    # a planilha sem as folhas exigidas no diálogo de arquivo
    # </ACTION>
    # <Result> O popup de importação mal sucedida abre, a página
    # Login abre e o Users.db continua sem a linha do usuário
    # </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert any("Importação mal sucedida." in texto
               for texto in _textos_dos_popups(popups))
    assert _linha_users_db(USUARIO_IMPORTADO_EXCEL) is None
    assert nav.page_name(window) == "Login"
    logger.info("[OK] ImportFromExcel recusou a planilha inválida.")
