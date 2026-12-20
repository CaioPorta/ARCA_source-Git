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

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.
    - Usuário inválido digitado não tem conta.

    Aspectos técnicos:
    - Sem conta garantida; `Users.db` em `tests/test_output/` (sem
      `--use-official-db`); cotações substituídas (sem
      `--visual-check`).
    - Popups capturados (Cancel/Ok), sem modal/destrutivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O app aponta para o banco oficial, sem exigir conta; o corpo do
        teste não escreve nele.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Clicar na versão: popup de versão abre, continua no Login.
    2. Preencher usuário inválido e senha inválida: campos aceitam
       o texto digitado.
    3. Clicar em entrar: continua no Login.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Clicar no botão de versão </ACTION>
    # <RESULT> Popup de versão abre e continua na página Login </RESULT>
    assert nav.is_clickable(window, "Button_VersionInfo"), \
        "Button_VersionInfo não clicável no Login"
    nav.click(window, qtbot, "Button_VersionInfo", harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    assert popups, "Popup de versão não abriu"
    logger.info("[OK] Popup de versão abre e continua na página Login.")

    # <ACTION> Preencher usuário inválido e senha inválida </ACTION>
    # <RESULT> Campos mostram o usuário e a senha digitados </RESULT>
    window.TextBox_NomeDeUsuario.setText("usuario_inexistente_nav")
    window.TextBox_Senha.setText("senha_errada")
    assert window.TextBox_NomeDeUsuario.text() == \
        "usuario_inexistente_nav"
    assert window.TextBox_Senha.text() == "senha_errada"
    logger.info("[OK] Campos mostram o usuário e a senha digitados.")

    # <ACTION> Clicar em entrar com as credenciais inválidas </ACTION>
    # <RESULT> Continua na página Login, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_LogIn"), \
        "Button_LogIn não clicável no Login"
    nav.click(window, qtbot, "Button_LogIn", harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Login: versão e login inválido sem crash.")


def test_login_paginas_auxiliares(harness):
    """
    Objetivo: cada página auxiliar do Login abre na página certa,
    o formulário vazio não avança e o botão voltar retorna ao Login.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.
    - Formulários das páginas auxiliares começam vazios.

    Aspectos técnicos:
    - Sem conta garantida; `Users.db` em `tests/test_output/` (sem
      `--use-official-db`); cotações substituídas (sem
      `--visual-check`).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O app aponta para o banco oficial, sem exigir conta; o corpo do
        teste não escreve nele.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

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

    # <ACTION> Abrir Esqueci a senha a partir do Login </ACTION>
    # <RESULT> Página AuxilioSenha abre </RESULT>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    logger.info("[OK] Página AuxilioSenha abre.")

    # <ACTION> Confirmar sem preencher o e-mail </ACTION>
    # <RESULT> Continua em AuxilioSenha, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    logger.info("[OK] Continua em AuxilioSenha, sem crash.")

    # <ACTION> Clicar em voltar em AuxilioSenha </ACTION>
    # <RESULT> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Página Login abre.")

    # <ACTION> Abrir Criar usuário a partir do Login </ACTION>
    # <RESULT> Página CriarUsuario abre </RESULT>
    ui.go_Criar_usuario_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Página CriarUsuario abre.")

    # <ACTION> Confirmar sem preencher o e-mail </ACTION>
    # <RESULT> Continua em CriarUsuario, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Continua em CriarUsuario, sem crash.")

    # <ACTION> Clicar em caminho padrão </ACTION>
    # <RESULT> Continua em CriarUsuario, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_PathPadrao"), \
        "Button_PathPadrao não clicável em CriarUsuario"
    nav.click(window, qtbot, "Button_PathPadrao", harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Continua em CriarUsuario, sem crash.")

    # <ACTION> Clicar em voltar em CriarUsuario </ACTION>
    # <RESULT> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Página Login abre.")

    # <ACTION> Abrir Importar usuário a partir do Login </ACTION>
    # <RESULT> Página ImportarUsuario abre </RESULT>
    ui.go_Importar_usuario_without_login_page(window, qtbot,
                                              harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em voltar em ImportarUsuario </ACTION>
    # <RESULT> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Páginas auxiliares do Login sem crash.")


def test_home_header(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: elementos do header da Home respondem sem sair da
    página: o botão de mostrar ou ocultar valores, o rótulo de
    patrimônio e o rótulo de rendimento.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Valores da Home estão no estado inicial de quando loga.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Popups capturados (Cancel/Ok), sem modal/destrutivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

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

    # <ACTION> Primeiro clique no botão de mostrar ou ocultar
    # valores </ACTION>
    # <RESULT> Continua na Home, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_ShowHideValues"), \
        "Button_ShowHideValues não clicável na Home"
    nav.click(window, qtbot, "Button_ShowHideValues", harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Continua na Home, sem crash.")

    # <ACTION> Segundo clique no botão de mostrar ou ocultar
    # valores </ACTION>
    # <RESULT> Continua na Home, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_ShowHideValues"), \
        "Button_ShowHideValues não clicável na Home após o 1º clique"
    nav.click(window, qtbot, "Button_ShowHideValues", harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Continua na Home, sem crash.")

    # <ACTION> Clicar no rótulo de patrimônio </ACTION>
    # <RESULT> Popup de informação do patrimônio abre e continua
    # na Home </RESULT>
    assert nav.is_clickable(window, "Label_Patrimonio"), \
        "Label_Patrimonio não clicável na Home"
    antes = len(popups)
    nav.click(window, qtbot, "Label_Patrimonio", harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    assert len(popups) > antes, \
        "Popup de informação de Label_Patrimonio não abriu"
    logger.info("[OK] Popup de informação do patrimônio abre e continua na Home.")

    # <ACTION> Clicar no rótulo de rendimento </ACTION>
    # <RESULT> Popup de informação do rendimento abre e continua
    # na Home </RESULT>
    assert nav.is_clickable(window, "Label_Rendimento"), \
        "Label_Rendimento não clicável na Home"
    antes = len(popups)
    nav.click(window, qtbot, "Label_Rendimento", harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    assert len(popups) > antes, \
        "Popup de informação de Label_Rendimento não abriu"
    logger.info("[OK] Header da Home sem crash.")


@pytest.mark.official_db_risks_to_be_modified
def test_perfil_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: cada subpágina do Perfil abre na página auxiliar
    certa e o botão voltar retorna ao Perfil, sem crashar e sem
    destruir a conta.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Conta íntegra.
    - Encerrar conta só é aberto e cancelado, nada é destruído.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Popups capturados (Cancel/Ok), sem modal/destrutivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - A troca de moeda no combo pode ficar gravada nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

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

    # <ACTION> Abrir o Perfil a partir da Home </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    ui.go_Perfil_page(window, qtbot, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em mudar e-mail </ACTION>
    # <RESULT> Página auxiliar MudarEmail abre </RESULT>
    assert nav.is_clickable(window, "Button_MudarEmail"), \
        "Button_MudarEmail não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarEmail", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarEmail"
    logger.info("[OK] Página auxiliar MudarEmail abre.")

    # <ACTION> Clicar em voltar em MudarEmail </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em mudar senha </ACTION>
    # <RESULT> Página auxiliar MudarSenha abre </RESULT>
    assert nav.is_clickable(window, "Button_MudarSenha"), \
        "Button_MudarSenha não clicável no Perfil"
    nav.click(window, qtbot, "Button_MudarSenha", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarSenha"
    logger.info("[OK] Página auxiliar MudarSenha abre.")

    # <ACTION> Clicar em alterar com os campos de senha vazios
    # </ACTION>
    # <RESULT> Continua em MudarSenha, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_Alterar"), \
        "Button_Alterar não clicável em MudarSenha"
    nav.click(window, qtbot, "Button_Alterar", harness.for_visual_check)
    assert nav.aux_page_name(window) == "MudarSenha"
    logger.info("[OK] Continua em MudarSenha, sem crash.")

    # <ACTION> Clicar em voltar em MudarSenha </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em moeda corrente no header </ACTION>
    # <RESULT> Página auxiliar EscolhaMoeda abre </RESULT>
    assert nav.is_clickable(window, "Button_Currency"), \
        "Button_Currency não clicável no Perfil"
    nav.click(window, qtbot, "Button_Currency", harness.for_visual_check)
    assert nav.aux_page_name(window) == "EscolhaMoeda"
    logger.info("[OK] Página auxiliar EscolhaMoeda abre.")

    # <ACTION> Selecionar a segunda moeda do combo </ACTION>
    # <RESULT> Combo mostra a segunda moeda selecionada e continua
    # em EscolhaMoeda </RESULT>
    combo = nav.widget(window, "ComboBox_Currency")
    assert combo is not None, \
        "ComboBox_Currency ausente em EscolhaMoeda"
    assert combo.count() > 1, \
        "ComboBox_Currency deveria ter mais de uma moeda"
    combo.setCurrentIndex(1)
    ui.visual_sleep(harness.for_visual_check)
    assert combo.currentIndex() == 1
    assert nav.aux_page_name(window) == "EscolhaMoeda"
    logger.info("[OK] Combo mostra a segunda moeda selecionada e continua em EscolhaMoeda.")

    # <ACTION> Clicar em voltar em EscolhaMoeda </ACTION>
    # <RESULT> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Página auxiliar Perfil abre.")

    # <ACTION> Clicar em encerrar conta </ACTION>
    # <RESULT> Diálogo de confirmação abre e é cancelado, continua
    # no Perfil e a conta segue logada </RESULT>
    assert nav.is_clickable(window, "Button_EndAccount"), \
        "Button_EndAccount não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_EndAccount", harness.for_visual_check)
    assert len(popups) > antes, \
        "Diálogo de encerrar conta não abriu"
    assert nav.aux_page_name(window) == "Perfil"
    assert window.LoggedIn
    logger.info("[OK] Diálogo de confirmação abre e é cancelado, continua no Perfil e a conta segue logada.")

    # <ACTION> Clicar no botão de versão do Perfil </ACTION>
    # <RESULT> Popup de versão abre e continua no Perfil </RESULT>
    assert nav.is_clickable(window, "Button_VersionInfo"), \
        "Button_VersionInfo não clicável no Perfil"
    antes = len(popups)
    nav.click(window, qtbot, "Button_VersionInfo", harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    assert len(popups) > antes, "Popup de versão não abriu no Perfil"
    logger.info("[OK] Popup de versão abre e continua no Perfil.")

    # <ACTION> Clicar em voltar no Perfil </ACTION>
    # <RESULT> Página Home abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home abre.")

    # <ACTION> Clicar em sair na Home </ACTION>
    # <RESULT> Página Login abre </RESULT>
    assert nav.is_clickable(window, "Button_Sair"), \
        "Button_Sair não clicável na Home"
    nav.click(window, qtbot, "Button_Sair", harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Perfil e subpáginas sem crash.")
