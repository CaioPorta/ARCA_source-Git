# -*- coding: utf-8 -*-
import pytest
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
import sqlite3
from pathlib import Path

from openpyxl import load_workbook
from PIL import Image

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.import_export_helpers import (
    EMAIL_IMPORTADO_DB, EMAIL_IMPORTADO_EXCEL,
    USUARIO_IMPORTADO_DB, USUARIO_IMPORTADO_EXCEL,
    _abrir_confirmacao_email_importacao_excel, _abrir_perfil,
    _cwd_unificado, _linha_users_db, _textos_dos_popups)
from tests.libs.logger_setup import logger


def test_exportar_db_sucesso(harness, assure_account_exists, login,
                             monkeypatch, dialogos, pasta_saida):
    """
    Objetivo: exportar o banco do usuário logado para a pasta
    escolhida no diálogo gera uma cópia .db datada do banco e o
    popup de exportação bem sucedida.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Pasta de saída temporária vazia escolhida no diálogo substituído.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em exportar para .db e escolher a pasta
    # temporária no diálogo </ACTION>
    # <Result> Um arquivo .db datado do usuário é criado na pasta
    # com a tabela Perfil, o popup de sucesso abre e continua no
    # Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToDB"), \
        "Button_ExportDBToDB não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToDB", harness.for_visual_check)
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

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Diálogo de pasta substituído por cancelamento; pasta de saída
      temporária vazia.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em exportar para .db e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> Nenhum arquivo é criado, nenhum popup de exportação
    # abre e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToDB"), \
        "Button_ExportDBToDB não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToDB", harness.for_visual_check)
    assert dialogos["chamadas"] == ["askdirectory"]
    assert sorted(pasta_saida.iterdir()) == []
    assert "Exportação bem sucedida." not in \
        _textos_dos_popups(popups)
    assert "Exportação mal sucedida." not in \
        _textos_dos_popups(popups)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToDB cancelado não criou arquivo.")


@pytest.mark.official_db_risks_to_be_modified
def test_exportar_excel_sucesso(harness, assure_account_exists, login,
                                monkeypatch, dialogos, pasta_saida,
                                banco_residual_exportacao, capsys):
    """
    Objetivo: exportar o banco do usuário logado para Excel gera o
    .xlsx datado na pasta escolhida, ajusta as colunas pelo Excel
    COM substituído e pede a abertura do arquivo gerado.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Pasta de saída temporária vazia; banco residual de exportação
      removido pela fixture antes do teste.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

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
        nav.click(window, qtbot, "Button_ExportDBToExcel",
                  harness.for_visual_check)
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

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Diálogo de pasta substituído por cancelamento; pasta de saída
      temporária vazia.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em exportar para Excel e cancelar o diálogo
    # de pasta </ACTION>
    # <Result> O aviso de salvar as planilhas abertas abre, nenhum
    # arquivo é criado, o Excel COM não é usado, nenhuma abertura
    # é pedida e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_ExportDBToExcel"), \
        "Button_ExportDBToExcel não clicável no Perfil"
    nav.click(window, qtbot, "Button_ExportDBToExcel",
              harness.for_visual_check)
    assert dialogos["chamadas"] == ["askdirectory"]
    assert sorted(pasta_saida.iterdir()) == []
    assert dialogos["excel_com"] == []
    assert dialogos["abertos"] == []
    assert any("SALVE seu trabalho" in texto
               for texto in _textos_dos_popups(popups))
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ExportToExcel cancelado não criou arquivo.")


