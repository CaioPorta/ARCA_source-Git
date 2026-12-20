# -*- coding: utf-8 -*-
import pytest
"""Confirmação de email e alteração de senha: páginas 6, 7, 8, 8b,
17a e 17b, sempre com o envio de email mockado.

Objetivo: cada página de confirmação abre a partir do fluxo real,
rejeita o código errado sem sair da página, reenvia o email pelo
botão Reenviar email, aceita o código certo e leva à página
esperada, e o botão voltar retorna à página anterior. Nenhum email
real é enviado: EnviarEmailDeConfirmacao é substituído por um
registrador, então nenhum teste toca a rede.
"""
import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.confirmacao_email_helpers import (
    aguardar_envios, chegar_alteracao_senha,
    chegar_confirmacao_criar, chegar_confirmacao_encerrar,
    chegar_confirmacao_importar, chegar_confirmacao_pos_mudanca,
    codigo_errado, mock_email,
    usuario_unico)
from tests.libs.logger_setup import logger


def test_recuperacao_email_por_email_case_1(harness,
                                             assure_account_exists,
                                             user_info, monkeypatch):
    """
    Objetivo: recuperar a senha informando o email da conta abre a
    página 6, o código errado é rejeitado, o reenvio gera um novo
    envio e o código certo abre a página 7.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.

    Main test steps:
    1. Abrir Esqueci a senha e informar o email da conta: página
       RecuperacaoEmail abre e um email é registrado para a conta.
    2. Confirmar com o código errado: continua em
       RecuperacaoEmail e o erro de código aparece.
    3. Clicar em Reenviar email: um segundo envio é registrado e
       continua em RecuperacaoEmail.
    4. Confirmar com o código do reenvio: página AlteracaoSenha
       abre.
    5. Clicar em voltar em AlteracaoSenha: página Login abre.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, _senha, email, _moeda, _path = user_info

    # <ACTION> Abrir Esqueci a senha e informar o email da conta
    # </ACTION>
    # <Result> Página RecuperacaoEmail abre e um email é registrado
    # para o email e o usuário da conta </RESULT>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    window.TextBox_EmailOuUsuario.setText(email)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "RecuperacaoEmail"
    aguardar_envios(qtbot, enviados, 1)
    assert enviados[-1][0] == email.lower()
    assert enviados[-1][1] == nome_de_usuario
    logger.info("[OK] Página RecuperacaoEmail abre e um email é registrado para o email e o usuário da conta.")

    # <ACTION> Confirmar com o código errado </ACTION>
    # <Result> Continua em RecuperacaoEmail e o erro de código
    # aparece </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(
        codigo_errado(enviados[-1][2]))
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em RecuperacaoEmail"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "RecuperacaoEmail"
    assert window.Label_Erro1.text() == "Código não confere."
    logger.info("[OK] Continua em RecuperacaoEmail e o erro de código aparece.")

    # <ACTION> Clicar em Reenviar email </ACTION>
    # <Result> Um segundo envio é registrado para a conta e
    # continua em RecuperacaoEmail </RESULT>
    assert nav.is_clickable(window, "Button_ResendEmail"), \
        "Button_ResendEmail não clicável em RecuperacaoEmail"
    nav.click(window, qtbot, "Button_ResendEmail", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 2)
    assert nav.page_name(window) == "RecuperacaoEmail"
    assert enviados[-1][0] == email.lower()
    logger.info("[OK] Um segundo envio é registrado para a conta e continua em RecuperacaoEmail.")

    # <ACTION> Confirmar com o código do reenvio </ACTION>
    # <Result> Página AlteracaoSenha abre </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlteracaoSenha"
    logger.info("[OK] Página AlteracaoSenha abre.")

    # <ACTION> Clicar em voltar em AlteracaoSenha </ACTION>
    # <Result> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Recuperação por email sem crash.")


def test_recuperacao_email_por_usuario_case_2(harness,
                                               assure_account_exists,
                                               user_info, monkeypatch):
    """
    Objetivo: recuperar a senha informando o nome de usuário abre
    a página 6 e o botão voltar retorna a AuxilioSenha.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.

    Main test steps:
    1. Abrir Esqueci a senha e informar o nome de usuário: página
       RecuperacaoEmail abre e um email é registrado para a conta.
    2. Clicar em voltar em RecuperacaoEmail: página AuxilioSenha
       abre.
    3. Clicar em voltar em AuxilioSenha: página Login abre.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, _senha, email, _moeda, _path = user_info

    # <ACTION> Abrir Esqueci a senha e informar o nome de usuário
    # </ACTION>
    # <Result> Página RecuperacaoEmail abre e um email é registrado
    # para o email e o usuário da conta </RESULT>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    window.TextBox_EmailOuUsuario.setText(nome_de_usuario)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "RecuperacaoEmail"
    aguardar_envios(qtbot, enviados, 1)
    assert enviados[-1][0] == email.lower()
    assert enviados[-1][1] == nome_de_usuario
    logger.info("[OK] Página RecuperacaoEmail abre e um email é registrado para o email e o usuário da conta.")

    # <ACTION> Clicar em voltar em RecuperacaoEmail </ACTION>
    # <Result> Página AuxilioSenha abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    logger.info("[OK] Página AuxilioSenha abre.")

    # <ACTION> Clicar em voltar em AuxilioSenha </ACTION>
    # <Result> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Recuperação por usuário sem crash.")


