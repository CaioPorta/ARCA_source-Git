# -*- coding: utf-8 -*-
"""Navegação: Login, Home, Perfil e parâmetros.

Objetivo: todo elemento habilitado dessas páginas é clicável sem
crashar e leva à página esperada ou abre o popup esperado. Sem
casos funcionais de inserir dados, alterar dados ou remover dados
(PR futura); o diálogo destrutivo de encerrar conta é aberto e
cancelado, e os popups são capturados em vez de exibidos.
"""
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def test_login_elementos(harness, monkeypatch):
    """
    Objetivo: elementos da tela de Login respondem sem crashar;
    login inválido fica na página e a versão abre o popup certo.

    Main test steps:
    1. Clicar na versão: popup de versão abre, continua no Login.
    2. Preencher usuário inválido e senha inválida: campos aceitam
       o texto digitado.
    3. Clicar em entrar: continua no Login.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Clicar no botão de versão </Action>
    # <Result> Popup de versão abre e continua na página Login </Result>
    assert nav.is_clickable(window, "Button_VersionInfo"), \
        "Button_VersionInfo não clicável no Login"
    nav.click(window, qtbot, "Button_VersionInfo")
    assert nav.page_name(window) == "Login"
    assert popups, "Popup de versão não abriu"

    # <Action> Preencher usuário inválido e senha inválida </Action>
    # <Result> Campos mostram o usuário e a senha digitados </Result>
    window.TextBox_NomeDeUsuario.setText("usuario_inexistente_nav")
    window.TextBox_Senha.setText("senha_errada")
    assert window.TextBox_NomeDeUsuario.text() == \
        "usuario_inexistente_nav"
    assert window.TextBox_Senha.text() == "senha_errada"

    # <Action> Clicar em entrar com as credenciais inválidas </Action>
    # <Result> Continua na página Login, sem crash </Result>
    assert nav.is_clickable(window, "Button_LogIn"), \
        "Button_LogIn não clicável no Login"
    nav.click(window, qtbot, "Button_LogIn")
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Login: versão e login inválido sem crash.")


def test_login_paginas_auxiliares(harness):
    """
    Objetivo: cada página auxiliar do Login abre na página certa,
    o formulário vazio não avança e o botão voltar retorna ao Login.

    Main test steps:
    1. Abrir Esqueci a senha: página AuxilioSenha abre.
    2. Confirmar sem preencher o e-mail: continua em AuxilioSenha.
    3. Voltar: página Login.
    4. Abrir Criar usuário: página CriarUsuario abre.
    5. Confirmar sem preencher o e-mail: continua em CriarUsuario.
    6. Clicar em caminho padrão: continua em CriarUsuario.
    7. Voltar: página Login.
    8. Abrir Importar usuário: página ImportarUsuario abre.
    9. Voltar: página Login.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Abrir Esqueci a senha a partir do Login </Action>
    # <Result> Página AuxilioSenha abre </Result>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"

    # <Action> Confirmar sem preencher o e-mail </Action>
    # <Result> Continua em AuxilioSenha, sem crash </Result>
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert nav.page_name(window) == "AuxilioSenha"

    # <Action> Clicar em voltar em AuxilioSenha </Action>
    # <Result> Página Login abre </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"

    # <Action> Abrir Criar usuário a partir do Login </Action>
    # <Result> Página CriarUsuario abre </Result>
    ui.go_Criar_usuario_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"

    # <Action> Confirmar sem preencher o e-mail </Action>
    # <Result> Continua em CriarUsuario, sem crash </Result>
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail")
    assert nav.page_name(window) == "CriarUsuario"

    # <Action> Clicar em caminho padrão </Action>
    # <Result> Continua em CriarUsuario, sem crash </Result>
    assert nav.is_clickable(window, "Button_PathPadrao"), \
        "Button_PathPadrao não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathPadrao")
    assert nav.page_name(window) == "CriarUsuario"

    # <Action> Clicar em voltar em CriarUsuario </Action>
    # <Result> Página Login abre </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"

    # <Action> Abrir Importar usuário a partir do Login </Action>
    # <Result> Página ImportarUsuario abre </Result>
    ui.go_Importar_usuario_without_login_page(window, qtbot,
                                              harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"

    # <Action> Clicar em voltar em ImportarUsuario </Action>
    # <Result> Página Login abre </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Páginas auxiliares do Login sem crash.")


def test_home_header(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: elementos do header da Home respondem sem sair da
    página: o botão de mostrar ou ocultar valores, o rótulo de
    patrimônio e o rótulo de rendimento.

    Main test steps:
    1. Primeiro clique no botão de mostrar ou ocultar valores:
       continua na Home.
    2. Segundo clique no mesmo botão: continua na Home.
    3. Clicar no rótulo de patrimônio: popup de informação abre e
       continua na Home.
    4. Clicar no rótulo de rendimento: popup de informação abre e
       continua na Home.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <Action> Primeiro clique no botão de mostrar ou ocultar
    # valores </Action>
    # <Result> Continua na Home, sem crash </Result>
    assert nav.is_clickable(window, "Button_ShowHideValues"), \
        "Button_ShowHideValues não clicável na Home"
    nav.click(window, qtbot, "Button_ShowHideValues")
    assert nav.page_name(window) == "Home"

    # <Action> Segundo clique no botão de mostrar ou ocultar
    # valores </Action>
    # <Result> Continua na Home, sem crash </Result>
    assert nav.is_clickable(window, "Button_ShowHideValues"), \
        "Button_ShowHideValues não clicável na Home após o 1º clique"
    nav.click(window, qtbot, "Button_ShowHideValues")
    assert nav.page_name(window) == "Home"

    # <Action> Clicar no rótulo de patrimônio </Action>
    # <Result> Popup de informação do patrimônio abre e continua
    # na Home </Result>
    assert nav.is_clickable(window, "Label_Patrimonio"), \
        "Label_Patrimonio não clicável na Home"
    antes = len(popups)
    nav.click(window, qtbot, "Label_Patrimonio")
    assert nav.page_name(window) == "Home"
    assert len(popups) > antes, \
        "Popup de informação de Label_Patrimonio não abriu"

    # <Action> Clicar no rótulo de rendimento </Action>
    # <Result> Popup de informação do rendimento abre e continua
    # na Home </Result>
    assert nav.is_clickable(window, "Label_Rendimento"), \
        "Label_Rendimento não clicável na Home"
    antes = len(popups)
    nav.click(window, qtbot, "Label_Rendimento")
    assert nav.page_name(window) == "Home"
    assert len(popups) > antes, \
        "Popup de informação de Label_Rendimento não abriu"
    logger.info("[OK] Header da Home sem crash.")


@pytest.mark.defect("DEFECT-TODO: To be investigated")
def test_perfil_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: cada subpágina do Perfil abre na página auxiliar
    certa e o botão voltar retorna ao Perfil, sem crashar e sem
    destruir a conta.

    Main test steps:
    1. Abrir o Perfil a partir da Home: página auxiliar Perfil.
    2. Clicar em mudar e-mail: página auxiliar MudarEmail abre.
    3. Voltar: página auxiliar Perfil.
    4. Clicar em mudar senha: página auxiliar MudarSenha abre.
    5. Clicar em alterar com os campos vazios: continua em
       MudarSenha.
    6. Voltar: página auxiliar Perfil.
    7. Clicar em moeda corrente no header: página auxiliar
       EscolhaMoeda abre.
    8. Selecionar a segunda moeda do combo: seleção muda e
       continua em EscolhaMoeda.
    9. Voltar: página auxiliar Perfil.
    10. Clicar em encerrar conta: diálogo de confirmação abre,
        é cancelado, continua no Perfil e a conta segue logada.
    11. Clicar na versão: popup de versão abre e continua no
        Perfil.
    12. Voltar: página Home.
    13. Clicar em sair: página Login abre.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Abrir o Perfil a partir da Home </Action>
    # <Result> Página auxiliar Perfil abre </Result>
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar em mudar e-mail </Action>
    # <Result> Página auxiliar MudarEmail abre </Result>
    assert nav.is_clickable(window, "Button_MudarEmail"), \
        "Button_MudarEmail não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarEmail")
    assert nav.aux_page_name(window) == "MudarEmail"

    # <Action> Clicar em voltar em MudarEmail </Action>
    # <Result> Página auxiliar Perfil abre </Result>
    nav.click_return(window, qtbot)
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar em mudar senha </Action>
    # <Result> Página auxiliar MudarSenha abre </Result>
    assert nav.is_clickable(window, "Button_MudarSenha"), \
        "Button_MudarSenha não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarSenha")
    assert nav.aux_page_name(window) == "MudarSenha"

    # <Action> Clicar em alterar com os campos de senha vazios
    # </Action>
    # <Result> Continua em MudarSenha, sem crash </Result>
    assert nav.is_clickable(window, "Button_Alterar"), \
        "Button_Alterar não clicável em MudarSenha"
    nav.click(window, qtbot, "Button_Alterar")
    assert nav.aux_page_name(window) == "MudarSenha"

    # <Action> Clicar em voltar em MudarSenha </Action>
    # <Result> Página auxiliar Perfil abre </Result>
    nav.click_return(window, qtbot)
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar em moeda corrente no header </Action>
    # <Result> Página auxiliar EscolhaMoeda abre </Result>
    assert nav.is_clickable(window, "Button_Currency"), \
        "Button_Currency não clicável no Perfil"
    nav.click(window, qtbot, "Button_Currency")
    assert nav.aux_page_name(window) == "EscolhaMoeda"

    # <Action> Selecionar a segunda moeda do combo </Action>
    # <Result> Combo mostra a segunda moeda selecionada e continua
    # em EscolhaMoeda </Result>
    combo = nav.widget(window, "ComboBox_Currency")
    assert combo is not None, \
        "ComboBox_Currency ausente em EscolhaMoeda"
    assert combo.count() > 1, \
        "ComboBox_Currency deveria ter mais de uma moeda"
    combo.setCurrentIndex(1)
    assert combo.currentIndex() == 1
    assert nav.aux_page_name(window) == "EscolhaMoeda"

    # <Action> Clicar em voltar em EscolhaMoeda </Action>
    # <Result> Página auxiliar Perfil abre </Result>
    nav.click_return(window, qtbot)
    assert nav.aux_page_name(window) == "Perfil"

    # <Action> Clicar em encerrar conta </Action>
    # <Result> Diálogo de confirmação abre e é cancelado, continua
    # no Perfil e a conta segue logada </Result>
    assert nav.is_clickable(window, "Button_EndAccount"), \
        "Button_EndAccount não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_EndAccount")
    assert len(popups) > antes, \
        "Diálogo de encerrar conta não abriu"
    assert nav.aux_page_name(window) == "Perfil"
    assert window.LoggedIn

    # <Action> Clicar no botão de versão do Perfil </Action>
    # <Result> Popup de versão abre e continua no Perfil </Result>
    assert nav.is_clickable(window, "Button_VersionInfo"), \
        "Button_VersionInfo não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_VersionInfo")
    assert nav.aux_page_name(window) == "Perfil"
    assert len(popups) > antes, "Popup de versão não abriu no Perfil"

    # <Action> Clicar em voltar no Perfil </Action>
    # <Result> Página Home abre </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"

    # <Action> Clicar em sair na Home </Action>
    # <Result> Página Login abre </Result>
    assert nav.is_clickable(window, "Button_Sair"), \
        "Button_Sair não clicável na Home"
    nav.click(window, qtbot, "Button_Sair")
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Perfil e subpáginas sem crash.")
