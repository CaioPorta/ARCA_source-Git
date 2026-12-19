# -*- coding: utf-8 -*-
"""Atalhos de teclado e header (cabeçalho) em todas as páginas.

Objetivo: verificar, na HMI real, os atalhos de
``HMI_Events.keyPressEvent`` (Escape, H, P, C, M, N, T, A, D) e a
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
import pandas as pd
import pytest
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication, QLineEdit

import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import core.RecomendacoesMercado as Rec
import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


# Todos os widgets que PutHeader cria, na ordem de criação. O
# header de cada página é um subconjunto ordenado desta lista.
_HEADER_ATTRS = (
    "Button_Return",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Sair",
    "Button_AttCotacoesManuais",
    "Button_AttCotacoes",
    "Button_Perfil",
    "Button_Currency",
)

# Composições exatas de header, na ordem do HBoxLayout_Header.
_HEADER_VAZIO = ()
_HEADER_SO_RETURN = ("Button_Return",)
_HEADER_HOME = (
    "Button_AttCotacoes",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Sair",
    "Button_Perfil",
)
_HEADER_COMPLETO = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Perfil",
)
_HEADER_SEM_MANUAIS = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_Perfil",
)
_HEADER_PERFIL = (
    "Button_Return",
    "Button_AttCotacoes",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Currency",
)
_HEADER_INSERCAO_MANUAIS = (
    "Button_Return",
    "Button_Home",
    "Button_ShowHideValues",
    "Label_Patrimonio",
    "TextBox_Patrimonio",
    "Label_Rendimento",
    "TextBox_Rendimento",
    "Button_AttCotacoesManuais",
    "Button_Perfil",
)


def _header_attrs(window):
    """Nomes dos atributos dos widgets do header, na ordem."""
    nomes = {id(getattr(window, nome)): nome
             for nome in _HEADER_ATTRS}
    return tuple(nomes.get(id(widget), type(widget).__name__)
                 for widget in ui.header_widgets(window))


def _pressionar(window, qtbot, tecla):
    """Enviar a tecla para a janela principal, com o foco nela.

    O foco vai para a janela antes da tecla: com o foco num campo
    de texto, a letra é digitada no campo e não chega ao
    keyPressEvent da janela, que é o comportamento verificado no
    teste de digitação em campo.
    """
    window.setFocus()
    qtbot.keyClick(window, tecla)
    QApplication.instance().processEvents()


def _seed_bolsa(window):
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios",
                              "Ações Nacionais", "Financiamento", 0.0,
                              "XP", "Bolsa")


def _seed_cripto(window):
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")


def _seed_banco(window):
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)


def _clicar(window, qtbot, attr):
    assert nav.is_clickable(window, attr), attr
    nav.click(window, qtbot, attr)


# --- Abertura de cada página, sem login ---

def _abrir_login(harness):
    pass


def _abrir_auxilio_senha(harness):
    ui.go_Esqueci_senha_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_criar_usuario(harness):
    ui.go_Criar_usuario_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_importar_usuario(harness):
    ui.go_Importar_usuario_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


def _abrir_analise_mercado(harness):
    ui.go_Analise_without_login_page(
        harness.window, harness.qtbot, harness.for_visual_check)


# --- Abertura de cada página, com login (origem: Home) ---

def _abrir_home(harness):
    pass


def _abrir_negociacoes(harness):
    ui.go_Trades_page(harness.window, harness.qtbot,
                      harness.for_visual_check)


def _abrir_arca(harness):
    ui.go_ARCA_page(harness.window, harness.qtbot,
                    harness.for_visual_check)
    harness.qtbot.wait(500)


def _abrir_desempenho(harness):
    ui.go_Desempenho_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_tributacao(harness):
    ui.go_Tributacao_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_mercado_dup(harness):
    ui.go_MercadoDup_page(harness.window, harness.qtbot,
                          harness.for_visual_check)


def _abrir_bolsa(harness):
    _abrir_negociacoes(harness)
    ui.go_Trades_Bolsa_page(harness.window, harness.qtbot,
                            harness.for_visual_check)


def _abrir_cripto(harness):
    _abrir_negociacoes(harness)
    ui.go_Trades_Criptomoedas_page(harness.window, harness.qtbot,
                                   harness.for_visual_check)


def _abrir_bancos(harness):
    _seed_banco(harness.window)
    _abrir_negociacoes(harness)
    _clicar(harness.window, harness.qtbot, "Button_Bancos")


# DEFECT-TODO (app, não harness): abrir RegistrosBolsa quebra
# sempre, com ou sem seed. CreatePage23 lê
# self.ComboBox_Corretoras e self.BolsaOuCripto, mas quem tem
# esses atributos é a janela (self.HMI); HMI_Trades_Bolsa não
# os tem nem delega para a janela. O AttributeError sai no
# slot do clique (pytest-qt: CALL ERROR, exceções capturadas
# no event loop do Qt), antes da tabela e antes do PutHeader:
# a página fica meio montada e o header exibido continua sendo
# o da página Bolsa. Todo caso que abre RegistrosBolsa leva o
# marker defect abaixo; quando o app for corrigido, o caso
# passa e o marker deve sair.
_DEFECT_REGISTROS_BOLSA = pytest.mark.defect(
    "DEFECT-TODO: RegistrosBolsa quebra ao abrir "
    "(CreatePage23: self.ComboBox_Corretoras/self.BolsaOuCripto "
    "não existem em HMI_Trades_Bolsa, são da HMI)")

# DEFECT-TODO (app, não harness): abrir RegistrosCripto
# quebra sempre, com ou sem seed. No ramo RegistrosCripto do
# CreatePage, a verificação pós-página lê BolsaOuCripto sem
# self.; como outros ramos atribuem esse nome local, ele é
# local em toda a função e esse ramo levanta
# UnboundLocalError. A página e o header já foram montados
# (CreatePage40 e PutHeader rodam antes), mas a exceção sai
# no slot do clique (pytest-qt: CALL ERROR, exceções
# capturadas no event loop do Qt). Todo caso que abre
# RegistrosCripto leva o marker defect abaixo; quando o app
# for corrigido, o caso passa e o marker deve sair.
_DEFECT_REGISTROS_CRIPTO = pytest.mark.defect(
    "DEFECT-TODO: RegistrosCripto quebra ao abrir "
    "(CreatePage: BolsaOuCripto sem self. levanta "
    "UnboundLocalError depois de CreatePage40/PutHeader)")


def _abrir_registros_bolsa(harness):
    _seed_bolsa(harness.window)
    _abrir_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AlterarOPBolsa")


def _abrir_registros_cripto(harness):
    _seed_cripto(harness.window)
    _abrir_cripto(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AlterarOPCriptomoedas")


def _abrir_perfil(harness):
    ui.go_Perfil_page(harness.window, harness.qtbot,
                      harness.for_visual_check)


def _abrir_insercao_manuais(harness):
    _abrir_arca(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AttCotacoesManuais")


def _abrir_mudar_email(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_MudarEmail")


def _abrir_mudar_senha(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_MudarSenha")


def _abrir_escolha_moeda(harness):
    _abrir_perfil(harness)
    _clicar(harness.window, harness.qtbot, "Button_Currency")


def _abrir_detalhe_arca(harness):
    _abrir_arca(harness)
    _clicar(harness.window, harness.qtbot,
            "Button_AcoesENegociosInvisivel")
    harness.qtbot.wait(300)
    # Nao clica em Button_EspecificaInvisivel: abrir o detalhe
    # pelo grafico especifico derruba o processo da suite na CI
    # neste contexto (sem report); o detalhe em si ja e coberto
    # com defect em test_arca_paginas_detalhe. Aqui fica a
    # pagina ARCA com o grafico especifico da categoria.


def _abrir_adicionar_corretora_bolsa(harness):
    _abrir_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddCorretora")


def _abrir_adicionar_novo_ativo(harness):
    _abrir_registros_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddAtivo")


def _abrir_nova_operacao_bolsa(harness):
    _abrir_registros_bolsa(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddOperacao")


def _abrir_adicionar_novo_banco(harness):
    _abrir_bancos(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddBanco")


def _abrir_adicionar_corretora_cripto(harness):
    _seed_cripto(harness.window)
    _abrir_cripto(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddCorretora")


def _abrir_nova_operacao_cripto(harness):
    _abrir_registros_cripto(harness)
    _clicar(harness.window, harness.qtbot, "Button_AddOperacao")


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
                     id="registros-bolsa",
                     marks=_DEFECT_REGISTROS_BOLSA),
        pytest.param(_abrir_registros_cripto, "RegistrosCripto",
                     None, _HEADER_SEM_MANUAIS,
                     id="registros-cripto",
                     marks=_DEFECT_REGISTROS_CRIPTO),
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
    _pressionar(window, qtbot, Qt.Key_H)
    assert window.ShowValues is False
    assert window.TextBox_Patrimonio.echoMode() == \
        QLineEdit.Password
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar H de novo na página Home </ACTION>
    # <Result> Os valores voltam a ficar mostrados, o campo de
    # patrimônio volta ao modo normal e a página Home continua
    # exibida </RESULT>
    _pressionar(window, qtbot, Qt.Key_H)
    assert window.ShowValues is True
    assert window.TextBox_Patrimonio.echoMode() == QLineEdit.Normal
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho H mostra e oculta valores.")


def test_atalho_p_abre_perfil(harness, assure_account_exists,
                              login):
    """
    Objetivo: a tecla P abre a página auxiliar Perfil a partir
    da página Home.

    Main test steps:
    1. Pressionar P na página Home. A página auxiliar Perfil é
       exibida sobre a página Home.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar P na página Home </ACTION>
    # <Result> A página auxiliar Perfil é exibida e a página
    # principal continua sendo a página Home </RESULT>
    _pressionar(window, qtbot, Qt.Key_P)
    assert nav.aux_page_name(window) == "Perfil"
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho P abre o Perfil.")


