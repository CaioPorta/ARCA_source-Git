# -*- coding: utf-8 -*-
"""Atalhos de teclado e header (cabeçalho) em todas as páginas.

Objetivo: verificar, na HMI real, os atalhos de
``HMI_Events.keyPressEvent`` (Escape, H, P, C, M, N, T, A, D),
o botão voltar do mouse (botão 4) e a
composição exata do header montado por ``PutHeader`` em cada
página alcançável sem fluxo funcional de inserção, de alteração
ou de remoção de dados.

Um caso por teste: cada atalho de letra tem o seu teste, cada
destino de Escape é um caso parametrizado explícito e cada
página do header é um caso parametrizado explícito. Nenhum teste
tem desvio condicional: a página de origem, a página de destino
e o header esperado são dados do caso, não decisões do teste.

Os destinos de Escape que exigem submeter formulário (código de
e-mail, cotação encontrada ou não encontrada, importação) não
são exercitados aqui; a lista completa está no NOTES.md da
proposta.
"""
import pytest
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QLineEdit

from tests.libs.navegacao_helpers import (
    _HEADER_VAZIO, _HEADER_SO_RETURN,
    _HEADER_HOME, _HEADER_COMPLETO, _HEADER_SEM_MANUAIS,
    _HEADER_PERFIL, _HEADER_INSERCAO_MANUAIS, _header_attrs,
    _pressionar, _pressionar_botao_voltar_mouse,
    _pressionar_botao_avancar_mouse, _desativar_botao_return,
    _abrir_login,
    _abrir_auxilio_senha, _abrir_criar_usuario, _abrir_importar_usuario,
    _abrir_analise_mercado, _abrir_home, _abrir_negociacoes,
    _abrir_arca, _abrir_desempenho, _abrir_tributacao,
    _abrir_mercado_dup, _abrir_bolsa, _abrir_cripto,
    _abrir_bancos, _abrir_registros_bolsa, _abrir_registros_cripto,
    _abrir_perfil, _abrir_insercao_manuais, _abrir_mudar_email,
    _abrir_mudar_senha, _abrir_escolha_moeda, _abrir_detalhe_arca,
    _abrir_adicionar_corretora_bolsa, _abrir_adicionar_novo_ativo, _abrir_nova_operacao_bolsa,
    _abrir_adicionar_novo_banco, _abrir_adicionar_corretora_cripto, _abrir_nova_operacao_cripto,
)
import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


# Composições exatas de header, na ordem do HBoxLayout_Header.


    # Nao clica em Button_EspecificaInvisivel: abrir o detalhe
    # pelo grafico especifico derruba o processo da suite na CI
    # neste contexto (sem report); o detalhe em si ja e coberto
    # com defect em test_arca_paginas_detalhe. Aqui fica a
    # pagina ARCA com o grafico especifico da categoria.


# --- Header em cada página ---

