# -*- coding: utf-8 -*-
"""Navegação: Negociações, depois Bolsa e Bancos.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página esperada ou ao popup esperado. Seed mínimo via DBManager
só para habilitar os botões de corretora, os botões de ativo e os
botões de banco. Nenhum caso funcional de inserção é assertado.
Nenhum caso funcional de alteração é assertado. Nenhum caso
funcional de remoção é assertado. As páginas de submit são
abertas e abandonadas pelo botão de retorno de cada página. Os
diálogos destrutivos são cancelados.
"""
import pytest

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger


def _seed_bolsa(window):
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios",
                              "Ações Nacionais", "Financiamento", 0.0,
                              "XP", "Bolsa")


def test_bolsa_sem_corretora_botoes_desabilitados(
        harness, assure_account_exists, login):
    """
    Objetivo: sem corretora, só Adicionar corretora está
    habilitado na página Bolsa; os demais destinos estão
    desabilitados.

    Main test steps:
    1. Home, depois Negociações, depois Bolsa.
    2. Conferir o combo de corretoras vazio.
    3. Conferir Adicionar corretora habilitado.
    4. Conferir Deletar corretora desabilitado.
    5. Conferir Renomear corretora desabilitado.
    6. Conferir Registros desabilitado.
    7. Conferir Depósitos e Saques desabilitado.
    8. Conferir Em conta-corrente desabilitado.
    9. Abrir Adicionar corretora.
    10. Voltar sem gravar.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home, depois Negociações, depois Bolsa </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Conferir o combo de corretoras </Action>
    # <Result> Combo vazio, sem corretora selecionada </Result>
    combo = nav.widget(window, "ComboBox_Corretoras")
    assert combo is not None
    assert combo.count() == 0
    assert combo.currentText() == ""

    # <Action> Conferir Adicionar corretora </Action>
    # <Result> Button_AddCorretora clicável </Result>
    assert nav.is_clickable(window, "Button_AddCorretora"), "Button_AddCorretora"

    # <Action> Conferir Deletar corretora, Renomear corretora,
    # Registros, Depósitos e Saques e Em conta-corrente </Action>
    # <Result> Cada um dos cinco botões não está clicável </Result>
    for attr in ("Button_DeleteCorretora", "Button_RenameCorretora",
                 "Button_AlterarOPBolsa",
                 "Button_DepositosESaquesBolsa",
                 "Button_ContaCorrenteBolsa"):
        assert not nav.is_clickable(window, attr), attr

    # <Action> Abrir Adicionar corretora </Action>
    # <Result> Página AdicionarCorretoraBolsa </Result>
    nav.click(window, qtbot, "Button_AddCorretora")
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"

    # <Action> Voltar sem gravar </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Bolsa sem corretora: estados corretos.")


@pytest.mark.defect("DEFECT-TODO: To be investigated")
def test_bolsa_com_corretora_subpaginas(harness, assure_account_exists,
                                        login, monkeypatch):
    """
    Objetivo: com corretora e com ativo, todas as subpáginas da
    Bolsa abrem e voltam; deletar é cancelado; o popup do
    calendário abre e cancela; o popup do relógio abre e cancela;
    cada botão de info abre o seu popup.

    Main test steps:
    1. Seed de corretora e seed de ativo.
    2. Home, depois Negociações, depois Bolsa.
    3. Abrir Renomear corretora e voltar.
    4. Clicar Deletar corretora com o diálogo cancelado.
    5. Abrir Registros.
    6. Alternar a apresentação de DT e de ST.
    7. Abrir Adicionar ativo e voltar.
    8. Abrir Renomear ativo e voltar.
    9. Abrir Nova operação.
    10. Clicar Compra, Venda, Desdobramento, Grupamento,
        Bonificação e Limpar campos.
    11. Clicar Info2, Info3, Info4, Info5, Info6, Info7 e Info8.
    12. Abrir o calendário e cancelar.
    13. Abrir o relógio e cancelar.
    14. Voltar a Registros.
    15. Abrir Alterar operação e voltar.
    16. Abrir Deletar operação e cancelar.
    17. Voltar à Bolsa.
    18. Abrir Depósitos e Saques.
    19. Clicar Depósito.
    20. Clicar Saque.
    21. Voltar à Bolsa pelo Button_Voltar.
    22. Abrir Saldo em conta-corrente.
    23. Voltar à Bolsa pelo Button_Voltar.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Seed de corretora e seed de ativo </Action>
    # <Result> Corretora XP e ativo PETR4 existem no banco </Result>
    _seed_bolsa(window)

    # <Action> Home, depois Negociações, depois Bolsa </Action>
    # <Result> Página EdicaoNegociacoesBolsa com corretora </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Renomear corretora </Action>
    # <Result> Página RenomearCorretoraBolsa </Result>
    assert nav.is_clickable(window, "Button_RenameCorretora"), "Button_RenameCorretora"
    nav.click(window, qtbot, "Button_RenameCorretora")
    assert nav.page_name(window) == "RenomearCorretoraBolsa"

    # <Action> Voltar de Renomear corretora </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Clicar Deletar corretora com o diálogo cancelado
    # </Action>
    # <Result> Continua na Bolsa, corretora intacta </Result>
    assert nav.is_clickable(window, "Button_DeleteCorretora"), "Button_DeleteCorretora"
    nav.click(window, qtbot, "Button_DeleteCorretora")
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Registros </Action>
    # <Result> Página RegistrosBolsa </Result>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa")
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Clicar Button_DTeST quatro vezes </Action>
    # <Result> Continua em RegistrosBolsa, sem crash </Result>
    assert nav.is_clickable(window, "Button_DTeST"), "Button_DTeST"
    nav.click(window, qtbot, "Button_DTeST")
    assert nav.page_name(window) == "RegistrosBolsa"
    nav.click(window, qtbot, "Button_DTeST")
    nav.click(window, qtbot, "Button_DTeST")
    nav.click(window, qtbot, "Button_DTeST")
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Adicionar ativo </Action>
    # <Result> Página AdicionarNovoAtivo </Result>
    assert nav.is_clickable(window, "Button_AddAtivo"), "Button_AddAtivo"
    nav.click(window, qtbot, "Button_AddAtivo")
    assert nav.page_name(window) == "AdicionarNovoAtivo"

    # <Action> Voltar de Adicionar ativo </Action>
    # <Result> Página RegistrosBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Renomear ativo </Action>
    # <Result> Página RenomearAtivo </Result>
    assert nav.is_clickable(window, "Button_RenameAtivo"), "Button_RenameAtivo"
    nav.click(window, qtbot, "Button_RenameAtivo")
    assert nav.page_name(window) == "RenomearAtivo"

    # <Action> Voltar de Renomear ativo </Action>
    # <Result> Página RegistrosBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Nova operação </Action>
    # <Result> Página InformarNovaOperacaoBolsa </Result>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    nav.click(window, qtbot, "Button_AddOperacao")
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"

    # <Action> Clicar Compra, Venda, Desdobramento, Grupamento,
    # Bonificação e Limpar campos </Action>
    # <Result> Cada clique continua em InformarNovaOperacaoBolsa
    # </Result>
    for attr in ("Button_Compra", "Button_Venda",
                 "Button_Desdobramento", "Button_Grupamento",
                 "Button_Bonificacao", "Button_LimparCampos"):
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr)
        assert nav.page_name(window) == "InformarNovaOperacaoBolsa", attr

    # <Action> Clicar Info2, Info3, Info4, Info5, Info6, Info7 e
    # Info8 </Action>
    # <Result> Cada clique abre um popup </Result>
    for attr in ("Button_Info2", "Button_Info3", "Button_Info4",
                 "Button_Info5", "Button_Info6", "Button_Info7",
                 "Button_Info8"):
        assert nav.is_clickable(window, attr), attr
        antes = len(popups)
        nav.click(window, qtbot, attr)
        assert len(popups) > antes, f"Popup {attr} não abriu"

    # <Action> Abrir o calendário e cancelar o popup </Action>
    # <Result> Popup do calendário abre e fecha </Result>
    assert nav.is_clickable(window, "Button_Calendario"), "Button_Calendario"
    nav.click(window, qtbot, "Button_Calendario")
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Calendario não abriu"
    nav.close_popup_button(popup, qtbot)
    qtbot.wait(300)

    # <Action> Abrir o relógio e cancelar o popup </Action>
    # <Result> Popup do relógio abre e fecha </Result>
    assert nav.is_clickable(window, "Button_Relogio"), "Button_Relogio"
    nav.click(window, qtbot, "Button_Relogio")
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Relogio não abriu"
    nav.close_popup_button(popup, qtbot)
    qtbot.wait(300)

    # <Action> Voltar de Nova operação </Action>
    # <Result> Página RegistrosBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Alterar operação </Action>
    # <Result> Página AlterarOperacoesBolsa </Result>
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    nav.click(window, qtbot, "Button_AlterarOperacao")
    assert nav.page_name(window) == "AlterarOperacoesBolsa"

    # <Action> Voltar de Alterar operação </Action>
    # <Result> Página RegistrosBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Deletar operação </Action>
    # <Result> Página DeletarOperacoesBolsa </Result>
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    nav.click(window, qtbot, "Button_DeletarOperacao")
    assert nav.page_name(window) == "DeletarOperacoesBolsa"

    # <Action> Cancelar Deletar operação </Action>
    # <Result> Página RegistrosBolsa </Result>
    assert nav.is_clickable(window, "Button_Cancelar"), "Button_Cancelar"
    nav.click(window, qtbot, "Button_Cancelar")
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Voltar de Registros </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Depósitos e Saques </Action>
    # <Result> Página InformarDepositosSaqBolsa </Result>
    assert nav.is_clickable(window, "Button_DepositosESaquesBolsa"), "Button_DepositosESaquesBolsa"
    nav.click(window, qtbot, "Button_DepositosESaquesBolsa")
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"

    # <Action> Clicar Depósito </Action>
    # <Result> Continua em InformarDepositosSaqBolsa </Result>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    nav.click(window, qtbot, "Button_Deposito")
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"

    # <Action> Clicar Saque </Action>
    # <Result> Continua em InformarDepositosSaqBolsa </Result>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    nav.click(window, qtbot, "Button_Saque")
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"

    # <Action> Clicar Button_Voltar, com o rótulo Voltar </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar")
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Saldo em conta-corrente </Action>
    # <Result> Página SaldoContaCorrenteBolsa </Result>
    assert nav.is_clickable(window, "Button_ContaCorrenteBolsa"), "Button_ContaCorrenteBolsa"
    nav.click(window, qtbot, "Button_ContaCorrenteBolsa")
    assert nav.page_name(window) == "SaldoContaCorrenteBolsa"

    # <Action> Clicar Button_Voltar, com o rótulo Deixar como está
    # </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar")
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Subpáginas Bolsa sem crash.")


