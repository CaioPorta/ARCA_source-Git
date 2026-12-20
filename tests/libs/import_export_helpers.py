# -*- coding: utf-8 -*-
"""Helpers dos testes de importação/exportação de arquivos.

Fakes de tkinter/COM, usuários importados de teste, leitura/limpeza
da linha do Users.db e abertura do Perfil/confirmação de email da
importação Excel. As fixtures que usam estes helpers moram em
tests/functional/ui/workflow/conftest.py.
"""
import gc
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav


ASSETS = Path(__file__).resolve().parents[1] / "assets"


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
    real = Path(__file__).resolve().parents[2] / "src" / "assets"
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
    nav.click(window, qtbot, "Button_ImportDBToExcel",
              harness.for_visual_check)
    assert nav.page_name(window) == "ImportacaoUsuario"

    window.TextBox_NomeDeUsuario.setText(USUARIO_IMPORTADO_EXCEL)
    window.TextBox_Email.setText(EMAIL_IMPORTADO_EXCEL)
    window.TextBox_Senha1.setText("senha1")
    window.TextBox_Senha2.setText("senha1")
    assert nav.is_clickable(window, "Button_PathEspecifico"), \
        "Button_PathEspecifico não clicável em ImportacaoUsuario"
    nav.click(window, qtbot, "Button_PathEspecifico", harness.for_visual_check)
    assert window.TextBox_Path.text() == str(pasta)

    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em ImportacaoUsuario"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    qtbot.waitUntil(lambda: len(codigos) == 1, timeout=5000)
    return codigos[0]
