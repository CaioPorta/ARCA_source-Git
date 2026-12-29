# -*- coding: utf-8 -*-
"""
Created on Sat Nov  6 16:17:33 2021

@author: caiop
"""
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout
)
from PyQt5.QtCore import Qt, QTimer


class OperacaoRegistradaComSucesso(QWidget):
    def __init__(self, HMI, tempo):
        self.HMI = HMI
        self.tempo = tempo
        super().__init__()
        tela = QApplication.primaryScreen().geometry()
        self.screen_height = tela.height()
        self.screen_width = tela.width()
        x_pos = int(self.screen_width/2-int(self.screen_width*0.15))
        y_pos = int(self.screen_height/2+int(self.screen_height*0.15))
        width = int(self.screen_width*0.3)
        height = int(self.screen_height*0.1)
        self.setGeometry(x_pos, y_pos, width, height)

        self.setAutoFillBackground(True)
        background = self.palette()
        background.setColor(self.backgroundRole(), QColor(str('#%02x%02x%02x' % (0,0,0))))
        self.setPalette(background)
        self.setWindowFlag(Qt.FramelessWindowHint)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.Label_Titulo = QLabel()
        self.Label_Titulo.setStyleSheet('color: green')
        self.Label_Titulo.setFont(self.HMI.font22)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.Label_Titulo.setText("Operação registrada com sucesso")
        self.layout.addWidget(self.Label_Titulo, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.show()
        self.Esmaecer()

    def Esmaecer(self):
        # O fade roda na thread da GUI (QTimer), nunca numa
        # WorkerThread: mexer em widget Qt fora da thread principal
        # enquanto o usuário navega (ex.: voltar para Registros logo
        # após registrar) pode derrubar o app. Mesma cadência de
        # antes: tempo*10 passos, um a cada tempo*10 ms.
        self._passos = max(1, int(self.tempo*10))
        self._passo = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._EsmaecerPasso)
        self._timer.start(max(1, int(self.tempo*10)))

    def _EsmaecerPasso(self):
        self._passo += 1
        if self._passo >= self._passos:
            self._timer.stop()
            self.close()
            return
        alfa = (self._passos-self._passo)/self._passos
        self.Label_Titulo.setStyleSheet('color: rgba(20,255,20,'+str(alfa)+');')

    def closeEvent(self, event):
        timer = getattr(self, '_timer', None)
        if timer is not None:
            timer.stop()
        super().closeEvent(event)
