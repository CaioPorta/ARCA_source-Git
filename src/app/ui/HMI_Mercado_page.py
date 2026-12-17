# -*- coding: utf-8 -*-
"""
Created on Sat Sep 18 22:55:39 2021

@author: Caio Moreira Porta
"""
from PyQt5.QtGui import (
    QBrush, QColor, QFont, QCursor, QMovie,
)
from PyQt5.QtWidgets import (
    QLabel, QListWidget, QListWidgetItem, QPushButton, QTabWidget,
    QToolTip, QVBoxLayout, QWidget,
)
from PyQt5.QtCore import (
    QSize, Qt, QThread, pyqtSignal,
)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import pandas as pd

from ui.pages import PAGE_BY_NAME
from ui.popup.RecomendacoesWindow import RecomendacoesWindow
import core.AnaliseMercadoCaio as AnaliseMercadoCaio
import core.RecomendacoesMercado as Recomendacoes


class Thread_AnaliseMercadoCaio(QThread):
    """Coleta e analisa os dados fora da thread da interface (~15 s de rede)."""
    resultado_pronto = pyqtSignal(object)
    erro_ocorrido = pyqtSignal(str)

    def run(self):
        try:
            self.resultado_pronto.emit(AnaliseMercadoCaio.analisar())
        except AnaliseMercadoCaio.ErroColetaDados as erro:
            self.erro_ocorrido.emit(str(erro))
        except Exception as erro:  # não deixar a página travada em "carregando"
            self.erro_ocorrido.emit("Erro inesperado na análise: %s" % erro)


class Thread_Recomendacoes(QThread):
    """Coleta as recomendações das fontes fora da thread da interface.

    Cada fonte falha isolada (ver Recomendacoes.coletar_todas), então o
    resultado sempre chega: registros e/ou erro por fonte.
    """
    resultado_pronto = pyqtSignal(object)

    def run(self):
        self.resultado_pronto.emit(Recomendacoes.coletar_todas())