@pytest.mark.parametrize(
    "abrir,pagina,aux,header",
    [
        pytest.param(_abrir_login, "Login", None, _HEADER_VAZIO,
                     id="login-sem-header"),
        pytest.param(_abrir_auxilio_senha, "AuxilioSenha", None,
                     _HEADER_SO_RETURN, id="auxilio-senha"),
        pytest.param(_abrir_criar_usuario, "CriarUsuario", None,
                     _HEADER_SO_RETURN, id="criar-usuario"),
        pytest.param(_abrir_importar_usuario, "ImportarUsuario",
                     None, _HEADER_SO_RETURN,
                     id="importar-usuario"),
        pytest.param(_abrir_analise_mercado, "AnaliseMercado",
                     None, _HEADER_SO_RETURN,
                     id="analise-mercado"),
    ],
)
def test_header_sem_login(harness, abrir, pagina, aux, header):
    """
    Objetivo: sem login, a página indicada pelo caso exibe
    exatamente o header indicado pelo caso. A página Login não
    tem header. As demais páginas sem login têm só o botão de
    retorno no header, sem botão de início, sem botão de mostrar
    ou ocultar valores, sem patrimônio, sem rendimento e sem
    botão de perfil.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.
    - Cada caso abre sua página a partir do login, sem logar.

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
    1. Abrir a página indicada pelo parâmetro abrir, a partir da
       página Login.
    2. Conferir a página exibida, a página auxiliar exibida e a
       composição exata do header.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página indicada pelo parâmetro abrir
    # </ACTION>
    # <Result> A página indicada por pagina é exibida, a página
    # auxiliar indicada por aux é exibida e o header é exatamente
    # a composição indicada por header </RESULT>
    abrir(harness)
    assert nav.page_name(window) == pagina
    assert nav.aux_page_name(window) == aux
    assert _header_attrs(window) == header, pagina
    logger.info(f"[OK] Header sem login de {pagina}.")


@pytest.mark.parametrize(
    "abrir,pagina,aux,header",
    [
        pytest.param(_abrir_home, "Home", None, _HEADER_HOME,
                     id="home"),
        pytest.param(_abrir_negociacoes, "EdicaoNegociacoes", None,
                     _HEADER_SEM_MANUAIS, id="negociacoes"),
        pytest.param(_abrir_arca, "ARCA", None, _HEADER_COMPLETO,
                     id="arca"),
        pytest.param(_abrir_desempenho, "Desempenho", None,
                     _HEADER_COMPLETO, id="desempenho"),
        pytest.param(_abrir_tributacao, "Tributacao", None,
                     _HEADER_SEM_MANUAIS, id="tributacao"),
        pytest.param(_abrir_mercado_dup, "AnaliseMercadoDup", None,
                     _HEADER_SEM_MANUAIS, id="mercado-dup"),
        pytest.param(_abrir_bolsa, "EdicaoNegociacoesBolsa", None,
                     _HEADER_SEM_MANUAIS, id="bolsa"),
        pytest.param(_abrir_cripto, "EdicaoNegociacoesCripto",
                     None, _HEADER_SEM_MANUAIS, id="cripto"),
        pytest.param(_abrir_bancos,
                     "EditacaoContasCorrentesBancos", None,
                     _HEADER_SEM_MANUAIS, id="bancos"),
        pytest.param(_abrir_registros_bolsa, "RegistrosBolsa",
                     None, _HEADER_SEM_MANUAIS,
                     id="registros-bolsa"),
        pytest.param(_abrir_registros_cripto, "RegistrosCripto",
                     None, _HEADER_SEM_MANUAIS,
                     id="registros-cripto"),
        pytest.param(_abrir_detalhe_arca, "ARCA", None,
                     _HEADER_COMPLETO,
                     id="grafico-especifico-arca"),
        pytest.param(_abrir_perfil, "Home", "Perfil",
                     _HEADER_PERFIL, id="perfil-aux"),
        pytest.param(_abrir_insercao_manuais, "ARCA",
                     "InsercaoCotacoesManuais",
                     _HEADER_INSERCAO_MANUAIS, id="insercao-aux"),
        pytest.param(_abrir_mudar_email, "Home", "MudarEmail",
                     _HEADER_COMPLETO, id="mudar-email-aux"),
    ],
)
@pytest.mark.official_db_risks_to_be_modified
def test_header_com_login(harness, assure_account_exists, login,
                          abrir, pagina, aux, header):
    """
    Objetivo: com login, a página indicada pelo caso exibe
    exatamente o header indicado pelo caso, na ordem indicada
    pelo caso. A página Home não tem botão de retorno e não tem
    botão de início no header, e tem o botão de sair. A página
    auxiliar Perfil tem o botão de moeda corrente no header e
    não tem o botão de perfil. A página auxiliar de inserção de
    cotações manuais não tem o botão de atualizar cotações.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Cada caso parte da Home.
    - Bancos/Registros têm banco Bradesco, corretora XP com PETR4 e
      corretora Binance cadastrados.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Seed mínimo pela helper nesses casos.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Alguns casos cadastram banco/corretora/ativo nela, sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Abrir a página indicada pelo parâmetro abrir, a partir da
       página Home.
    2. Conferir a página exibida, a página auxiliar exibida e a
       composição exata do header.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página indicada pelo parâmetro abrir
    # </ACTION>
    # <Result> A página indicada por pagina é exibida, a página
    # auxiliar indicada por aux é exibida e o header é exatamente
    # a composição indicada por header </RESULT>
    abrir(harness)
    assert nav.page_name(window) == pagina
    assert nav.aux_page_name(window) == aux
    assert _header_attrs(window) == header, pagina
    logger.info(f"[OK] Header com login de {pagina}/{aux}.")


