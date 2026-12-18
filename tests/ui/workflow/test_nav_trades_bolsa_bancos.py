# -*- coding: utf-8 -*-
"""Navegação: Negociações -> Bolsa e Bancos.

Objetivo: todo elemento habilitado é clicável sem crashar e leva
à página/popup esperado. Seed mínimo via DBManager só para
habilitar os botões (corretora/ativo/banco); nenhum caso
funcional de inserir/alterar/remover é assertado — submits são
abertos e cancelados pelo Return, destrutivos são cancelados.
"""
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
    habilitado na página Bolsa; os demais destinos, desabilitados.

    Main test steps:
    1. Home -> Negociações -> Bolsa.
    2. Conferir enabled/disabled e abrir Adicionar corretora.
    3. Voltar sem gravar.
    """
    window, qtbot = harness.window, harness.qtbot

    # <Action> Home -> Negociações -> Bolsa </Action>
    # <Result> Página EdicaoNegociacoesBolsa </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)

    # <Action> Conferir estado dos botões sem corretora </Action>
    # <Result> Só Adicionar corretora habilitado </Result>
    if not (nav.widget(window, "ComboBox_Corretoras")
            and nav.widget(window, "ComboBox_Corretoras").currentText()):
        assert nav.is_clickable(window, "Button_AddCorretora")
        for attr in ("Button_DeleteCorretora", "Button_RenameCorretora",
                     "Button_AlterarOPBolsa",
                     "Button_DepositosESaquesBolsa",
                     "Button_ContaCorrenteBolsa"):
            w = nav.widget(window, attr)
            assert w is None or not w.isEnabled(), attr

    # <Action> Abrir Adicionar corretora e voltar sem gravar </Action>
    # <Result> AdicionarCorretoraBolsa abre e retorna à Bolsa </Result>
    nav.click(window, qtbot, "Button_AddCorretora")
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Bolsa sem corretora: estados corretos.")


def test_bolsa_subpaginas(harness, assure_account_exists, login,
                          monkeypatch):
    """
    Objetivo: com corretora/ativo, todas as subpáginas da Bolsa
    abrem e voltam; deletar é cancelado; popups calendário/relógio
    abrem e cancelam; infos abrem.

    Main test steps:
    1. Seed corretora+ativo, Home -> Negociações -> Bolsa.
    2. Renomear corretora e voltar; deletar cancelado fica.
    3. Registros: adicionar/renomear ativo, nova/alterar/deletar
       operação (cancelando), DT/ST, infos, calendário/relógio.
    4. Depósitos/saques e conta-corrente: abrir e voltar.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    _seed_bolsa(window)

    # <Action> Home -> Negociações -> Bolsa </Action>
    # <Result> Página EdicaoNegociacoesBolsa com corretora </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)

    # <Action> Abrir Renomear corretora e voltar </Action>
    # <Result> RenomearCorretoraBolsa abre e retorna </Result>
    assert nav.is_clickable(window, "Button_RenameCorretora")
    nav.click(window, qtbot, "Button_RenameCorretora")
    assert nav.page_name(window) == "RenomearCorretoraBolsa"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Clicar Deletar corretora (diálogo cancelado) </Action>
    # <Result> Continua na Bolsa, corretora intacta </Result>
    assert nav.is_clickable(window, "Button_DeleteCorretora")
    nav.click(window, qtbot, "Button_DeleteCorretora")
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Registros </Action>
    # <Result> Página RegistrosBolsa </Result>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa")
    nav.click(window, qtbot, "Button_AlterarOPBolsa")
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Alternar DT/ST </Action>
    # <Result> Continua em Registros, sem crash </Result>
    if nav.is_clickable(window, "Button_DTeST"):
        nav.click(window, qtbot, "Button_DTeST")
        assert nav.page_name(window) == "RegistrosBolsa"
        nav.click(window, qtbot, "Button_DTeST")
        nav.click(window, qtbot, "Button_DTeST")
        nav.click(window, qtbot, "Button_DTeST")
        assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Adicionar ativo e voltar </Action>
    # <Result> AdicionarNovoAtivo abre e retorna a Registros </Result>
    assert nav.is_clickable(window, "Button_AddAtivo")
    nav.click(window, qtbot, "Button_AddAtivo")
    assert nav.page_name(window) == "AdicionarNovoAtivo"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Renomear ativo e voltar </Action>
    # <Result> RenomearAtivo abre e retorna a Registros </Result>
    if nav.is_clickable(window, "Button_RenameAtivo"):
        nav.click(window, qtbot, "Button_RenameAtivo")
        assert nav.page_name(window) == "RenomearAtivo"
        nav.click_return(window, qtbot)
        assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Nova operação; toggles, infos, calendário e
    # relógio (cancelados); voltar </Action>
    # <Result> InformarNovaOperacaoBolsa responde e retorna </Result>
    assert nav.is_clickable(window, "Button_AddOperacao")
    nav.click(window, qtbot, "Button_AddOperacao")
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    for attr in ("Button_Compra", "Button_Venda",
                 "Button_Desdobramento", "Button_Grupamento",
                 "Button_Bonificacao", "Button_LimparCampos"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "InformarNovaOperacaoBolsa", attr
    for i in range(2, 9):
        attr = f"Button_Info{i}"
        if nav.is_clickable(window, attr):
            antes = len(popups)
            nav.click(window, qtbot, attr)
            assert len(popups) > antes, f"Popup {attr} não abriu"
    for attr in ("Button_Calendario", "Button_Relogio"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            qtbot.wait(300)
            popup = nav.open_popup(window)
            assert popup is not None, f"Popup de {attr} não abriu"
            nav.close_popup_button(popup, qtbot)
            qtbot.wait(300)
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Alterar operação e voltar </Action>
    # <Result> AlterarOperacoesBolsa abre e retorna </Result>
    if nav.is_clickable(window, "Button_AlterarOperacao"):
        nav.click(window, qtbot, "Button_AlterarOperacao")
        assert nav.page_name(window) == "AlterarOperacoesBolsa"
        nav.click_return(window, qtbot)
        assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Abrir Deletar operação e cancelar </Action>
    # <Result> DeletarOperacoesBolsa abre, cancelar retorna </Result>
    if nav.is_clickable(window, "Button_DeletarOperacao"):
        nav.click(window, qtbot, "Button_DeletarOperacao")
        assert nav.page_name(window) == "DeletarOperacoesBolsa"
        assert nav.is_clickable(window, "Button_Cancelar")
        nav.click(window, qtbot, "Button_Cancelar")
        assert nav.page_name(window) == "RegistrosBolsa"

    # <Action> Voltar à Bolsa, abrir Depósitos/Saques e voltar </Action>
    # <Result> InformarDepositosSaqBolsa abre e retorna </Result>
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    assert nav.is_clickable(window, "Button_DepositosESaquesBolsa")
    nav.click(window, qtbot, "Button_DepositosESaquesBolsa")
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    for attr in ("Button_Deposito", "Button_Saque"):
        if nav.is_clickable(window, attr):
            nav.click(window, qtbot, attr)
            assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    if nav.is_clickable(window, "Button_Voltar"):
        nav.click(window, qtbot, "Button_Voltar")
    else:
        nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"

    # <Action> Abrir Saldo conta-corrente e deixar como está </Action>
    # <Result> SaldoContaCorrenteBolsa abre e retorna </Result>
    assert nav.is_clickable(window, "Button_ContaCorrenteBolsa")
    nav.click(window, qtbot, "Button_ContaCorrenteBolsa")
    assert nav.page_name(window) == "SaldoContaCorrenteBolsa"
    if nav.is_clickable(window, "Button_Voltar"):
        nav.click(window, qtbot, "Button_Voltar")
    else:
        nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Subpáginas Bolsa sem crash.")


def test_bancos_subpaginas(harness, assure_account_exists, login,
                           monkeypatch):
    """
    Objetivo: página Bancos e subpáginas abrem e voltam; deletar
    banco é cancelado sem destruir nada.

    Main test steps:
    1. Seed banco, Home -> Negociações -> Bancos.
    2. Adicionar banco e voltar; renomear e voltar.
    3. Deletar cancelado fica em Bancos.
    """
    nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)

    # <Action> Home -> Negociações -> Bancos </Action>
    # <Result> Página EditacaoContasCorrentesBancos </Result>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bancos")
    nav.click(window, qtbot, "Button_Bancos")
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Abrir Adicionar banco e voltar </Action>
    # <Result> AdicionarNovoBanco abre e retorna </Result>
    assert nav.is_clickable(window, "Button_AddBanco")
    nav.click(window, qtbot, "Button_AddBanco")
    assert nav.page_name(window) == "AdicionarNovoBanco"
    nav.click_return(window, qtbot)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Abrir Renomear banco e voltar </Action>
    # <Result> RenomearBanco abre e retorna </Result>
    if nav.is_clickable(window, "Button_RenameBanco"):
        nav.click(window, qtbot, "Button_RenameBanco")
        assert nav.page_name(window) == "RenomearBanco"
        nav.click_return(window, qtbot)
        assert nav.page_name(window) == "EditacaoContasCorrentesBancos"

    # <Action> Clicar Deletar banco (diálogo cancelado) </Action>
    # <Result> Continua em Bancos, banco intacto </Result>
    if nav.is_clickable(window, "Button_DeleteBanco"):
        nav.click(window, qtbot, "Button_DeleteBanco")
        assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Bancos e subpáginas sem crash.")