class HMI_Mercado(object):
    def __init__(self, HMI):
        self.HMI = HMI
        QToolTip.setFont(QFont('Arial', 12))

    def CreatePage5(self):
        self.CreatePage13() # Mudar isso aqui, criar outro ramo provavelmente. Com loggedIn True da pra salvar preferências pessoais, tipo ativo favorito etc

    def CreatePage13(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Background_2 = QLabel()
        Background_2 = 'rgb(0, 0, 0)'
        self.Background_2.setStyleSheet("background-color: "+Background_2)

        self.Background_3 = QLabel()
        Background_3 = 'rgb(0, 0, 0)'
        self.Background_3.setStyleSheet("background-color: "+Background_3)

        self.Background_4 = QLabel()
        Background_4 = 'rgb(0, 0, 0)'
        self.Background_4.setStyleSheet("background-color: "+Background_4)

        self.HMI.Label_Titulo = QLabel('Análise do mercado')
        self.HMI.Label_Titulo.setStyleSheet('color: white')
        self.HMI.Label_Titulo.setFont(self.HMI.font30)
        self.HMI.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.HMI.Gif_Mercado1 = QLabel()
        self.HMI.Movie_Mercado1 = QMovie("./images/AnaliseDoMercadoGifIcone.gif")
        self.HMI.Movie_Mercado1.setScaledSize(QSize().scaled(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
        self.HMI.Gif_Mercado1.setMovie(self.HMI.Movie_Mercado1)
        self.HMI.Movie_Mercado1.start()

        self.HMI.Button_Mercado1 = QPushButton("Análise do Mercado\nModelo Firnas")
        # self.HMI.Button_Mercado1.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['Tributacao'].page_id))
        self.HMI.Button_Mercado1.setFont(self.HMI.font24)
        self.HMI.Button_Mercado1.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_Mercado1.setFixedSize(int(self.HMI.frameGeometry().width()/3*.96),int(self.HMI.frameGeometry().height()/5))
        self.HMI.Button_Mercado1.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Mercado1.setToolTip("Análise do Mercado Modelo Firnas")

        self.HMI.Button_MercadoInvisivel1 = QPushButton()
        # self.HMI.Button_MercadoInvisivel1.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['Tributacao'].page_id))
        self.HMI.Button_MercadoInvisivel1.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_MercadoInvisivel1.setFixedSize(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110))
        self.HMI.Button_MercadoInvisivel1.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_MercadoInvisivel1.setToolTip("Análise do Mercado Modelo Firnas")

        self.HMI.Gif_Mercado2 = QLabel()
        self.HMI.Movie_Mercado2 = QMovie("./images/AnaliseDoMercadoGifIcone.gif")
        self.HMI.Movie_Mercado2.setScaledSize(QSize().scaled(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
        self.HMI.Gif_Mercado2.setMovie(self.HMI.Movie_Mercado2)
        self.HMI.Movie_Mercado2.start()

        self.HMI.Button_Mercado2 = QPushButton("Análise do Mercado\nModelo Isa")
        # self.HMI.Button_Mercado2.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['52'].page_id))
        self.HMI.Button_Mercado2.setFont(self.HMI.font24)
        self.HMI.Button_Mercado2.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_Mercado2.setFixedSize(int(self.HMI.frameGeometry().width()/3*.96),int(self.HMI.frameGeometry().height()/5))
        self.HMI.Button_Mercado2.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Mercado2.setToolTip("Análise do Mercado Modelo Isa")

        self.HMI.Button_MercadoInvisivel2 = QPushButton()
        # self.HMI.Button_MercadoInvisivel2.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['52'].page_id))
        self.HMI.Button_MercadoInvisivel2.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_MercadoInvisivel2.setFixedSize(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110))
        self.HMI.Button_MercadoInvisivel2.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_MercadoInvisivel2.setToolTip("Análise do Mercado Modelo Isa")

        self.HMI.Gif_Mercado3 = QLabel()
        self.HMI.Movie_Mercado3 = QMovie("./images/AnaliseDoMercadoGifIcone.gif")
        self.HMI.Movie_Mercado3.setScaledSize(QSize().scaled(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
        self.HMI.Gif_Mercado3.setMovie(self.HMI.Movie_Mercado3)
        self.HMI.Movie_Mercado3.start()

        self.HMI.Button_Mercado3 = QPushButton("Análise do Mercado\nModelo Cabrero")
        self.HMI.Button_Mercado3.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['AnaliseMercadoCaio'].page_id))
        self.HMI.Button_Mercado3.setFont(self.HMI.font24)
        self.HMI.Button_Mercado3.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_Mercado3.setFixedSize(int(self.HMI.frameGeometry().width()/3*.96),int(self.HMI.frameGeometry().height()/5))
        self.HMI.Button_Mercado3.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Mercado3.setToolTip("Análise do Mercado Modelo Cabrero")

        self.HMI.Button_MercadoInvisivel3 = QPushButton()
        self.HMI.Button_MercadoInvisivel3.pressed.connect(lambda: self.HMI.CreatePage(PAGE_BY_NAME['AnaliseMercadoCaio'].page_id))
        self.HMI.Button_MercadoInvisivel3.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.HMI.Button_MercadoInvisivel3.setFixedSize(int(self.HMI.frameGeometry().width()/3*.98),int(self.HMI.frameGeometry().height()*4/5-110))
        self.HMI.Button_MercadoInvisivel3.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_MercadoInvisivel3.setToolTip("Análise do Mercado Modelo Cabrero")

        if self.HMI.frameGeometry().width() < self.HMI.screen_width*0.7:
            self.HMI.Button_Mercado1.setFont(self.HMI.font20)
            self.HMI.Button_Mercado2.setFont(self.HMI.font20)
            self.HMI.Button_Mercado3.setFont(self.HMI.font20)
        else:
            self.HMI.Button_Mercado1.setFont(self.HMI.font24)
            self.HMI.Button_Mercado2.setFont(self.HMI.font24)
            self.HMI.Button_Mercado3.setFont(self.HMI.font24)

        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.Background_1, 0, 0, 1, 3)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.Background_2, 0, 0, 5, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.Background_3, 0, 1, 5, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.Background_4, 0, 2, 5, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Label_Titulo, 0, 0, 1, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Gif_Mercado1, 0, 0, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_MercadoInvisivel1, 0, 0, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_Mercado1, 4, 0, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Gif_Mercado2, 0, 1, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_MercadoInvisivel2, 0, 1, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_Mercado2, 4, 1, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Gif_Mercado3, 0, 2, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_MercadoInvisivel3, 0, 2, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_Mercado3, 4, 2, 1, 1)

    def CreatePage51(self):pass

    def CreatePage52(self):pass

    # ------------------------------------------------------------------
    # Página 53 — Modelo Cabrero (desempenho/análise do Caio)
    #
    # Arquitetura pensada para crescer: cada feature é um PAINEL
    # independente, construído por um método ``_Painel<Nome>_Mercado53``
    # que retorna o widget pronto (e dispara sua própria coleta em
    # QThread, se precisar). O layout é só o registro PAINEIS abaixo:
    # (método construtor, linha, coluna, rowspan, colspan) na grade 5x3.
    #
    # Para adicionar uma feature nova:
    #   1. lógica/dados em src/app/core/<NovoModulo>.py (sem GUI);
    #   2. método _Painel<NovaFeature>_Mercado53(self) -> QWidget;
    #   3. uma linha no registro PAINEIS_MERCADO53 ajustando a grade.
    # Nenhum painel conhece os outros; título (linha 0) e status
    # (linha 4) são da página, não dos painéis.
    # ------------------------------------------------------------------
    def CreatePage53(self):
        self.Background_1 = QLabel()
        self.Background_1.setStyleSheet("background-color: rgb(0, 0, 0)")

        self.HMI.Label_Titulo = QLabel('Análise do Mercado — Modelo Cabrero')
        self.HMI.Label_Titulo.setStyleSheet('color: white')
        self.HMI.Label_Titulo.setFont(self.HMI.font30)
        self.HMI.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.HMI.Label_Status_Mercado53 = QLabel(
            'Carregando dados do Ipeadata (CAGED e Ibovespa)...')
        self.HMI.Label_Status_Mercado53.setStyleSheet('color: orange')
        self.HMI.Label_Status_Mercado53.setFont(self.HMI.font14)
        self.HMI.Label_Status_Mercado53.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.HMI.Label_Status_Mercado53.setWordWrap(True)

        # Registro de painéis da página (ver arquitetura acima).
        paineis = [
            (self._PainelGrafico_Mercado53,        1, 0, 3, 2),
            (self._PainelRecomendacoes_Mercado53,  1, 2, 3, 1),
            # Próximas features entram aqui, ex.:
            # (self._Painel<NovaFeature>_Mercado53, linha, coluna, rowspan, colspan),
        ]
        grade = self.HMI.F_GLayout[self.HMI.GCount-1]
        grade.addWidget(self.Background_1, 0, 0, 5, 3)
        grade.addWidget(self.HMI.Label_Titulo, 0, 0, 1, 3,
                        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        for construir, linha, coluna, rowspan, colspan in paineis:
            grade.addWidget(construir(), linha, coluna, rowspan, colspan)
        grade.addWidget(self.HMI.Label_Status_Mercado53, 4, 0, 1, 3,
                        Qt.AlignmentFlag.AlignCenter)

    def _PainelGrafico_Mercado53(self):
        """Painel: derivada da razão de emprego (CAGED) x Ibovespa, MM6."""
        # Canvas vazio enquanto os dados não chegam.
        self.HMI.Figura_Mercado53 = Figure(figsize=(13, 6))
        self.HMI.Figura_Mercado53.patch.set_facecolor('black')
        self.HMI.GraphWidget_Mercado53 = FigureCanvas(self.HMI.Figura_Mercado53)
        # Coleta em segundo plano para não travar a interface.
        self.HMI.setCursor(QCursor(Qt.CursorShape.WaitCursor))
        self.Thread_Mercado53 = Thread_AnaliseMercadoCaio()
        self.Thread_Mercado53.resultado_pronto.connect(self.PlotarGrafico_Mercado53)
        self.Thread_Mercado53.erro_ocorrido.connect(self.MostrarErro_Mercado53)
        self.Thread_Mercado53.start()
        return self.HMI.GraphWidget_Mercado53

    def _PainelRecomendacoes_Mercado53(self):
        """Painel: Top 10 Compra / Top 10 Venda por fonte + lista completa."""
        self.HMI.Painel_Recomendacoes53 = QWidget()
        self.HMI.Painel_Recomendacoes53.setStyleSheet(
            'background-color: black; color: white')
        layout_painel = QVBoxLayout(self.HMI.Painel_Recomendacoes53)
        self.HMI.Label_Recomendacoes53 = QLabel(
            'Recomendações (sinal mensal, horizonte > 6 meses)\nCarregando fontes...')
        self.HMI.Label_Recomendacoes53.setFont(self.HMI.font14)
        self.HMI.Label_Recomendacoes53.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.HMI.Label_Recomendacoes53.setWordWrap(True)
        layout_painel.addWidget(self.HMI.Label_Recomendacoes53)
        self.HMI.Abas_Recomendacoes53 = QTabWidget()
        self.HMI.Abas_Recomendacoes53.setStyleSheet(
            'QTabWidget::pane {border: 1px solid rgb(60,60,60)} '
            'QTabBar::tab {background-color: rgb(30,30,30); color: white; '
            'padding: 4px} QTabBar::tab:selected '
            '{background-color: rgb(60,60,60)}')
        self.Listas_Recomendacoes53 = {}
        for fonte in Recomendacoes.FONTES:
            aba = QWidget()
            layout_aba = QVBoxLayout(aba)
            lista = QListWidget()
            lista.setStyleSheet('background-color: black; color: white; '
                                'border: none')
            lista.setFont(self.HMI.font12)
            layout_aba.addWidget(lista)
            self.Listas_Recomendacoes53[fonte] = lista
            self.HMI.Abas_Recomendacoes53.addTab(aba, fonte)
        layout_painel.addWidget(self.HMI.Abas_Recomendacoes53)
        self.HMI.Button_ListaCompleta53 = QPushButton(
            'Ver lista completa (com filtros)')
        self.HMI.Button_ListaCompleta53.setFont(self.HMI.font14)
        self.HMI.Button_ListaCompleta53.setStyleSheet(
            'QPushButton {background-color: rgb(30,30,30); color: white; '
            'border: 1px solid rgb(60,60,60); padding: 6px}')
        self.HMI.Button_ListaCompleta53.setCursor(
            QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_ListaCompleta53.setEnabled(False)
        self.HMI.Button_ListaCompleta53.pressed.connect(
            self.AbrirListaCompleta_Mercado53)
        layout_painel.addWidget(self.HMI.Button_ListaCompleta53)
        self.Recomendacoes_PorFonte53 = None
        self.Recomendacoes_Convergentes53 = {}

        self.Thread_Recomendacoes53 = Thread_Recomendacoes()
        self.Thread_Recomendacoes53.resultado_pronto.connect(
            self.PreencherRecomendacoes_Mercado53)
        self.Thread_Recomendacoes53.start()
        return self.HMI.Painel_Recomendacoes53

    def PreencherRecomendacoes_Mercado53(self, por_fonte):
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        self.Recomendacoes_PorFonte53 = por_fonte
        convergentes = Recomendacoes.convergencias(por_fonte)
        self.Recomendacoes_Convergentes53 = convergentes
        for fonte, lista in self.Listas_Recomendacoes53.items():
            lista.clear()
            dados = por_fonte.get(fonte, {'registros': [], 'erro': 'sem dados'})
            if dados['erro']:
                item = QListWidgetItem('Indisponível: %s' % dados['erro'])
                item.setForeground(QBrush(QColor(255, 180, 80)))
                lista.addItem(item)
                continue
            for titulo, registros, cor in (
                    ('— Top 10 Compra —',
                     Recomendacoes.top_compra(dados['registros']),
                     QColor(120, 255, 150)),
                    ('— Top 10 Venda —',
                     Recomendacoes.top_venda(dados['registros']),
                     QColor(255, 130, 130))):
                cabecalho = QListWidgetItem(titulo)
                cabecalho.setForeground(QBrush(cor))
                fonte_negrito = QFont()
                fonte_negrito.setBold(True)
                cabecalho.setFont(fonte_negrito)
                lista.addItem(cabecalho)
                for registro in registros:
                    convergente = registro['ticker'] in convergentes
                    texto = '%s%s  %+.2f' % (
                        '★ ' if convergente else '', registro['ticker'],
                        registro['score'])
                    item = QListWidgetItem(texto)
                    item.setForeground(QBrush(cor))
                    if convergente:
                        item.setBackground(QBrush(QColor(90, 70, 0)))
                        item.setFont(fonte_negrito)
                        item.setToolTip('Convergente: %s concordam em %s' % (
                            ' + '.join(
                                convergentes[registro['ticker']]['fontes']),
                            convergentes[registro['ticker']]['recomendacao']))
                    lista.addItem(item)
        self.HMI.Label_Recomendacoes53.setText(
            'Recomendações (sinal mensal, horizonte > 6 meses)\n'
            '★ = convergente (≥2 fontes concordam)')
        self.HMI.Button_ListaCompleta53.setEnabled(True)

    def AbrirListaCompleta_Mercado53(self):
        if not self.Recomendacoes_PorFonte53:
            return
        janela = RecomendacoesWindow(
            self.HMI, self.Recomendacoes_PorFonte53,
            self.Recomendacoes_Convergentes53, parent=self.HMI)
        janela.exec_()

    def PlotarGrafico_Mercado53(self, resultado):
        self.HMI.unsetCursor()
        # Se o usuário já saiu da página, não desenha por cima de outra tela.
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        df = resultado['dados']
        defasagem = resultado['defasagem_otima']
        r = resultado['r_otimo']

        figura = self.HMI.Figura_Mercado53
        figura.clear()
        eixo = figura.add_subplot(111)
        eixo.set_facecolor('black')
        eixo.plot(df.index, df['z_derivada'], color='#e74c3c', lw=2,
                  label='Derivada da razão MM6, z ponderado')
        # Ibovespa invertido (correlação negativa) e defasado no ponto ótimo.
        eixo.plot(df.index, -df['z_ibov'].shift(-defasagem),
                  color='#5dade2', lw=2,
                  label=('− Ibovespa var12 MM6 defasado %+d meses '
                         '(ótimo, r=%.2f), z ponderado' % (defasagem, r)))
        for inicio, fim in AnaliseMercadoCaio.EPISODIOS_PESO_REDUZIDO:
            eixo.axvspan(pd.Timestamp(inicio), pd.Timestamp(fim),
                         color='orange', alpha=0.15)
        eixo.axhline(0, color='gray', ls='--')
        eixo.grid(alpha=0.3)
        eixo.set_ylabel('σ (ponderado)', color='white')
        eixo.set_title('Média móvel 6 meses — defasagem ótima %+d meses (r=%.2f)'
                       % (defasagem, r), color='white')
        eixo.tick_params(colors='white')
        for borda in eixo.spines.values():
            borda.set_color('white')
        legenda = eixo.legend(fontsize=9)
        legenda.get_frame().set_facecolor('black')
        for texto in legenda.get_texts():
            texto.set_color('white')
        figura.tight_layout()
        self.HMI.GraphWidget_Mercado53.draw()

        self.HMI.Label_Status_Mercado53.setStyleSheet('color: white')
        self.HMI.Label_Status_Mercado53.setText(
            'Razão desligamentos/admissões (CAGED, 12m) x Ibovespa (var. 12m), '
            'MM6, peso 0,25 em Dilma 2 e pandemia (faixas laranja). '
            'Suavização infla a correlação e correlação não é causalidade.')

    def MostrarErro_Mercado53(self, mensagem):
        self.HMI.unsetCursor()
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        self.HMI.Label_Status_Mercado53.setStyleSheet('color: red')
        self.HMI.Label_Status_Mercado53.setText(
            'Não foi possível carregar a análise. %s '
            'Verifique a conexão e tente abrir a página novamente.' % mensagem)