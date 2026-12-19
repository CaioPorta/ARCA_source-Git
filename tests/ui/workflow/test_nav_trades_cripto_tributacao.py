# -*- coding: utf-8 -*-
"""Navegação: Negociações, depois Criptomoedas. Depois Tributação.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página esperada ou ao popup esperado. Seed mínimo só para
habilitar botões. Nenhum caso funcional de inserção é assertado.
Nenhum caso funcional de alteração é assertado. Nenhum caso
funcional de remoção é assertado. O export do IR é cancelado no
diálogo de ano.
"""
from PyQt5.QtWidgets import QInputDialog
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def test_cripto_subpaginas_case_1(harness, assure_account_exists,
                                  login, monkeypatch):
    """
    Objetivo: com corretora cripto semeada, Adicionar corretora
    abre e volta, Renomear corretora abre e volta e Deletar
    corretora é cancelado sem sair de Criptomoedas.

    Main test steps:
    1. Seed da corretora Binance.
    2. Home, depois Negociações, depois Criptomoedas.
    3. Abrir Adicionar corretora.
    4. Voltar de Adicionar corretora.
    5. Abrir Renomear corretora.
    6. Voltar de Renomear corretora.
    7. Clicar Deletar corretora com o diálogo cancelado.
    """
    nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Seed da corretora Binance </Action>
    # <Result> Corretora Binance existe no banco de dados </Result>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")

    # <Action> Home, depois Negociações, depois Criptomoedas </Action>
    # <Result> Página EdicaoNegociacoesCripto </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Abrir Adicionar corretora </Action>
    # <Result> Página AdicionarCorretoraCripto </Result>
    assert nav.is_clickable(window, "Button_AddCorretora"), "Button_AddCorretora"
    nav.click(window, qtbot, "Button_AddCorretora")
    assert nav.page_name(window) == "AdicionarCorretoraCripto"

    # <Action> Voltar de Adicionar corretora </Action>
    # <Result> Página EdicaoNegociacoesCripto </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Abrir Renomear corretora </Action>
    # <Result> Página RenomearCorretoraCripto </Result>
    assert nav.is_clickable(window, "Button_RenameCorretora"), "Button_RenameCorretora"
    nav.click(window, qtbot, "Button_RenameCorretora")
    assert nav.page_name(window) == "RenomearCorretoraCripto"

    # <Action> Voltar de Renomear corretora </Action>
    # <Result> Página EdicaoNegociacoesCripto </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Clicar Deletar corretora com o diálogo cancelado </Action>
    # <Result> Continua na página EdicaoNegociacoesCripto </Result>
    assert nav.is_clickable(window, "Button_DeleteCorretora"), "Button_DeleteCorretora"
    nav.click(window, qtbot, "Button_DeleteCorretora")
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"
    logger.info("[OK] Cripto case 1 sem crash.")


