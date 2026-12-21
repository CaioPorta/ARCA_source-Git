# -*- coding: utf-8 -*-
"""Helpers dos testes CRUD das tabelas de trade de Cripto.

Interações reais com a HMI verdadeira (cliques via qtbot, popup
de calendário e popup de relógio de verdade, reusados dos
helpers de Bolsa) e leitura do estado resultante (tabela de
operações, tabela de estoque visível e última linha da tabela
Refinado, onde ficam estoque, hold, stake, custo e preço médio
por moeda e o resultado, que a página não mostra). Sem asserts
aqui: quem confere o resultado é o teste.
"""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.crud_bolsa_helpers import (
    clicar,
    definir_data_futura,
    selecionar_data_hora,
    texto_rotulo,
    voltar,
)

__all__ = [
    "abrir_edicao_cripto",
    "alterar_preco",
    "clicar",
    "definir_data_futura",
    "estado_edicao",
    "estado_formulario",
    "estado_registros",
    "estado_selecionadas",
    "operacoes_bruto",
    "preencher_campos",
    "refinado",
    "selecionar_data_hora",
    "selecionar_linha",
    "texto_rotulo",
    "voltar",
]


def abrir_edicao_cripto(harness):
    """Seed Binance/BRL e Home -> Negociações -> Criptomoedas.

    BTC e BRL entram na tabela Cotações (cotação manual) para a
    primeira operação não disparar o aviso de nova moeda nem a
    busca online de cotação: o estado é o de uma conta que já
    conhece as duas moedas.
    """
    window, qtbot = harness.window, harness.qtbot
    window.DBManager.AddCorretora("Cripto", "Binance", "BRL")
    cotacoes, _ = window.DBManager.GetDataDB(
        "SELECT * FROM Cotações")
    conhecidas = {linha[2] for linha in cotacoes}
    for moeda in ("BTC", "BRL"):
        if moeda not in conhecidas:
            window.DBManager.AddRowInCurrentDB(
                "Cotações", [("Modo", "Manual"),
                             ("DataDeAtualização",
                              "2026-01-01 10:00:00"),
                             ("Ativo", moeda),
                             ("Cotação", 1.0)])
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Criptomoedas_page(window, qtbot,
                                   harness.for_visual_check)


def estado_edicao(window):
    """Página e corretora selecionada na edição de Cripto."""
    return {
        "pagina": nav.page_name(window),
        "corretora": window.ComboBox_Corretoras.currentText(),
    }


def _linhas(tabela):
    linhas = []
    for linha in range(tabela.rowCount()):
        linhas.append(tuple(
            tabela.item(linha, coluna).text()
            for coluna in range(tabela.columnCount())))
    return linhas


def estado_registros(window):
    """Página, corretora, operações e estoque visíveis."""
    return {
        "pagina": nav.page_name(window),
        "corretora": window.ComboBox_Corretoras.currentText(),
        "linhas": _linhas(window.Table_Operacoes_Realizadas),
        "estoque": _linhas(window.Table_Estoque),
    }


def estado_selecionadas(window):
    """Linhas da tabela de operações selecionadas (alterar/deletar)."""
    return _linhas(window.Table_Operacoes_Selecionadas)


def estado_formulario(window):
    """Tipo selecionado e campos do formulário de operação."""
    return {
        "tipo": window.TipoDeOperacao,
        "par_esquerda": window.TextBox_Par_Esquerda.text(),
        "par_direita": window.TextBox_Par_Direita.text(),
        "qqt": window.TextBox_Qqt.text(),
        "preco": window.TextBox_Preco.text(),
        "taxa": window.TextBox_Taxa.text(),
        "moeda_taxa": window.TextBox_MoedaDaTaxa.text(),
        "conversao": window.TextBox_Conversao.text(),
        "obs": window.TextBox_Obs.text(),
    }


def preencher_campos(window, par_esquerda, par_direita, qqt, preco,
                     taxa, moeda_taxa, conversao):
    window.TextBox_Par_Esquerda.setText(par_esquerda)
    window.TextBox_Par_Direita.setText(par_direita)
    window.TextBox_Qqt.setText(qqt)
    window.TextBox_Preco.setText(preco)
    window.TextBox_Taxa.setText(taxa)
    window.TextBox_MoedaDaTaxa.setText(moeda_taxa)
    window.TextBox_Conversao.setText(conversao)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def alterar_preco(window, preco):
    window.TextBox_Preco.setText(preco)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def selecionar_linha(window, qtbot, linha, for_visual_check):
    """Clicar de verdade na linha da tabela de operações."""
    tabela = window.Table_Operacoes_Realizadas
    item = tabela.item(linha, 0)
    qtbot.mouseClick(tabela.viewport(), Qt.LeftButton,
                     pos=tabela.visualItemRect(item).center())
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)
    return sorted({indice.row()
                   for indice in tabela.selectedIndexes()})


def operacoes_bruto(window):
    """Linhas da tabela Bruto da Binance, em ordem de registro."""
    linhas, _ = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Bruto")
    colunas = ("Obs", "Data", "Tipo", "ParEsquerdo", "ParDireito",
               "Preco", "Qqt", "Taxa", "MoedaDaTaxa", "Conversao")
    return [dict(zip(colunas, linha)) for linha in linhas]


def refinado(window):
    """Última linha da tabela Refinado da Binance, por nome de coluna.

    É onde ficam EstoqueDe/HoldDe/StakeDe/CustoDe/PreçoMédioDe
    por moeda e o Resultado da última operação, que a tabela de
    Registros não mostra. Sem operação registrada, a tabela só
    tem o cabeçalho inicial e o retorno é um dicionário vazio.
    """
    linhas, descricao = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨Binance¨Cripto¨Refinado")
    if not linhas or descricao is None:
        return {}
    colunas = [coluna[0] for coluna in descricao]
    return dict(zip(colunas, linhas[-1]))
