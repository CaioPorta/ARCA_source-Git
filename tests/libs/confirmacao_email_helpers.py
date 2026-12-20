# -*- coding: utf-8 -*-
"""Helpers dos fluxos de confirmação de email e alteração de senha.

Envio de email mockado (registrador), usuário único e chegada a
cada página de confirmação pelo fluxo real da HMI.
"""
import uuid

from PyQt5.QtWidgets import QMessageBox

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from ui.HMI import IHMmain


def mock_email(monkeypatch):
    """Substituir o envio real de email por um registrador.

    O app gera o código numa thread e chama
    EnviarEmailDeConfirmacao(email, usuário, código); o registrador
    guarda cada chamada em vez de abrir a conexão SMTP. Devolve a
    lista de (email, usuário, código) na ordem das chamadas.
    """
    enviados = []

    def _registrar(self, email, nome_de_usuario, codigo):
        enviados.append((email, nome_de_usuario, codigo))

    monkeypatch.setattr(IHMmain, "EnviarEmailDeConfirmacao",
                        _registrar)
    return enviados


def aguardar_envios(qtbot, enviados, quantidade):
    """Esperar a thread do app registrar a quantidade de envios."""
    qtbot.waitUntil(lambda: len(enviados) >= quantidade,
                    timeout=5000)


def codigo_errado(codigo):
    """Código de seis dígitos diferente do código gerado."""
    return str((int(codigo[0]) + 1) % 10) + codigo[1:]


def usuario_unico():
    """Nome de usuário e email novos, sem colisão entre execuções."""
    sufixo = uuid.uuid4().hex[:8]
    return "nav_" + sufixo, "nav_" + sufixo + "@example.com"


def preencher_formulario_usuario(window, nome_de_usuario, email):
    """Preencher nome de usuário, email e as duas senhas iguais."""
    window.TextBox_NomeDeUsuario.setText(nome_de_usuario)
    window.TextBox_Email.setText(email)
    window.TextBox_Senha1.setText("Senha123")
    window.TextBox_Senha2.setText("Senha123")


def chegar_alteracao_senha(harness, enviados, user_info):
    """Login, Esqueci a senha, código certo: termina na página 7."""
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, _senha, email, _moeda, _path = user_info
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    window.TextBox_EmailOuUsuario.setText(email)
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 1)
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)


def chegar_confirmacao_criar(harness, enviados):
    """Login, Criar usuário preenchido: termina na página 8."""
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, email = usuario_unico()
    ui.go_Criar_usuario_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    preencher_formulario_usuario(window, nome_de_usuario, email)
    nav.click(window, qtbot, "Button_PathPadrao", harness.for_visual_check)
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 1)
    return nome_de_usuario, email


def chegar_confirmacao_importar(harness, enviados):
    """Login, Importar usuário preenchido: termina na página 8b."""
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, email = usuario_unico()
    ui.go_Importar_usuario_without_login_page(
        window, qtbot, harness.for_visual_check)
    nav.click(window, qtbot, "Button_ImportDBToExcel",
              harness.for_visual_check)
    preencher_formulario_usuario(window, nome_de_usuario, email)
    nav.click(window, qtbot, "Button_PathPadrao", harness.for_visual_check)
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 1)
    return nome_de_usuario, email


def chegar_confirmacao_pos_mudanca(harness, enviados, email_novo):
    """Home logada, Perfil, Mudar o email: termina na página 17a."""
    window, qtbot = harness.window, harness.qtbot
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    nav.click(window, qtbot, "Button_MudarEmail", harness.for_visual_check)
    window.TextBox_Email.setText(email_novo)
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 1)


def chegar_confirmacao_encerrar(harness, enviados, monkeypatch):
    """Home logada, Perfil, Encerrar a conta confirmado no diálogo:
    termina na página 17b."""
    window, qtbot = harness.window, harness.qtbot
    monkeypatch.setattr(QMessageBox, "exec",
                        lambda self_dialog: QMessageBox.Yes)
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    nav.click(window, qtbot, "Button_EndAccount", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 1)
