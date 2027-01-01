# -*- coding: utf-8 -*-
"""Helpers do teste de ordenação da tabela Moeda/Estoque (Cripto).

Monta só o entorno mínimo que CreateTable_40_3/CreateTable_40_4
leem (fontes, geometria, corretora selecionada e os dados de
estoque), com as tabelas QTableWidget verdadeiras: o clique no
cabeçalho e a reordenação são os do app, sem mock da tabela.
"""
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                '..', '..', 'src', 'app'))

from PyQt5.QtCore import QRect, Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QTableWidget

from ui.trades.trades_criptomoedas.HMI_Presentation import (
    HMI_Presentation)


def montar_tabela_estoque(qtbot, dados):
    """Tabela Moeda/Estoque criada como na página RegistrosCripto."""
    hmi = SimpleNamespace(
        Table_EstoqueHeader=QTableWidget(),
        Table_Estoque=QTableWidget(),
        font12=QFont(),
        font14=QFont(),
        ShowValues=True,
        frameGeometry=lambda: QRect(0, 0, 1600, 900),
        ComboBox_Corretoras=SimpleNamespace(
            currentText=lambda: 'Binance'),
        DBManager=SimpleNamespace(
            GetAllAtivosPorCorretora_Cripto=lambda corretora: list(dados)),
    )
    apresentacao = HMI_Presentation()
    apresentacao.HMI = hmi
    hmi._apresentacao = apresentacao  # mantém o slot do clique vivo
    apresentacao.CreateTable_40_3()
    apresentacao.CreateTable_40_4()
    qtbot.addWidget(hmi.Table_EstoqueHeader)
    qtbot.addWidget(hmi.Table_Estoque)
    hmi.Table_EstoqueHeader.show()
    hmi.Table_Estoque.show()
    return hmi


def clicar_cabecalho_estoque(qtbot, hmi, coluna):
    """Clique esquerdo no centro da célula do cabeçalho."""
    cabecalho = hmi.Table_EstoqueHeader
    centro = cabecalho.visualItemRect(
        cabecalho.item(0, coluna)).center()
    qtbot.mouseClick(cabecalho.viewport(), Qt.MouseButton.LeftButton,
                     pos=centro)


def moedas_na_tabela_estoque(hmi):
    """Moedas na ordem exibida, de cima para baixo."""
    tabela = hmi.Table_Estoque
    return [tabela.item(linha, 0).text()
            for linha in range(tabela.rowCount())]