@pytest.mark.official_db_risks_to_be_modified
def test_trocar_foto_perfil_sucesso(harness, assure_account_exists,
                                    login, dialogos, foto_destino, foto_asset):
    """
    Objetivo: escolher a foto gerada para o teste no diálogo copia a
    foto para o destino do usuário e recorta a foto exibida em um
    quadrado, voltando para a página Perfil.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Foto retangular 40x20 gerada em `tmp_path` e destinos da foto de
      perfil limpos pela fixture antes do teste.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar na foto de perfil e escolher a foto retangular
    # 40x20 gerada para o teste no diálogo </ACTION>
    # <Result> A cópia da foto existe no destino do usuário, a foto
    # recortada mede 20x20 e a página Perfil é reconstruída
    # </RESULT>
    assert nav.is_clickable(window, "Button_ProfilePhoto"), \
        "Button_ProfilePhoto não clicável no Perfil"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ProfilePhoto",
                  harness.for_visual_check)
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert foto_destino[0].exists(), \
        "ChangeProfilePhoto não copiou a foto para o destino"
    with Image.open(str(foto_destino[1])) as foto_recortada:
        assert foto_recortada.size == (20, 20)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ChangeProfilePhoto copiou e recortou a foto.")


@pytest.mark.official_db_risks_to_be_modified
def test_trocar_foto_perfil_cancelado(harness, assure_account_exists,
                                      login, dialogos, foto_destino):
    """
    Objetivo: cancelar o diálogo de foto não cria foto nenhuma no
    destino do usuário e reconstrói a página Perfil.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Diálogo de arquivo substituído por cancelamento e destinos da foto
      de perfil limpos pela fixture antes do teste.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar na foto de perfil e cancelar o diálogo de
    # arquivo </ACTION>
    # <Result> Nenhuma foto é criada nos destinos e a página Perfil
    # é reconstruída </RESULT>
    assert nav.is_clickable(window, "Button_ProfilePhoto"), \
        "Button_ProfilePhoto não clicável no Perfil"
    nav.click(window, qtbot, "Button_ProfilePhoto", harness.for_visual_check)
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert foto_destino[0].exists() is False
    assert foto_destino[1].exists() is False
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] ChangeProfilePhoto cancelado não criou foto.")


@pytest.mark.official_db_risks_to_be_modified
def test_mudar_path_usuario_sucesso(harness, assure_account_exists,
                                    login, dialogos, pasta_saida,
                                    path_original):
    """
    Objetivo: mudar o caminho do usuário para uma pasta nova move o
    banco do usuário para ela, atualiza o Path no Users.db e passa
    a apontar a HMI para a pasta nova.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Banco do usuário tester na pasta original registrada no
      `Users.db`; pasta de destino temporária nova e vazia.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em mudar o caminho e escolher a pasta nova no
    # diálogo </ACTION>
    # <Result> O banco do usuário existe somente na pasta nova, o
    # Path do Users.db e o UserPath da HMI apontam para a pasta
    # nova e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath", harness.for_visual_check)
    assert dialogos["chamadas"] == ["askdirectory"]
    assert (destino / (window.User + ".db")).exists()
    assert (Path(path_original) / (window.User + ".db")).exists() \
        is False
    assert window.DBManager.UserPath == str(destino)
    assert _linha_users_db(window.User)[2] == str(destino)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Change UserPath moveu o banco do usuário.")


@pytest.mark.official_db_risks_to_be_modified
def test_mudar_path_usuario_cancelado(harness, assure_account_exists,
                                      login, dialogos, path_original):
    """
    Objetivo: cancelar o diálogo de pasta do Change UserPath mantém
    o banco na pasta original e o Path do Users.db inalterado.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Banco do usuário tester na pasta original registrada no
      `Users.db`; diálogo de pasta substituído por cancelamento.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em mudar o caminho e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> O banco continua na pasta original, o UserPath e o
    # Path do Users.db continuam originais e continua no Perfil
    # </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath", harness.for_visual_check)
    assert dialogos["chamadas"] == ["askdirectory"]
    assert (Path(path_original) / (window.User + ".db")).exists()
    assert window.DBManager.UserPath == path_original
    assert _linha_users_db(window.User)[2] == path_original
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Change UserPath cancelado manteve o banco.")


