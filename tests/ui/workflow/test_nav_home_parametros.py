# -*- coding: utf-8 -*-
"""Navegação: Login, Home, Perfil e parâmetros.

Objetivo: todo elemento habilitado dessas páginas é clicável sem
crashar e leva à página/popup esperado. Sem casos funcionais de
inserir/alterar/remover dados (PR futura); caminhos destrutivos
são abertos e cancelados, e-mail é mockado.
"""
import os

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def _step(window, nome):
    """Annotation temporária de diagnóstico (crash em test_perfil)."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        _step.n = getattr(_step, "n", 0) + 1
        nivel = ("notice", "warning", "error")[(_step.n - 1) // 9 % 3]
        msg = f"::{nivel} title=perfil-step-{_step.n:02d}::{nome} VersionUpdate={getattr(window,'VersionUpdate',None)} aux={nav.aux_page_name(window)}\n"
        os.write(1, msg.encode("ascii", "replace"))


def test_login_elementos(harness, monkeypatch):
    """
    Objetivo: elementos da tela de Login respondem sem crashar;
    login inválido fica na página e a versão abre o popup certo.

    Main test steps:
    1. Clicar na versão: popup de versão abre, continua no Login.
    2. Logar com credenciais inválidas: continua no Login com erro.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Clicar no botão de versão </Action>
    # <Result> Popup de versão abre e continua na página Login </Result>
    assert nav.is_clickable(window, "Button_VersionInfo")
    nav.click(window, qtbot, "Button_VersionInfo")
    assert nav.page_name(window) == "Login"
    assert popups, "Popup de versão não abriu"

    # <Action> Tentar logar com usuário/senha inválidos </Action>
    # <Result> Continua na página Login (sem crash) </Result>
    window.TextBox_NomeDeUsuario.setText("usuario_inexistente_nav")
    window.TextBox_Senha.setText("senha_errada")
    assert nav.is_clickable(window, "Button_LogIn")
    nav.click(window, qtbot, "Button_LogIn")
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Login: versão e login inválido sem crash.")