def test_recuperacao_email_inexistente_case_1(harness, monkeypatch):
    """
    Objetivo: informar um email sem conta não abre a página 6 e
    nenhum email é registrado.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - O e-mail único gerado pelo teste não tem conta no `Users.db` de
      teste.

    Main test steps:
    1. Abrir Esqueci a senha e informar um email sem conta:
       continua em AuxilioSenha, o erro de email aparece e nenhum
       envio é registrado.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    _nome_de_usuario, email = usuario_unico()

    # <ACTION> Abrir Esqueci a senha e informar um email sem conta
    # </ACTION>
    # <Result> Continua em AuxilioSenha, o erro de email aparece e
    # nenhum envio é registrado </RESULT>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    window.TextBox_EmailOuUsuario.setText(email)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    assert window.Label_Erro1.text() == "Email não encontrado."
    assert enviados == []
    logger.info("[OK] Email inexistente rejeitado sem envio.")


def test_recuperacao_usuario_inexistente_case_2(harness, monkeypatch):
    """
    Objetivo: informar um nome de usuário sem conta não abre a
    página 6 e nenhum email é registrado.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - O nome de usuário único gerado pelo teste não tem conta no
      `Users.db` de teste.

    Main test steps:
    1. Abrir Esqueci a senha e informar um nome de usuário sem
       conta: continua em AuxilioSenha, o erro de usuário aparece
       e nenhum envio é registrado.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, _email = usuario_unico()

    # <ACTION> Abrir Esqueci a senha e informar um nome de usuário
    # sem conta </ACTION>
    # <Result> Continua em AuxilioSenha, o erro de usuário aparece
    # e nenhum envio é registrado </RESULT>
    ui.go_Esqueci_senha_without_login_page(window, qtbot,
                                           harness.for_visual_check)
    window.TextBox_EmailOuUsuario.setText(nome_de_usuario)
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AuxilioSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    assert window.Label_Erro1.text() == "Usuário não encontrado."
    assert enviados == []
    logger.info("[OK] Usuário inexistente rejeitado sem envio.")