@pytest.mark.official_db_risks_to_be_modified
def test_mudar_path_usuario_mesma_pasta(harness,
                                        assure_account_exists, login,
                                        dialogos, path_original):
    """
    Objetivo: escolher no diálogo a pasta onde o banco do usuário
    já está não move o banco nem altera o Path do Users.db.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists` e
      logada por `login`, na Home: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Banco do usuário tester na pasta original registrada no
      `Users.db`, que é a pasta escolhida no diálogo substituído.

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
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em mudar o caminho e escolher a pasta atual do
    # banco no diálogo </ACTION>
    # <Result> O banco continua na pasta atual, o UserPath e o Path
    # do Users.db continuam os mesmos e continua no Perfil
    # </RESULT>
    assert nav.is_clickable(window, "Button_MudarPath"), \
        "Button_MudarPath não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarPath", harness.for_visual_check)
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

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Formulário de criar usuário com campo de caminho vazio; pasta
      temporária escolhida no diálogo substituído.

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
    logger.info("[OK] Página CriarUsuario abre.")

    # <ACTION> Clicar em caminho específico e escolher a pasta
    # temporária no diálogo </ACTION>
    # <Result> O campo de caminho mostra a pasta escolhida, o botão
    # específico fica em caixa alta, o botão padrão fica em caixa
    # baixa e continua em CriarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico", harness.for_visual_check)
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

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Formulário de criar usuário com campo de caminho vazio; diálogo de
      pasta substituído por cancelamento.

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
    logger.info("[OK] Página CriarUsuario abre.")

    # <ACTION> Clicar em caminho específico e cancelar o diálogo de
    # pasta </ACTION>
    # <Result> O campo de caminho continua vazio, o botão específico
    # continua em caixa baixa e continua em CriarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico", harness.for_visual_check)
    assert dialogos["chamadas"] == ["askdirectory"]
    assert window.TextBox_Path.text() == ""
    assert window.Button_PathEspecifico.text() == "específico"
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Path Específico cancelado manteve o padrão.")


@pytest.mark.official_db_risks_to_be_modified
def test_importar_db_usuario_novo_sucesso(harness, monkeypatch,
                                          dialogos, banco_importavel):
    """
    Objetivo: importar o banco mínimo de tests/assets de um usuário
    ainda ausente do Users.db cadastra o usuário com a pasta do
    arquivo como Path e volta para o Login com popup de sucesso.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Banco mínimo montado em `tmp_path` a partir de
      `tests/assets/import_usuario_minimo.sql`; o usuário dele ainda não
      existe no `Users.db` de teste.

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
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em importar via .db e escolher o banco
    # temporário montado de import_usuario_minimo.sql </ACTION>
    # <Result> O Users.db ganha a linha do usuário importado com a
    # pasta do arquivo como Path, o popup de sucesso nomeia o
    # usuário e a página Login abre </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB",
                  harness.for_visual_check)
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

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Diálogo de arquivo substituído por cancelamento; nenhum usuário é
      importado.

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
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em importar via .db e cancelar o diálogo de
    # arquivo </ACTION>
    # <Result> Nenhum popup de importação abre e continua em
    # ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB",
                  harness.for_visual_check)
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

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Arquivo `.db` em `tmp_path` com bytes que não são um banco SQLite.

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
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em importar via .db e escolher o arquivo com
    # bytes que não são um banco SQLite </ACTION>
    # <Result> O popup de importação mal sucedida abre e continua
    # em ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB",
                  harness.for_visual_check)
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert any("Importação mal sucedida." in texto
               for texto in _textos_dos_popups(popups))
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] ImportFromDB recusou o arquivo inválido.")


@pytest.mark.official_db_risks_to_be_modified
def test_importar_db_usuario_existente_recusado(
        harness, monkeypatch, dialogos, usuario_db_existente):
    """
    Objetivo: importar o banco de um usuário já presente no
    Users.db e recusar a substituição no diálogo de escolha mantém
    a linha original e abre o popup de importação cancelada.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - O usuário do banco mínimo já existe no `Users.db` de teste, com
      Path conhecido, e a substituição é recusada no diálogo.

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
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em importar via .db, escolher o banco do
    # usuário já cadastrado e cancelar a substituição no diálogo de
    # escolha </ACTION>
    # <Result> O popup de importação cancelada abre, a linha do
    # Users.db mantém o Path original e continua em
    # ImportarUsuario </RESULT>
    assert nav.is_clickable(window, "Button_ImportDBToDB"), \
        "Button_ImportDBToDB não clicável em ImportarUsuario"
    with _cwd_unificado():
        nav.click(window, qtbot, "Button_ImportDBToDB",
                  harness.for_visual_check)
    assert dialogos["chamadas"] == ["askopenfilename"]
    assert any("Importação cancelada." in texto
               for texto in _textos_dos_popups(popups))
    assert _linha_users_db(USUARIO_IMPORTADO_DB) == (
        USUARIO_IMPORTADO_DB, EMAIL_IMPORTADO_DB,
        "path_original_teste")
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] ImportFromDB recusou substituir o usuário.")


@pytest.mark.official_db_risks_to_be_modified
def test_importar_excel_sucesso(harness, monkeypatch, dialogos,
                                tmp_path, usuario_excel_importavel, planilha_asset):
    """
    Objetivo: importar a planilha mínima gerada para o teste pelo
    formulário completo cria o banco do usuário novo na pasta do
    Path Específico, cadastra o usuário no Users.db e volta para o
    Login com popup de sucesso.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Planilha mínima gerada em `tmp_path`, só com cabeçalhos e nenhuma
      corretora; usuário da importação ainda não existe no `Users.db` de
      teste e o banco dele ainda não existe na pasta temporária; envio
      de e-mail substituído por registrador.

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
    logger.info("[OK] Página ConfirmacaoEmailImportar abre e o código de confirmação capturado é devolvido para digitação.")

    # <ACTION> Digitar o código de confirmação, confirmar e escolher
    # import_excel_minimo.xlsx no diálogo de arquivo </ACTION>
    # <Result> O banco do usuário novo existe na pasta temporária
    # com a linha de Perfil, o Users.db ganha a linha do usuário
    # com a pasta temporária como Path, o popup de sucesso abre e
    # a página Login abre </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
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


