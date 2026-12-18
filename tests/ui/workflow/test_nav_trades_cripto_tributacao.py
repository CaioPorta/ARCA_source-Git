# -*- coding: utf-8 -*-
"""Navegação: Negociações -> Criptomoedas e Tributação.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página/popup esperado. Seed mínimo só para habilitar botões;
nenhum caso funcional de inserir/alterar/remover é assertado.
Export do IR é cancelado no diálogo de ano.
"""
from PyQt5.QtWidgets import QInputDialog

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def test_cripto_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: com corretora cripto, subpáginas abrem e voltam;
    deletar é cancelado; toggles/infos da nova operação respondem.

    Main test steps:
    1. Seed corretora, Home -> Negociações -> Criptomoedas.
    2. Adicionar/renomear corretora e voltar; deletar cancelado.
    3. Registros: nova operação (toggles/infos), alterar, deletar
       cancelado.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")

    # <Action> Home -> Negociações -> Criptomoedas </Action>
    # <Result> Página EdicaoNegociacoesCripto </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)

    # <Action> Abrir Adicionar corretora e voltar </Action>
    # <Result> AdicionarCorretoraCripto abre e retorna </Result>
    assert nav.is_clickable(window, "Button_AddCorretora")
    nav.click(window, qtbot, "Button_AddCorretora")
    assert nav.page_name(window) == "AdicionarCorretoraCripto"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Abrir Renomear corretora e voltar </Action>
    # <Result> RenomearCorretoraCripto abre e retorna </Result>
    if nav.is_clickable(window, "Button_RenameCorretora"):
        nav.click(window, qtbot, "Button_RenameCorretora")
        assert nav.page_name(window) == "RenomearCorretoraCripto"
        nav.click_return(window, qtbot)
        assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Clicar Deletar corretora (diálogo cancelado) </Action>
    # <Result> Continua em Criptomoedas, corretora intacta </Result>
    if nav.is_clickable(window, "Button_DeleteCorretora"):
        nav.click(window, qtbot, "Button_DeleteCorretora")
        assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Abrir Registros </Action>
    # <Result> Página RegistrosCripto </Result>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas")
    nav.click(window, qtbot, "Button_AlterarOPCriptomoedas")
    assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Nova operação; toggles e infos; voltar </Action>
    # <Result> InformarNovaOperacaoCripto responde e retorna </Result>
    assert nav.is_clickable(window, "Button_AddOperacao")
    nav.click(window, qtbot, "Button_AddOperacao")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"
    for attr in ("Button_Compra", "Button_Venda", "Button_Deposito",
                 "Button_Saque", "Button_Drop", "Button_Burn",
                 "Button_Stake", "Button_Unstake", "Button_Hold",
                 "Button_Unhold", "Button_LimparCampos"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == \
                "InformarNovaOperacaoCripto", attr
    for attr in ("Button_Info3", "Button_Info8", "Button_Info9",
                 "Button_Info10", "Button_Info11", "Button_Info12",
                 "Button_Info13", "Button_Info14", "Button_Info15"):
        if nav.is_clickable(window, attr):
            antes = len(popups)
            nav.click(window, qtbot, attr)
            assert len(popups) > antes, f"Popup {attr} não abriu"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Alterar operação e voltar </Action>
    # <Result> AlterarOperacaoCripto abre e retorna </Result>
    if nav.is_clickable(window, "Button_AlterarOperacao"):
        nav.click(window, qtbot, "Button_AlterarOperacao")
        assert nav.page_name(window) == "AlterarOperacaoCripto"
        nav.click_return(window, qtbot)
        assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Deletar operação e cancelar </Action>
    # <Result> DeletarOperacaoCripto abre, cancelar retorna </Result>
    if nav.is_clickable(window, "Button_DeletarOperacao"):
        nav.click(window, qtbot, "Button_DeletarOperacao")
        assert nav.page_name(window) == "DeletarOperacaoCripto"
        assert nav.is_clickable(window, "Button_Cancelar")
        nav.click(window, qtbot, "Button_Cancelar")
        assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Subpáginas Cripto sem crash.")


def test_tributacao_elementos(harness, assure_account_exists, login,
                              monkeypatch):
    """
    Objetivo: toggles DT/ST e Cripto/B3 ciclam sem crashar;
    exportar IR cancelado no ano não gera nada nem sai da página;
    cotações manuais pelo header abre e volta.

    Main test steps:
    1. Home -> Tributação.
    2. Clicar DT/ST e Cripto/B3: continua em Tributação.
    3. Exportar IR cancelado: continua em Tributação.
    4. Cotações manuais (header) e voltar; voltar à Home.
    """
    window, qtbot = harness.window, harness.qtbot
    monkeypatch.setattr(
        QInputDialog, "getItem",
        staticmethod(lambda *a, **k: ("", False)))

    # <Action> Home -> Tributação </Action>
    # <Result> Página Tributacao </Result>
    ui.go_Tributacao_page(window, qtbot, harness.for_visual_check)

    # <Action> Clicar toggles DT/ST e Cripto/B3 </Action>
    # <Result> Tabelas reciclam, continua em Tributação </Result>
    for attr in ("Button_DTeST", "Button_CriptoeB3"):
        if nav.is_clickable(window, attr):
            for _ in range(3):
                nav.click(window, qtbot, attr)
                assert nav.page_name(window) == "Tributacao", attr

    # <Action> Clicar Exportar IR e cancelar no ano </Action>
    # <Result> Continua em Tributação, nada gerado </Result>
    if nav.is_clickable(window, "Button_RegistrarMudancas"):
        nav.click(window, qtbot, "Button_RegistrarMudancas")
        assert nav.page_name(window) == "Tributacao"

    # <Action> Abrir cotações manuais pelo header e voltar </Action>
    # <Result> Aux InsercaoCotacoesManuais abre e retorna </Result>
    if nav.is_clickable(window, "Button_AttCotacoesManuais"):
        nav.click(window, qtbot, "Button_AttCotacoesManuais")
        assert nav.aux_page_name(window) == "InsercaoCotacoesManuais"
        if nav.is_clickable(window, "Button_Voltar"):
            nav.click(window, qtbot, "Button_Voltar")
        elif nav.is_clickable(window, "Button_Pronto"):
            nav.click(window, qtbot, "Button_Pronto")
        else:
            nav.click_return(window, qtbot)
        assert nav.page_name(window) == "Tributacao"

    # <Action> Voltar </Action>
    # <Result> Página Home </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Tributação sem crash.")