@pytest.mark.defect("DEFECT-TODO: To be investigated")
def test_cripto_subpaginas_case_2(harness, assure_account_exists,
                                  login, monkeypatch):
    """
    Objetivo: com corretora cripto semeada, Registros abre, Nova
    operação abre, cada botão de tipo de operação responde sem
    sair da página, cada botão de info abre o seu popup, Alterar
    operação abre e volta e Deletar operação abre e é cancelado.

    Main test steps:
    1. Seed da corretora Binance.
    2. Home, depois Negociações, depois Criptomoedas.
    3. Abrir Registros.
    4. Abrir Nova operação.
    5. Clicar Compra na nova operação.
    6. Clicar Venda na nova operação.
    7. Clicar Depósito na nova operação.
    8. Clicar Saque na nova operação.
    9. Clicar Drop na nova operação.
    10. Clicar Burn na nova operação.
    11. Clicar Stake na nova operação.
    12. Clicar Unstake na nova operação.
    13. Clicar Hold na nova operação.
    14. Clicar Unhold na nova operação.
    15. Clicar Limpar campos na nova operação.
    16. Clicar Button_Info3 na nova operação.
    17. Clicar Button_Info8 na nova operação.
    18. Clicar Button_Info9 na nova operação.
    19. Clicar Button_Info10 na nova operação.
    20. Clicar Button_Info11 na nova operação.
    21. Clicar Button_Info12 na nova operação.
    22. Clicar Button_Info13 na nova operação.
    23. Clicar Button_Info14 na nova operação.
    24. Clicar Button_Info15 na nova operação.
    25. Voltar de Nova operação para Registros.
    26. Abrir Alterar operação.
    27. Voltar de Alterar operação para Registros.
    28. Abrir Deletar operação.
    29. Cancelar Deletar operação e voltar para Registros.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Seed da corretora Binance </Action>
    # <Result> Corretora Binance existe no banco de dados </Result>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")

    # <Action> Home, depois Negociações, depois Criptomoedas </Action>
    # <Result> Página EdicaoNegociacoesCripto </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesCripto"

    # <Action> Abrir Registros </Action>
    # <Result> Página RegistrosCripto </Result>
    assert nav.is_clickable(window, "Button_AlterarOPCriptomoedas"), "Button_AlterarOPCriptomoedas"
    nav.click(window, qtbot, "Button_AlterarOPCriptomoedas")
    assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Nova operação </Action>
    # <Result> Página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    nav.click(window, qtbot, "Button_AddOperacao")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Compra na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Compra"), "Button_Compra"
    nav.click(window, qtbot, "Button_Compra")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Venda na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Venda"), "Button_Venda"
    nav.click(window, qtbot, "Button_Venda")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Depósito na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    nav.click(window, qtbot, "Button_Deposito")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Saque na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    nav.click(window, qtbot, "Button_Saque")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Drop na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Drop"), "Button_Drop"
    nav.click(window, qtbot, "Button_Drop")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Burn na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Burn"), "Button_Burn"
    nav.click(window, qtbot, "Button_Burn")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Stake na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Stake"), "Button_Stake"
    nav.click(window, qtbot, "Button_Stake")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Unstake na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Unstake"), "Button_Unstake"
    nav.click(window, qtbot, "Button_Unstake")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Hold na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Hold"), "Button_Hold"
    nav.click(window, qtbot, "Button_Hold")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Unhold na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_Unhold"), "Button_Unhold"
    nav.click(window, qtbot, "Button_Unhold")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Limpar campos na nova operação </Action>
    # <Result> Continua na página InformarNovaOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_LimparCampos"), "Button_LimparCampos"
    nav.click(window, qtbot, "Button_LimparCampos")
    assert nav.page_name(window) == "InformarNovaOperacaoCripto"

    # <Action> Clicar Button_Info3 na nova operação </Action>
    # <Result> Popup de Button_Info3 abre </Result>
    assert nav.is_clickable(window, "Button_Info3"), "Button_Info3"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info3")
    assert len(popups) > antes, "Popup Button_Info3 não abriu"

    # <Action> Clicar Button_Info8 na nova operação </Action>
    # <Result> Popup de Button_Info8 abre </Result>
    assert nav.is_clickable(window, "Button_Info8"), "Button_Info8"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info8")
    assert len(popups) > antes, "Popup Button_Info8 não abriu"

    # <Action> Clicar Button_Info9 na nova operação </Action>
    # <Result> Popup de Button_Info9 abre </Result>
    assert nav.is_clickable(window, "Button_Info9"), "Button_Info9"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info9")
    assert len(popups) > antes, "Popup Button_Info9 não abriu"

    # <Action> Clicar Button_Info10 na nova operação </Action>
    # <Result> Popup de Button_Info10 abre </Result>
    assert nav.is_clickable(window, "Button_Info10"), "Button_Info10"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info10")
    assert len(popups) > antes, "Popup Button_Info10 não abriu"

    # <Action> Clicar Button_Info11 na nova operação </Action>
    # <Result> Popup de Button_Info11 abre </Result>
    assert nav.is_clickable(window, "Button_Info11"), "Button_Info11"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info11")
    assert len(popups) > antes, "Popup Button_Info11 não abriu"

    # <Action> Clicar Button_Info12 na nova operação </Action>
    # <Result> Popup de Button_Info12 abre </Result>
    assert nav.is_clickable(window, "Button_Info12"), "Button_Info12"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info12")
    assert len(popups) > antes, "Popup Button_Info12 não abriu"

    # <Action> Clicar Button_Info13 na nova operação </Action>
    # <Result> Popup de Button_Info13 abre </Result>
    assert nav.is_clickable(window, "Button_Info13"), "Button_Info13"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info13")
    assert len(popups) > antes, "Popup Button_Info13 não abriu"

    # <Action> Clicar Button_Info14 na nova operação </Action>
    # <Result> Popup de Button_Info14 abre </Result>
    assert nav.is_clickable(window, "Button_Info14"), "Button_Info14"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info14")
    assert len(popups) > antes, "Popup Button_Info14 não abriu"

    # <Action> Clicar Button_Info15 na nova operação </Action>
    # <Result> Popup de Button_Info15 abre </Result>
    assert nav.is_clickable(window, "Button_Info15"), "Button_Info15"
    antes = len(popups)
    nav.click(window, qtbot, "Button_Info15")
    assert len(popups) > antes, "Popup Button_Info15 não abriu"

    # <Action> Voltar de Nova operação </Action>
    # <Result> Página RegistrosCripto </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Alterar operação </Action>
    # <Result> Página AlterarOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    nav.click(window, qtbot, "Button_AlterarOperacao")
    assert nav.page_name(window) == "AlterarOperacaoCripto"

    # <Action> Voltar de Alterar operação </Action>
    # <Result> Página RegistrosCripto </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosCripto"

    # <Action> Abrir Deletar operação </Action>
    # <Result> Página DeletarOperacaoCripto </Result>
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    nav.click(window, qtbot, "Button_DeletarOperacao")
    assert nav.page_name(window) == "DeletarOperacaoCripto"

    # <Action> Cancelar Deletar operação </Action>
    # <Result> Página RegistrosCripto </Result>
    assert nav.is_clickable(window, "Button_Cancelar"), "Button_Cancelar"
    nav.click(window, qtbot, "Button_Cancelar")
    assert nav.page_name(window) == "RegistrosCripto"
    logger.info("[OK] Cripto case 2 sem crash.")


@pytest.mark.defect("DEFECT-TODO: To be investigated")
def test_tributacao_elementos(harness, assure_account_exists, login,
                              monkeypatch):
    """
    Objetivo: o toggle Button_DTeST cicla três vezes sem crashar,
    o toggle Button_CriptoeB3 cicla três vezes sem crashar,
    Exportar IR cancelado no ano não sai da página e cotações
    manuais pelo header abre e volta pelo Button_Pronto. Neste
    teste nenhuma cotação manual é semeada, então a página
    InsercaoCotacoesManuais adiciona Button_Pronto ao layout e
    não adiciona Button_Voltar ao layout, e Button_Pronto está
    conectado para retornar à página anterior.

    Main test steps:
    1. Home, depois Tributação.
    2. Clicar o toggle Button_DTeST três vezes.
    3. Clicar o toggle Button_CriptoeB3 três vezes.
    4. Clicar Exportar IR e cancelar no ano.
    5. Abrir cotações manuais pelo header.
    6. Clicar Button_Pronto nas cotações manuais.
    7. Voltar para a Home.
    """
    window, qtbot = harness.window, harness.qtbot
    monkeypatch.setattr(
        QInputDialog, "getItem",
        staticmethod(lambda *a, **k: ("", False)))

    # <Action> Home, depois Tributação </Action>
    # <Result> Página Tributacao </Result>
    ui.go_Tributacao_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"

    # <Action> Clicar o toggle Button_DTeST três vezes </Action>
    # <Result> Cada clique continua na página Tributacao </Result>
    for _ in range(3):
        assert nav.is_clickable(window, "Button_DTeST"), "Button_DTeST"
        nav.click(window, qtbot, "Button_DTeST")
        assert nav.page_name(window) == "Tributacao"

    # <Action> Clicar o toggle Button_CriptoeB3 três vezes </Action>
    # <Result> Cada clique continua na página Tributacao </Result>
    for _ in range(3):
        assert nav.is_clickable(window, "Button_CriptoeB3"), "Button_CriptoeB3"
        nav.click(window, qtbot, "Button_CriptoeB3")
        assert nav.page_name(window) == "Tributacao"

    # <Action> Clicar Exportar IR e cancelar no ano </Action>
    # <Result> Continua na página Tributacao </Result>
    assert nav.is_clickable(window, "Button_RegistrarMudancas"), "Button_RegistrarMudancas"
    nav.click(window, qtbot, "Button_RegistrarMudancas")
    assert nav.page_name(window) == "Tributacao"

    # <Action> Abrir cotações manuais pelo header </Action>
    # <Result> Página auxiliar InsercaoCotacoesManuais </Result>
    assert nav.is_clickable(window, "Button_AttCotacoesManuais"), "Button_AttCotacoesManuais"
    nav.click(window, qtbot, "Button_AttCotacoesManuais")
    assert nav.aux_page_name(window) == "InsercaoCotacoesManuais"

    # <Action> Clicar Button_Pronto nas cotações manuais </Action>
    # <Result> Página Tributacao </Result>
    assert nav.is_clickable(window, "Button_Pronto"), "Button_Pronto"
    nav.click(window, qtbot, "Button_Pronto")
    assert nav.page_name(window) == "Tributacao"

    # <Action> Voltar de Tributação </Action>
    # <Result> Página Home </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Tributação sem crash.")