def test_atalho_c_abre_insercao_cotacoes_manuais(
        harness, assure_account_exists, login):
    """
    Objetivo: a tecla C abre a página auxiliar de inserção de
    cotações manuais a partir da página Home.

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
    _pressionar(window, qtbot, Qt.Key_C)
    assert nav.aux_page_name(window) == "InsercaoCotacoesManuais"
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Atalho C abre as cotações manuais.")


def test_atalho_m_volta_para_home(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla M volta para a página Home a partir do
    hub ARCA.

    Main test steps:
    1. Abrir o hub ARCA a partir da página Home.
    2. Pressionar M no hub ARCA. A página Home é exibida.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir o hub ARCA a partir da página Home </ACTION>
    # <Result> A página ARCA é exibida </RESULT>
    _abrir_arca(harness)
    assert nav.page_name(window) == "ARCA"

    # <ACTION> Pressionar M no hub ARCA </ACTION>
    # <Result> A página Home é exibida, sem página auxiliar
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_M)
    assert nav.page_name(window) == "Home"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho M volta para a Home.")


def test_atalho_n_abre_negociacoes(harness, assure_account_exists,
                                   login):
    """
    Objetivo: a tecla N abre a página de edição das negociações
    a partir da página Home.

    Main test steps:
    1. Pressionar N na página Home. A página EdicaoNegociacoes
       é exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar N na página Home </ACTION>
    # <Result> A página EdicaoNegociacoes é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_N)
    assert nav.page_name(window) == "EdicaoNegociacoes"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho N abre Negociações.")