def test_alteracao_senha_senhas_diferentes_case_1(
        harness, assure_account_exists, user_info, monkeypatch):
    """
    Objetivo: na página 7, duas senhas novas diferentes são
    rejeitadas sem sair da página.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.

    Main test steps:
    1. Chegar à página AlteracaoSenha pelo código certo: página
       AlteracaoSenha abre.
    2. Informar duas senhas novas diferentes e clicar em
       Recuperar: continua em AlteracaoSenha e o erro de senhas
       diferentes aparece.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Chegar à página AlteracaoSenha pelo código certo
    # </ACTION>
    # <Result> Página AlteracaoSenha abre </RESULT>
    chegar_alteracao_senha(harness, enviados, user_info)
    assert nav.page_name(window) == "AlteracaoSenha"
    logger.info("[OK] Página AlteracaoSenha abre.")

    # <ACTION> Informar duas senhas novas diferentes e clicar em
    # Recuperar </ACTION>
    # <Result> Continua em AlteracaoSenha e o erro de senhas
    # diferentes aparece </RESULT>
    window.TextBox_NovaSenha1.setText("NovaSenha123")
    window.TextBox_NovaSenha2.setText("OutraSenha456")
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AlteracaoSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlteracaoSenha"
    assert window.Label_Erro1.text() == \
        "As senhas digitadas não são iguais."
    logger.info("[OK] Senhas diferentes rejeitadas na página 7.")


def test_alteracao_senha_senha_curta_case_2(
        harness, assure_account_exists, user_info, monkeypatch):
    """
    Objetivo: na página 7, uma senha nova com três caracteres é
    rejeitada sem sair da página.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.

    Main test steps:
    1. Chegar à página AlteracaoSenha pelo código certo: página
       AlteracaoSenha abre.
    2. Informar a mesma senha curta nos dois campos e clicar em
       Recuperar: continua em AlteracaoSenha e o erro de senha
       curta aparece.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Chegar à página AlteracaoSenha pelo código certo
    # </ACTION>
    # <Result> Página AlteracaoSenha abre </RESULT>
    chegar_alteracao_senha(harness, enviados, user_info)
    assert nav.page_name(window) == "AlteracaoSenha"
    logger.info("[OK] Página AlteracaoSenha abre.")

    # <ACTION> Informar a mesma senha curta nos dois campos e
    # clicar em Recuperar </ACTION>
    # <Result> Continua em AlteracaoSenha e o erro de senha curta
    # aparece </RESULT>
    window.TextBox_NovaSenha1.setText("ab1")
    window.TextBox_NovaSenha2.setText("ab1")
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AlteracaoSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlteracaoSenha"
    assert window.Label_Erro1.text() == \
        "A senha tem que ter pelo menos 4 caracteres."
    logger.info("[OK] Senha curta rejeitada na página 7.")


