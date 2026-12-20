# -*- coding: utf-8 -*-
"""Fixtures dos testes de tests/functional/ui/workflow/.

Coletores offline do Modelo Cabrero e fixtures de arquivo dos
testes de importação/exportação (antes definidas dentro dos
arquivos test_*.py). Fixture que só um arquivo usa continua
sendo pedida explicitamente por ele; _coletores_offline é
aplicada a test_modelo_cabrero.py via pytestmark usefixtures,
sem vazar para os outros arquivos da pasta.
"""
import os
import shutil
import sqlite3
from pathlib import Path

import pytest
from openpyxl import Workbook
from PIL import Image

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
from tests.libs.import_export_helpers import (
    ASSETS, EMAIL_IMPORTADO_DB,
    USUARIO_IMPORTADO_DB, USUARIO_IMPORTADO_EXCEL, _JanelaTkFalsa,
    _Win32Falso, _apagar_arquivo_temporario, _apagar_linha_users_db)
from tests.libs.recomendacoes_helpers import (
    _resultado_minimo, instalar_coletores_offline)
from ui.home_and_parameters import HMI_Events as eventos


@pytest.fixture
def _coletores_offline(monkeypatch):
    """Sem rede de verdade ao abrir a página Modelo Cabrero.

    Aplicada a todos os testes de test_modelo_cabrero.py via
    pytestmark; a análise em si cada teste substitui (ou não)
    conforme o caso.
    """
    instalar_coletores_offline(monkeypatch)


@pytest.fixture
def _coletores_offline_cabrero(monkeypatch):
    """Coletores offline + análise mínima, para header/Escape.

    Variante de _coletores_offline usada só pelos dois testes de
    header/Escape do Modelo Cabrero em test_nav_atalhos_header.py:
    lá também a análise é substituída pelo resultado mínimo,
    porque só o header e o Escape estão sob teste.
    """
    instalar_coletores_offline(monkeypatch)
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar",
                        _resultado_minimo)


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
    residual = (Path(__file__).resolve().parents[4] / "src"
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