def test_atalho_t_abre_tributacao(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla T abre a página Tributação a partir da
    página Home.

    Main test steps:
    1. Pressionar T na página Home. A página Tributacao é
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar T na página Home </ACTION>
    # <Result> A página Tributacao é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_T)
    assert nav.page_name(window) == "Tributacao"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho T abre Tributação.")


def test_atalho_a_abre_arca(harness, assure_account_exists, login):
    """
    Objetivo: a tecla A abre o hub ARCA a partir da página Home.

    Main test steps:
    1. Pressionar A na página Home. A página ARCA é exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar A na página Home </ACTION>
    # <Result> A página ARCA é exibida, sem página auxiliar
    # </RESULT>
    _pressionar(window, qtbot, Qt.Key_A)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho A abre o hub ARCA.")


def test_atalho_d_abre_desempenho(harness, assure_account_exists,
                                  login):
    """
    Objetivo: a tecla D abre a página Desempenho a partir da
    página Home.

    Main test steps:
    1. Pressionar D na página Home. A página Desempenho é
       exibida.
    """
    window, qtbot = harness.window, harness.qtbot
    assert nav.page_name(window) == "Home"

    # <ACTION> Pressionar D na página Home </ACTION>
    # <Result> A página Desempenho é exibida, sem página
    # auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_D)
    assert nav.page_name(window) == "Desempenho"
    assert nav.aux_page_name(window) is None
    logger.info("[OK] Atalho D abre Desempenho.")


def test_atalho_h_sem_login_alterna_valores(harness):
    """
    Objetivo: sem login, na página Login, a tecla H alterna
    mostrar e ocultar valores sem trocar de página. O atalho
    não tem guarda de login no keyPressEvent.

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
    _pressionar(window, qtbot, Qt.Key_H)
    assert window.ShowValues is False
    assert nav.page_name(window) == "Login"
    logger.info("[OK] Atalho H sem login alterna valores.")


def test_letra_digitada_em_campo_nao_navega(
        harness, assure_account_exists, login):
    """
    Objetivo: com o foco num campo de texto, a tecla P é
    digitada no campo e não abre a página auxiliar Perfil.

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

    # <ACTION> Colocar o foco no campo do nome da nova corretora
    # e pressionar P </ACTION>
    # <Result> A letra p entra no campo, a página
    # AdicionarCorretoraBolsa continua exibida e nenhuma página
    # auxiliar é exibida </RESULT>
    window.TextBox_NovaCorretora.setFocus()
    qtbot.keyClick(window.TextBox_NovaCorretora, Qt.Key_P)
    QApplication.instance().processEvents()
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

    # <ACTION> Pressionar Escape na página de origem </ACTION>
    # <Result> A página indicada por destino é exibida, sem
    # página auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape)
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

    # <ACTION> Pressionar Escape na página de origem </ACTION>
    # <Result> A página indicada por destino e a página auxiliar
    # indicada por destino_aux são exibidas </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape)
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
                     id="registros-bolsa-para-bolsa",
                     marks=_DEFECT_REGISTROS_BOLSA),
        pytest.param(_abrir_adicionar_novo_ativo,
                     "AdicionarNovoAtivo", "RegistrosBolsa",
                     id="add-ativo-para-registros-bolsa",
                     marks=_DEFECT_REGISTROS_BOLSA),
        pytest.param(_abrir_nova_operacao_bolsa,
                     "InformarNovaOperacaoBolsa", "RegistrosBolsa",
                     id="nova-operacao-bolsa-para-registros",
                     marks=_DEFECT_REGISTROS_BOLSA),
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
                     id="registros-cripto-para-cripto",
                     marks=_DEFECT_REGISTROS_CRIPTO),
        pytest.param(_abrir_nova_operacao_cripto,
                     "InformarNovaOperacaoCripto",
                     "RegistrosCripto",
                     id="nova-operacao-cripto-para-registros",
                     marks=_DEFECT_REGISTROS_CRIPTO),
    ],
)
def test_escape_subpaginas(harness, assure_account_exists, login,
                           abrir, origem, destino):
    """
    Objetivo: nas subpáginas de Bolsa, de Bancos e de
    Criptomoedas, Escape na página indicada pelo caso exibe
    exatamente a página de destino indicada pelo caso, que é a
    página mãe da subpágina. Um caso por ramo do Escape: as
    páginas irmãs do mesmo ramo compartilham o destino e estão
    listadas em NOTES.md.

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

    # <ACTION> Pressionar Escape na subpágina de origem
    # </ACTION>
    # <Result> A página indicada por destino é exibida, sem
    # página auxiliar </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape)
    assert nav.page_name(window) == destino
    assert nav.aux_page_name(window) is None
    logger.info(f"[OK] Escape subpágina: {origem} -> {destino}.")


# --- Modelo Cabrero: o único header que depende de LoggedIn ---

@pytest.fixture
def _coletores_offline(monkeypatch):
    """Sem rede de verdade ao abrir a página Modelo Cabrero.

    Abrir a página dispara a coleta de recomendações em thread;
    com os coletores offline e a análise substituída por um
    resultado mínimo, o que se exercita é só o header e o
    Escape, como em test_modelo_cabrero.py.
    """
    def offline():
        raise Rec.ErroFonte("sem internet (teste)")

    for fonte in Rec.FONTES:
        monkeypatch.setitem(Rec.COLETORES, fonte, offline)
    monkeypatch.setattr(AnaliseMercadoCaio, "analisar",
                        _resultado_minimo)


def _resultado_minimo(defasagem=-1, dados_brutos=None, **_kwargs):
    indice = pd.date_range("2020-01-01", periods=24, freq="MS")
    dados = pd.DataFrame(
        {
            "z_derivada": [0.1 * (i % 5 - 2) for i in range(24)],
            "z_ibov": [0.1 * (2 - i % 5) for i in range(24)],
        },
        index=indice,
    )
    return {
        "dados": dados,
        "dados_brutos": dados_brutos,
        "defasagem": defasagem,
        "mm_otima": 8,
        "r_otimo": -0.5,
    }


def test_header_e_escape_cabrero_sem_login(
        harness, _coletores_offline):
    """
    Objetivo: sem login, a página Modelo Cabrero exibe só o
    botão de retorno no header, e Escape volta para a página
    AnaliseMercado.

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

    # <ACTION> Pressionar Escape no Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercado é exibida </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape)
    assert nav.page_name(window) == "AnaliseMercado"
    logger.info("[OK] Cabrero sem login: header e Escape.")


def test_header_e_escape_cabrero_com_login(
        harness, assure_account_exists, login, _coletores_offline):
    """
    Objetivo: com login, a página Modelo Cabrero exibe o header
    completo, e Escape volta para a página AnaliseMercado, que
    exibe só o botão de retorno no header mesmo com login. A
    origem com login é a página AnaliseMercadoDup, e o destino
    do Escape é a página AnaliseMercado.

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

    # <ACTION> Pressionar Escape no Modelo Cabrero </ACTION>
    # <Result> A página AnaliseMercado é exibida e o header tem
    # só o botão de retorno, mesmo com login </RESULT>
    _pressionar(window, qtbot, Qt.Key_Escape)
    assert nav.page_name(window) == "AnaliseMercado"
    assert _header_attrs(window) == _HEADER_SO_RETURN
    logger.info("[OK] Cabrero com login: header e Escape.")