# --- Atalhos de letra, com login ---

def test_atalho_h_mostra_e_oculta_valores(
        harness, assure_account_exists, login):
    """
    Objetivo: a tecla H alterna mostrar e ocultar valores na
    página Home, sem trocar de página.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Valores da Home estão visíveis no início.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar H na página Home, com os valores mostrados.
       Os valores passam a ficar ocultos e o campo de patrimônio
       passa a usar o modo de senha.
    2. Pressionar H de novo. Os valores voltam a ficar mostrados
       e o campo de patrimônio volta ao modo normal.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"
    assert window.ShowValues is True

    # <ACTION> Pressionar H na página Home </ACTION>
    # <Result> Os valores ficam ocultos, o campo de patrimônio
    # usa o modo de senha e a página Home continua exibida
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_H, harness.for_visual_check)
    assert window.ShowValues is False
    assert window.TextBox_Patrimonio.echoMode() == \
        QLineEdit.Password
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Os valores ficam ocultos, o campo de patrimônio usa o modo de senha e a página Home continua exibida.")

    # <ACTION> Pressionar H de novo na página Home </ACTION>
    # <Result> Os valores voltam a ficar mostrados, o campo de
    # patrimônio volta ao modo normal e a página Home continua
    # exibida </RESULT>
    _pressionar(window, qtbot, Qt.Key_H, harness.for_visual_check)
    assert window.ShowValues is True
    assert window.TextBox_Patrimonio.echoMode() == QLineEdit.Normal
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho H mostra e oculta valores.")


def test_atalho_p_abre_perfil(harness, assure_account_exists,
                              login):
    """
    Objetivo: a tecla P abre a página auxiliar Perfil a partir
    da página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar P na página Home. A página auxiliar Perfil é
       exibida sobre a página Home.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar P na página Home </ACTION>
    # <Result> A página auxiliar Perfil é exibida e a página
    # principal continua sendo a página Home </RESULT>
    _pressionar(window, qtbot, Qt.Key_P, harness.for_visual_check)
    assert nav.aux_page_name(window) == "Perfil"
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho P abre o Perfil.")


def test_atalho_c_abre_insercao_cotacoes_manuais(
        harness, assure_account_exists, login):
    """
    Objetivo: a tecla C abre a página auxiliar de inserção de
    cotações manuais a partir da página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar C na página Home. A página auxiliar
       InsercaoCotacoesManuais é exibida sobre a página Home.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar C na página Home </ACTION>
    # <Result> A página auxiliar InsercaoCotacoesManuais é
    # exibida e a página principal continua sendo a página Home
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_C, harness.for_visual_check)
    assert nav.aux_page_name(window) == "InsercaoCotacoesManuais"
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho C abre as cotações manuais.")


def test_atalho_m_volta_para_home(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla M volta para a página Home a partir do
    hub ARCA.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Abrir o hub ARCA a partir da página Home.
    2. Pressionar M no hub ARCA. A página Home é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o hub ARCA a partir da página Home </ACTION>
    # <Result> A página ARCA é exibida </RESULT>
    _abrir_arca(harness)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] A página ARCA é exibida.")

    # <ACTION> Pressionar M no hub ARCA </ACTION>
    # <Result> A página Home é exibida, sem página auxiliar
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_M, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho M volta para a Home.")


def test_atalho_n_abre_negociacoes(harness, assure_account_exists,
                                   login):
    """
    Objetivo: a tecla N abre a página de edição das negociações
    a partir da página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar N na página Home. A página EdicaoNegociacoes
       é exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar N na página Home </ACTION>
    # <Result> A página EdicaoNegociacoes é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_N, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoes"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho N abre Negociações.")


