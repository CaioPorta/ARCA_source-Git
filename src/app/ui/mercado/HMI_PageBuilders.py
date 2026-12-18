# -*- coding: utf-8 -*-
"""
Mercado behaviour split into a single concern.
HMI_PageBuilders - pagebuilders helpers (inherited by the composition root).
"""
from PyQt5.QtGui import (QCursor, QMovie)
from PyQt5.QtWidgets import (QLabel, QPushButton, QSpinBox, QToolTip)
from PyQt5.QtCore import (QSize, Qt, QThread, pyqtSignal)

from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
import pandas as pd

from ui.pages import (PAGE_BY_NAME)
import core.AnaliseMercadoCaio as AnaliseMercadoCaio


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


    def CreatePage53(self):
        # Análise do Mercado — Modelo Cabrero (Caio):
        # derivada da razão de emprego formal (CAGED) x Ibovespa,
        # curvas normalizadas (z ponderado). O usuário escolhe a
        # defasagem (meses inteiros, padrão -1) e o programa encontra
        # a janela da média móvel (MM) ótima para ela.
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

        # Entrada da defasagem desejada (meses inteiros) + recalcular.
        self.HMI.Label_Defasagem_Mercado53 = QLabel(
            'Defasagem desejada (meses, negativo = bolsa antes):')
        self.HMI.Label_Defasagem_Mercado53.setStyleSheet('color: white')
        self.HMI.Label_Defasagem_Mercado53.setFont(self.HMI.font14)
        self.HMI.Label_Defasagem_Mercado53.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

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

        self.HMI.Button_Recalcular_Mercado53 = QPushButton(
            'Recalcular (achar MM ótima)')
        self.HMI.Button_Recalcular_Mercado53.setFont(self.HMI.font14)
        self.HMI.Button_Recalcular_Mercado53.setCursor(
            QCursor(Qt.CursorShape.PointingHandCursor))
        self.HMI.Button_Recalcular_Mercado53.pressed.connect(
            self.Recalcular_Mercado53)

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

        # Canvas vazio enquanto os dados não chegam.
        self.HMI.Figura_Mercado53 = Figure(figsize=(13, 6))
        self.HMI.Figura_Mercado53.patch.set_facecolor('black')
        self.HMI.GraphWidget_Mercado53 = FigureCanvas(self.HMI.Figura_Mercado53)

        # Gif de loading sobre o gráfico enquanto a coleta/análise
        # roda na thread, mesmo padrão do botão de atualizar cotações
        # do cabeçalho (QMovie em ./images/Updating.gif). Começa
        # escondido; Recalcular_Mercado53 mostra e dá play, e o
        # fim (gráfico, cache ou erro) para e esconde.
        self.HMI.Gif_Loading_Mercado53 = QLabel()
        self.HMI.Movie_Loading_Mercado53 = QMovie("./images/Loading4.gif")
        self.HMI.Movie_Loading_Mercado53.setScaledSize(QSize().scaled(int(self.HMI.frameGeometry().width()),int(self.HMI.frameGeometry().height()/5*.95), Qt.KeepAspectRatio))
        self.HMI.Gif_Loading_Mercado53.setMovie(
            self.HMI.Movie_Loading_Mercado53)
        self.HMI.Movie_Loading_Mercado53.jumpToFrame(0)
        self.HMI.Gif_Loading_Mercado53.hide()

        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.Background_1, 0, 0, 6, 4)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Label_Titulo, 0, 0, 1, 4, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Label_Defasagem_Mercado53, 1, 0, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.SpinBox_Defasagem_Mercado53, 1, 1, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_Recalcular_Mercado53, 1, 2, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Button_Atualizar_Mercado53, 1, 3, 1, 1)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.GraphWidget_Mercado53, 2, 0, 3, 4)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Gif_Loading_Mercado53, 2, 0, 3, 4, Qt.AlignmentFlag.AlignCenter)
        self.HMI.F_GLayout[self.HMI.GCount-1].addWidget(self.HMI.Label_Status_Mercado53, 5, 0, 1, 4, Qt.AlignmentFlag.AlignCenter)

        self.Recalcular_Mercado53()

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
        figura.tight_layout()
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