@pytest.mark.official_db_risks_to_be_modified
def test_importar_excel_cancelado(harness, monkeypatch, dialogos,
                                  tmp_path,
                                  usuario_excel_importavel):
    """
    Objetivo: cancelar o diálogo de arquivo do ImportFromExcel
    depois do código de confirmação não cria banco nem linha no
    Users.db e mantém a página de confirmação de email.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Usuário da importação ainda não existe no `Users.db` de teste;
      diálogo de arquivo substituído por cancelamento depois do código;
      envio de e-mail substituído por registrador.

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
    logger.info("[OK] Página ConfirmacaoEmailImportar abre e o código de confirmação capturado é devolvido para digitação.")

    # <ACTION> Digitar o código de confirmação, confirmar e cancelar
    # o diálogo de arquivo </ACTION>
    # <Result> Nenhum banco é criado na pasta temporária, nenhum
    # popup de importação abre e continua em
    # ConfirmacaoEmailImportar </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert (tmp_path / (USUARIO_IMPORTADO_EXCEL + ".db")).exists() \
        is False
    assert _linha_users_db(USUARIO_IMPORTADO_EXCEL) is None
    assert _textos_dos_popups(popups) == []
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    logger.info("[OK] ImportFromExcel cancelado não criou usuário.")


@pytest.mark.official_db_risks_to_be_modified
def test_importar_excel_arquivo_invalido(harness, monkeypatch,
                                         dialogos, tmp_path,
                                         usuario_excel_importavel,
                                         planilha_invalida):
    """
    Objetivo: importar uma planilha sem as folhas exigidas depois
    do código de confirmação abre o popup de importação mal
    sucedida, volta para o Login e não cadastra o usuário.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Popups de mensagem capturados via `capture_message_boxes` (retorno
      Cancel/Ok), sem diálogo modal real nem caminho destrutivo
      confirmado.
    - Diálogos de arquivo substituídos pela fixture `dialogos` (retorno
      definido pelo teste; vazio reproduz cancelamento); Excel COM e
      abertura externa também substituídos.
    - Planilha em `tmp_path` sem nenhuma das folhas exigidas; usuário da
      importação ainda não existe no `Users.db` de teste; envio de
      e-mail substituído por registrador.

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
    logger.info("[OK] Página ConfirmacaoEmailImportar abre e o código de confirmação capturado é devolvido para digitação.")

    # <ACTION> Digitar o código de confirmação, confirmar e escolher
    # a planilha sem as folhas exigidas no diálogo de arquivo
    # </ACTION>
    # <Result> O popup de importação mal sucedida abre, a página
    # Login abre e o Users.db continua sem a linha do usuário
    # </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(codigo)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável na confirmação"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert any("Importação mal sucedida." in texto
               for texto in _textos_dos_popups(popups))
    assert _linha_users_db(USUARIO_IMPORTADO_EXCEL) is None
    assert nav.page_name(window) == "Login"
    logger.info("[OK] ImportFromExcel recusou a planilha inválida.")