@pytest.mark.official_db_risks_to_be_modified
def test_alteracao_senha_valida_case_3(
        harness, assure_account_exists, user_info, monkeypatch):
    """
    Objetivo: na página 7, a mesma senha nova válida nos dois
    campos altera a senha da conta e abre a Home logada.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - A senha atual da conta tester é a de `login_tester.toml`
      (restaurada ao final do teste).

    Main test steps:
    1. Chegar à página AlteracaoSenha pelo código certo: página
       AlteracaoSenha abre.
    2. Informar a mesma senha nova válida nos dois campos e
       clicar em Recuperar: página Home abre, a conta está logada
       e a senha gravada é a senha nova.
    3. Restaurar a senha original da conta de teste: a senha
       gravada volta a ser a senha original.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    nome_de_usuario, senha_original = user_info[0], user_info[1]

    # <ACTION> Chegar à página AlteracaoSenha pelo código certo
    # </ACTION>
    # <Result> Página AlteracaoSenha abre </RESULT>
    chegar_alteracao_senha(harness, enviados, user_info)
    assert nav.page_name(window) == "AlteracaoSenha"
    logger.info("[OK] Página AlteracaoSenha abre.")

    # <ACTION> Informar a mesma senha nova válida nos dois campos
    # e clicar em Recuperar </ACTION>
    # <Result> Página Home abre, a conta está logada e a senha
    # gravada é a senha nova </RESULT>
    window.TextBox_NovaSenha1.setText("NovaSenha123")
    window.TextBox_NovaSenha2.setText("NovaSenha123")
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AlteracaoSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    assert window.LoggedIn
    assert window.DBManager.GetPasswdByUser(nome_de_usuario) == \
        "NovaSenha123"
    logger.info("[OK] Página Home abre, a conta está logada e a senha gravada é a senha nova.")

    # <ACTION> Restaurar a senha original da conta de teste
    # </ACTION>
    # <Result> A senha gravada volta a ser a senha original
    # </RESULT>
    window.DBManager.ChangePassword(senha_original)
    assert window.DBManager.GetPasswdByUser(nome_de_usuario) == \
        senha_original
    logger.info("[OK] Senha alterada e restaurada na página 7.")


@pytest.mark.official_db_risks_to_be_modified
def test_confirmacao_email_criar_case_1(harness, monkeypatch):
    """
    Objetivo: criar um usuário novo abre a página 8, o código
    errado é rejeitado, o reenvio gera um novo envio e o código
    certo cria a conta e abre a Home logada.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Usuário e e-mail únicos gerados pelo teste, ainda sem conta e sem
      banco de usuário.

    Main test steps:
    1. Preencher Criar usuário com dados novos e confirmar: página
       ConfirmacaoEmailCriar abre e um email é registrado para o
       email novo.
    2. Confirmar com o código errado: continua em
       ConfirmacaoEmailCriar e o erro de código aparece.
    3. Clicar em Reenviar email: um segundo envio é registrado e
       continua em ConfirmacaoEmailCriar.
    4. Confirmar com o código do reenvio: página Home abre e a
       conta nova está logada.
    5. Apagar a conta nova criada pelo teste: a conta é apagada.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preencher Criar usuário com dados novos e confirmar
    # </ACTION>
    # <Result> Página ConfirmacaoEmailCriar abre e um email é
    # registrado para o email novo </RESULT>
    nome_de_usuario, email = chegar_confirmacao_criar(harness,
                                                       enviados)
    assert nav.page_name(window) == "ConfirmacaoEmailCriar"
    assert enviados[-1][0] == email
    assert enviados[-1][1] == nome_de_usuario
    logger.info("[OK] Página ConfirmacaoEmailCriar abre e um email é registrado para o email novo.")

    # <ACTION> Confirmar com o código errado </ACTION>
    # <Result> Continua em ConfirmacaoEmailCriar e o erro de
    # código aparece </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(
        codigo_errado(enviados[-1][2]))
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em " \
        "ConfirmacaoEmailCriar"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "ConfirmacaoEmailCriar"
    assert window.Label_Erro1.text() == "O código não confere."
    logger.info("[OK] Continua em ConfirmacaoEmailCriar e o erro de código aparece.")

    # <ACTION> Clicar em Reenviar email </ACTION>
    # <Result> Um segundo envio é registrado para o email novo e
    # continua em ConfirmacaoEmailCriar </RESULT>
    assert nav.is_clickable(window, "Button_ResendEmail"), \
        "Button_ResendEmail não clicável em ConfirmacaoEmailCriar"
    nav.click(window, qtbot, "Button_ResendEmail", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 2)
    assert nav.page_name(window) == "ConfirmacaoEmailCriar"
    assert enviados[-1][0] == email
    logger.info("[OK] Um segundo envio é registrado para o email novo e continua em ConfirmacaoEmailCriar.")

    # <ACTION> Confirmar com o código do reenvio </ACTION>
    # <Result> Página Home abre e a conta nova está logada
    # </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    assert window.LoggedIn
    assert window.User == nome_de_usuario
    logger.info("[OK] Página Home abre e a conta nova está logada.")

    # <ACTION> Apagar a conta nova criada pelo teste </ACTION>
    # <Result> A conta nova é apagada </RESULT>
    assert window.DBManager.DeleteUserDB() is True
    logger.info("[OK] Criação confirmada por email sem crash.")


