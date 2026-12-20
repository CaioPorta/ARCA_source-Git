# -*- coding: utf-8 -*-
"""
Mercado behaviour split into a single concern.
HMI_PageBuilders - pagebuilders helpers (inherited by the composition root).
"""
from PyQt5.QtGui import (QBrush, QColor, QCursor, QFont, QMovie)
from PyQt5.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QListWidget,
                             QListWidgetItem, QPushButton, QSpinBox,
                             QInputDialog, QLineEdit, QMessageBox, QTabWidget, QToolTip,
                             QVBoxLayout, QWidget)
from PyQt5.QtCore import (QSize, Qt, QThread, pyqtSignal)
from PyQt5 import sip

from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
import pandas as pd

from ui.pages import (PAGE_BY_NAME)
import core.AnaliseMercadoCaio as AnaliseMercadoCaio
from ui.popup.RecomendacoesWindow import RecomendacoesWindow
import core.RecomendacoesMercado as Recomendacoes


def criar_figura_mercado53():
    """Figura do gráfico do Modelo Cabrero.

    Layout `constrained` em vez de `tight_layout()`: o canvas fica
    numa coluna estreita da página e, com título em duas linhas,
    legenda longa e colorbar, o tight layout colapsava as margens
    e emitia "UserWarning: Tight layout not applied" sem aplicar
    layout nenhum. O constrained layout recalcula as margens a
    cada desenho (inclusive ao redimensionar a janela) e sobrevive
    ao `figura.clear()` entre um gráfico e outro.
    """
    figura = Figure(figsize=(13, 6), layout='constrained')
    figura.patch.set_facecolor('black')
    return figura


class Thread_AnaliseMercadoCaio(QThread):
    """Analisa fora da thread da interface. Sem cache são ~15 s de
    rede (coleta); com `dados_brutos` em cache, trocar a defasagem
    não recoletar nada, só refaz a varredura da MM ótima."""
    resultado_pronto = pyqtSignal(object)
    erro_ocorrido = pyqtSignal(str)

    def __init__(self, defasagem=AnaliseMercadoCaio.DEFASAGEM_PADRAO,
                 dados_brutos=None, forcar_coleta=False):
        super().__init__()
        self.defasagem = defasagem
        self.dados_brutos = dados_brutos
        self.forcar_coleta = forcar_coleta

    def run(self):
        try:
            self.resultado_pronto.emit(AnaliseMercadoCaio.analisar(
                defasagem=self.defasagem, dados_brutos=self.dados_brutos,
                forcar_coleta=self.forcar_coleta))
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
        try:
            resultado = Recomendacoes.coletar_todas()
        except Exception as erro:  # nunca deixar o painel em "carregando"
            resultado = {fonte: {'registros': [],
                                 'erro': 'erro inesperado: %s' % erro}
                         for fonte in Recomendacoes.FONTES}
        self.resultado_pronto.emit(resultado)