def test_bancos_com_banco_subpaginas(harness, assure_account_exists,
                                     login, monkeypatch):
    """
    Objetivo: com banco, a página Bancos e as subpáginas abrem e
    voltam; deletar banco é cancelado sem destruir nada.

    Main test steps:
    1. Seed de banco.
    2. Home, depois Negociações, depois Bancos.
    3. Abrir Adicionar banco e voltar.
    4. Abrir Renomear banco e voltar.
    5. Clicar Deletar banco com o diálogo cancelado.
    """
    nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <Action> Seed de banco </Action>
    # <Result> Banco Bradesco existe no banco de dados </Result>
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)

    # <Action> Home, depois Negociações, depois Bancos </Action>
    # <Result> Página EditacaoContasCorrentesBancos </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bancos"), "Button_Bancos"
    nav.click(window, qtbot, "Button_Bancos")
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Abrir Adicionar banco </Action>
    # <Result> Página AdicionarNovoBanco </Result>
    assert nav.is_clickable(window, "Button_AddBanco"), "Button_AddBanco"
    nav.click(window, qtbot, "Button_AddBanco")
    assert nav.page_name(window) == "AdicionarNovoBanco"

    # <Action> Voltar de Adicionar banco </Action>
    # <Result> Página EditacaoContasCorrentesBancos </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Abrir Renomear banco </Action>
    # <Result> Página RenomearBanco </Result>
    assert nav.is_clickable(window, "Button_RenameBanco"), "Button_RenameBanco"
    nav.click(window, qtbot, "Button_RenameBanco")
    assert nav.page_name(window) == "RenomearBanco"

    # <Action> Voltar de Renomear banco </Action>
    # <Result> Página EditacaoContasCorrentesBancos </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Clicar Deletar banco com o diálogo cancelado
    # </Action>
    # <Result> Continua em Bancos, banco intacto </Result>
    assert nav.is_clickable(window, "Button_DeleteBanco"), "Button_DeleteBanco"
    nav.click(window, qtbot, "Button_DeleteBanco")
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Bancos e subpáginas sem crash.")