def test_confirmacao_email_criar_voltar_case_2(harness, monkeypatch):
    """
    Objetivo: o botão voltar da página 8 retorna a CriarUsuario.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Usuário e e-mail únicos gerados pelo teste, ainda sem conta e sem
      banco de usuário.

    Main test steps:
    1. Preencher Criar usuário com dados novos e confirmar: página
       ConfirmacaoEmailCriar abre.
    2. Clicar em voltar em ConfirmacaoEmailCriar: página
       CriarUsuario abre.
    3. Clicar em voltar em CriarUsuario: página Login abre.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preencher Criar usuário com dados novos e confirmar
    # </ACTION>
    # <Result> Página ConfirmacaoEmailCriar abre </RESULT>
    chegar_confirmacao_criar(harness, enviados)
    assert nav.page_name(window) == "ConfirmacaoEmailCriar"
    logger.info("[OK] Página ConfirmacaoEmailCriar abre.")

    # <ACTION> Clicar em voltar em ConfirmacaoEmailCriar </ACTION>
    # <Result> Página CriarUsuario abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "CriarUsuario"
    logger.info("[OK] Página CriarUsuario abre.")

    # <ACTION> Clicar em voltar em CriarUsuario </ACTION>
    # <Result> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Voltar da página 8 sem crash.")


def test_confirmacao_email_importar_case_1(harness, monkeypatch):
    """
    Objetivo: importar um usuário novo abre a página 8b, o código
    errado é rejeitado, o reenvio gera um novo envio e o código
    certo dispara a importação do arquivo Excel.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Usuário e e-mail únicos gerados pelo teste, ainda sem conta; a
      abertura do arquivo de importação é substituída por registrador
      (`OnButtonPressed`), sem importar arquivo real.

    Main test steps:
    1. Preencher Importação de usuário com dados novos e
       confirmar: página ConfirmacaoEmailImportar abre e um email
       é registrado para o email novo.
    2. Confirmar com o código errado: continua em
       ConfirmacaoEmailImportar e o erro de código aparece.
    3. Clicar em Reenviar email: um segundo envio é registrado e
       continua em ConfirmacaoEmailImportar.
    4. Confirmar com o código do reenvio: a importação do arquivo
       Excel é disparada e continua em ConfirmacaoEmailImportar,
       porque a abertura do arquivo está mockada.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    importacoes = []

    # <ACTION> Preencher Importação de usuário com dados novos e
    # confirmar </ACTION>
    # <Result> Página ConfirmacaoEmailImportar abre e um email é
    # registrado para o email novo </RESULT>
    nome_de_usuario, email = chegar_confirmacao_importar(harness,
                                                          enviados)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    assert enviados[-1][0] == email
    assert enviados[-1][1] == nome_de_usuario
    logger.info("[OK] Página ConfirmacaoEmailImportar abre e um email é registrado para o email novo.")

    # <ACTION> Confirmar com o código errado </ACTION>
    # <Result> Continua em ConfirmacaoEmailImportar e o erro de
    # código aparece </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(
        codigo_errado(enviados[-1][2]))
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em " \
        "ConfirmacaoEmailImportar"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    assert window.Label_Erro1.text() == "O código não confere."
    logger.info("[OK] Continua em ConfirmacaoEmailImportar e o erro de código aparece.")

    # <ACTION> Clicar em Reenviar email </ACTION>
    # <Result> Um segundo envio é registrado para o email novo e
    # continua em ConfirmacaoEmailImportar </RESULT>
    assert nav.is_clickable(window, "Button_ResendEmail"), \
        "Button_ResendEmail não clicável em " \
        "ConfirmacaoEmailImportar"
    nav.click(window, qtbot, "Button_ResendEmail", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 2)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    assert enviados[-1][0] == email
    logger.info("[OK] Um segundo envio é registrado para o email novo e continua em ConfirmacaoEmailImportar.")

    # <ACTION> Mockar a abertura do arquivo Excel e confirmar com
    # o código do reenvio </ACTION>
    # <Result> A importação do arquivo Excel é disparada e
    # continua em ConfirmacaoEmailImportar </RESULT>
    monkeypatch.setattr(window, "OnButtonPressed",
                        lambda acao: importacoes.append(acao))
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert importacoes == ["ImportFromExcel"]
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    logger.info("[OK] Importação confirmada por email sem crash.")