class HMI_PageBuilders:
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
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Label_Titulo, 0, 0, 1, 4, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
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
    # Nenhum painel conhece os outros; o título (linha 0) é da
    # página, e a explicação/status do gráfico mora dentro do
    # painel do gráfico, alinhada à coluna dele (não à página).
    # ------------------------------------------------------------------
    def CreatePage53(self):
        # Análise do Mercado — Modelo Cabrero (Caio):
        # derivada da razão de emprego formal (CAGED) x Ibovespa,
        # curvas normalizadas (z ponderado). O usuário escolhe a
        # defasagem (meses inteiros, padrão -1) e o programa encontra
        # a janela da média móvel (MM) ótima para ela. Painel lateral
        # com recomendações Compra/Venda por fonte (horizonte > 6 meses).
        self.Background_1 = QLabel()
        self.Background_1.setStyleSheet("background-color: rgb(0, 0, 0)")

        self.HMI.Label_Titulo = QLabel('Análise do Mercado — Modelo Cabrero (longo prazo)')
        self.HMI.Label_Titulo.setStyleSheet('color: white')
        self.HMI.Label_Titulo.setFont(self.HMI.font30)
        self.HMI.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Registro de painéis da página (ver arquitetura acima).
        paineis = [
            (self._PainelGrafico_Mercado53,        1, 0, 4, 2),
            (self._PainelRecomendacoes_Mercado53,  1, 2, 4, 1),
            # Próximas features entram aqui, ex.:
            # (self._Painel<NovaFeature>_Mercado53, linha, coluna, rowspan, colspan),
        ]
        grade = self.HMI.F_GLayout[self.HMI.GCount-1]
        grade.addWidget(self.Background_1, 0, 0, 5, 3)
        grade.addWidget(self.HMI.Label_Titulo, 0, 0, 1, 3,
                        Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        for construir, linha, coluna, rowspan, colspan in paineis:
            grade.addWidget(construir(), linha, coluna, rowspan, colspan)

    def _PainelGrafico_Mercado53(self):
        """Painel: emprego formal (CAGED) x Ibovespa, defasagem escolhida
        pelo usuário e MM ótima por varredura (ver core)."""
        self.HMI.Painel_Grafico53 = QWidget()
        self.HMI.Painel_Grafico53.setStyleSheet(
            'background-color: black; color: white')
        layout_painel = QVBoxLayout(self.HMI.Painel_Grafico53)

        # Entrada da defasagem desejada (meses inteiros) + recalcular.
        layout_defasagem = QHBoxLayout()
        self.HMI.Label_Defasagem_Mercado53 = QLabel(
            'Defasagem desejada (meses, negativo = bolsa antes):')
        self.HMI.Label_Defasagem_Mercado53.setStyleSheet('color: white')
        self.HMI.Label_Defasagem_Mercado53.setFont(self.HMI.font14)
        self.HMI.Label_Defasagem_Mercado53.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout_defasagem.addWidget(self.HMI.Label_Defasagem_Mercado53)

        self.HMI.SpinBox_Defasagem_Mercado53 = QSpinBox()
        self.HMI.SpinBox_Defasagem_Mercado53.setRange(
            -AnaliseMercadoCaio.DEFASAGEM_MAXIMA,
            AnaliseMercadoCaio.DEFASAGEM_MAXIMA)
        self.HMI.SpinBox_Defasagem_Mercado53.setValue(
            AnaliseMercadoCaio.DEFASAGEM_PADRAO)
        self.HMI.SpinBox_Defasagem_Mercado53.setSuffix(' meses')
        self.HMI.SpinBox_Defasagem_Mercado53.setFont(self.HMI.font14)
        self.HMI.SpinBox_Defasagem_Mercado53.setToolTip(
            'Defasagem em meses inteiros. O programa procura a média '
            'móvel (MM) ótima para essa defasagem.')
        layout_defasagem.addWidget(self.HMI.SpinBox_Defasagem_Mercado53)

        self.HMI.Button_Recalcular_Mercado53 = QPushButton(
            'Recalcular (achar MM ótima)')
        self.HMI.Button_Recalcular_Mercado53.setFont(self.HMI.font14)
        self.HMI.Button_Recalcular_Mercado53.setCursor(
            QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Recalcular_Mercado53.pressed.connect(
            self.Recalcular_Mercado53)
        layout_defasagem.addWidget(self.HMI.Button_Recalcular_Mercado53)
        layout_painel.addLayout(layout_defasagem)

        # Atualizar: tenta coletar de novo na API (ignora o cache em
        # memória e o CSV local; conseguindo, atualiza gráfico e cache).
        self.HMI.Button_Atualizar_Mercado53 = QPushButton('Atualizar dados')
        self.HMI.Button_Atualizar_Mercado53.setFont(self.HMI.font14)
        self.HMI.Button_Atualizar_Mercado53.setCursor(
            QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Atualizar_Mercado53.setToolTip(
            'Coleta os dados de novo no Ipeadata e atualiza o gráfico '
            'e a cópia local usada quando o PC está offline.')
        self.HMI.Button_Atualizar_Mercado53.pressed.connect(
            self.Atualizar_Mercado53)
        layout_defasagem.addWidget(self.HMI.Button_Atualizar_Mercado53)

        # Canvas vazio enquanto os dados não chegam.
        self.HMI.Figura_Mercado53 = criar_figura_mercado53()
        self.HMI.GraphWidget_Mercado53 = FigureCanvas(self.HMI.Figura_Mercado53)

        # Gif de loading sobre o gráfico enquanto a coleta/análise
        # roda na thread, mesmo padrão do botão de atualizar cotações
        # do cabeçalho (QMovie em ./images/Loading4.gif). Começa
        # escondido; Recalcular_Mercado53 mostra e dá play, e o
        # fim (gráfico, cache ou erro) para e esconde.
        self.HMI.Gif_Loading_Mercado53 = QLabel()
        self.HMI.Movie_Loading_Mercado53 = QMovie("./images/Loading4.gif")
        self.HMI.Movie_Loading_Mercado53.setScaledSize(QSize().scaled(int(self.HMI.frameGeometry().width()),int(self.HMI.frameGeometry().height()/5*.95), Qt.KeepAspectRatio))
        self.HMI.Gif_Loading_Mercado53.setMovie(
            self.HMI.Movie_Loading_Mercado53)
        self.HMI.Movie_Loading_Mercado53.jumpToFrame(0)
        self.HMI.Gif_Loading_Mercado53.hide()

        # Grade 1x1: gif sobreposto ao centro do canvas.
        grade_grafico = QGridLayout()
        grade_grafico.setContentsMargins(0, 0, 0, 0)
        grade_grafico.addWidget(self.HMI.GraphWidget_Mercado53, 0, 0)
        grade_grafico.addWidget(self.HMI.Gif_Loading_Mercado53, 0, 0,
                                Qt.AlignmentFlag.AlignCenter)
        layout_painel.addLayout(grade_grafico)

        # Explicação/status do gráfico dentro do painel, para ficar
        # alinhada à coluna do gráfico (2/3 da página) e não
        # centralizada na página inteira, sob as recomendações.
        self.HMI.Label_Status_Mercado53 = QLabel(
            'Carregando dados do Ipeadata (CAGED e Ibovespa)...')
        self.HMI.Label_Status_Mercado53.setStyleSheet('color: orange')
        self.HMI.Label_Status_Mercado53.setFont(self.HMI.font14)
        self.HMI.Label_Status_Mercado53.setAlignment(
            Qt.AlignmentFlag.AlignCenter)
        self.HMI.Label_Status_Mercado53.setWordWrap(True)
        layout_painel.addWidget(self.HMI.Label_Status_Mercado53)

        self.Recalcular_Mercado53()
        return self.HMI.Painel_Grafico53

    def _PainelRecomendacoes_Mercado53(self):
        """Painel: Top 10 Compra / Top 10 Venda por fonte + lista completa."""
        self.HMI.Painel_Recomendacoes53 = QWidget()
        self.HMI.Painel_Recomendacoes53.setStyleSheet(
            'background-color: black; color: white')
        layout_painel = QVBoxLayout(self.HMI.Painel_Recomendacoes53)
        self.HMI.Label_Recomendacoes53 = QLabel(
            'Recomendações (sinal mensal, horizonte para além de 6 meses)\nCarregando fontes...')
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
        self.HMI.Button_TokenBrapi53 = QPushButton()
        self.HMI.Button_TokenBrapi53.setFont(self.HMI.font14)
        self.HMI.Button_TokenBrapi53.setStyleSheet(
            'QPushButton {background-color: rgb(30,30,30); color: white; '
            'border: 1px solid rgb(60,60,60); padding: 6px}')
        self.HMI.Button_TokenBrapi53.setCursor(
            QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_TokenBrapi53.pressed.connect(
            self.ConfigurarTokenBrapi_Mercado53)
        layout_painel.addWidget(self.HMI.Button_TokenBrapi53)
        self._AtualizarBotaoTokenBrapi53()
        self.Recomendacoes_PorFonte53 = None
        self.Recomendacoes_Convergentes53 = {}

        self._ColetarRecomendacoes53()
        return self.HMI.Painel_Recomendacoes53

    def _AtualizarBotaoTokenBrapi53(self):
        configurado = Recomendacoes.carregar_token_brapi() is not None
        self.HMI.Button_TokenBrapi53.setText(
            'Token brapi: configurado (trocar/remover)' if configurado
            else 'Token brapi: não configurado (inserir)')

    def _ColetarRecomendacoes53(self):
        self.Thread_Recomendacoes53 = Thread_Recomendacoes()
        self.Thread_Recomendacoes53.resultado_pronto.connect(
            self.PreencherRecomendacoes_Mercado53)
        self.Thread_Recomendacoes53.start()

    def ConfigurarTokenBrapi_Mercado53(self):
        # Token entra só pela GUI (nunca variável de ambiente) e fica
        # guardado localmente; o campo abre vazio, sem mostrar o atual.
        configurado = Recomendacoes.carregar_token_brapi() is not None
        texto, aceito = QInputDialog.getText(
            self.HMI, 'Token brapi',
            'Cole o token gratuito de https://brapi.dev/dashboard '
            '(fica guardado só neste computador).'
            + ('\nDeixe vazio e confirme para remover o atual.'
               if configurado else ''),
            QLineEdit.Password)
        if not aceito:
            return
        if not texto.strip():
            if configurado:
                Recomendacoes.remover_token_brapi()
        else:
            try:
                Recomendacoes.salvar_token_brapi(texto)
            except ValueError as erro:
                QMessageBox.warning(self.HMI, 'Token brapi', str(erro))
                return
        self._AtualizarBotaoTokenBrapi53()
        if not self.Thread_Recomendacoes53.isRunning():
            self._ColetarRecomendacoes53()

    def PreencherRecomendacoes_Mercado53(self, por_fonte):
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        # A coleta é assíncrona: se a página foi reconstruída/destruída
        # enquanto a thread rodava, as listas antigas já foram deletadas
        # pelo Qt e tocar nelas levanta RuntimeError no event loop.
        if any(sip.isdeleted(lista)
               for lista in getattr(self, 'Listas_Recomendacoes53', {}).values()):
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
        # Coerência offline: sem nenhum registro (ex.: sem internet),
        # o botão da lista completa fica desabilitado e o rótulo diz
        # que as fontes estão indisponíveis, em vez de fingir sucesso.
        tem_registros = any(dados.get('registros')
                            for dados in por_fonte.values())
        if tem_registros:
            self.HMI.Label_Recomendacoes53.setText(
                'Recomendações (sinal mensal, horizonte para além de 6 meses)\n'
                '★ = convergente (2 fontes ou mais concordam)')
        else:
            self.HMI.Label_Recomendacoes53.setText(
                'Recomendações indisponíveis\n'
                'Verifique a conexão e abra a página novamente.')
        self.HMI.Button_ListaCompleta53.setEnabled(tem_registros)

    def AbrirListaCompleta_Mercado53(self):
        if not self.Recomendacoes_PorFonte53:
            return
        janela = RecomendacoesWindow(
            self.HMI, self.Recomendacoes_PorFonte53,
            self.Recomendacoes_Convergentes53, parent=self.HMI)
        janela.exec_()

    def _MostrarLoading_Mercado53(self):
        self.HMI.Gif_Loading_Mercado53.show()
        self.HMI.Movie_Loading_Mercado53.start()

    def _EsconderLoading_Mercado53(self):
        # getattr: a thread pode terminar depois de o usuário sair
        # da página e os widgets serem recriados/apagados.
        movie = getattr(self.HMI, 'Movie_Loading_Mercado53', None)
        if movie is not None:
            movie.stop()
        gif = getattr(self.HMI, 'Gif_Loading_Mercado53', None)
        if gif is not None:
            gif.hide()

    def Atualizar_Mercado53(self):
        # Botão Atualizar: recoletar na API mesmo já tendo dados.
        self.Recalcular_Mercado53(forcar_coleta=True)

    def Recalcular_Mercado53(self, forcar_coleta=False):
        # (Re)analisa na defasagem do SpinBox, em segundo plano para
        # não travar a interface; com cache, sem recoletar.
        if getattr(self, 'Thread_Mercado53', None) is not None \
                and self.Thread_Mercado53.isRunning():
            return
        defasagem = self.HMI.SpinBox_Defasagem_Mercado53.value()
        self.HMI.Label_Status_Mercado53.setStyleSheet('color: orange')
        self.HMI.Label_Status_Mercado53.setText(
            'Procurando a MM ótima para a defasagem de %+d meses...'
            % defasagem if getattr(self, 'DadosBrutos_Mercado53', None) is not None
            and not forcar_coleta else
            'Carregando dados do Ipeadata (CAGED e Ibovespa)...')
        self.HMI.Button_Recalcular_Mercado53.setEnabled(False)
        self.HMI.Button_Atualizar_Mercado53.setEnabled(False)
        self._MostrarLoading_Mercado53()
        self.HMI.setCursor(QCursor(Qt.CursorShape.WaitCursor))
        self.Thread_Mercado53 = Thread_AnaliseMercadoCaio(
            defasagem=defasagem,
            dados_brutos=getattr(self, 'DadosBrutos_Mercado53', None),
            forcar_coleta=forcar_coleta)
        self.Thread_Mercado53.resultado_pronto.connect(self.PlotarGrafico_Mercado53)
        self.Thread_Mercado53.erro_ocorrido.connect(self.MostrarErro_Mercado53)
        self.Thread_Mercado53.start()

    def PlotarGrafico_Mercado53(self, resultado):
        self._EsconderLoading_Mercado53()
        self.HMI.unsetCursor()
        # Se o usuário já saiu da página, não desenha por cima de outra tela.
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        self.DadosBrutos_Mercado53 = resultado['dados_brutos']
        self.HMI.Button_Recalcular_Mercado53.setEnabled(True)
        self.HMI.Button_Atualizar_Mercado53.setEnabled(True)
        df = resultado['dados']
        defasagem = resultado['defasagem']
        mm = resultado['mm_otima']
        # O núcleo calcula a correlação da derivada da razão
        # demissões/admissões com o Ibovespa (negativa). No gráfico
        # plotamos a razão INVERTIDA (admissões/demissões) e o
        # Ibovespa direto, então o sinal do r exibido inverte:
        # as curvas plotadas têm correlação positiva. A defasagem
        # escolhida não muda (a varredura é por |r|).
        r = -resultado['r_otimo']

        figura = self.HMI.Figura_Mercado53
        figura.clear()
        eixo = figura.add_subplot(111)
        eixo.set_facecolor('black')
        # Razão invertida: vermelha sobe = razão admissões/demissões
        # subindo = emprego formal melhorando. Azul sobe = Ibovespa
        # (direto, sem inverter) subindo. As duas sobem juntas em
        # tempos bons e caem juntas em crise.
        curva_emprego = -df['z_derivada']
        eixo.plot(df.index, curva_emprego, color='#e74c3c', lw=2,
                  label=('Emprego formal melhorando ↑ / piorando ↓\n'
                         '(variação da razão admissões/demissões, '
                         'MM%d)' % mm))
        # Ibovespa direto (não invertido), na defasagem pedida.
        curva_ibov = df['z_ibov'].shift(-defasagem)
        eixo.plot(df.index, curva_ibov,
                  color='#5dade2', lw=2,
                  label=('Bolsa subindo ↑ / caindo ↓ (Ibovespa,\n'
                         'variação em 12 meses, MM%d, defasado %+d mês)'
                         % (mm, defasagem)))
        # Bolinhas nos cruzamentos das curvas, nos dois sentidos:
        # PREENCHIMENTO pelo ângulo de cruzamento (verde claro =
        # toque suave, vermelho = cruzamento mais fechado),
        # NORMALIZADO pelo maior ângulo de todos os cruzamentos;
        # BORDA pela direção (verde = razão cruza o Ibovespa pra
        # cima, vermelha = pra baixo). Cor relativa: pode mudar
        # quando dados novos alterarem o ângulo máximo. Ângulo
        # definido pelas inclinações em dz/mês — ver
        # core/AnaliseMercadoCaio.py.
        cruzamentos = AnaliseMercadoCaio.cruzamentos_curvas(
            curva_emprego.values, curva_ibov.values,
            normalizar_cor_pelo_maximo=True)
        if cruzamentos:
            angulo_maximo = max(c['angulo_graus'] for c in cruzamentos)
            rotulos = {
                'subindo': 'Razão cruza o Ibovespa pra cima ↑ '
                           '(borda verde)',
                'descendo': 'Razão cruza o Ibovespa pra baixo ↓ '
                            '(borda vermelha)',
            }
            for sentido in ('subindo', 'descendo'):
                grupo = [c for c in cruzamentos
                         if c['direcao'] == sentido]
                if not grupo:
                    continue
                datas = []
                for cruzamento in grupo:
                    posicao = cruzamento['posicao']
                    indice = min(int(posicao), len(df.index) - 2)
                    fracao = posicao - indice
                    datas.append(df.index[indice]
                                 + fracao * (df.index[indice + 1]
                                             - df.index[indice]))
                eixo.scatter(
                    datas, [c['y'] for c in grupo],
                    c=[c['cor'] for c in grupo], s=90, zorder=5,
                    edgecolors=AnaliseMercadoCaio
                    .COR_BORDA_CRUZAMENTO[sentido],
                    linewidths=2.0, label=rotulos[sentido])
            # Colorbar na faixa real de ângulos (0 ao máximo global),
            # com as mesmas cores normalizadas do preenchimento.
            mapa_cores = LinearSegmentedColormap.from_list(
                'angulo_cruzamento',
                [AnaliseMercadoCaio.cor_por_angulo(
                    fracao * angulo_maximo, angulo_maximo=angulo_maximo)
                 for fracao in (0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0)])
            ticks = [angulo_maximo * fracao
                     for fracao in (0.0, 0.25, 0.5, 0.75, 1.0)]
            barra = figura.colorbar(
                ScalarMappable(
                    norm=Normalize(0, max(angulo_maximo, 1e-9)),
                    cmap=mapa_cores),
                ax=eixo, ticks=ticks, shrink=0.9)
            barra.ax.set_yticklabels(['%.0f' % tick for tick in ticks])
            barra.set_label(
                'Ângulo do cruzamento (°), preenchimento normalizado '
                'pelo máximo', color='white')
            barra.ax.tick_params(colors='white')
            barra.outline.set_edgecolor('white')
        eventos = AnaliseMercadoCaio.EVENTOS_CATACLISMICOS
        for indice, (_nome, inicio, fim, _peso) in enumerate(eventos):
            eixo.axvspan(
                pd.Timestamp(inicio), pd.Timestamp(fim),
                color='orange', alpha=0.15,
                label=('Eventos cataclísmicos (peso reduzido): '
                       + ', '.join(nome for nome, _i, _f, _p in eventos)
                       ) if indice == 0 else None)
        eixo.axhline(0, color='gray', ls='--')
        eixo.grid(alpha=0.3)
        eixo.set_ylabel('desvios-padrão da média (z ponderado)',
                        color='white')
        eixo.set_title(
            'Emprego formal × Ibovespa — sobem juntas em tempos bons, '
            'caem juntas em crise\n'
            'normalizadas (z ponderado), MM%d (ótima pra defasagem '
            '%+d mês), correlação r=%.2f' % (mm, defasagem, r),
            color='white')
        eixo.tick_params(colors='white')
        for borda in eixo.spines.values():
            borda.set_color('white')
        legenda = eixo.legend(fontsize=9)
        legenda.get_frame().set_facecolor('black')
        for texto in legenda.get_texts():
            texto.set_color('white')
        # Sem tight_layout(): a figura usa constrained layout
        # (ver criar_figura_mercado53), aplicado no draw().
        self.HMI.GraphWidget_Mercado53.draw()

        aviso = resultado.get('aviso')
        self.HMI.Label_Status_Mercado53.setStyleSheet(
            'color: orange' if aviso else 'color: white')
        self.HMI.Label_Status_Mercado53.setText(
            (aviso + ' ' if aviso else '')
            + 'Razão admissões/desligamentos (CAGED, 12m) x Ibovespa (var. 12m). '
            'MM%d escolhida por varredura de MM%d-MM%d meses na '
            'defasagem de %+d meses (o r forma um platô entre janelas '
            'vizinhas; em empate técnico fica a menor MM). '
            'Peso reduzido nos eventos cataclísmicos ('
            % (mm, AnaliseMercadoCaio.MM_MINIMA,
               AnaliseMercadoCaio.MM_MAXIMA, defasagem)
            + ', '.join('%s: %s' % (nome, ('%g' % peso).replace('.', ','))
                        for nome, _i, _f, peso
                        in AnaliseMercadoCaio.EVENTOS_CATACLISMICOS)
            + '; faixas laranja). '
            'Bolinhas = cruzamentos das curvas: preenchimento pelo '
            'ângulo do cruzamento, normalizado pelo maior ângulo da '
            'série (verde claro = toque mais suave, vermelho = '
            'cruzamento mais fechado; cor relativa, pode mudar com '
            'dados novos); borda verde = razão cruza o Ibovespa pra '
            'cima, borda vermelha = pra baixo. '
            'Suavização infla a correlação e correlação não é causalidade.')

    def MostrarErro_Mercado53(self, mensagem):
        self._EsconderLoading_Mercado53()
        self.HMI.unsetCursor()
        self.HMI.Button_Recalcular_Mercado53.setEnabled(True)
        self.HMI.Button_Atualizar_Mercado53.setEnabled(True)
        if self.HMI.PageID != PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
            return
        self.HMI.Label_Status_Mercado53.setStyleSheet('color: red')
        self.HMI.Label_Status_Mercado53.setText(
            'Não foi possível carregar a análise. %s '
            'Verifique a conexão e use o botão Atualizar dados.' % mensagem)
