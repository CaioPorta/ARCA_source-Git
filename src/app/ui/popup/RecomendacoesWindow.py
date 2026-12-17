# -*- coding: utf-8 -*-
"""
Popup com a lista completa de recomendações compra/neutro/venda
por fonte, com filtros. Aberto a partir da página do Modelo Cabrero.
"""
from PyQt5.QtGui import QBrush, QColor, QFont
from PyQt5.QtWidgets import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit, QTableWidget,
    QTableWidgetItem, QVBoxLayout,
)
from PyQt5.QtCore import Qt

import core.RecomendacoesMercado as Recomendacoes

COR_CONVERGENTE = QColor(90, 70, 0)       # dourado escuro
COR_COMPRA = QColor(120, 255, 150)
COR_VENDA = QColor(255, 130, 130)


class RecomendacoesWindow(QDialog):
    def __init__(self, HMI, por_fonte, convergentes, parent=None):
        super().__init__(parent)
        self.HMI = HMI
        self.por_fonte = por_fonte
        self.convergentes = convergentes
        self.setWindowTitle('Recomendações — lista completa por fonte')
        self.resize(int(HMI.frameGeometry().width() * 0.7),
                    int(HMI.frameGeometry().height() * 0.8))
        self.setStyleSheet('background-color: black; color: white')

        layout = QVBoxLayout(self)

        filtros = QHBoxLayout()
        self.Combo_Fonte = QComboBox()
        self.Combo_Fonte.addItems(['Todas as fontes'] + Recomendacoes.FONTES)
        self.Combo_Recomendacao = QComboBox()
        self.Combo_Recomendacao.addItems(
            ['Todas', Recomendacoes.COMPRA, Recomendacoes.NEUTRO,
             Recomendacoes.VENDA])
        self.Combo_Convergentes = QComboBox()
        self.Combo_Convergentes.addItems(['Todos', 'Só convergentes ★'])
        self.Busca_Ticker = QLineEdit()
        self.Busca_Ticker.setPlaceholderText('Buscar ticker...')
        for widget in (self.Combo_Fonte, self.Combo_Recomendacao,
                       self.Combo_Convergentes, self.Busca_Ticker):
            widget.setStyleSheet('background-color: rgb(30,30,30); color: white')
            filtros.addWidget(widget)
        layout.addLayout(filtros)

        self.Tabela = QTableWidget(0, 5)
        self.Tabela.setHorizontalHeaderLabels(
            ['Ticker', 'Fonte', 'Recomendação', 'Score', 'Preço (R$)'])
        self.Tabela.setSortingEnabled(True)
        self.Tabela.setStyleSheet(
            'QTableWidget {background-color: black; color: white; '
            'gridline-color: rgb(60,60,60)} '
            'QHeaderView::section {background-color: rgb(30,30,30); '
            'color: white}')
        layout.addWidget(self.Tabela)

        self.Label_Rodape = QLabel(
            '★ = convergente: pelo menos 2 fontes concordam em Compra ou '
            'Venda. Sinal técnico (tendência/momentum), não é previsão de '
            'longo prazo nem recomendação de investimento.')
        self.Label_Rodape.setWordWrap(True)
        layout.addWidget(self.Label_Rodape)

        self.Combo_Fonte.currentIndexChanged.connect(self.AtualizarTabela)
        self.Combo_Recomendacao.currentIndexChanged.connect(self.AtualizarTabela)
        self.Combo_Convergentes.currentIndexChanged.connect(self.AtualizarTabela)
        self.Busca_Ticker.textChanged.connect(self.AtualizarTabela)
        self.AtualizarTabela()

    def _registros_filtrados(self):
        fonte = self.Combo_Fonte.currentText()
        recomendacao = self.Combo_Recomendacao.currentText()
        so_convergentes = self.Combo_Convergentes.currentIndex() == 1
        busca = self.Busca_Ticker.text().strip().upper()
        registros = []
        for nome_fonte, dados in self.por_fonte.items():
            if fonte != 'Todas as fontes' and nome_fonte != fonte:
                continue
            for registro in dados.get('registros', []):
                if (recomendacao != 'Todas'
                        and registro['recomendacao'] != recomendacao):
                    continue
                if so_convergentes and registro['ticker'] not in self.convergentes:
                    continue
                if busca and busca not in registro['ticker']:
                    continue
                registros.append(registro)
        return sorted(registros, key=lambda r: -abs(r['score']))

    def AtualizarTabela(self):
        registros = self._registros_filtrados()
        self.Tabela.setSortingEnabled(False)
        self.Tabela.setRowCount(len(registros))
        for linha, registro in enumerate(registros):
            convergente = registro['ticker'] in self.convergentes
            ticker = ('★ ' if convergente else '') + registro['ticker']
            preco = ('%.2f' % registro['preco']
                     if registro['preco'] is not None else '—')
            valores = [ticker, registro['fonte'], registro['recomendacao'],
                       '%+.2f' % registro['score'], preco]
            for coluna, valor in enumerate(valores):
                item = QTableWidgetItem(valor)
                if coluna == 3:
                    item.setData(Qt.ItemDataRole.DisplayRole, registro['score'])
                    item.setText('%+.2f' % registro['score'])
                if registro['recomendacao'] == Recomendacoes.COMPRA:
                    item.setForeground(QBrush(COR_COMPRA))
                elif registro['recomendacao'] == Recomendacoes.VENDA:
                    item.setForeground(QBrush(COR_VENDA))
                if convergente:
                    item.setBackground(QBrush(COR_CONVERGENTE))
                    fonte = QFont()
                    fonte.setBold(True)
                    item.setFont(fonte)
                self.Tabela.setItem(linha, coluna, item)
        self.Tabela.setSortingEnabled(True)
        self.Tabela.resizeColumnsToContents()