def test_confirmacao_email_importar_voltar_case_2(harness,
                                                   monkeypatch):
    """
    Objetivo: o botão voltar da página 8b retorna a
    ImportacaoUsuario.

    Condições iniciais:
    - App aberto na página Login, sem login e sem conta garantida por
      fixture; na execução padrão (sem `--use-official-db`) o `Users.db`
      é o de `tests/test_output/`, não o oficial.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Usuário e e-mail únicos gerados pelo teste, ainda sem conta e sem
      banco de usuário.

    Main test steps:
    1. Preencher Importação de usuário com dados novos e
       confirmar: página ConfirmacaoEmailImportar abre.
    2. Clicar em voltar em ConfirmacaoEmailImportar: página
       ImportacaoUsuario abre.
    3. Clicar em voltar em ImportacaoUsuario: página
       ImportarUsuario abre.
    4. Clicar em voltar em ImportarUsuario: página Login abre.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Preencher Importação de usuário com dados novos e
    # confirmar </ACTION>
    # <Result> Página ConfirmacaoEmailImportar abre </RESULT>
    chegar_confirmacao_importar(harness, enviados)
    assert nav.page_name(window) == "ConfirmacaoEmailImportar"
    logger.info("[OK] Página ConfirmacaoEmailImportar abre.")

    # <ACTION> Clicar em voltar em ConfirmacaoEmailImportar
    # </ACTION>
    # <Result> Página ImportacaoUsuario abre </RESULT>
    assert nav.is_clickable(window, "Button_Return"), \
        "Button_Return não clicável em ConfirmacaoEmailImportar"
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "ImportacaoUsuario"
    logger.info("[OK] Página ImportacaoUsuario abre.")

    # <ACTION> Clicar em voltar em ImportacaoUsuario </ACTION>
    # <Result> Página ImportarUsuario abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "ImportarUsuario"
    logger.info("[OK] Página ImportarUsuario abre.")

    # <ACTION> Clicar em voltar em ImportarUsuario </ACTION>
    # <Result> Página Login abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Voltar da página 8b sem crash.")


@pytest.mark.official_db_risks_to_be_modified
def test_confirmacao_email_pos_mudanca_case_1(
        harness, assure_account_exists, login, user_info,
        monkeypatch):
    """
    Objetivo: mudar o email no Perfil abre a página 17a, o código
    errado é rejeitado, o reenvio gera um novo envio e o código
    certo grava o email novo e retorna ao Perfil.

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
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - E-mail novo único gerado pelo teste, ainda não usado por conta
      nenhuma (o e-mail original é restaurado ao final).

    Main test steps:
    1. Informar um email novo em Mudar o email e confirmar: página
       auxiliar ConfirmacaoEmailPosMudanca abre e um email é
       registrado para o email novo.
    2. Confirmar com o código errado: continua em
       ConfirmacaoEmailPosMudanca e o erro de código aparece.
    3. Clicar em Reenviar email: um segundo envio é registrado e
       continua em ConfirmacaoEmailPosMudanca.
    4. Confirmar com o código do reenvio: página auxiliar Perfil
       abre e o email da conta é o email novo.
    5. Restaurar o email original da conta de teste: o email da
       conta volta a ser o email original.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    email_original = user_info[2]
    _nome_de_usuario, email_novo = usuario_unico()

    # <ACTION> Informar um email novo em Mudar o email e confirmar
    # </ACTION>
    # <Result> Página auxiliar ConfirmacaoEmailPosMudanca abre e
    # um email é registrado para o email novo </RESULT>
    chegar_confirmacao_pos_mudanca(harness, enviados, email_novo)
    assert nav.aux_page_name(window) == \
        "ConfirmacaoEmailPosMudanca"
    assert enviados[-1][0] == email_novo
    assert enviados[-1][1] == user_info[0]
    logger.info("[OK] Página auxiliar ConfirmacaoEmailPosMudanca abre e um email é registrado para o email novo.")

    # <ACTION> Confirmar com o código errado </ACTION>
    # <Result> Continua em ConfirmacaoEmailPosMudanca e o erro de
    # código aparece </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(
        codigo_errado(enviados[-1][2]))
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em " \
        "ConfirmacaoEmailPosMudanca"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.aux_page_name(window) == \
        "ConfirmacaoEmailPosMudanca"
    assert window.Label_Erro1.text() == "O código não confere."
    logger.info("[OK] Continua em ConfirmacaoEmailPosMudanca e o erro de código aparece.")

    # <ACTION> Clicar em Reenviar email </ACTION>
    # <Result> Um segundo envio é registrado para o email novo e
    # continua em ConfirmacaoEmailPosMudanca </RESULT>
    assert nav.is_clickable(window, "Button_ResendEmail"), \
        "Button_ResendEmail não clicável em " \
        "ConfirmacaoEmailPosMudanca"
    nav.click(window, qtbot, "Button_ResendEmail", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 2)
    assert nav.aux_page_name(window) == \
        "ConfirmacaoEmailPosMudanca"
    assert enviados[-1][0] == email_novo
    logger.info("[OK] Um segundo envio é registrado para o email novo e continua em ConfirmacaoEmailPosMudanca.")

    # <ACTION> Confirmar com o código do reenvio </ACTION>
    # <Result> Página auxiliar Perfil abre e o email da conta é o
    # email novo </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    assert window.Email == email_novo
    logger.info("[OK] Página auxiliar Perfil abre e o email da conta é o email novo.")

    # <ACTION> Restaurar o email original da conta de teste
    # </ACTION>
    # <Result> O email da conta volta a ser o email original
    # </RESULT>
    window.Email = window.DBManager.UpdateEmail(email_original)
    assert window.Email == email_original.lower()
    logger.info("[OK] Mudança de email confirmada sem crash.")


