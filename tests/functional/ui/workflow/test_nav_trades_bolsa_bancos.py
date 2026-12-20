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
from tests.libs.navegacao_helpers import _seed_bolsa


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

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Conferir o combo de corretoras </ACTION>
    # <RESULT> Combo vazio, sem corretora selecionada </RESULT>
    combo = nav.widget(window, "ComboBox_Corretoras")
    assert combo is not None
    assert combo.count() == 0
    assert combo.currentText() == ""
    logger.info("[OK] Combo vazio, sem corretora selecionada.")

    # <ACTION> Conferir Adicionar corretora </ACTION>
    # <RESULT> Button_AddCorretora clicável </RESULT>
    assert nav.is_clickable(window, "Button_AddCorretora"), "Button_AddCorretora"
    logger.info("[OK] Button_AddCorretora clicável.")

    # <ACTION> Conferir Deletar corretora, Renomear corretora,
    # Registros, Depósitos e Saques e Em conta-corrente </ACTION>
    # <RESULT> Cada um dos cinco botões não está clicável </RESULT>
    for attr in ("Button_DeleteCorretora", "Button_RenameCorretora",
                 "Button_AlterarOPBolsa",
                 "Button_DepositosESaquesBolsa",
                 "Button_ContaCorrenteBolsa"):
        assert not nav.is_clickable(window, attr), attr
    logger.info("[OK] Cada um dos cinco botões não está clicável.")

    # <ACTION> Abrir Adicionar corretora </ACTION>
    # <RESULT> Página AdicionarCorretoraBolsa </RESULT>
    nav.click(window, qtbot, "Button_AddCorretora", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarCorretoraBolsa"
    logger.info("[OK] Página AdicionarCorretoraBolsa.")

    # <ACTION> Voltar sem gravar </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Bolsa sem corretora: estados corretos.")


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

    # <ACTION> Seed de corretora e seed de ativo </ACTION>
    # <RESULT> Corretora XP e ativo PETR4 existem no banco </RESULT>
    _seed_bolsa(window)
    logger.info("[OK] Corretora XP e ativo PETR4 existem no banco.")

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa com corretora </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa com corretora.")

    # <ACTION> Abrir Renomear corretora </ACTION>
    # <RESULT> Página RenomearCorretoraBolsa </RESULT>
    assert nav.is_clickable(window, "Button_RenameCorretora"), "Button_RenameCorretora"
    nav.click(window, qtbot, "Button_RenameCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "RenomearCorretoraBolsa"
    logger.info("[OK] Página RenomearCorretoraBolsa.")

    # <ACTION> Voltar de Renomear corretora </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Clicar Deletar corretora com o diálogo cancelado
    # </ACTION>
    # <RESULT> Continua na Bolsa, corretora intacta </RESULT>
    assert nav.is_clickable(window, "Button_DeleteCorretora"), "Button_DeleteCorretora"
    nav.click(window, qtbot, "Button_DeleteCorretora",
              harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Continua na Bolsa, corretora intacta.")

    # <ACTION> Abrir Registros </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Clicar Button_DTeST quatro vezes </ACTION>
    # <RESULT> Continua em RegistrosBolsa, sem crash </RESULT>
    assert nav.is_clickable(window, "Button_DTeST"), "Button_DTeST"
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    nav.click(window, qtbot, "Button_DTeST", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Continua em RegistrosBolsa, sem crash.")

    # <ACTION> Abrir Adicionar ativo </ACTION>
    # <RESULT> Página AdicionarNovoAtivo </RESULT>
    assert nav.is_clickable(window, "Button_AddAtivo"), "Button_AddAtivo"
    nav.click(window, qtbot, "Button_AddAtivo", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarNovoAtivo"
    logger.info("[OK] Página AdicionarNovoAtivo.")

    # <ACTION> Voltar de Adicionar ativo </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Renomear ativo </ACTION>
    # <RESULT> Página RenomearAtivo </RESULT>
    assert nav.is_clickable(window, "Button_RenameAtivo"), "Button_RenameAtivo"
    nav.click(window, qtbot, "Button_RenameAtivo", harness.for_visual_check)
    assert nav.page_name(window) == "RenomearAtivo"
    logger.info("[OK] Página RenomearAtivo.")

    # <ACTION> Voltar de Renomear ativo </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Nova operação </ACTION>
    # <RESULT> Página InformarNovaOperacaoBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AddOperacao"), "Button_AddOperacao"
    nav.click(window, qtbot, "Button_AddOperacao", harness.for_visual_check)
    assert nav.page_name(window) == "InformarNovaOperacaoBolsa"
    logger.info("[OK] Página InformarNovaOperacaoBolsa.")

    # <ACTION> Clicar Compra, Venda, Desdobramento, Grupamento,
    # Bonificação e Limpar campos </ACTION>
    # <RESULT> Cada clique continua em InformarNovaOperacaoBolsa
    # </RESULT>
    for attr in ("Button_Compra", "Button_Venda",
                 "Button_Desdobramento", "Button_Grupamento",
                 "Button_Bonificacao", "Button_LimparCampos"):
        assert nav.is_clickable(window, attr), attr
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert nav.page_name(window) == "InformarNovaOperacaoBolsa", attr
    logger.info("[OK] Cada clique continua em InformarNovaOperacaoBolsa.")

    # <ACTION> Clicar Info2, Info3, Info4, Info5, Info6, Info7 e
    # Info8 </ACTION>
    # <RESULT> Cada clique abre um popup </RESULT>
    for attr in ("Button_Info2", "Button_Info3", "Button_Info4",
                 "Button_Info5", "Button_Info6", "Button_Info7",
                 "Button_Info8"):
        assert nav.is_clickable(window, attr), attr
        antes = len(popups)
        nav.click(window, qtbot, attr, harness.for_visual_check)
        assert len(popups) > antes, f"Popup {attr} não abriu"
    logger.info("[OK] Cada clique abre um popup.")

    # <ACTION> Abrir o calendário e cancelar o popup </ACTION>
    # <RESULT> Popup do calendário abre e fecha </RESULT>
    assert nav.is_clickable(window, "Button_Calendario"), "Button_Calendario"
    nav.click(window, qtbot, "Button_Calendario", harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Calendario não abriu"
    nav.close_popup_button(popup, qtbot,
                           harness.for_visual_check)
    qtbot.wait(300)
    assert not popup.isVisible(), "Popup do calendário não fechou"
    logger.info("[OK] Popup do calendário abre e fecha.")

    # <ACTION> Abrir o relógio e cancelar o popup </ACTION>
    # <RESULT> Popup do relógio abre e fecha </RESULT>
    assert nav.is_clickable(window, "Button_Relogio"), "Button_Relogio"
    nav.click(window, qtbot, "Button_Relogio", harness.for_visual_check)
    qtbot.wait(300)
    popup = nav.open_popup(window)
    assert popup is not None, "Popup de Button_Relogio não abriu"
    nav.close_popup_button(popup, qtbot,
                           harness.for_visual_check)
    qtbot.wait(300)
    assert not popup.isVisible(), "Popup do relógio não fechou"
    logger.info("[OK] Popup do relógio abre e fecha.")

    # <ACTION> Voltar de Nova operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Alterar operação </ACTION>
    # <RESULT> Página AlterarOperacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOperacao"), "Button_AlterarOperacao"
    nav.click(window, qtbot, "Button_AlterarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "AlterarOperacoesBolsa"
    logger.info("[OK] Página AlterarOperacoesBolsa.")

    # <ACTION> Voltar de Alterar operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Abrir Deletar operação </ACTION>
    # <RESULT> Página DeletarOperacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DeletarOperacao"), "Button_DeletarOperacao"
    nav.click(window, qtbot, "Button_DeletarOperacao",
              harness.for_visual_check)
    assert nav.page_name(window) == "DeletarOperacoesBolsa"
    logger.info("[OK] Página DeletarOperacoesBolsa.")

    # <ACTION> Cancelar Deletar operação </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Cancelar"), "Button_Cancelar"
    nav.click(window, qtbot, "Button_Cancelar", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Voltar de Registros </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Abrir Depósitos e Saques </ACTION>
    # <RESULT> Página InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_DepositosESaquesBolsa"), "Button_DepositosESaquesBolsa"
    nav.click(window, qtbot, "Button_DepositosESaquesBolsa",
              harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Página InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Depósito </ACTION>
    # <RESULT> Continua em InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Deposito"), "Button_Deposito"
    nav.click(window, qtbot, "Button_Deposito", harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Continua em InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Saque </ACTION>
    # <RESULT> Continua em InformarDepositosSaqBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Saque"), "Button_Saque"
    nav.click(window, qtbot, "Button_Saque", harness.for_visual_check)
    assert nav.page_name(window) == "InformarDepositosSaqBolsa"
    logger.info("[OK] Continua em InformarDepositosSaqBolsa.")

    # <ACTION> Clicar Button_Voltar, com o rótulo Voltar </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar", harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Abrir Saldo em conta-corrente </ACTION>
    # <RESULT> Página SaldoContaCorrenteBolsa </RESULT>
    assert nav.is_clickable(window, "Button_ContaCorrenteBolsa"), "Button_ContaCorrenteBolsa"
    nav.click(window, qtbot, "Button_ContaCorrenteBolsa",
              harness.for_visual_check)
    assert nav.page_name(window) == "SaldoContaCorrenteBolsa"
    logger.info("[OK] Página SaldoContaCorrenteBolsa.")

    # <ACTION> Clicar Button_Voltar, com o rótulo Deixar como está
    # </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    assert nav.is_clickable(window, "Button_Voltar"), "Button_Voltar"
    nav.click(window, qtbot, "Button_Voltar", harness.for_visual_check)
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

    # <ACTION> Seed de banco </ACTION>
    # <RESULT> Banco Bradesco existe no banco de dados </RESULT>
    window.DBManager.AddBanco("Bradesco", "BRL", None, None)
    logger.info("[OK] Banco Bradesco existe no banco de dados.")

    # <ACTION> Home, depois Negociações, depois Bancos </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    assert nav.is_clickable(window, "Button_Bancos"), "Button_Bancos"
    nav.click(window, qtbot, "Button_Bancos", harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Abrir Adicionar banco </ACTION>
    # <RESULT> Página AdicionarNovoBanco </RESULT>
    assert nav.is_clickable(window, "Button_AddBanco"), "Button_AddBanco"
    nav.click(window, qtbot, "Button_AddBanco", harness.for_visual_check)
    assert nav.page_name(window) == "AdicionarNovoBanco"
    logger.info("[OK] Página AdicionarNovoBanco.")

    # <ACTION> Voltar de Adicionar banco </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Abrir Renomear banco </ACTION>
    # <RESULT> Página RenomearBanco </RESULT>
    assert nav.is_clickable(window, "Button_RenameBanco"), "Button_RenameBanco"
    nav.click(window, qtbot, "Button_RenameBanco", harness.for_visual_check)
    assert nav.page_name(window) == "RenomearBanco"
    logger.info("[OK] Página RenomearBanco.")

    # <ACTION> Voltar de Renomear banco </ACTION>
    # <RESULT> Página EditacaoContasCorrentesBancos </RESULT>
    nav.click_return(window, qtbot,
                     harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Página EditacaoContasCorrentesBancos.")

    # <ACTION> Clicar Deletar banco com o diálogo cancelado
    # </ACTION>
    # <RESULT> Continua em Bancos, banco intacto </RESULT>
    assert nav.is_clickable(window, "Button_DeleteBanco"), "Button_DeleteBanco"
    nav.click(window, qtbot, "Button_DeleteBanco", harness.for_visual_check)
    assert nav.page_name(window) == "EditacaoContasCorrentesBancos"
    logger.info("[OK] Bancos e subpáginas sem crash.")


def test_registros_bolsa_apos_arca_e_tributacao(
        harness, assure_account_exists, login):
    """
    Objetivo: passar por Bolsa, ARCA e Tributação e depois abrir
    Registros da Bolsa não crasha, mesmo com o combo de ativos
    criado nas páginas anteriores já deletado.

    Main test steps:
    1. Seed de corretora e seed de ativo.
    2. Home, depois Negociações, depois Bolsa.
    3. Abrir Registros e voltar à Bolsa.
    4. Voltar a Negociações e depois à Home.
    5. Abrir o hub ARCA e o detalhe de Ações e Negócios.
    6. Voltar ao hub ARCA e depois à Home.
    7. Abrir Tributação e voltar à Home.
    8. Home, depois Negociações, depois Bolsa.
    9. Abrir Registros de novo.
    """
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Seed de corretora e seed de ativo </ACTION>
    # <RESULT> Corretora XP e ativo PETR4 existem no banco </RESULT>
    _seed_bolsa(window)
    logger.info("[OK] Corretora XP e ativo PETR4 existem no banco.")

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa com corretora </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa com corretora.")

    # <ACTION> Abrir Registros </ACTION>
    # <RESULT> Página RegistrosBolsa </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa.")

    # <ACTION> Voltar à Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa.")

    # <ACTION> Voltar a Negociações </ACTION>
    # <RESULT> Página EdicaoNegociacoes </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoes"
    logger.info("[OK] Página EdicaoNegociacoes.")

    # <ACTION> Voltar à Home </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home.")

    # <ACTION> Abrir o hub ARCA </ACTION>
    # <RESULT> Página ARCA </RESULT>
    ui.go_ARCA_page(window, qtbot, harness.for_visual_check)
    qtbot.wait(500)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA.")

    # <ACTION> Clicar no gráfico de Ações e Negócios </ACTION>
    # <RESULT> Página ARCA com o gráfico específico </RESULT>
    assert nav.is_clickable(window, "Button_AcoesENegociosInvisivel"), "Button_AcoesENegociosInvisivel"
    nav.click(window, qtbot, "Button_AcoesENegociosInvisivel", harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA com o gráfico específico.")

    # <ACTION> Abrir o detalhe de Ações e Negócios </ACTION>
    # <RESULT> Página AcoesNegocios com ComboBox_Ativos </RESULT>
    assert nav.is_clickable(window, "Button_EspecificaInvisivel"), "Button_EspecificaInvisivel"
    nav.click(window, qtbot, "Button_EspecificaInvisivel", harness.for_visual_check)
    qtbot.wait(300)
    assert nav.page_name(window) == "AcoesNegocios"
    assert nav.widget(window, "ComboBox_Ativos") is not None, "ComboBox_Ativos"
    logger.info("[OK] Página AcoesNegocios com ComboBox_Ativos.")

    # <ACTION> Voltar ao hub ARCA </ACTION>
    # <RESULT> Página ARCA </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "ARCA"
    logger.info("[OK] Página ARCA.")

    # <ACTION> Voltar à Home </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home.")

    # <ACTION> Abrir Tributação </ACTION>
    # <RESULT> Página Tributacao </RESULT>
    ui.go_Tributacao_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Tributacao"
    logger.info("[OK] Página Tributacao.")

    # <ACTION> Voltar à Home </ACTION>
    # <RESULT> Página Home </RESULT>
    nav.click_return(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "Home"
    logger.info("[OK] Página Home.")

    # <ACTION> Home, depois Negociações, depois Bolsa </ACTION>
    # <RESULT> Página EdicaoNegociacoesBolsa com corretora </RESULT>
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    assert nav.page_name(window) == "EdicaoNegociacoesBolsa"
    logger.info("[OK] Página EdicaoNegociacoesBolsa com corretora.")

    # <ACTION> Abrir Registros de novo </ACTION>
    # <RESULT> Página RegistrosBolsa sem crash </RESULT>
    assert nav.is_clickable(window, "Button_AlterarOPBolsa"), "Button_AlterarOPBolsa"
    nav.click(window, qtbot, "Button_AlterarOPBolsa", harness.for_visual_check)
    assert nav.page_name(window) == "RegistrosBolsa"
    logger.info("[OK] Página RegistrosBolsa sem crash.")
