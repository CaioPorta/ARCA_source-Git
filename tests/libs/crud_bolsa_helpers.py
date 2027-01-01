# -*- coding: utf-8 -*-
"""Helpers dos testes CRUD das tabelas de trade da Bolsa.

Interações reais com a HMI verdadeira (cliques via qtbot, popup
de calendário e popup de relógio de verdade) e leitura dos registros
resultantes, sem misturar as fontes: operacoes_bruto_ui e o
campo Em estoque (registros_bolsa) vêm só da UI;
operacoes_bruto_db traz só as linhas cruas do banco, onde
ficam custo da operação, custo total, custo médio e resultado,
que a página não mostra. Sem asserts aqui: quem confere o
resultado é o teste.
"""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

import tests.libs.ui_helpers as ui
import tests.libs.ui_nav_helpers as nav
from tests.libs.constants import BOTOES_TIPO_OPERACAO
from tests.libs.crud_helpers import (clicar, definir_data_futura,
                                     selecionar_data, selecionar_hora,
                                     texto_rotulo)
from tests.libs.navegacao_helpers import _seed_bolsa


def abrir_registros_bolsa(harness):
    """Seed XP/PETR4 limpo e Home -> Negociações -> Bolsa -> Registros."""
    window, qtbot = harness.window, harness.qtbot
    _seed_bolsa(window)
    ui.go_Trades_page(window, qtbot, harness.for_visual_check)
    ui.go_Trades_Bolsa_page(window, qtbot, harness.for_visual_check)
    nav.click(window, qtbot, "Button_AlterarOPBolsa",
              harness.for_visual_check)


def voltar(window, qtbot, for_visual_check):
    nav.click_return(window, qtbot, for_visual_check)


def registros_bolsa(window):
    """Página, ativo, Em estoque e linhas visíveis da tabela."""
    tabela = window.Table_Operacoes_Realizadas_com_Ativo
    linhas = []
    for linha in range(tabela.rowCount()):
        linhas.append(tuple(
            tabela.item(linha, coluna).text()
            for coluna in range(tabela.columnCount())))
    return {
        "pagina": nav.page_name(window),
        "ativo": window.ComboBox_Ativos.currentText(),
        "estoque": window.TextBox_Msg2.text(),
        "linhas": linhas,
    }


def estado_formulario(window):
    """Tipo selecionado, observação e campos do formulário."""
    return {
        "tipo": window.TipoDeOperacao,
        "obs": window.TextBox_Obs.text(),
        "qqt": window.TextBox_Qqt.text(),
        "preco": window.TextBox_Preco.text(),
        "corretagem": window.TextBox_Corretagem.text(),
        "taxa_b3": window.TextBox_TaxaB3.text(),
    }


def preencher_campos(window, qqt, preco, corretagem, taxa_b3):
    window.TextBox_Qqt.setText(qqt)
    window.TextBox_Preco.setText(preco)
    window.TextBox_Corretagem.setText(corretagem)
    window.TextBox_TaxaB3.setText(taxa_b3)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def alterar_preco(window, preco):
    window.TextBox_Preco.setText(preco)
    QApplication.instance().processEvents()
    return estado_formulario(window)


def selecionar_linha(window, qtbot, linha, for_visual_check):
    """Clicar de verdade na linha da tabela de operações."""
    tabela = window.Table_Operacoes_Realizadas_com_Ativo
    item = tabela.item(linha, 0)
    qtbot.mouseClick(tabela.viewport(), Qt.LeftButton,
                     pos=tabela.visualItemRect(item).center())
    QApplication.instance().processEvents()
    ui.visual_sleep(for_visual_check)
    return sorted({indice.row()
                   for indice in tabela.selectedIndexes()})


def operacoes_bruto_db(window):
    """Linhas cruas da tabela Bruto de PETR4/XP, em ordem de registro.

    Só DB: é onde ficam CustoDaOperacao, CustoTotal, CustoMedio
    e Resultado, que a página de Registros não mostra. Estoque
    não se lê daqui: vem do campo Em estoque da UI.
    """
    linhas, _ = window.DBManager.GetDataDB(
        "SELECT * FROM OPs¨PETR4¨XP¨Bolsa¨Bruto")
    colunas = ("Data", "Tipo", "Qqt", "Preco", "Corretagem",
               "TaxaB3Per", "TaxaB3", "Obs", "Estoque",
               "CustoDaOperacao", "CustoTotal", "CustoMedio",
               "Resultado")
    return [dict(zip(colunas, linha)) for linha in linhas]


def operacoes_bruto_ui(window):
    """Operações como apresentadas na UI, em ordem de registro.

    Só UI: Data, Tipo, Qqt, Preco, Corretagem, TaxaB3Per, TaxaB3
    e Obs são lidos das células da tabela de Registros (a mais
    recente aparece primeiro na tela, por isso a inversão): quem
    faz o round para duas casas é a UI ('%.2f' em
    CreateTable_23_2), não o teste. Nada aqui vem do banco:
    Estoque vem do campo Em estoque da página (registros_bolsa)
    e CustoDaOperacao, CustoTotal, CustoMedio e Resultado ficam
    só em operacoes_bruto_db.
    """
    tabela = window.Table_Operacoes_Realizadas_com_Ativo
    colunas = ("Data", "Tipo", "Qqt", "Preco", "Corretagem",
               "TaxaB3Per", "TaxaB3", "Obs")
    linhas_ui = []
    for linha in range(tabela.rowCount()):
        celulas = [tabela.item(linha, coluna).text()
                   for coluna in range(len(colunas))]
        if celulas[1] == "VAZIO":
            continue
        operacao = dict(zip(colunas, celulas))
        operacao["Qqt"] = int(float(operacao["Qqt"]))
        for campo in ("Preco", "Corretagem", "TaxaB3Per", "TaxaB3"):
            operacao[campo] = float(operacao[campo])
        linhas_ui.append(operacao)
    linhas_ui.reverse()
    return linhas_ui


def adicionar_operacao(harness, ano, mes, dia, hora, tipo, qqt, preco,
                       corretagem, taxa_b3, minuto=0):
    """Adicionar uma operação pela HMI, de RegistrosBolsa a RegistrosBolsa.

    tipo é um de Compra, Venda, Desdobramento, Grupamento ou
    Bonificação. Corretagem, Taxa B3 e minuto vêm do cenário de teste
    (minuto padrão 0).
    Sem asserts: quem confere é o teste.
    """
    if tipo not in BOTOES_TIPO_OPERACAO:
        raise ValueError(
            "tipo de operação desconhecido: %r (esperado um de %s)"
            % (tipo, ", ".join(BOTOES_TIPO_OPERACAO)))
    window, qtbot = harness.window, harness.qtbot
    clicar(window, qtbot, "Button_AddOperacao",
           harness.for_visual_check)
    selecionar_data(harness, ano, mes, dia)
    selecionar_hora(harness, hora, minuto)
    clicar(window, qtbot, BOTOES_TIPO_OPERACAO[tipo],
           harness.for_visual_check)
    preencher_campos(window, str(qqt), preco, corretagem, taxa_b3)
    clicar(window, qtbot, "Button_RegistrarOperacao",
           harness.for_visual_check)
    voltar(window, qtbot, harness.for_visual_check)
    return {"registros": registros_bolsa(window),
            "operacoes_bruto_ui": operacoes_bruto_ui(window),
            "operacoes_bruto_db": operacoes_bruto_db(window)}