def test_confirmacao_email_pos_mudanca_voltar_case_2(
        harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: o botão voltar da página 17a retorna ao Perfil sem
    gravar o email novo.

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
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - E-mail novo único gerado pelo teste, ainda não usado por conta
      nenhuma.

    Main test steps:
    1. Informar um email novo em Mudar o email e confirmar: página
       auxiliar ConfirmacaoEmailPosMudanca abre.
    2. Clicar em voltar em ConfirmacaoEmailPosMudanca: página
       auxiliar Perfil abre.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    _nome_de_usuario, email_novo = usuario_unico()

    # <ACTION> Informar um email novo em Mudar o email e confirmar
    # </ACTION>
    # <Result> Página auxiliar ConfirmacaoEmailPosMudanca abre
    # </RESULT>
    chegar_confirmacao_pos_mudanca(harness, enviados, email_novo)
    assert nav.aux_page_name(window) == \
        "ConfirmacaoEmailPosMudanca"
    logger.info("[OK] Página auxiliar ConfirmacaoEmailPosMudanca abre.")

    # <ACTION> Clicar em voltar em ConfirmacaoEmailPosMudanca
    # </ACTION>
    # <Result> Página auxiliar Perfil abre </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    logger.info("[OK] Voltar da página 17a sem crash.")


def test_confirmacao_encerrar_conta_case_1(
        harness, assure_account_exists, login, user_info,
        monkeypatch):
    """
    Objetivo: confirmar o encerramento no diálogo abre a página
    17b, o código errado é rejeitado, o reenvio gera um novo
    envio e o botão voltar retorna ao Perfil com a conta logada.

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
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Diálogo de encerrar conta confirmado pela substituição de
      `QMessageBox.exec` (Yes); a conta tester não é apagada neste caso.

    Main test steps:
    1. Clicar em Encerrar a conta e confirmar o diálogo: página
       auxiliar ConfirmacaoLogout abre e um email é registrado
       para o email da conta.
    2. Confirmar com o código errado: continua em
       ConfirmacaoLogout e o erro de código aparece.
    3. Clicar em Reenviar email: um segundo envio é registrado e
       continua em ConfirmacaoLogout.
    4. Clicar em voltar em ConfirmacaoLogout: página auxiliar
       Perfil abre e a conta segue logada.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Clicar em Encerrar a conta e confirmar o diálogo
    # </ACTION>
    # <Result> Página auxiliar ConfirmacaoLogout abre e um email é
    # registrado para o email da conta </RESULT>
    chegar_confirmacao_encerrar(harness, enviados, monkeypatch)
    assert nav.aux_page_name(window) == "ConfirmacaoLogout"
    assert enviados[-1][0] == user_info[2].lower()
    assert enviados[-1][1] == user_info[0]
    logger.info("[OK] Página auxiliar ConfirmacaoLogout abre e um email é registrado para o email da conta.")

    # <ACTION> Confirmar com o código errado </ACTION>
    # <Result> Continua em ConfirmacaoLogout e o erro de código
    # aparece </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(
        codigo_errado(enviados[-1][2]))
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em " \
        "ConfirmacaoLogout"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.aux_page_name(window) == "ConfirmacaoLogout"
    assert window.Label_Erro1.text() == "O código não confere."
    logger.info("[OK] Continua em ConfirmacaoLogout e o erro de código aparece.")

    # <ACTION> Clicar em Reenviar email </ACTION>
    # <Result> Um segundo envio é registrado para o email da conta
    # e continua em ConfirmacaoLogout </RESULT>
    assert nav.is_clickable(window, "Button_ResendEmail"), \
        "Button_ResendEmail não clicável em ConfirmacaoLogout"
    nav.click(window, qtbot, "Button_ResendEmail", harness.for_visual_check)
    aguardar_envios(qtbot, enviados, 2)
    assert nav.aux_page_name(window) == "ConfirmacaoLogout"
    assert enviados[-1][0] == user_info[2].lower()
    logger.info("[OK] Um segundo envio é registrado para o email da conta e continua em ConfirmacaoLogout.")

    # <ACTION> Clicar em voltar em ConfirmacaoLogout </ACTION>
    # <Result> Página auxiliar Perfil abre e a conta segue logada
    # </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    assert window.LoggedIn
    logger.info("[OK] Encerramento não confirmado sem crash.")


def test_confirmacao_encerrar_conta_codigo_certo_case_2(
        harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: o código certo na página 17b chama a exclusão da
    conta uma única vez, sem apagar a conta de teste.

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
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Diálogo de encerrar conta confirmado (Yes) e `DeleteUserDB`
      substituído por registrador que falha: a conta tester não é
      apagada de verdade.

    Main test steps:
    1. Clicar em Encerrar a conta e confirmar o diálogo: página
       auxiliar ConfirmacaoLogout abre.
    2. Confirmar com o código certo e a exclusão da conta mockada
       para falhar: a exclusão é chamada uma vez, continua em
       ConfirmacaoLogout e a conta segue logada.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    exclusoes = []
    monkeypatch.setattr(window.DBManager, "DeleteUserDB",
                        lambda: exclusoes.append(True) or False)

    # <ACTION> Clicar em Encerrar a conta e confirmar o diálogo
    # </ACTION>
    # <Result> Página auxiliar ConfirmacaoLogout abre </RESULT>
    chegar_confirmacao_encerrar(harness, enviados, monkeypatch)
    assert nav.aux_page_name(window) == "ConfirmacaoLogout"
    logger.info("[OK] Página auxiliar ConfirmacaoLogout abre.")

    # <ACTION> Confirmar com o código certo e a exclusão da conta
    # mockada para falhar </ACTION>
    # <Result> A exclusão é chamada uma vez, continua em
    # ConfirmacaoLogout e a conta segue logada </RESULT>
    window.TextBox_CodigoDeConfirmacao.setText(enviados[-1][2])
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em " \
        "ConfirmacaoLogout"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert exclusoes == [True]
    assert nav.aux_page_name(window) == "ConfirmacaoLogout"
    assert window.LoggedIn
    logger.info("[OK] Código certo do encerramento sem apagar a "
                "conta.")


def test_alteracao_senha_login_falha_mostra_erro_e_loga_warning(
        harness, assure_account_exists, user_info, monkeypatch,
        captura_log_app):
    """
    Objetivo: na página 7, se o login com a senha atual falha
    (arquivo fora do local declarado), a senha não é alterada, o
    erro aparece na tela e o log registra WARNING — sem ERROR.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - Envio de e-mail substituído por registrador (`mock_email`): nenhum
      SMTP nem internet; o código é lido do registro.
    - Senha atual ilegível simulada: `GetPasswdByUser` substituído por
      senha que não confere.

    Main test steps:
    1. Chegar à página AlteracaoSenha pelo código certo: página
       AlteracaoSenha abre.
    2. Informar a mesma senha nova válida nos dois campos com a
       senha atual ilegível e clicar em Recuperar: continua em
       AlteracaoSenha, o erro de recuperação aparece e o WARNING
       de login falhado é logado.
    """
    enviados = mock_email(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Chegar à página AlteracaoSenha pelo código certo
    # </ACTION>
    # <Result> Página AlteracaoSenha abre </Result>
    chegar_alteracao_senha(harness, enviados, user_info)
    assert nav.page_name(window) == "AlteracaoSenha"

    # Senha atual ilegível simula o arquivo fora do local declarado:
    # ConnectTo com ela falha e a recuperação é recusada.
    monkeypatch.setattr(
        window.DBManager, "GetPasswdByUser",
        lambda usuario: "senha-que-nao-confere")
    logger.info("[OK] Página AlteracaoSenha abre.")
    # <ACTION> Informar a mesma senha nova válida nos dois campos e
    # clicar em Recuperar </ACTION>
    # <Result> Continua em AlteracaoSenha, o erro de recuperação
    # aparece e o WARNING de login falhado é logado </Result>
    window.TextBox_NovaSenha1.setText("NovaSenha123")
    window.TextBox_NovaSenha2.setText("NovaSenha123")
    assert nav.is_clickable(window, "Button_ConfirmacaoDeEmail"), \
        "Button_ConfirmacaoDeEmail não clicável em AlteracaoSenha"
    nav.click(window, qtbot, "Button_ConfirmacaoDeEmail",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlteracaoSenha"
    assert window.Label_Erro1.text() == \
        "Não foi possível recuperar a senha.\n" \
        "Verifique se o arquivo está no local declarado."
    assert any("Recuperação de senha: login falhou" in mensagem
               for mensagem in captura_log_app.mensagens())
    logger.info("[OK] Recuperação recusada com erro na tela e "
                "WARNING no log, sem ERROR.")