def test_atalho_t_abre_tributacao(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla T abre a página Tributação a partir da
    página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar T na página Home. A página Tributacao é
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar T na página Home </ACTION>
    # <Result> A página Tributacao é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_T, harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho T abre Tributação.")


def test_atalho_a_abre_arca(harness, assure_account_exists, login):
    """
    Objetivo: a tecla A abre o hub ARCA a partir da página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar A na página Home. A página ARCA é exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar A na página Home </ACTION>
    # <Result> A página ARCA é exibida, sem página auxiliar
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_A, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho A abre o hub ARCA.")


def test_atalho_d_abre_desempenho(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla D abre a página Desempenho a partir da
    página Home.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).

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
    1. Pressionar D na página Home. A página Desempenho é
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar D na página Home </ACTION>
    # <Result> A página Desempenho é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_D, harness.for_visual_check)
    assert nav.page_name(window) == "Desempenho"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho D abre Desempenho.")


def test_atalho_h_sem_login_alterna_valores(harness):
    """
    Objetivo: sem login, na página Login, a tecla H alterna
    mostrar e ocultar valores sem trocar de página. O atalho
    não tem guarda de login no keyPressEvent.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.
    - Valores estão visíveis no início, na página de login.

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
    1. Pressionar H na página Login, com os valores mostrados.
       Os valores passam a ficar ocultos e a página Login
       continua exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Login"
    assert window.LoggedIn is False
    assert window.ShowValues is True

    # <ACTION> Pressionar H na página Login </ACTION>
    # <Result> Os valores ficam ocultos e a página Login
    # continua exibida </RESULT>
    _pressionar(window, qtbot, Qt.Key_H, harness.for_visual_check)
    assert window.ShowValues is False
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Atalho H sem login alterna valores.")


def test_letra_digitada_em_campo_nao_navega(
        harness, assure_account_exists, login):
    """
    Objetivo: com o foco num campo de texto, a tecla P é
    digitada no campo e não abre a página auxiliar Perfil.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Nenhum cadastro prévio é exigido para abrir Adicionar corretora da
      Bolsa logado.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Sem seed.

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
    1. Abrir Adicionar corretora da Bolsa.
    2. Colocar o foco no campo do nome da nova corretora e
       pressionar P. A letra p entra no campo e a página
       AdicionarCorretoraBolsa continua exibida, sem página
       auxiliar.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Adicionar corretora da Bolsa </ACTION>
    # <Result> A página AdicionarCorretoraBolsa é exibida
    # </RESULT>
    _abrir_adicionar_corretora_bolsa(harness)
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"
    logger.info("[OK] A página AdicionarCorretoraBolsa é exibida.")

    # <ACTION> Colocar o foco no campo do nome da nova corretora
    # e pressionar P </ACTION>
    # <Result> A letra p entra no campo, a página
    # AdicionarCorretoraBolsa continua exibida e nenhuma página
    # auxiliar é exibida </RESULT>
    window.TextBox_NovaCorretora.setFocus()
    qtbot.keyClick(window.TextBox_NovaCorretora, Qt.Key_P)
    QApplication.instance().processEvents()
    ui.visual_sleep(harness.for_visual_check)
    assert window.TextBox_NovaCorretora.text() == "p"
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Letra digitada em campo não navega.")


# --- Escape: destino de cada página de origem ---

@pytest.mark.parametrize(
    "abrir,origem,destino",
    [
        pytest.param(_abrir_login, "Login", "Login",
                     id="login-fica"),
        pytest.param(_abrir_auxilio_senha, "AuxilioSenha",
                     "Login", id="auxilio-senha-para-login"),
        pytest.param(_abrir_criar_usuario, "CriarUsuario",
                     "Login", id="criar-usuario-para-login"),
        pytest.param(_abrir_importar_usuario, "ImportarUsuario",
                     "Login", id="importar-usuario-para-login"),
        pytest.param(_abrir_analise_mercado, "AnaliseMercado",
                     "Login", id="analise-mercado-para-login"),
    ],
)
def test_escape_sem_login(harness, abrir, origem, destino):
    """
    Objetivo: sem login, Escape na página indicada pelo caso
    exibe exatamente a página de destino indicada pelo caso. Na
    página Login, Escape não tem destino mapeado e a página
    Login continua exibida.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.
    - Cada caso abre sua página de origem sem logar.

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
    1. Abrir a página de origem indicada pelo caso.
    2. Pressionar Escape. A página de destino indicada pelo
       caso é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página de origem indicada pelo caso
    # </ACTION>
    # <Result> A página indicada por origem é exibida </RESULT>
    abrir(harness)
    assert nav.page_name(window) == origem
    logger.info("[OK] A página indicada por origem é exibida.")

    # <ACTION> Pressionar Escape na página de origem </ACTION>
    # <Result> A página indicada por destino é exibida, sem
    # página auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape, harness.for_visual_check)
    assert nav.page_name(window) == destino
    assert nav.aux_page_name(window) is None
    logger.info(f"[OK] Escape sem login: {origem} -> {destino}.")


@pytest.mark.parametrize(
    "abrir,origem,origem_aux,destino,destino_aux",
    [
        pytest.param(_abrir_home, "Home", None, "Home", None,
                     id="home-fica"),
        pytest.param(_abrir_negociacoes, "EdicaoNegociacoes",
                     None, "Home", None,
                     id="negociacoes-para-home"),
        pytest.param(_abrir_arca, "ARCA", None, "Home", None,
                     id="arca-para-home"),
        pytest.param(_abrir_desempenho, "Desempenho", None,
                     "Home", None, id="desempenho-para-home"),
        pytest.param(_abrir_tributacao, "Tributacao", None,
                     "Home", None, id="tributacao-para-home"),
        pytest.param(_abrir_mercado_dup, "AnaliseMercadoDup",
                     None, "Home", None,
                     id="mercado-dup-para-home"),
        pytest.param(_abrir_bolsa, "EdicaoNegociacoesBolsa", None,
                     "EdicaoNegociacoes", None,
                     id="bolsa-para-negociacoes"),
        pytest.param(_abrir_cripto, "EdicaoNegociacoesCripto",
                     None, "EdicaoNegociacoes", None,
                     id="cripto-para-negociacoes"),
        pytest.param(_abrir_bancos,
                     "EditacaoContasCorrentesBancos", None,
                     "EdicaoNegociacoes", None,
                     id="bancos-para-negociacoes"),
        pytest.param(_abrir_detalhe_arca, "ARCA", None,
                     "Home", None,
                     id="grafico-especifico-arca-para-home"),
        pytest.param(_abrir_perfil, "Home", "Perfil", "Home",
                     None, id="perfil-aux-fecha"),
        pytest.param(_abrir_insercao_manuais, "ARCA",
                     "InsercaoCotacoesManuais", "ARCA", None,
                     id="insercao-aux-fecha"),
        pytest.param(_abrir_mudar_email, "Home", "MudarEmail",
                     "Home", "Perfil",
                     id="mudar-email-para-perfil"),
        pytest.param(_abrir_mudar_senha, "Home", "MudarSenha",
                     "Home", "Perfil",
                     id="mudar-senha-para-perfil"),
        pytest.param(_abrir_escolha_moeda, "Home", "EscolhaMoeda",
                     "Home", "Perfil",
                     id="escolha-moeda-para-perfil"),
    ],
)
@pytest.mark.official_db_risks_to_be_modified
def test_escape_com_login(harness, assure_account_exists, login,
                          abrir, origem, origem_aux, destino,
                          destino_aux):
    """
    Objetivo: com login, Escape na página indicada pelo caso
    exibe exatamente a página de destino indicada pelo caso, com
    exatamente a página auxiliar de destino indicada pelo caso.
    Na página Home, Escape não tem destino mapeado e a página
    Home continua exibida. Nas páginas auxiliares Perfil e
    InsercaoCotacoesManuais, Escape fecha a página auxiliar e
    volta para a página principal que estava embaixo. Nas
    páginas auxiliares derivadas do Perfil, Escape volta para a
    página auxiliar Perfil.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Cada caso parte da Home.
    - Bancos/Registros têm banco Bradesco, corretora XP com PETR4 e
      corretora Binance cadastrados.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Seed mínimo pela helper nesses casos.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Alguns casos cadastram banco/corretora/ativo nela, sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Abrir a página de origem indicada pelo caso.
    2. Pressionar Escape. A página de destino e a página
       auxiliar de destino indicadas pelo caso são exibidas.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página de origem indicada pelo caso
    # </ACTION>
    # <Result> A página indicada por origem e a página auxiliar
    # indicada por origem_aux são exibidas </RESULT>
    abrir(harness)
    assert nav.page_name(window) == origem
    assert nav.aux_page_name(window) == origem_aux
    logger.info("[OK] A página indicada por origem e a página auxiliar indicada por origem_aux são exibidas.")

    # <ACTION> Pressionar Escape na página de origem </ACTION>
    # <Result> A página indicada por destino e a página auxiliar
    # indicada por destino_aux são exibidas </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape, harness.for_visual_check)
    assert nav.page_name(window) == destino
    assert nav.aux_page_name(window) == destino_aux
    logger.info(
        f"[OK] Escape com login: {origem}/{origem_aux} -> "
        f"{destino}/{destino_aux}.")


@pytest.mark.parametrize(
    "abrir,origem,destino",
    [
        pytest.param(_abrir_adicionar_corretora_bolsa,
                     "AdicionarCorretoraBolsa",
                     "EdicaoNegociacoesBolsa",
                     id="add-corretora-bolsa-para-bolsa"),
        pytest.param(_abrir_registros_bolsa, "RegistrosBolsa",
                     "EdicaoNegociacoesBolsa",
                     id="registros-bolsa-para-bolsa"),
        pytest.param(_abrir_adicionar_novo_ativo,
                     "AdicionarNovoAtivo", "RegistrosBolsa",
                     id="add-ativo-para-registros-bolsa"),
        pytest.param(_abrir_nova_operacao_bolsa,
                     "InformarNovaOperacaoBolsa", "RegistrosBolsa",
                     id="nova-operacao-bolsa-para-registros"),
        pytest.param(_abrir_adicionar_novo_banco,
                     "AdicionarNovoBanco",
                     "EditacaoContasCorrentesBancos",
                     id="add-banco-para-bancos"),
        pytest.param(_abrir_adicionar_corretora_cripto,
                     "AdicionarCorretoraCripto",
                     "EdicaoNegociacoesCripto",
                     id="add-corretora-cripto-para-cripto"),
        pytest.param(_abrir_registros_cripto, "RegistrosCripto",
                     "EdicaoNegociacoesCripto",
                     id="registros-cripto-para-cripto"),
        pytest.param(_abrir_nova_operacao_cripto,
                     "InformarNovaOperacaoCripto",
                     "RegistrosCripto",
                     id="nova-operacao-cripto-para-registros"),
    ],
)
@pytest.mark.official_db_risks_to_be_modified
def test_escape_subpaginas(harness, assure_account_exists, login,
                           abrir, origem, destino):
    """
    Objetivo: nas subpáginas de Bolsa, de Bancos e de
    Criptomoedas, Escape na página indicada pelo caso exibe
    exatamente a página de destino indicada pelo caso, que é a
    página mãe da subpágina. Um caso por ramo do Escape: as
    páginas irmãs do mesmo ramo compartilham o destino e estão
    listadas em NOTES.md.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.
    - Cada caso tem cadastro mínimo conforme a subpágina: corretora XP
      com PETR4, corretora Binance ou banco Bradesco.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Seed mínimo pela helper.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e cotação reais
        podem aparecer/buscar na internet (mocks próprios do teste
        continuam).
    - `--use-official-db`: não compatível.
      - Alguns casos cadastram banco/corretora/ativo nela, sem limpeza.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1. Abrir a subpágina de origem indicada pelo caso, com o
       seed mínimo de corretora, de ativo ou de banco.
    2. Pressionar Escape. A página mãe indicada pelo caso é
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a subpágina de origem indicada pelo caso
    # </ACTION>
    # <Result> A página indicada por origem é exibida </RESULT>
    abrir(harness)
    assert nav.page_name(window) == origem
    logger.info("[OK] A página indicada por origem é exibida.")

    # <ACTION> Pressionar Escape na subpágina de origem
    # </ACTION>
    # <Result> A página indicada por destino é exibida, sem
    # página auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape, harness.for_visual_check)
    assert nav.page_name(window) == destino
    assert nav.aux_page_name(window) is None
    logger.info(f"[OK] Escape subpágina: {origem} -> {destino}.")


def test_header_e_escape_cabrero_sem_login(
        harness, _coletores_offline_cabrero):
    """
    Objetivo: sem login, a página Modelo Cabrero exibe só o
    botão de retorno no header, e Escape volta para a página
    AnaliseMercado.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.

    Aspectos técnicos:
    - Sem conta garantida; `Users.db` em `tests/test_output/` (sem
      `--use-official-db`); cotações substituídas (sem
      `--visual-check`).
    - Coletores de recomendação offline; análise pelo resultado
      mínimo.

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
    1. Abrir Análise do Mercado a partir da página Login e
       abrir o Modelo Cabrero. O header tem só o botão de
       retorno.
    2. Pressionar Escape. A página AnaliseMercado é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Análise do Mercado sem login e abrir o
    # Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercadoCaio é exibida e o header
    # tem só o botão de retorno </RESULT>
    _abrir_analise_mercado(harness)
    ui.go_ModeloCabrero_page(window, qtbot,
                             harness.for_visual_check)
    assert nav.page_name(window) == "AnaliseMercadoCaio"
    assert window.LoggedIn is False
    assert _header_attrs(window) == _HEADER_SO_RETURN
    logger.info("[OK] A página AnaliseMercadoCaio é exibida e o header tem só o botão de retorno.")

    # <ACTION> Pressionar Escape no Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercado é exibida </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape, harness.for_visual_check)
    assert nav.page_name(window) == "AnaliseMercado"
    logger.info("[OK] Cabrero sem login: header e Escape.")


def test_header_e_escape_cabrero_com_login(
        harness, assure_account_exists, login, _coletores_offline_cabrero):
    """
    Objetivo: com login, a página Modelo Cabrero exibe o header
    completo, e Escape volta para a página AnaliseMercado, que
    exibe só o botão de retorno no header mesmo com login. A
    origem com login é a página AnaliseMercadoDup, e o destino
    do Escape é a página AnaliseMercado.

    Condições iniciais:
    - Logado na Home (conta de teste, sem dados oficiais).
    - Internet desnecessária.

    Aspectos técnicos:
    - Conta tester por fixture (`tests/test_output/`, sem
      `--use-official-db`; reutiliza/cria mínimo (criado apagado no
      teardown)); cotações substituídas (sem `--visual-check`).
    - Coletores de recomendação offline; análise pelo resultado
      mínimo.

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
    1. Abrir Análise do Mercado a partir da página Home e abrir
       o Modelo Cabrero. O header é o header completo.
    2. Pressionar Escape. A página AnaliseMercado é exibida e o
       header tem só o botão de retorno.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Análise do Mercado com login e abrir o
    # Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercadoCaio é exibida e o header
    # é o header completo </RESULT>
    _abrir_mercado_dup(harness)
    ui.go_ModeloCabrero_page(window, qtbot,
                             harness.for_visual_check)
    assert nav.page_name(window) == "AnaliseMercadoCaio"
    assert window.LoggedIn is True
    assert _header_attrs(window) == _HEADER_COMPLETO
    logger.info("[OK] A página AnaliseMercadoCaio é exibida e o header é o header completo.")

    # <ACTION> Pressionar Escape no Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercado é exibida e o header tem
    # só o botão de retorno, mesmo com login </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape, harness.for_visual_check)
    assert nav.page_name(window) == "AnaliseMercado"
    assert _header_attrs(window) == _HEADER_SO_RETURN
    logger.info("[OK] Cabrero com login: header e Escape.")


# --- Botão voltar do mouse (botão 4) ---

def test_botao_voltar_mouse_com_return_disponivel(harness):
    """
    Objetivo: sem login, pressionar o botão voltar do mouse
    (botão 4) sobre um campo da página AuxilioSenha executa o
    botão Return do header e exibe a página Login.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.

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
    1. Abrir a página AuxilioSenha a partir da página Login.
    2. Pressionar o botão voltar do mouse sobre o campo de
       e-mail ou usuário. A página Login é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página AuxilioSenha </ACTION>
    # <Result> A página AuxilioSenha é exibida, com o botão
    # Return no header </RESULT>
    _abrir_auxilio_senha(harness)
    assert nav.page_name(window) == "AuxilioSenha"
    assert _header_attrs(window) == _HEADER_SO_RETURN
    logger.info("[OK] A página AuxilioSenha é exibida.")

    # <ACTION> Pressionar o botão voltar do mouse sobre o campo
    # de e-mail ou usuário </ACTION>
    # <Result> A página Login é exibida, sem página auxiliar
    # </RESULT>
    _pressionar_botao_voltar_mouse(
        window, qtbot, "TextBox_EmailOuUsuario",
        harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Botão voltar do mouse: AuxilioSenha -> Login.")


def test_botao_voltar_mouse_sem_return(harness):
    """
    Objetivo: sem login, pressionar o botão voltar do mouse
    (botão 4) na página Login, que não tem botão Return no
    header, mantém a página Login exibida.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.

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
    1. Conferir a página Login exibida, sem header.
    2. Pressionar o botão voltar do mouse sobre o campo do nome
       de usuário. A página Login continua exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Conferir a página inicial </ACTION>
    # <Result> A página Login é exibida, sem header </RESULT>
    assert nav.page_name(window) == "Login"
    assert _header_attrs(window) == _HEADER_VAZIO
    logger.info("[OK] A página Login é exibida, sem header.")

    # <ACTION> Pressionar o botão voltar do mouse sobre o campo
    # do nome de usuário </ACTION>
    # <Result> A página Login continua exibida, sem página
    # auxiliar </RESULT>
    _pressionar_botao_voltar_mouse(
        window, qtbot, "TextBox_NomeDeUsuario",
        harness.for_visual_check)
    assert nav.page_name(window) == "Login"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Botão voltar do mouse sem Return: fica no Login.")


def test_botao_voltar_mouse_com_return_desabilitado(harness):
    """
    Objetivo: sem login, com o botão Return do header
    desabilitado na página AuxilioSenha, pressionar o botão
    voltar do mouse (botão 4) mantém a página AuxilioSenha
    exibida.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.

    Aspectos técnicos:
    - Sem conta garantida; `Users.db` em `tests/test_output/` (sem
      `--use-official-db`); cotações substituídas (sem
      `--visual-check`).
    - O botão Return é desabilitado pela helper do teste.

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
    1. Abrir a página AuxilioSenha e desabilitar o botão Return.
    2. Pressionar o botão voltar do mouse sobre o campo de
       e-mail ou usuário. A página AuxilioSenha continua
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página AuxilioSenha e desabilitar o botão
    # Return </ACTION>
    # <Result> A página AuxilioSenha é exibida e o botão Return
    # está desabilitado </RESULT>
    _abrir_auxilio_senha(harness)
    _desativar_botao_return(window)
    assert nav.page_name(window) == "AuxilioSenha"
    assert window.Button_Return.isEnabled() is False
    logger.info("[OK] AuxilioSenha com Return desabilitado.")

    # <ACTION> Pressionar o botão voltar do mouse sobre o campo
    # de e-mail ou usuário </ACTION>
    # <Result> A página AuxilioSenha continua exibida, sem
    # página auxiliar </RESULT>
    _pressionar_botao_voltar_mouse(
        window, qtbot, "TextBox_EmailOuUsuario",
        harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Botão voltar do mouse com Return desabilitado.")


def test_botao_avancar_mouse_nao_volta(harness):
    """
    Objetivo: sem login, pressionar o botão avançar do mouse
    (botão 5) na página AuxilioSenha mantém a página
    AuxilioSenha exibida; só o botão voltar executa o Return.

    Condições iniciais:
    - Sem login, na página de login.
    - Sem dados oficiais.
    - Internet desnecessária.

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
    1. Abrir a página AuxilioSenha a partir da página Login.
    2. Pressionar o botão avançar do mouse sobre o campo de
       e-mail ou usuário. A página AuxilioSenha continua
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir a página AuxilioSenha </ACTION>
    # <Result> A página AuxilioSenha é exibida, com o botão
    # Return no header </RESULT>
    _abrir_auxilio_senha(harness)
    assert nav.page_name(window) == "AuxilioSenha"
    assert _header_attrs(window) == _HEADER_SO_RETURN
    logger.info("[OK] A página AuxilioSenha é exibida.")

    # <ACTION> Pressionar o botão avançar do mouse sobre o campo
    # de e-mail ou usuário </ACTION>
    # <Result> A página AuxilioSenha continua exibida, sem
    # página auxiliar </RESULT>
    _pressionar_botao_avancar_mouse(
        window, qtbot, "TextBox_EmailOuUsuario",
        harness.for_visual_check)
    assert nav.page_name(window) == "AuxilioSenha"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Botão avançar do mouse não volta.")