def test_login_paginas_auxiliares(harness):
    """
    Objetivo: Esqueci a senha / Importar / Criar usuário abrem e
    voltam; formulários vazios não avançam nem crasham.

    Main test steps:
    1. Esqueci a senha: confirmar vazio fica, voltar ao Login.
    2. Criar usuário: confirmar vazio fica, voltar ao Login.
    3. Importar usuário: voltar ao Login.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Login -> Esqueci a senha, confirmar sem preencher </Action>
    # <Result> Continua em AuxilioSenha, sem crash </Result>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail")
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert nav.page_name(window) == "AuxilioSenha"

    # <Action> Voltar </Action>
    # <Result> Página Login </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"

    # <Action> Login -> Criar usuário, confirmar sem preencher </Action>
    # <Result> Continua em CriarUsuario, sem crash </Result>
    ui.go_Criar_usuario_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail")
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert nav.page_name(window) == "CriarUsuario"
    # Caminho padrão limpa o path e continua na página.
    if nav.is_clickable(window, "Button_PathPadrao"):
        nav.click(window, qtbot, "Button_PathPadrao")
        assert nav.page_name(window) == "CriarUsuario"

    # <Action> Voltar </Action>
    # <Result> Página Login </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"

    # <Action> Login -> Importar usuário e voltar </Action>
    # <Result> ImportarUsuario abre e retorna ao Login </Result>
    ui.go_Importar_usuario_without_login_page(window, qtbot,
                                              harness.for_visual_check)
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Páginas auxiliares do Login sem crash.")


def test_home_header(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: elementos do header da Home (mostrar/ocultar valores,
    patrimônio, rendimento) respondem sem sair da página.

    Main test steps:
    1. Clicar mostrar/ocultar valores duas vezes: continua na Home.
    2. Clicar patrimônio e rendimento: popups Info abrem, Home fica.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <Action> Clicar mostrar/ocultar valores duas vezes </Action>
    # <Result> Continua na Home, sem crash </Result>
    assert nav.is_clickable(window, "Button_ShowHideValues")
    nav.click(window, qtbot, "Button_ShowHideValues")
    assert nav.page_name(window) == "Home"
    nav.click(window, qtbot, "Button_ShowHideValues")
    assert nav.page_name(window) == "Home"

    # <Action> Clicar nos rótulos de patrimônio e rendimento </Action>
    # <Result> Popups Info abrem e a Home continua </Result>
    for attr in ("Label_Patrimonio", "Label_Rendimento"):
        if nav.is_clickable(window, attr):
            antes = len(popups)
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "Home"
            assert len(popups) > antes, f"Popup Info de {attr} não abriu"
    logger.info("[OK] Header da Home sem crash.")


def test_perfil_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: subpáginas do Perfil (mudar email/senha, moeda,
    encerrar conta cancelado, versão) abrem e voltam sem crashar
    e sem destruir a conta.

    Main test steps:
    1. Home -> Perfil.
    2. Mudar email e voltar; mudar senha (inválido fica) e voltar.
    3. Moeda: trocar seleção (sem efeito) e voltar.
    4. Encerrar conta: diálogo cancelado, continua no Perfil.
    5. Versão: popup abre. Voltar à Home e sair para o Login.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home -> Perfil </Action>
    # <Result> Página aux Perfil </Result>
    _step(window, 'antes-go-perfil')
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    _step(window, 'depois-go-perfil')
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar Mudar email e voltar </Action>
    # <Result> Aux MudarEmail abre e retorna ao Perfil </Result>
    assert nav.is_clickable(window, "Button_MudarEmail")
    _step(window, "antes-Button_MudarEmail"); nav.click(window, qtbot, "Button_MudarEmail"); _step(window, "depois-Button_MudarEmail")
    assert nav.aux_page_name(window) == "MudarEmail"
    _step(window, 'antes-return'); nav.click_return(window, qtbot); _step(window, 'depois-return')
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar Mudar senha, alterar com campos vazios </Action>
    # <Result> Aux MudarSenha abre e continua nela (inválido) </Result>
    assert nav.is_clickable(window, "Button_MudarSenha")
    _step(window, "antes-Button_MudarSenha"); nav.click(window, qtbot, "Button_MudarSenha"); _step(window, "depois-Button_MudarSenha")
    assert nav.aux_page_name(window) == "MudarSenha"
    if nav.is_clickable(window, "Button_Alterar"):
        _step(window, "antes-Button_Alterar"); nav.click(window, qtbot, "Button_Alterar"); _step(window, "depois-Button_Alterar")
        assert nav.aux_page_name(window) == "MudarSenha"
    _step(window, 'antes-return'); nav.click_return(window, qtbot); _step(window, 'depois-return')
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar moeda no header e trocar a seleção </Action>
    # <Result> Aux EscolhaMoeda abre, seleção não crasha, volta </Result>
    if nav.is_clickable(window, "Button_Currency"):
        _step(window, "antes-Button_Currency"); nav.click(window, qtbot, "Button_Currency"); _step(window, "depois-Button_Currency")
        assert nav.aux_page_name(window) == "EscolhaMoeda"
        combo = nav.widget(window, "ComboBox_Currency")
        if combo is not None and combo.count() > 1:
            combo.setCurrentIndex(1)
        assert nav.aux_page_name(window) == "EscolhaMoeda"
        _step(window, 'antes-return'); nav.click_return(window, qtbot); _step(window, 'depois-return')
        assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar encerrar conta (diálogo cancelado) </Action>
    # <Result> Diálogo abre, conta intacta, continua no Perfil </Result>
    if nav.is_clickable(window, "Button_EndAccount"):
        antes = len(popups)
        _step(window, "antes-Button_EndAccount"); nav.click(window, qtbot, "Button_EndAccount"); _step(window, "depois-Button_EndAccount")
        assert nav.aux_page_name(window) == "Perfil"
        assert window.LoggedIn

    # <Action> Clicar versão no Perfil </Action>
    # <Result> Popup de versão abre, continua no Perfil </Result>
    if nav.is_clickable(window, "Button_VersionInfo"):
        antes = len(popups)
        _step(window, "antes-Button_VersionInfo"); nav.click(window, qtbot, "Button_VersionInfo"); _step(window, "depois-Button_VersionInfo")
        assert nav.aux_page_name(window) == "Perfil"
        assert len(popups) > antes

    # <Action> Voltar à Home e clicar Sair </Action>
    # <Result> Home, depois Login deslogado </Result>
    _step(window, 'antes-return'); nav.click_return(window, qtbot); _step(window, 'depois-return')
    assert nav.page_name(window) == "Home"
    assert nav.is_clickable(window, "Button_Sair")
    _step(window, "antes-Button_Sair"); nav.click(window, qtbot, "Button_Sair"); _step(window, "depois-Button_Sair")
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Perfil e subpáginas sem crash.")
