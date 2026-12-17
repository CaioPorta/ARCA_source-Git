"""
Created on Sun Sep  5 01:44:04 2021

@author: Caio Moreira Porta
"""
import os
import sys
import ctypes

import time
from datetime import datetime
from datetime import timedelta
from calendar import monthrange
from shutil import copyfile

import tkinter
from tkinter import filedialog

import xlsxwriter
from openpyxl import load_workbook
import win32com.client as win32

from PIL import Image

import sqlite3
import random

from PyQt5.QtGui import (
    QFont, QCursor, QPixmap,
    QIcon, QColor, QMovie,
    QBrush
)
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QLineEdit,
    QComboBox, QGridLayout, QHBoxLayout,
    QToolTip, QMessageBox,
    QTableWidget, QTableWidgetItem,
    QAbstractScrollArea, QApplication
)
from PyQt5.QtCore import (
    QSize, Qt,
    QCoreApplication, QEvent
)

import _thread
from threading import Lock
from core.BackgroundProcesses import BackgroundProcess as BP
from core.BackgroundProcesses import WorkerThread

import ui.HMI_Trades_page as HMI_Trades_page
import ui.HMI_Tributacao_page as HMI_Tributacao_page
import ui.HMI_ARCA_page as HMI_ARCA_page
import ui.HMI_Desempenho_page as HMI_Desempenho_page
import ui.HMI_Mercado_page as HMI_Mercado_page
import core.DBManager as DBManager
import core.YahooFinance as YahooFinance
import core.Calcular as Calcular
import ui.popup.LoadingWindow as LoadingWindow
import core.VersionChecker as VersionChecker
from ui.pages import PAGE_BY_NAME

from ui.popup.CalendarWindow import CalendarWindow as Calendario
from ui.popup.RelogioWindow import RelogioWindow as Relogio
import ui.popup.OperacaoRegistradaComSucesso as OperacaoRegistradaComSucesso


class IHMmain(QWidget):
    def __init__(self):
        self.APPVersion = "Versão Beta 0.0.5.5.33.2" #AnáliseDoMercado.Desempenho.ARCA.Tributação.NegociaçõesEGestãoDeDB.HMI
        self.OnlineVersion = ""
        super().__init__()
        self.setObjectName("IHM")

        # Initial parameters definition

        # HMI fixed parameters
        user32 = ctypes.windll.user32
        screensize = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        self.screen_height = screensize[1]
        self.screen_width = screensize[0]
        self.font8 = QFont('Times New Roman', 8)
        self.font8.setBold(False)
        self.font9 = QFont('Times New Roman', 9)
        self.font9.setBold(False)
        self.font10 = QFont('Times New Roman', 10)
        self.font10.setBold(False)
        self.font12 = QFont('Times New Roman', 12)
        self.font12.setBold(False)
        self.font14 = QFont('Times New Roman', 14)
        self.font16 = QFont('Times New Roman', 16)
        self.font18 = QFont('Times New Roman', 18)
        self.font20 = QFont('Times New Roman', 20, QFont.Bold)
        self.font22 = QFont('Times New Roman', 22, QFont.Bold)
        self.font24 = QFont('Cooper Black', 24, QFont.Bold)
        self.font26 = QFont('Cooper Black', 26, QFont.Bold)
        self.font28 = QFont('Cooper Black', 28, QFont.Bold)
        self.font30 = QFont('Cooper Black', 30, QFont.Bold)
        QToolTip.setFont(QFont('Arial', 12))

        pixmap = QPixmap("./images/ThinkingMonkey.png")
        self.CustomCursor_ThinkingMonkey = QCursor(pixmap, 32, 32)

        # Layout creation

        # Window creation
        self.setWindowTitle("Finanças")
        self.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
        self.setAutoFillBackground(True)
        background = self.palette()
        background.setColor(self.backgroundRole(), QColor(str('#%02x%02x%02x' % (5, 5, 15))))
        self.setPalette(background)
        self.setMinimumSize(QSize(int(self.screen_width*0.5), int(self.screen_height*0.6)))
        self.showMaximized()

        self.GLayout = QGridLayout()
        self.setLayout(self.GLayout)

        self.installEventFilter(self)

        # Inicialização do programa
        self.F_GLayout = [] # GridLayouts que ficam dentro do GLayout
        self.GCount = 0 # Contador de GridLayouts que tem no GLayout
        self.HBoxCount = 0 # Contador de HBoxLayouts que tem no GLayout
        self.VBoxCount = 0 # Contador de VBoxLayouts que tem no GLayout
        self.PageID= PAGE_BY_NAME['Home'].page_id
        self.PageIDAux = ''
        self.OutraJanelaAberta = False
        self.ClockWindowOpen = False
        self.CalendarWindowOpen = False
        self.VersionUpdate = False

    def initialize(self, check_version=True):
        self.CreatePage(PAGE_BY_NAME['Home'].page_id) # Página inicial do programa
        if check_version:
            self.VersionChecker = VersionChecker.VersionChecker(self)

    def InicializacaoUsuario(self):
        # Inicialização usuário
        self.idxCorretora = 0 # Memoriza qual corretora que estava sendo observada antes de trocar de página
        self.idxBanco = 0
        self.idxPapel = 0 # Memoriza qual papel que estava sendo observado antes de trocar de página
        self.idxAtivo = 0
        self.idxTipoDeAtivo = 0
        self.idxSubtipoDeAtivo = 0
        self.idxSetorAtivo = 0
        self.DTeST = "NotDefined"
        self.Patrimonio = 'calculando...'
        self.Rendimento = 'calculando...'
        self.SumContasCorrentes = 0.
        self.Cache_Cotacao = 0.
        self.AtualizarCotacoes_is_running = False
        self.ThreadLock = Lock()

        self.LoggedIn = False
        self.ShowValues = True
        self.filedialogIsOpen = False
        self.ParteImportacao = 1

        self.YahooFinance = YahooFinance.YahooFinance(self)
        self.DBManager = DBManager.DBManager(self)
        self.Calcular = Calcular.Calcular(self)

        self.DBManager.Disconnect()

        self.HMI_Trades = HMI_Trades_page.HMI_Trades(self)
        self.HMI_Tributacao = HMI_Tributacao_page.HMI_Tributacao(self)
        self.HMI_ARCA = HMI_ARCA_page.HMI_ARCA(self)
        self.HMI_Desempenho = HMI_Desempenho_page.HMI_Desempenho(self)
        self.HMI_Mercado = HMI_Mercado_page.HMI_Mercado(self)

    def CreatePage_Decisao(self):
        """
            Pages Creation
        """
        if self.PageID== PAGE_BY_NAME['AdicionarNovoAtivo'].page_id:
            if len(self.TextBox_NomeNovoAtivo.text())>0 and len(self.TextBox_NomeNovoAtivo.text())<7 and not self.TextBox_NomeNovoAtivo.text().upper() == "USD":
                self.setCursor(Qt.CursorShape.WaitCursor)
                if self.TextBox_NomeNovoAtivo.text() in self.DBManager.GetAllTickers(): # Otimizador
                    IsShare, self.Cache_Cotacao = self.YahooFinance.isShare(self.TextBox_NomeNovoAtivo.text())
                    self.unsetCursor()
                    if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id)
                    else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id)
                else:
                    # Perguntar se mesmo assim quer buscar
                    MessageBox_Msg1 = QMessageBox()
                    MessageBox_Msg1.setWindowTitle("Escolha um")
                    MessageBox_Msg1.setText("O ativo não está contido na lista de pré-checagem.\nDeseja mesmo assim tentar buscar a cotação online?\n(Isso pode levar alguns minutos)")
                    MessageBox_Msg1.setIcon(QMessageBox.Warning)
                    MessageBox_Msg1.setStandardButtons(QMessageBox.No|QMessageBox.Yes|QMessageBox.Cancel)
                    MessageBox_Msg1.setDefaultButton(QMessageBox.Yes)
                    MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
                    returnValue = MessageBox_Msg1.exec()

                    if returnValue == QMessageBox.Yes:
                        IsShare, self.Cache_Cotacao = self.YahooFinance.isShare(self.TextBox_NomeNovoAtivo.text())
                        self.unsetCursor()
                        if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id)
                        else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id)
                    elif returnValue == QMessageBox.No:
                        IsShare = False; self.Cache_Cotacao = 0.
                        self.unsetCursor()
                        if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id)
                        else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id)
            else:
                try: self.Label_Erro1.deleteLater()
                except: pass
                self.Label_Erro1 = QLabel()
                self.Label_Erro1.setStyleSheet('color: red')
                self.Label_Erro1.setFont(self.font12)
                self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.Label_Erro1.setText("Insira um ticker válido com até 6 caracteres.\nPara 'USD' utilize 'USDT' ou equivalente.") # Substitui a string do erro mais provável
                self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 17, 0, 1, 3, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        elif self.PageID== PAGE_BY_NAME['RenomearAtivo'].page_id:
            if len(self.TextBox_NovoNomeAtivo.text())>0 and len(self.TextBox_NovoNomeAtivo.text())<7 and not self.TextBox_NovoNomeAtivo.text().upper() == "USD":
                self.setCursor(Qt.CursorShape.WaitCursor)
                if self.TextBox_NovoNomeAtivo.text() in self.DBManager.GetAllTickers(): # Otimizador
                    IsShare, self.Cache_Cotacao = self.YahooFinance.isShare(self.TextBox_NovoNomeAtivo.text())
                    self.unsetCursor()
                    if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id)
                    else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id)
                else:
                    # Perguntar se mesmo assim quer buscar
                    MessageBox_Msg1 = QMessageBox()
                    MessageBox_Msg1.setWindowTitle("Escolha um")
                    MessageBox_Msg1.setText("O ativo não está contido na lista de pré-checagem.\nDeseja mesmo assim tentar buscar a cotação online?\n(Isso pode levar alguns minutos)")
                    MessageBox_Msg1.setIcon(QMessageBox.Warning)
                    MessageBox_Msg1.setStandardButtons(QMessageBox.No|QMessageBox.Yes|QMessageBox.Cancel)
                    MessageBox_Msg1.setDefaultButton(QMessageBox.Yes)
                    MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
                    returnValue = MessageBox_Msg1.exec()

                    if returnValue == QMessageBox.Yes:
                        IsShare, self.Cache_Cotacao = self.YahooFinance.isShare(self.TextBox_NovoNomeAtivo.text())
                        self.unsetCursor()
                        if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id)
                        else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id)
                    elif returnValue == QMessageBox.No:
                        IsShare = False; self.Cache_Cotacao = 0.
                        self.unsetCursor()
                        if IsShare: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id)
                        else: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id)
            else:
                try: self.Label_Erro1.deleteLater()
                except: pass
                self.Label_Erro1 = QLabel()
                self.Label_Erro1.setStyleSheet('color: red')
                self.Label_Erro1.setFont(self.font12)
                self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.Label_Erro1.setText("Insira um ticker válido com até 6 caracteres.\nPara 'USD' utilize 'USDT' ou equivalente.") # Substitui a string do erro mais provável
                self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 17, 0, 1, 3, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

    def CreatePage(self, PageID):
        if self.OutraJanelaAberta:
            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra janela aberta.\nFeche a janela aberta e tente novamente.')
            if self.CalendarWindowOpen:
                self.Window_Calendario.close()
                self.Window_Calendario.show()
            elif self.ClockWindowOpen:
                self.Window_Relogio.close()
                self.Window_Relogio.show()
        else:
            if PageID== PAGE_BY_NAME['Home'].page_id:
                if self.PageIDAux== PAGE_BY_NAME['ConfirmacaoLogout'].page_id:
                    if self.TextBox_CodigoDeConfirmacao.text() == self.CodigoDeConfirmacaoGerado:
                        if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                            self.LoggedIn = self.DBManager.DeleteUserDB()
                            if not self.LoggedIn:
                                if os.path.exists(os.getcwd()+"\\images\\ProfilePhoto_"+self.User+".jpg"):
                                    os.remove(os.getcwd()+"\\images\\ProfilePhoto_"+self.User+".jpg")

                                os.execl(sys.executable, sys.executable, *sys.argv) # Reboot app | It doesn't work when running by script, only by .exe
                    # self.InicializacaoUsuario()
                        else:
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                    else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('O código não confere.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_CodigoDeConfirmacao.setFocus()
                elif self.PageID == "1":
                    self.DBManager.Disconnect()
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['Home'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(0, 0, 1, 20)
                    self.InicializacaoUsuario()
                    self.CreatePage0()
                    self.PutHeader()
                else:
                    self.InicializacaoUsuario()
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['Home'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(0, 0, 1, 20)
                    self.CreatePage0()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['MinhaCarteira'].page_id:
                if self.PageID== PAGE_BY_NAME['AlteracaoSenha'].page_id:
                    if (self.TextBox_NovaSenha1.text() == self.TextBox_NovaSenha2.text() and
                        len(self.TextBox_NovaSenha1.text())>3): # Condições para passar pra página 1
                            self.LoggedIn = self.DBManager.ConnectTo(self.User, self.DBManager.GetPasswdByUser(self.User))
                            self.DBManager.ChangePassword(self.TextBox_NovaSenha1.text())
                            self.ClearPage()
                            self.PageID= PAGE_BY_NAME['MinhaCarteira'].page_id
                            self.PageIDAux = ''
                            self.InsertGridLayout(1, 0, 1, 20)
                            self.CreatePage1()
                            self.PutHeader()
                            self.YahooFinance.Thread_GetAllTickers()
                            self.DBManager.UpdatePatrimonioRendimento()
                            # self.DBManager.AtualizarCotacoes()
                    else:
                        if not self.TextBox_NovaSenha1.text() == self.TextBox_NovaSenha2.text():
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('As senhas digitadas não são iguais.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            self.TextBox_NovaSenha1.setFocus()
                        elif not len(self.TextBox_NovaSenha1.text())>3:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('A senha tem que ter pelo menos 4 caracteres.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            self.TextBox_NovaSenha1.setFocus()
                elif self.PageID== PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id:
                    if self.TextBox_CodigoDeConfirmacao.text() == self.CodigoDeConfirmacaoGerado: # Condições para passar pra página 1
                        self.LoggedIn = self.DBManager.CriarNovoPerfil()
                        if self.LoggedIn:
                            self.User = self.TextBox_NomeDeUsuario.text()
                            self.Email = self.TextBox_Email.text().lower()
                            if self.DBManager.CheckIfUserExists(self.User) == "Arquivo não encontrado":
                                def UpdateUserPath(UserName, PathNovo):
                                    currdir = os.getcwd()
                                    conn = sqlite3.connect(currdir+'\\Users.db')
                                    cursor = conn.cursor()
                                    cursor.execute("UPDATE Usuários SET Path = (?) Where Usuário = (?)", [(PathNovo), UserName])
                                    conn.commit()
                                    conn.close()
                                self.DBManager.ThreadLock.acquire()
                                UpdateUserPath(self.User, self.TextBox_Path.text())
                                self.DBManager.ThreadLock.release()
                            self.ClearPage()
                            self.PageID= PAGE_BY_NAME['MinhaCarteira'].page_id
                            self.PageIDAux = ''
                            self.InsertGridLayout(1, 0, 1, 20)
                            self.CreatePage1()
                            self.PutHeader()
                            self.YahooFinance.Thread_GetAllTickers()
                            self.DBManager.UpdatePatrimonioRendimento()
                            # self.DBManager.AtualizarCotacoes()
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Ocorreu um erro inesperado. Tente novamente mais tarde.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 12, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                            # self.TextBox_NomeDeUsuario.setFocus()
                            self.TextBox_CodigoDeConfirmacao.setFocus()
                    else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('O código não confere.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 12, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_NomeDeUsuario.setFocus()
                elif self.PageID== PAGE_BY_NAME['Home'].page_id:
                    Resposta = self.DBManager.ConnectTo(self.TextBox_NomeDeUsuario.text(), self.TextBox_Senha.text())
                    if Resposta == "Arquivo não existe":
                        self.LoggedIn = False
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Usuário não encontrado.\nVerifique se o arquivo está no local declarado.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_NomeDeUsuario.setFocus()
                    elif Resposta: # Condições para passar pra página 1
                        self.LoggedIn = True
                        self.User = self.DBManager.User
                        self.Email = self.DBManager.Email
                        self.ClearPage()
                        self.PageID= PAGE_BY_NAME['MinhaCarteira'].page_id
                        self.PageIDAux = ''
                        self.InsertGridLayout(1, 0, 1, 20)
                        self.CreatePage1()
                        self.PutHeader()
                        self.YahooFinance.Thread_GetAllTickers()
                        self.DBManager.UpdatePatrimonioRendimento()
                        # self.DBManager.AtualizarCotacoes()
                    else:
                        self.LoggedIn = False
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Usuário ou senha incorreto.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_NomeDeUsuario.setFocus()
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['MinhaCarteira'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.CreatePage1()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['AuxilioSenha'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AuxilioSenha'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage2()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['ImportarUsuario'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['ImportarUsuario'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage3()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['ImportacaoUsuario'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['ImportacaoUsuario'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage3b()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['CriarUsuario'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CriarUsuario'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage4()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AnaliseMercado'].page_id: # Cria a mesma página da 13
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AnaliseMercado'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Mercado.CreatePage5()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['RecuperacaoEmail'].page_id:
                if "@" in self.TextBox_EmailOuUsuario.text(): isEmail = True
                else: isEmail = False

                if isEmail: # Recovering By Email
                    if self.DBManager.CheckIfEmailExists(self.TextBox_EmailOuUsuario.text().lower()):
                        self.Email = self.TextBox_EmailOuUsuario.text().lower()
                        self.User = self.DBManager.GetUserByEmail(self.TextBox_EmailOuUsuario.text())
                        self.ClearPage()
                        self.PageID= PAGE_BY_NAME['RecuperacaoEmail'].page_id
                        self.PageIDAux = ''
                        self.InsertGridLayout(1, 0, 1, 20)
                        self.CreatePage6(self.Email, self.User)
                        self.PutHeader()
                    else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Email não encontrado.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_EmailOuUsuario.setFocus()

                else: # Recovering By User
                    if self.DBManager.CheckIfUserExists(self.TextBox_EmailOuUsuario.text()):
                        self.Email = self.DBManager.GetEmailByUser(self.TextBox_EmailOuUsuario.text())
                        self.User = self.TextBox_EmailOuUsuario.text()
                        self.ClearPage()
                        self.PageID= PAGE_BY_NAME['RecuperacaoEmail'].page_id
                        self.PageIDAux = ''
                        self.InsertGridLayout(1, 0, 1, 20)
                        self.CreatePage6(self.Email, self.User)
                        self.PutHeader()
                    else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Usuário não encontrado.')
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                        self.TextBox_EmailOuUsuario.setFocus()
            elif PageID== PAGE_BY_NAME['AlteracaoSenha'].page_id:
                if self.TextBox_CodigoDeConfirmacao.text() == self.CodigoDeConfirmacaoGerado:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['AlteracaoSenha'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.CreatePage7()
                    self.PutHeader()
                else:
                    try: self.Label_Erro1.deleteLater()
                    except: pass
                    self.Label_Erro1 = QLabel()
                    self.Label_Erro1.setStyleSheet('color: red')
                    self.Label_Erro1.setFont(self.font12)
                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.Label_Erro1.setText('Código não confere.')
                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                    self.TextBox_CodigoDeConfirmacao.setFocus()
            elif PageID== PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id:
                if (len(self.TextBox_NomeDeUsuario.text())>0 and
                    not "@"  in self.TextBox_NomeDeUsuario.text() and
                    not ","  in self.TextBox_NomeDeUsuario.text() and
                    (not self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()) or
                     self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()) == "Arquivo não encontrado") and
                    "@" in self.TextBox_Email.text() and
                    not "'\'" in self.TextBox_Email.text() and
                    not "," in self.TextBox_Email.text() and
                    len(self.TextBox_Email.text())>3 and
                    not self.DBManager.CheckIfEmailExists(self.TextBox_Email.text()) and
                    self.TextBox_Senha1.text() == self.TextBox_Senha2.text() and
                    len(self.TextBox_Senha1.text())>3 and
                    not self.TextBox_Senha1.text().isnumeric() and
                    not self.TextBox_Senha1.text().isalpha()): # Condições para passar pra página 8
                        self.ClearPage()
                        self.PageID= PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id
                        self.PageIDAux = ''
                        self.InsertGridLayout(1, 0, 1, 20)
                        self.CreatePage8()
                        self.PutHeader()
                else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        if not len(self.TextBox_NomeDeUsuario.text()) > 0:
                            self.Label_Erro1.setText('Insira um nome de usuário')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
                        elif ("@" in self.TextBox_NomeDeUsuario.text() or
                            "," in self.TextBox_NomeDeUsuario.text() or
                            "'\'" in self.TextBox_NomeDeUsuario.text()):
                            self.Label_Erro1.setText("@ '\' , não são permitidos\nno nome de usuário.")
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
                        elif self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()):
                            self.Label_Erro1.setText('Esse nome de usuário já existe.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()

                        try: self.Label_Erro2.deleteLater()
                        except: pass
                        self.Label_Erro2 = QLabel()
                        self.Label_Erro2.setStyleSheet('color: red')
                        self.Label_Erro2.setFont(self.font12)
                        if (not "@" in self.TextBox_Email.text() or
                            "'\'" in self.TextBox_Email.text() or
                            "," in self.TextBox_Email.text()):
                            self.Label_Erro2.setText("Confira se seu email está correto.\n@ '\' , não são permitidos.")
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro2, 8, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Email.setFocus()
                        elif self.DBManager.CheckIfEmailExists(self.TextBox_Email.text()):
                            self.Label_Erro2.setText('Esse endereço de email já possiu uma conta.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro2, 8, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Email.setFocus()

                        try: self.Label_Erro3.deleteLater()
                        except: pass
                        self.Label_Erro3 = QLabel()
                        self.Label_Erro3.setStyleSheet('color: red')
                        self.Label_Erro3.setFont(self.font12)
                        if not self.TextBox_Senha1.text() == self.TextBox_Senha2.text():
                            self.Label_Erro3.setText('As senhas digitadas não são iguais.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Senha1.setFocus()
                        elif not len(self.TextBox_Senha2.text()) > 3:
                            self.Label_Erro3.setText('A senha tem que ter pelo menos 4 caracteres.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Senha1.setFocus()
                        elif not self.TextBox_Senha1.text().isnumeric() or not self.TextBox_Senha1.text().isalpha():
                            self.Label_Erro3.setText('A senha precisa ter pelo menos um número e uma letra ou símbolo.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
            elif PageID== PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id:
                if (len(self.TextBox_NomeDeUsuario.text())>0 and
                    not "@"  in self.TextBox_NomeDeUsuario.text() and
                    not ","  in self.TextBox_NomeDeUsuario.text() and
                    (not self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()) or
                     self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()) == "Arquivo não encontrado") and
                    "@" in self.TextBox_Email.text() and
                    not "'\'" in self.TextBox_Email.text() and
                    not "," in self.TextBox_Email.text() and
                    len(self.TextBox_Email.text())>3 and
                    not self.DBManager.CheckIfEmailExists(self.TextBox_Email.text()) and
                    self.TextBox_Senha1.text() == self.TextBox_Senha2.text() and
                    len(self.TextBox_Senha1.text())>3 and
                    not self.TextBox_Senha1.text().isnumeric() and
                    not self.TextBox_Senha1.text().isalpha()): # Condições para passar pra página 8
                        self.ClearPage()
                        self.PageID= PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id
                        self.PageIDAux = ''
                        self.InsertGridLayout(1, 0, 1, 20)
                        self.CreatePage8b()
                        self.PutHeader()
                else:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        if not len(self.TextBox_NomeDeUsuario.text()) > 0:
                            self.Label_Erro1.setText('Insira um nome de usuário')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
                        elif ("@" in self.TextBox_NomeDeUsuario.text() or
                            "," in self.TextBox_NomeDeUsuario.text() or
                            "'\'" in self.TextBox_NomeDeUsuario.text()):
                            self.Label_Erro1.setText("@ '\' , não são permitidos\nno nome de usuário.")
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
                        elif self.DBManager.CheckIfUserExists(self.TextBox_NomeDeUsuario.text()):
                            self.Label_Erro1.setText('Esse nome de usuário já existe.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()

                        try: self.Label_Erro2.deleteLater()
                        except: pass
                        self.Label_Erro2 = QLabel()
                        self.Label_Erro2.setStyleSheet('color: red')
                        self.Label_Erro2.setFont(self.font12)
                        if (not "@" in self.TextBox_Email.text() or
                            "'\'" in self.TextBox_Email.text() or
                            "," in self.TextBox_Email.text()):
                            self.Label_Erro2.setText("Confira se seu email está correto.\n@ '\' , não são permitidos.")
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro2, 8, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Email.setFocus()
                        elif self.DBManager.CheckIfEmailExists(self.TextBox_Email.text()):
                            self.Label_Erro2.setText('Esse endereço de email já possiu uma conta.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro2, 8, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Email.setFocus()

                        try: self.Label_Erro3.deleteLater()
                        except: pass
                        self.Label_Erro3 = QLabel()
                        self.Label_Erro3.setStyleSheet('color: red')
                        self.Label_Erro3.setFont(self.font12)
                        if not self.TextBox_Senha1.text() == self.TextBox_Senha2.text():
                            self.Label_Erro3.setText('As senhas digitadas não são iguais.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Senha1.setFocus()
                        elif not len(self.TextBox_Senha2.text()) > 3:
                            self.Label_Erro3.setText('A senha tem que ter pelo menos 4 caracteres.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_Senha1.setFocus()
                        elif not self.TextBox_Senha1.text().isnumeric() or not self.TextBox_Senha1.text().isalpha():
                            self.Label_Erro3.setText('A senha precisa ter pelo menos um número e uma letra ou símbolo.')
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro3, 10, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
                            self.TextBox_NomeDeUsuario.setFocus()
            elif PageID== PAGE_BY_NAME['ImportandoDadosExcel'].page_id:
                if self.TextBox_CodigoDeConfirmacao.text() == self.CodigoDeConfirmacaoGerado: # Condições para passar pra página 1
                    # self.ClearPage()
                    # self.PageID= PAGE_BY_NAME['ImportandoDadosExcel'].page_id
                    # self.PageIDAux = ''
                    # self.InsertGridLayout(1, 0, 1, 20)
                    # self.CreatePageImportFromExcel()
                    # self.PutHeader()
                    self.OnButtonPressed('ImportFromExcel')
                else:
                    try: self.Label_Erro1.deleteLater()
                    except: pass
                    self.Label_Erro1 = QLabel()
                    self.Label_Erro1.setStyleSheet('color: red')
                    self.Label_Erro1.setFont(self.font12)
                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.Label_Erro1.setText('O código não confere.')
                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 12, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                    self.TextBox_CodigoDeConfirmacao.setFocus()
            elif PageID in [PAGE_BY_NAME['Perfil'].page_id, '9_']: # Perfil, Tem ID especial
                if PageID == PAGE_BY_NAME['Perfil_'].page_id:
                    if self.PageIDAux== PAGE_BY_NAME['MudarSenha'].page_id:
                        if not self.DBManager.CalcularTributacao_is_running:
                            if self.TextBox_SenhaAtual.text() == self.DBManager.GetPasswdByUser(self.User):
                                if self.TextBox_Senha1.text() == self.TextBox_Senha2.text() and len(self.TextBox_Senha1.text())>3 and not self.TextBox_Senha1.text().isnumeric() and not self.TextBox_Senha1.text().isalpha():
                                    self.DBManager.ChangePassword(self.TextBox_Senha1.text())
                                    self.ClearPage()
                                    self.PageIDAux= PAGE_BY_NAME['Perfil'].page_id
                                    self.InsertGridLayout(1, 0, 1, 3)
                                    self.CreatePage9()
                                    self.PutHeader()
                                else:
                                    try: self.Label_Erro1.deleteLater()
                                    except: pass
                                    self.Label_Erro1 = QLabel()
                                    self.Label_Erro1.setStyleSheet('color: red')
                                    self.Label_Erro1.setFont(self.font12)
                                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.Label_Erro1.setText('As senhas digitadas não são iguais.' if not self.TextBox_Senha1.text() == self.TextBox_Senha2.text() else "A senha tem que ter pelo menos 4 caracteres,\nter pelo menos um número e uma letra ou símbolo.")
                                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                                    self.TextBox_Senha2.setFocus()
                            else:
                                try: self.Label_Erro1.deleteLater()
                                except: pass
                                self.Label_Erro1 = QLabel()
                                self.Label_Erro1.setStyleSheet('color: red')
                                self.Label_Erro1.setFont(self.font12)
                                self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                self.Label_Erro1.setText('Senha atual não confere.')
                                self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 13, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                                self.TextBox_SenhaAtual.setFocus()
                        else:
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                    elif self.PageIDAux== PAGE_BY_NAME['ConfirmacaoEmailPosMudanca'].page_id:
                        if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                            if self.TextBox_CodigoDeConfirmacao.text() == self.CodigoDeConfirmacaoGerado: # Condições para passar pra página 9
                                # Mudar Email
                                self.DBManager.UpdateEmail(self.TextBox_Email.text())
                                self.ClearPage()
                                self.PageIDAux= PAGE_BY_NAME['Perfil'].page_id
                                self.InsertGridLayout(1, 0, 1, 3)
                                self.CreatePage9()
                                self.PutHeader()
                            else:
                                try:
                                    self.Label_Erro1.deleteLater()
                                except:
                                    pass
                                self.Label_Erro1 = QLabel()
                                self.Label_Erro1.setStyleSheet('color: red')
                                self.Label_Erro1.setFont(self.font12)
                                self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                self.Label_Erro1.setText('O código não confere.')
                                self.F_GLayout[self.GCount - 1].addWidget(self.Label_Erro1, 12, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
                                self.TextBox_NomeDeUsuario.setFocus()
                        else:
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                else:
                    self.ClearPage()
                    self.PageIDAux= PAGE_BY_NAME['Perfil'].page_id
                    self.InsertGridLayout(1, 0, 1, 3)
                    self.CreatePage9()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['EdicaoNegociacoes'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['EdicaoNegociacoes'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.CreatePage10()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['ARCA'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['ARCA'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage11()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['Desempenho'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['Desempenho'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Desempenho.CreatePage12()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AnaliseMercadoDup'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AnaliseMercadoDup'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Mercado.CreatePage13()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['MudarEmail'].page_id:
                if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                    self.ClearPage()
                    self.PageIDAux= PAGE_BY_NAME['MudarEmail'].page_id
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.CreatePage14()
                    self.PutHeader()
                else:
                    MessageBox_Msg1 = QMessageBox.about(self, 'Aviso', 'Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
            elif PageID== PAGE_BY_NAME['MudarSenha'].page_id: # Derivação do perfil, Tem ID especial
                self.ClearPage()
                self.PageIDAux= PAGE_BY_NAME['MudarSenha'].page_id
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage15()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['ConfirmarEncerrarConta'].page_id: # MessageBox, não tem ID
                self.CreatePage16()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['ConfirmacaoEmailPosMudanca'].page_id: # Derivação do perfil, Tem ID especial
                if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                    self.ClearPage()
                    self.PageIDAux= PAGE_BY_NAME['ConfirmacaoEmailPosMudanca'].page_id
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.CreatePage17a()
                    self.PutHeader()
                else:
                    MessageBox_Msg1 = QMessageBox.about(self, 'Aviso', 'Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
            elif PageID== PAGE_BY_NAME['ConfirmacaoLogout'].page_id: # Derivação do perfil, Tem ID especial
                self.ClearPage()
                self.PageIDAux= PAGE_BY_NAME['ConfirmacaoLogout'].page_id
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePage17b()
                self.PutHeader()
            elif PageID in [PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id,'18_']:
                if PageID == PAGE_BY_NAME['EdicaoNegociacoesBolsa_'].page_id:
                    if self.PageID== PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id:
                        if len(self.TextBox_NovaCorretora.text())>0 and len(self.TextBox_NovaCorretora.text())<9:
                            if not self.DBManager.CalcularTributacao_is_running:
                                Executado = self.DBManager.AddCorretora()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id
                                    self.PageIDAux = ''
                                    self.InsertGridLayout(1, 0, 1, 20)
                                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage18()
                                    self.PutHeader()
                                else:
                                    try: self.Label_Erro1.deleteLater()
                                    except: pass
                                    self.Label_Erro1 = QLabel()
                                    self.Label_Erro1.setStyleSheet('color: red')
                                    self.Label_Erro1.setFont(self.font12)
                                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.Label_Erro1.setText('Corretora já existe.') # Substitui a string do erro mais provável
                                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 8 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                    elif self.PageID== PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id:
                        if len(self.TextBox_NovoNomeCorretora.text())>0 and len(self.TextBox_NovoNomeCorretora.text())<9:
                            if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                                Executado = self.DBManager.RenameCorretora()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id
                                    self.PageIDAux = ''
                                    self.InsertGridLayout(1, 0, 1, 20)
                                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage18()
                                    self.PutHeader()
                                else:
                                     try: self.Label_Erro1.deleteLater()
                                     except: pass
                                     self.Label_Erro1 = QLabel()
                                     self.Label_Erro1.setStyleSheet('color: red')
                                     self.Label_Erro1.setFont(self.font12)
                                     self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                     self.Label_Erro1.setText('Corretora já existe.') # Substitui a string do erro mais provável
                                     self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 8 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                    elif self.PageID== PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id:
                        try:
                            if not self.DBManager.CalcularTributacao_is_running:
                                self.DBManager.UpdateContaCorrente()
                                self.ClearPage()
                                self.PageID= PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id
                                self.PageIDAux = ''
                                self.InsertGridLayout(1, 0, 1, 20)
                                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage18()
                                self.PutHeader()
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                        except:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um valor válido.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 4, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage18()
                    self.PutHeader()
            elif PageID in [PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id,'19_']:
                if PageID == PAGE_BY_NAME['EdicaoNegociacoesCripto_'].page_id:
                    if self.PageID== PAGE_BY_NAME['AdicionarCorretoraCripto'].page_id:
                        if len(self.TextBox_NovaCorretora.text())>0 and len(self.TextBox_NovaCorretora.text())<12:
                            if not self.DBManager.CalcularTributacao_is_running:
                                Executado = self.DBManager.AddCorretora()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id
                                    self.PageIDAux = ''
                                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage19()
                                    self.PutHeader()
                                else:
                                    try: self.Label_Erro1.deleteLater()
                                    except: pass
                                    self.Label_Erro1 = QLabel()
                                    self.Label_Erro1.setStyleSheet('color: red')
                                    self.Label_Erro1.setFont(self.font12)
                                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.Label_Erro1.setText('Corretora já existe.') # Substitui a string do erro mais provável
                                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 14, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 11 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 14, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                    elif self.PageID== PAGE_BY_NAME['RenomearCorretoraCripto'].page_id:
                        if len(self.TextBox_NovoNomeCorretora.text())>0 and len(self.TextBox_NovoNomeCorretora.text())<12:
                            if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                                Executado = self.DBManager.RenameCorretora()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id
                                    self.PageIDAux = ''
                                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage19()
                                    self.PutHeader()
                                else:
                                     try: self.Label_Erro1.deleteLater()
                                     except: pass
                                     self.Label_Erro1 = QLabel()
                                     self.Label_Erro1.setStyleSheet('color: red')
                                     self.Label_Erro1.setFont(self.font12)
                                     self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                     self.Label_Erro1.setText('Corretora já existe.') # Substitui a string do erro mais provável
                                     self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 11 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id
                    self.PageIDAux = ''
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage19()
                    self.PutHeader()
            elif PageID in [PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id, 'Bancos_']:
                if PageID == PAGE_BY_NAME['EditacaoContasCorrentesBancos_'].page_id:
                    if self.PageID== PAGE_BY_NAME['AdicionarNovoBanco'].page_id:
                        if len(self.TextBox_NovoBanco.text())>0 and len(self.TextBox_NovoBanco.text())<12:
                            if not self.DBManager.CalcularTributacao_is_running:
                                Executado = self.DBManager.AddBanco()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id
                                    self.PageIDAux = ''
                                    self.InsertGridLayout(1, 0, 1, 20)
                                    self.HMI_Trades.CreatePageBancos()
                                    self.PutHeader()
                                else:
                                    try: self.Label_Erro1.deleteLater()
                                    except: pass
                                    self.Label_Erro1 = QLabel()
                                    self.Label_Erro1.setStyleSheet('color: red')
                                    self.Label_Erro1.setFont(self.font12)
                                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.Label_Erro1.setText('Banco já existe.') # Substitui a string do erro mais provável
                                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 14, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 11 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 14, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                    elif self.PageID== PAGE_BY_NAME['RenomearBanco'].page_id:
                        if len(self.TextBox_NovoNomeBanco.text())>0 and len(self.TextBox_NovoNomeBanco.text())<12:
                            if not self.DBManager.CalcularTributacao_is_running:
                                Executado = self.DBManager.RenameBanco()
                                if Executado:
                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id
                                    self.PageIDAux = ''
                                    self.InsertGridLayout(1, 0, 1, 20)
                                    self.HMI_Trades.CreatePageBancos()
                                    self.PutHeader()
                                else:
                                     try: self.Label_Erro1.deleteLater()
                                     except: pass
                                     self.Label_Erro1 = QLabel()
                                     self.Label_Erro1.setStyleSheet('color: red')
                                     self.Label_Erro1.setFont(self.font12)
                                     self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                     self.Label_Erro1.setText('Banco já existe.') # Substitui a string do erro mais provável
                                     self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Insira um nome válido com até 11 caracteres.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 11, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.HMI_Trades.CreatePageBancos()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['AdicionarNovoBanco'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AdicionarNovoBanco'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.CreatePageBancosAdd()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['BancosDelete'].page_id:
                self.HMI_Trades.CreatePageBancosDelete()
            elif PageID== PAGE_BY_NAME['RenomearBanco'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RenomearBanco'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.CreatePageBancosRename()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage20()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['ConfirmarDeletarCorretoraBolsa'].page_id: # MessageBox
                if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage21()
                else:
                    MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
            elif PageID== PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage22()
                self.PutHeader()
            elif PageID in [PAGE_BY_NAME['RegistrosBolsa'].page_id, '23_', '_23_']:
                if self.PageID== PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id:
                    if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                        if PageID == PAGE_BY_NAME['_RegistrosBolsa_'].page_id:
                            self.Modo = 'Manual'
                            self.DBManager.RenameAtivo()
                        elif PageID == PAGE_BY_NAME['RegistrosBolsa_'].page_id:
                            self.Modo = 'Auto'
                            self.DBManager.RenameAtivo()
                    else:
                        MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                elif self.PageID== PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id:
                    if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                        if PageID == PAGE_BY_NAME['RegistrosBolsa_'].page_id:
                            self.Modo = 'Manual'
                            self.DBManager.RenameAtivo()
                    else:
                        MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RegistrosBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage23()
                self.PutHeader()

                if self.DBManager.VerificarSeTemEstoqueNegativo(): MessageBox_Msg1 = QMessageBox.about(self,'Aviso','ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!')
                elif self.DBManager.VerificarSeTemCustoNegativo(): MessageBox_Msg1 = QMessageBox.about(self,'Aviso','CUSTO NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!')
            elif PageID in [PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id, '24_']:
                if PageID  == '24_':
                    try:
                        Data = str(self.Selecao_Ano+'/'+self.Selecao_Mes+'/'+self.Selecao_Dia+' '+self.Selecao_Hora+':'+self.Selecao_Minuto+':'+self.Selecao_Segundo)
                        Data = datetime.strptime(Data, '%Y/%m/%d %H:%M:%S')
                        sinal = 1 if self.Deposito else -1
                        Valor = float(self.TextBox_Valor.text())*sinal
                        if not self.DBManager.CalcularTributacao_is_running:
                            if self.DBManager.AddDepositoOuSaque(Data, Valor):
                                self.TextBox_Valor.setText('')
                                self.OnButtonPressed('Deposito')
                                self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_24_2()
                                self.TextBox_Valor.setFocus()
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Informação','Movimentação não registrada.\nJá tem registro nessa data.')
                                self.TextBox_Valor.setFocus()
                        else:
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nTente novamente mais tarde.')
                    except Exception as e:
                        print("Erro: Bolsa; Depósitos e Saques:\n",e)
                        self.TextBox_Valor.setStyleSheet('color: red')
                        self.TextBox_Valor.setFocus()
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage24()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage25()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AdicionarNovoAtivo'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AdicionarNovoAtivo'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage26()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['RenomearAtivo'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RenomearAtivo'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage27()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id:
                try: self.Label_Erro1.deleteLater()
                except: pass
                if self.PageID== PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id:
                    # Registrar na DBManager a operação
                    try:
                        # Verificar se os dados inseridos são coerentes e só então registrar na DB
                        data = self.Selecao_Dia+"/"+self.Selecao_Mes+"/"+self.Selecao_Ano+" "+self.Selecao_Hora+":"+self.Selecao_Minuto+":"+self.Selecao_Segundo
                        data = datetime.strptime(data, '%d/%m/%Y %H:%M:%S')
                        if data <= datetime.now():
                            if "%" in self.TextBox_TaxaB3.text():
                                TaxaB3Per = float(self.TextBox_TaxaB3.text().replace("%",""))
                                TaxaB3 = round(TaxaB3Per/100*int(self.TextBox_Qqt.text())*float(self.TextBox_Preco.text()),2)
                            else:
                                TaxaB3 = float(self.TextBox_TaxaB3.text())
                                TaxaB3Per = round(TaxaB3/int(self.TextBox_Qqt.text())/float(self.TextBox_Preco.text())*100,2)
                            check = int(self.TextBox_Qqt.text())
                            check = float(self.TextBox_Preco.text())
                            check = float(self.TextBox_Corretagem.text())
                            if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                                deubom = self.DBManager.AddOperacao()
                                if deubom:
                                    try:
                                        self.Msg = OperacaoRegistradaComSucesso.OperacaoRegistradaComSucesso(self, 4)
                                        self.LimparPage()
                                    except Exception as e:
                                        print(e)
                                else:
                                    try: self.Label_Erro1.deleteLater()
                                    except: pass
                                    self.Label_Erro1 = QLabel()
                                    self.Label_Erro1.setStyleSheet('color: red')
                                    self.Label_Erro1.setFont(self.font12)
                                    self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                    self.Label_Erro1.setText('Data inválida.\nTalvez já tenha uma operação nesse momento.') # Substitui a string do erro mais provável
                                    self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignRight)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Data inválida.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignRight)
                    except:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Confira os valores inseridos.') # Substitui a string do erro mais provável
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignRight)

                elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id,PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]:
                    try: self.Label_Erro1.deleteLater()
                    except: pass
                    # Registrar na DBManager o ativo TextBox_NomeNovoAtivo
                    try:
                        # Verificar se os dados inseridos são coerentes e só então registrar na DB
                        data = self.Selecao_Dia+"/"+self.Selecao_Mes+"/"+self.Selecao_Ano+" "+self.Selecao_Hora+":"+self.Selecao_Minuto+":"+self.Selecao_Segundo
                        data = datetime.strptime(data, '%d/%m/%Y %H:%M:%S')
                        if data<=datetime.now():
                            if "%" in self.TextBox_TaxaB3.text():
                                TaxaB3Per = float(self.TextBox_TaxaB3.text().replace("%",""))
                                TaxaB3 = round(TaxaB3Per/100*int(self.TextBox_Qqt.text())*float(self.TextBox_Preco.text()),2)
                            else:
                                TaxaB3 = float(self.TextBox_TaxaB3.text())
                                TaxaB3Per = round(TaxaB3/int(self.TextBox_Qqt.text())/float(self.TextBox_Preco.text())*100,2)
                            check = int(self.TextBox_Qqt.text())
                            check = float(self.TextBox_Preco.text())
                            check = float(self.TextBox_Corretagem.text())

                            if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                                try:
                                    self.DBManager.AddAtivo()
                                    self.DBManager.AddOperacao() # Sempre vai dar bom na criação do ativo
                                    self.AcabouDeRegistrarNovoAtivo = True
                                    self.ComboBox_Ativos.clear()
                                    ativos = self.DBManager.GetAtivos()
                                    for idx, ativo in enumerate(ativos):
                                        self.ComboBox_Ativos.addItem(ativo)
                                        if ativo == self.TextBox_NomeNovoAtivo.text():
                                            self.idxAtivo = idx
                                    self.ComboBox_Ativos.setCurrentIndex(self.idxAtivo)

                                    self.ClearPage()
                                    self.PageID= PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id
                                    self.PageIDAux = ''
                                    self.InsertGridLayout(1, 0, 1, 20)
                                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage28()
                                    self.PutHeader()
                                    self.Msg = OperacaoRegistradaComSucesso.OperacaoRegistradaComSucesso(self, 7)
                                except Exception as e:
                                    print(e)
                            else:
                                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('Data inválida.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 5, 1, 1, Qt.AlignmentFlag.AlignCenter)
                    except:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Confira os valores inseridos.') # Substitui a string do erro mais provável
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 5, 1, 1, Qt.AlignmentFlag.AlignCenter)

                elif len(self.ComboBox_Ativos)>0:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.HMI_Trades.HMI_Trades_Bolsa.CreatePage28()
                    self.PutHeader()
            elif PageID== PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage29()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage30()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['NaoImplementada31a'].page_id: MessageBox_Msg1 = QMessageBox.about(self,'Informação','Funcionalidade ainda não implementada.')
            elif PageID== PAGE_BY_NAME['NaoImplementada31b'].page_id: MessageBox_Msg1 = QMessageBox.about(self,'Informação','Funcionalidade ainda não implementada.')
            elif PageID== PAGE_BY_NAME['NaoImplementada32a'].page_id: MessageBox_Msg1 = QMessageBox.about(self,'Informação','Funcionalidade ainda não implementada.')
            elif PageID== PAGE_BY_NAME['NaoImplementada32b'].page_id: MessageBox_Msg1 = QMessageBox.about(self,'Informação','Funcionalidade ainda não implementada.')
            elif PageID == PAGE_BY_NAME['33'].page_id:
                try:
                    self.LW = LoadingWindow.LoadingWindow(self)
                    self.LW.show()
                    self.Thread_BuscarSetoresExistentes = WorkerThread('Thread_BuscarSetoresExistentes', self)
                    self.Thread_BuscarSetoresExistentes.start()
                except Exception as e: print(e)
            elif PageID== PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage34a()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage34b()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage35a()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage35b()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['InformarNovaOperacaoManualBolsa_Auto'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.ModoManualAtivo = False
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage36a()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['InformarNovaOperacaoManualBolsa_Manual'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.ModoManualAtivo = True
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage36a()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['ImportarUsuario'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.ModoManualAtivo = True
                self.HMI_Trades.HMI_Trades_Bolsa.CreatePage36a()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AdicionarCorretoraCripto'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AdicionarCorretoraCripto'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage37()
                self.PutHeader()
            elif PageID == PAGE_BY_NAME['ConfirmarDeletarCorretoraCripto'].page_id: # MessageBox
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage38()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['RenomearCorretoraCripto'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RenomearCorretoraCripto'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage39()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['RegistrosCripto'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RegistrosCripto'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage40()
                self.PutHeader()

                if self.DBManager.VerificarPrimeiraOperacao(): MessageBox_Msg1 = QMessageBox.about(self,'Aviso','A primeira operação deve ser do tipo DEPÓSITO ou DROP.')
                elif self.DBManager.VerificarSeTemEstoqueNegativo(): MessageBox_Msg1 = QMessageBox.about(self,'Aviso','ESTOQUE NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!')
                elif self.DBManager.VerificarSeTemCustoNegativo(): MessageBox_Msg1 = QMessageBox.about(self,'Aviso','CUSTO NEGATIVO! VERIFIQUE AS SUAS OPERAÇÕES!')
            elif PageID== PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id:
                try: self.Label_Erro1.deleteLater()
                except: pass
                if self.PageID== PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id:
                    # Registrar na DBManager a operação
                    try:
                        # Verificar se os dados inseridos são coerentes e só então registrar na DB
                        data = self.Selecao_Dia+"/"+self.Selecao_Mes+"/"+self.Selecao_Ano+" "+self.Selecao_Hora+":"+self.Selecao_Minuto+":"+self.Selecao_Segundo
                        data = datetime.strptime(data, '%d/%m/%Y %H:%M:%S')
                        if len(self.TextBox_Taxa.text())>0: check = float(self.TextBox_Taxa.text())
                        check = float(self.TextBox_Qqt.text())
                        check = float(self.TextBox_Preco.text())
                        if len(self.TextBox_Conversao.text())>0: check = float(self.TextBox_Conversao.text())
                        if not self.TextBox_Par_Esquerda.text() == self.TextBox_Par_Direita.text():
                            if not self.TextBox_Par_Esquerda.text() == '' or not self.TextBox_Par_Direita.text() == '':
                                if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                                    deubom = self.DBManager.AddOperacao()
                                    if deubom:
                                        try:
                                            self.Msg = OperacaoRegistradaComSucesso.OperacaoRegistradaComSucesso(self, 5)
                                            self.LimparPage()
                                        except Exception as e:
                                            print(e)
                                    else:
                                        try: self.Label_Erro1.deleteLater()
                                        except: pass
                                        self.Label_Erro1 = QLabel()
                                        self.Label_Erro1.setStyleSheet('color: red')
                                        self.Label_Erro1.setFont(self.font12)
                                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                        self.Label_Erro1.setText('Data inválida.\nTalvez já tenha uma operação nesse momento.') # Substitui a string do erro mais provável
                                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignCenter)
                                else:
                                    MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
                            else:
                                try: self.Label_Erro1.deleteLater()
                                except: pass
                                self.Label_Erro1 = QLabel()
                                self.Label_Erro1.setStyleSheet('color: red')
                                self.Label_Erro1.setFont(self.font12)
                                self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                                self.Label_Erro1.setText('As moedas devem ser declaradas.') # Substitui a string do erro mais provável
                                self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignCenter)
                        else:
                            try: self.Label_Erro1.deleteLater()
                            except: pass
                            self.Label_Erro1 = QLabel()
                            self.Label_Erro1.setStyleSheet('color: red')
                            self.Label_Erro1.setFont(self.font12)
                            self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                            self.Label_Erro1.setText('As moedas nos pares não podem ser iguais.') # Substitui a string do erro mais provável
                            self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignCenter)
                    except:
                        try: self.Label_Erro1.deleteLater()
                        except: pass
                        self.Label_Erro1 = QLabel()
                        self.Label_Erro1.setStyleSheet('color: red')
                        self.Label_Erro1.setFont(self.font12)
                        self.Label_Erro1.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.Label_Erro1.setText('Confira os valores inseridos.') # Substitui a string do erro mais provável
                        self.F_GLayout[self.GCount-1].addWidget(self.Label_Erro1, 6, 4, 1, 3, Qt.AlignmentFlag.AlignCenter)
                else:
                    self.ClearPage()
                    self.PageID= PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id
                    self.PageIDAux = ''
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage41()
                    self.PutHeader()
            elif PageID == PAGE_BY_NAME['IdeiaAbandonada'].page_id: # Ideia abandonada
                # self.ClearPage()
                # self.PageID = PAGE_BY_NAME['IdeiaAbandonada'].page_id:
                # self.PageIDAux = ''
                # self.InsertGridLayout(1, 0, 1, 20)
                # self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage42()
                # self.PutHeader()
                pass
            elif PageID== PAGE_BY_NAME['AlterarOperacaoCripto'].page_id: # Alter Cripto Operation
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AlterarOperacaoCripto'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage43()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['DeletarOperacaoCripto'].page_id: # Delete Cripto Operation
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['DeletarOperacaoCripto'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreatePage44()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id:
                if not self.DBManager.CalcularTributacao_is_running and not self.AtualizarCotacoes_is_running:
                    self.ClearPage()
                    self.PageIDAux= PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id # Tem ID especial, porque é compartilhado com outros ramos
                    self.InsertGridLayout(1, 0, 1, 20)
                    self.CreatePage45()
                    self.PutHeader()
                else:
                    MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Existe outra operação em andamento.\nPode ser que a tabela de cotações\nesteja sendo atualizada\n\nTente novamente mais tarde.')
            elif PageID== PAGE_BY_NAME['AcoesNegocios'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AcoesNegocios'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage46()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['RealEstate'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['RealEstate'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage47()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['Caixa'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['Caixa'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage48()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AtivosInternacionais'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AtivosInternacionais'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage49()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['CriptoARCA'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['CriptoARCA'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_ARCA.CreatePage50()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['Tributacao'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['Tributacao'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Tributacao.CreatePage51()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['AnaliseMercadoCaio'].page_id:
                self.ClearPage()
                self.PageID= PAGE_BY_NAME['AnaliseMercadoCaio'].page_id
                self.PageIDAux = ''
                self.InsertGridLayout(1, 0, 1, 20)
                self.HMI_Mercado.CreatePage53()
                self.PutHeader()
            elif PageID== PAGE_BY_NAME['EscolhaMoeda'].page_id:
                self.ClearPage()
                self.PageIDAux= PAGE_BY_NAME['EscolhaMoeda'].page_id # Derivação do perfil, Tem ID especial
                self.InsertGridLayout(1, 0, 1, 20)
                self.CreatePageChooseCurrency()
                self.PutHeader()
            elif PageID =='Confirmar email':
                pass
            elif PageID == PAGE_BY_NAME['Inserir nova senha'].page_id:
                pass
            elif PageID == PAGE_BY_NAME['Info1'].page_id: self.CreatePageInfo1()
            elif PageID == PAGE_BY_NAME['Info2'].page_id: self.CreatePageInfo2()
            elif PageID == PAGE_BY_NAME['Info3'].page_id: self.CreatePageInfo3()
            elif PageID == PAGE_BY_NAME['Info4'].page_id: self.CreatePageInfo4()
            elif PageID == PAGE_BY_NAME['Info5'].page_id: self.CreatePageInfo5()
            elif PageID == PAGE_BY_NAME['Info6'].page_id: self.CreatePageInfo6()
            elif PageID == PAGE_BY_NAME['Info7'].page_id: self.CreatePageInfo7()
            elif PageID == PAGE_BY_NAME['Info8'].page_id: self.CreatePageInfo8()
            elif PageID == PAGE_BY_NAME['Info9'].page_id: self.CreatePageInfo9()
            elif PageID == PAGE_BY_NAME['Info10'].page_id: self.CreatePageInfo10()
            elif PageID == PAGE_BY_NAME['Info11'].page_id: self.CreatePageInfo11()
            elif PageID == PAGE_BY_NAME['Info12'].page_id: self.CreatePageInfo12()
            elif PageID == PAGE_BY_NAME['Info13'].page_id: self.CreatePageInfo13()
            elif PageID == PAGE_BY_NAME['Info14'].page_id: self.CreatePageInfo14()
            elif PageID == PAGE_BY_NAME['Info15'].page_id: self.CreatePageInfo15()
            elif PageID == PAGE_BY_NAME['Info16'].page_id: self.CreatePageInfo16()
            elif PageID == PAGE_BY_NAME['Info17'].page_id: self.CreatePageInfo17()
            elif PageID == PAGE_BY_NAME['Info18'].page_id: self.CreatePageInfo18()
            elif PageID == PAGE_BY_NAME['Info19'].page_id: self.CreatePageInfo19()
            elif PageID == PAGE_BY_NAME['Info20'].page_id: self.CreatePageInfo20()
            elif PageID == PAGE_BY_NAME['Info21'].page_id: self.CreatePageInfo21()
            elif PageID == PAGE_BY_NAME['Info22'].page_id: self.CreatePageInfo22()
            elif PageID == PAGE_BY_NAME['Info23'].page_id: self.CreatePageInfo23()
            elif PageID == PAGE_BY_NAME['Info24'].page_id: self.CreatePageInfo24()
            elif PageID == PAGE_BY_NAME['Info25'].page_id: self.CreatePageInfo25()
            elif PageID == PAGE_BY_NAME['Info26'].page_id: self.CreatePageInfo26()
            elif PageID == PAGE_BY_NAME['Info27'].page_id: self.CreatePageInfo27()

    def LimparPage(self):
        if self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id]:
            self.TextBox_Qqt.setText('')
            self.TextBox_Preco.setText('')
            self.TextBox_Corretagem.setText('')
            if "%" in self.TextBox_TaxaB3.text(): self.DBManager.UpdateTaxa(float(self.TextBox_TaxaB3.text().replace('%','')))
            else: self.TextBox_TaxaB3.setText(self.DBManager.GetTaxaB3Per())
            self.TextBox_Obs.setText('')
            self.TextBox_Qqt.setFocus()
            try: self.Label_Erro1.deleteLater()
            except: pass
        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id]:
            self.TextBox_Par_Esquerda.setText('')
            self.TextBox_Par_Direita.setText('')
            self.TextBox_Qqt.setText('')
            if self.TipoDeOperacao in ['Compra', 'Venda']: self.TextBox_Preco.setText('')
            else: self.TextBox_Preco.setText('1')
            self.TextBox_Taxa.setText('0')
            self.TextBox_MoedaDaTaxa.setText(self.DBManager.GetUserCoinCurrency())
            self.TextBox_Conversao.setText('1')
            self.TextBox_Obs.setText('')
            self.TextBox_Par_Esquerda.setFocus()
            try: self.Label_Erro1.deleteLater()
            except: pass

    def CreatePage0(self):
        black = 'rgb(0, 0, 0)'
        self.Background_1 = QLabel()
        self.Background_1.setStyleSheet("background-color: "+black)

        self.Background_Entrar = QLabel()
        Background_Entrar = 'rgb(20, 20, 30)'
        self.Background_Entrar.setStyleSheet("background-color: "+Background_Entrar)

        self.Label_Titulo = QLabel()
        self.Label_Titulo.setText('Entrar')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)

        self.Label_NomeDeUsuario = QLabel()
        self.Label_NomeDeUsuario.setText('  Nome de usuário:')
        self.Label_NomeDeUsuario.setStyleSheet('color: white')
        self.Label_NomeDeUsuario.setFont(self.font16)

        self.TextBox_NomeDeUsuario = QLineEdit()
        self.TextBox_NomeDeUsuario.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.TextBox_NomeDeUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Label_Senha = QLabel()
        self.Label_Senha.setText('  Senha:')
        self.Label_Senha.setStyleSheet('color: white')
        self.Label_Senha.setFont(self.font16)

        self.TextBox_Senha = QLineEdit()
        self.TextBox_Senha.setEchoMode(QLineEdit.Password)
        self.TextBox_Senha.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.TextBox_Senha.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_LogIn = QPushButton()
        self.Button_LogIn.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.Button_LogIn.setFont(self.font16)
        self.Button_LogIn.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_LogIn.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_LogIn.setIcon(QIcon("./images/log_in.png"))
        self.Button_LogIn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_LogIn.setStyleSheet("QPushButton {background-color: rgb(20, 120, 30); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_LogIn.setToolTip("Log in")

        self.Button_EsqueciASenha = QPushButton("Esqueci a senha")
        self.Button_EsqueciASenha.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AuxilioSenha'].page_id))
        self.Button_EsqueciASenha.setFont(self.font12)
        self.Button_EsqueciASenha.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_EsqueciASenha.setToolTip("Esqueci a senha")
        self.Button_EsqueciASenha.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ImportarUsuario = QPushButton("Importar usuário")
        self.Button_ImportarUsuario.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportarUsuario'].page_id))
        # self.Button_ImportarUsuario.pressed.connect(lambda: self.OnButtonPressed('ImportFromDB'))
        self.Button_ImportarUsuario.setFont(self.font12)
        self.Button_ImportarUsuario.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ImportarUsuario.setToolTip("Importar usuário")
        self.Button_ImportarUsuario.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_CriarUsuario = QPushButton("Criar novo usuário")
        self.Button_CriarUsuario.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['CriarUsuario'].page_id))
        self.Button_CriarUsuario.setFont(self.font12)
        self.Button_CriarUsuario.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_CriarUsuario.setToolTip("Criar novo usuário")
        self.Button_CriarUsuario.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_VersionInfo = QPushButton()
        self.Button_VersionInfo.pressed.connect(lambda: QMessageBox.about(self,'Informação', self.APPVersion))
        self.Button_VersionInfo.setIcon(QIcon("./images/Info.png"))
        self.Button_VersionInfo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_VersionInfo.setStyleSheet("QPushButton {background-color: none; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_VersionInfo.setToolTip("Versão")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_Entrar, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 5, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_NomeDeUsuario, 7, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_NomeDeUsuario, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha, 9, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_LogIn, 11, 0, 2, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_EsqueciASenha, 17, 0, Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ImportarUsuario, 18, 0, Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_CriarUsuario, 19, 0, Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_VersionInfo, 19, 1, Qt.AlignmentFlag.AlignRight)

        self.Gif_Mercado = QLabel()
        self.Movie_Mercado = QMovie("./images/AnaliseDoMercadoGifIcone.gif")
        self.Movie_Mercado.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*3/4*.90),int(self.frameGeometry().height()*3/4*.95), Qt.KeepAspectRatio))
        self.Gif_Mercado.setMovie(self.Movie_Mercado)
        self.Movie_Mercado.start()

        self.Button_MercadoInvisivel = QPushButton()
        self.Button_MercadoInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AnaliseMercado'].page_id))
        self.Button_MercadoInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_MercadoInvisivel.setFixedSize(int(self.frameGeometry().width()*3/4*.90),int(self.frameGeometry().height()*3/4*.95))
        self.Button_MercadoInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_MercadoInvisivel.setToolTip("Ir para aba Mercado")

        self.Button_Mercado = QPushButton("Análise do\nMercado")
        self.Button_Mercado.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AnaliseMercado'].page_id))
        self.Button_Mercado.setFont(self.font30)
        self.Button_Mercado.setStyleSheet('QPushButton {background-color: black; color: white; border: none; outline: } QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_Mercado.setFixedSize(int(self.frameGeometry().width()*3/4*.9),int(self.frameGeometry().height()/4*.95))
        self.Button_Mercado.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Mercado.setToolTip("Ir para aba Mercado")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 2, 20, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_Mercado, 0, 2, 15, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_MercadoInvisivel, 0, 2, 15, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Mercado, 15, 2, 5, 1, Qt.AlignmentFlag.AlignCenter)

        self.TextBox_NomeDeUsuario.setFocus()

        self.unsetCursor()

    def CreatePage1(self):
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

        self.Label_Titulo = QLabel('Minha carteira')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Gif_Negociações = QLabel()
        self.Movie_Negociações = QMovie("./images/Trade_Icon.gif")
        self.Movie_Negociações.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
        self.Gif_Negociações.setMovie(self.Movie_Negociações)
        self.Movie_Negociações.start()

        self.Button_Negociações = QPushButton("Negociações")
        self.Button_Negociações.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoes'].page_id))
        self.Button_Negociações.setFont(self.font24)
        self.Button_Negociações.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_Negociações.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
        self.Button_Negociações.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Negociações.setToolTip("Ir para aba Negociações")

        self.Button_NegociaçõesInvisivel = QPushButton()
        self.Button_NegociaçõesInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoes'].page_id))
        self.Button_NegociaçõesInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_NegociaçõesInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))
        self.Button_NegociaçõesInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_NegociaçõesInvisivel.setToolTip("Ir para aba Negociações")

        self.Gif_Tributacao = QLabel()
        self.Movie_Tributacao = QMovie("./images/GIF_Tributacao.gif")
        self.Movie_Tributacao.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
        self.Gif_Tributacao.setMovie(self.Movie_Tributacao)
        self.Movie_Tributacao.start()

        self.Button_Tributacao = QPushButton("Tributação")
        self.Button_Tributacao.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Tributacao'].page_id))
        self.Button_Tributacao.setFont(self.font24)
        self.Button_Tributacao.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_Tributacao.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
        self.Button_Tributacao.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Tributacao.setToolTip("Ir para aba Tributação")

        self.Button_TributacaoInvisivel = QPushButton()
        self.Button_TributacaoInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Tributacao'].page_id))
        self.Button_TributacaoInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_TributacaoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))
        self.Button_TributacaoInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_TributacaoInvisivel.setToolTip("Ir para aba Tributação")

        self.Gif_ARCA = QLabel()
        self.Movie_ARCA = QMovie("./images/ArcaGifIcone.gif")
        self.Movie_ARCA.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
        self.Gif_ARCA.setMovie(self.Movie_ARCA)
        self.Movie_ARCA.start()

        self.Button_ARCA = QPushButton("ARCA")
        self.Button_ARCA.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ARCA'].page_id))
        self.Button_ARCA.setFont(self.font24)
        self.Button_ARCA.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ARCA.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
        self.Button_ARCA.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ARCA.setToolTip("IR para aba ARCA")

        self.Button_ARCAInvisivel = QPushButton()
        self.Button_ARCAInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ARCA'].page_id))
        self.Button_ARCAInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ARCAInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20))
        self.Button_ARCAInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ARCAInvisivel.setToolTip("Ir para aba ARCA")

        self.Gif_Desempenho = QLabel()
        self.Movie_Desempenho = QMovie("./images/Análise_de_Desempenho_Icon.gif")
        self.Movie_Desempenho.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
        self.Gif_Desempenho.setMovie(self.Movie_Desempenho)
        self.Movie_Desempenho.start()

        self.Button_Desempenho = QPushButton("Desempenho")
        self.Button_Desempenho.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Desempenho'].page_id))
        self.Button_Desempenho.setFont(self.font24)
        self.Button_Desempenho.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_Desempenho.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
        self.Button_Desempenho.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Desempenho.setToolTip("Ir para aba Desempenho")

        self.Button_DesempenhoInvisivel = QPushButton()
        self.Button_DesempenhoInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Desempenho'].page_id))
        self.Button_DesempenhoInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_DesempenhoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20))
        self.Button_DesempenhoInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_DesempenhoInvisivel.setToolTip("Ir para aba Desempenho")

        self.Gif_Mercado = QLabel()
        self.Movie_Mercado = QMovie("./images/AnaliseDoMercadoGifIcone.gif")
        self.Movie_Mercado.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
        self.Gif_Mercado.setMovie(self.Movie_Mercado)
        self.Movie_Mercado.start()

        self.Button_Mercado = QPushButton("Análise do\nMercado")
        self.Button_Mercado.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AnaliseMercadoDup'].page_id))
        self.Button_Mercado.setFont(self.font24)
        self.Button_Mercado.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_Mercado.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
        self.Button_Mercado.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Mercado.setToolTip("Ir para aba Análise do Mercado")

        self.Button_MercadoInvisivel = QPushButton()
        self.Button_MercadoInvisivel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AnaliseMercadoDup'].page_id))
        self.Button_MercadoInvisivel.setStyleSheet('QPushButton {background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_MercadoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110))
        self.Button_MercadoInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_MercadoInvisivel.setToolTip("Ir para aba Análise do Mercado")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 1, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_2, 0, 0, 5, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_3, 0, 1, 5, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_4, 0, 2, 5, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 0, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_Negociações, 1, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_NegociaçõesInvisivel, 1, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Negociações, 2, 0, 1, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_Tributacao, 3, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_TributacaoInvisivel, 3, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Tributacao, 4, 0, 1, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_ARCA, 1, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ARCAInvisivel, 1, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ARCA, 2, 1, 1, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_Desempenho, 3, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_DesempenhoInvisivel, 3, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Desempenho, 4, 1, 1, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Gif_Mercado, 0, 2, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_MercadoInvisivel, 0, 2, 4, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Mercado, 4, 2, 1, 1)

    def CreatePage2(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Auxílio de senha')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Insira o email associado à sua conta ou o nome de usuário:')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_EmailOuUsuario = QLineEdit()
        self.TextBox_EmailOuUsuario.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RecuperacaoEmail'].page_id))
        self.TextBox_EmailOuUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ConfirmacaoDeEmail = QPushButton('Seguinte')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RecuperacaoEmail'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 9, 0, 1, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_EmailOuUsuario, 10, 0, 1, 1, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 12, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter)
        self.TextBox_EmailOuUsuario.setFocus()

    def CreatePage3(self):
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

        self.Label_Titulo = QLabel('Importar usuário')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Button_ImportDBToExcel = QPushButton()
        self.Button_ImportDBToExcel.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportacaoUsuario'].page_id))
        self.Button_ImportDBToExcel.setStyleSheet('QPushButton {background-color: rgb(0, 0, 0); color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ImportDBToExcel.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))
        self.Button_ImportDBToExcel.setIconSize(QSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height())))
        self.Button_ImportDBToExcel.setIcon(QIcon("./images/import_from_excel_icon.png"))
        self.Button_ImportDBToExcel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ImportDBToExcel.setToolTip(r"Importar base de dados via arquivo .xlsx")

        self.Button_ImportDBToDB = QPushButton()
        self.Button_ImportDBToDB.pressed.connect(lambda: self.OnButtonPressed('ImportFromDB'))
        self.Button_ImportDBToDB.setStyleSheet('QPushButton {background-color: rgb(0, 0, 0); color: white; border: 1px solid rgb(0, 0, 0)} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ImportDBToDB.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))
        self.Button_ImportDBToDB.setIconSize(QSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height())))
        self.Button_ImportDBToDB.setIcon(QIcon("./images/import_from_db_icon.png"))
        self.Button_ImportDBToDB.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ImportDBToDB.setToolTip(r"Importar base de dados via arquivo .db")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_2, 0, 0, 1, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_3, 0, 0, 2, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_4, 0, 1, 2, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 0, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ImportDBToExcel, 1, 0, 2, 1, Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ImportDBToDB, 1, 1, 2, 1, Qt.AlignmentFlag.AlignTop)

    def CreatePage3b(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Importação de usuário')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_NomeDeUsuario = QLabel()
        self.Label_NomeDeUsuario.setStyleSheet('color: white')
        self.Label_NomeDeUsuario.setFont(self.font16)
        self.Label_NomeDeUsuario.setAlignment(Qt.AlignmentFlag.AlignCenter)

        minimo = 24
        maximo = 36
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_NomeDeUsuario.setText('Nome de usuário:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_NomeDeUsuario = QLineEdit()
        self.TextBox_NomeDeUsuario.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id))
        self.TextBox_NomeDeUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Label_Email = QLabel()
        self.Label_Email.setStyleSheet('color: white')
        self.Label_Email.setFont(self.font16)
        self.Label_Email.setAlignment(Qt.AlignmentFlag.AlignCenter)
        minimo = 19
        maximo = 21
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Email.setText('Email:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Email = QLineEdit()
        self.TextBox_Email.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id))
        self.TextBox_Email.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Label_Senha1 = QLabel()
        self.Label_Senha1.setStyleSheet('color: white')
        self.Label_Senha1.setFont(self.font16)
        self.Label_Senha1.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 19
        maximo = 21
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha1.setText('Senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha1 = QLineEdit()
        self.TextBox_Senha1.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id))
        self.TextBox_Senha1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha1.setEchoMode(QLineEdit.Password)

        self.Label_Senha2 = QLabel()
        self.Label_Senha2.setStyleSheet('color: white')
        self.Label_Senha2.setFont(self.font16)
        self.Label_Senha2.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 24
        maximo = 39
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha2.setText('Confirme a senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha2 = QLineEdit()
        self.TextBox_Senha2.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id))
        self.TextBox_Senha2.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha2.setEchoMode(QLineEdit.Password)

        self.ComboBox_Currency = QComboBox()
        self.ComboBox_Currency.setFont(self.font16)
        self.ComboBox_Currency.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.ComboBox_Currency.setStyleSheet("background-color: rgb(10, 10, 10) ; color: rgb(0, 255, 0);")
        for idx, coin in enumerate(self.DBManager.series_BasicInfo_MoedasFiat):
            self.ComboBox_Currency.addItem(coin)

        self.Label_Path = QLabel('Local de armazenamento:')
        self.Label_Path.setStyleSheet('color: white')
        self.Label_Path.setFont(self.font14)
        self.Label_Path.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.Button_PathPadrao = QPushButton('PADRÃO')
        self.Button_PathPadrao.pressed.connect(lambda: self.OnButtonPressed('Path Padrão'))
        self.Button_PathPadrao.setStyleSheet("QPushButton {background-color: green; color: white;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_PathPadrao.setFont(self.font16)
        self.Button_PathPadrao.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_PathPadrao.setToolTip(r"Usar o caminho padrão")

        self.Button_PathEspecifico = QPushButton('específico')
        self.Button_PathEspecifico.pressed.connect(lambda: self.OnButtonPressed('Path Específico'))
        self.Button_PathEspecifico.setStyleSheet("QPushButton {background-color: black; color: white;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_PathEspecifico.setFont(self.font16)
        self.Button_PathEspecifico.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_PathEspecifico.setToolTip(r"Informar o caminho específico")

        self.TextBox_Path = QLineEdit()
        self.TextBox_Path.setFixedWidth(int(self.frameGeometry().width()*0.9))
        self.TextBox_Path.setEnabled(False)
        self.TextBox_Path.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.TextBox_Path.setStyleSheet("background-color: black; color: white;")

        self.Button_ConfirmacaoDeEmail = QPushButton()
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("QPushButton {background-color: rgb(20, 120, 30)} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_ConfirmacaoDeEmail.setToolTip(r"Próxima etapa")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 3, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_NomeDeUsuario, 6, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_NomeDeUsuario, 7, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Email, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Email, 9, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha1, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha1, 11, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha2, 12, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha2, 13, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.ComboBox_Currency, 14, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Path, 15, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_PathPadrao, 16, 0, Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_PathEspecifico, 16, 1, Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Path, 17, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 18, 0, 2, 2, Qt.AlignmentFlag.AlignCenter)
        self.TextBox_NomeDeUsuario.setFocus()

    def CreatePage4(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Criação de usuário')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_NomeDeUsuario = QLabel()
        self.Label_NomeDeUsuario.setStyleSheet('color: white')
        self.Label_NomeDeUsuario.setFont(self.font16)
        self.Label_NomeDeUsuario.setAlignment(Qt.AlignmentFlag.AlignCenter)

        minimo = 24
        maximo = 36
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_NomeDeUsuario.setText('Nome de usuário:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_NomeDeUsuario = QLineEdit()
        self.TextBox_NomeDeUsuario.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id))
        self.TextBox_NomeDeUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Label_Email = QLabel()
        self.Label_Email.setStyleSheet('color: white')
        self.Label_Email.setFont(self.font16)
        self.Label_Email.setAlignment(Qt.AlignmentFlag.AlignCenter)
        minimo = 19
        maximo = 21
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Email.setText('Email:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Email = QLineEdit()
        self.TextBox_Email.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id))
        self.TextBox_Email.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Label_Senha1 = QLabel()
        self.Label_Senha1.setStyleSheet('color: white')
        self.Label_Senha1.setFont(self.font16)
        self.Label_Senha1.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 19
        maximo = 21
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha1.setText('Senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha1 = QLineEdit()
        self.TextBox_Senha1.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id))
        self.TextBox_Senha1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha1.setEchoMode(QLineEdit.Password)

        self.Label_Senha2 = QLabel()
        self.Label_Senha2.setStyleSheet('color: white')
        self.Label_Senha2.setFont(self.font16)
        self.Label_Senha2.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 24
        maximo = 39
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha2.setText('Confirme a senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha2 = QLineEdit()
        self.TextBox_Senha2.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id))
        self.TextBox_Senha2.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha2.setEchoMode(QLineEdit.Password)

        self.ComboBox_Currency = QComboBox()
        self.ComboBox_Currency.setFont(self.font16)
        self.ComboBox_Currency.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.ComboBox_Currency.setStyleSheet("background-color: rgb(10, 10, 10) ; color: rgb(0, 255, 0);")
        for idx, coin in enumerate(self.DBManager.series_BasicInfo_MoedasFiat):
            self.ComboBox_Currency.addItem(coin)

        self.Label_Path = QLabel('Local de armazenamento:')
        self.Label_Path.setStyleSheet('color: white')
        self.Label_Path.setFont(self.font14)
        self.Label_Path.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.Button_PathPadrao = QPushButton('PADRÃO')
        self.Button_PathPadrao.pressed.connect(lambda: self.OnButtonPressed('Path Padrão'))
        self.Button_PathPadrao.setStyleSheet("QPushButton {background-color: green; color: white;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_PathPadrao.setFont(self.font16)
        self.Button_PathPadrao.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_PathPadrao.setToolTip(r"Usar o caminho padrão")

        self.Button_PathEspecifico = QPushButton('específico')
        self.Button_PathEspecifico.pressed.connect(lambda: self.OnButtonPressed('Path Específico'))
        self.Button_PathEspecifico.setStyleSheet("QPushButton {background-color: black; color: white;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_PathEspecifico.setFont(self.font16)
        self.Button_PathEspecifico.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_PathEspecifico.setToolTip(r"Informar o caminho específico")

        self.TextBox_Path = QLineEdit()
        self.TextBox_Path.setFixedWidth(int(self.frameGeometry().width()*0.9))
        self.TextBox_Path.setEnabled(False)
        self.TextBox_Path.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.TextBox_Path.setStyleSheet("background-color: black; color: white;")

        self.Button_ConfirmacaoDeEmail = QPushButton()
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("QPushButton {background-color: rgb(20, 120, 30)} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_ConfirmacaoDeEmail.setToolTip(r"Próxima etapa")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 3, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_NomeDeUsuario, 6, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_NomeDeUsuario, 7, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Email, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Email, 9, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha1, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha1, 11, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha2, 12, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha2, 13, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.ComboBox_Currency, 14, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Path, 15, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_PathPadrao, 16, 0, Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_PathEspecifico, 16, 1, Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Path, 17, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 18, 0, 2, 2, Qt.AlignmentFlag.AlignCenter)
        self.TextBox_NomeDeUsuario.setFocus()

    def CreatePage6(self, Email, NomeDeUsuario):
        def Thread(threadname, parametros):
            self.setCursor(Qt.CursorShape.WaitCursor)
            Email, NomeDeUsuario = parametros
            # Geração do código de confirmação
            self.CodigoDeConfirmacaoGerado = str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))
            self.EnviarEmailDeConfirmacao(Email, NomeDeUsuario, self.CodigoDeConfirmacaoGerado)
            self.unsetCursor()
            self.TextBox_CodigoDeConfirmacao.setFocus()
        _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario)))

        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Confirmação de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Mandamos para '+Email[:3]+'***@***'+Email[-4:]+' um código de confirmação da conta.')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_CodigoDeConfirmacao = QLineEdit()
        self.TextBox_CodigoDeConfirmacao.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AlteracaoSenha'].page_id))
        self.TextBox_CodigoDeConfirmacao.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ResendEmail = QPushButton("Reenviar email")
        self.Button_ResendEmail.pressed.connect(lambda: _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario))))
        self.Button_ResendEmail.setFont(self.font12)
        self.Button_ResendEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ResendEmail.setFixedHeight(int(self.frameGeometry().height()/10*.99))
        self.Button_ResendEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ResendEmail.setToolTip(r"Clique aqui se não recebeu o email")
        self.Button_ResendEmail.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ConfirmacaoDeEmail = QPushButton('Seguinte')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AlteracaoSenha'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 9, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_CodigoDeConfirmacao, 10, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ResendEmail, 12, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 12, 1, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignLeft)
        self.TextBox_CodigoDeConfirmacao.setFocus()

    def CreatePage7(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Alteração de senha')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Digite uma nova senha:')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_NovaSenha1 = QLineEdit()
        self.TextBox_NovaSenha1.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.TextBox_NovaSenha1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_NovaSenha1.setEchoMode(QLineEdit.Password)

        self.Label_Msg2 = QLabel('Digite novamente a senha:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_NovaSenha2 = QLineEdit()
        self.TextBox_NovaSenha2.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.TextBox_NovaSenha2.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_NovaSenha2.setEchoMode(QLineEdit.Password)

        self.Button_ConfirmacaoDeEmail = QPushButton('Recuperar')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 9, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_NovaSenha1, 10, 0, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 11, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_NovaSenha2, 12, 0, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 14, 0, Qt.AlignmentFlag.AlignHCenter)
        self.TextBox_NovaSenha1.setFocus()

    def CreatePage8(self):
        Email = self.TextBox_Email.text()
        NomeDeUsuario = self.TextBox_NomeDeUsuario.text()

        # Envio de email com o código
        def Thread(threadname, parametros):
            self.setCursor(Qt.CursorShape.WaitCursor)
            Email, NomeDeUsuario = parametros
            # Geração do código de confirmação
            self.CodigoDeConfirmacaoGerado = str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))
            self.EnviarEmailDeConfirmacao(Email, NomeDeUsuario, self.CodigoDeConfirmacaoGerado)
            self.unsetCursor()
            self.TextBox_CodigoDeConfirmacao.setFocus()
        _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario)))

        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Confirmação de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Mandamos para '+Email[:3]+'***@***'+Email[-4:]+' um código de confirmação da conta.')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg2 = QLabel('Insira no campo abaixo o código de confirmação:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_CodigoDeConfirmacao = QLineEdit()
        self.TextBox_CodigoDeConfirmacao.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.TextBox_CodigoDeConfirmacao.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ResendEmail = QPushButton("Reenviar email")
        self.Button_ResendEmail.pressed.connect(lambda: _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario))))
        self.Button_ResendEmail.setFont(self.font12)
        self.Button_ResendEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ResendEmail.setFixedHeight(int(self.frameGeometry().height()/10*.99))
        self.Button_ResendEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ResendEmail.setToolTip(r"Clique aqui se não recebeu o email")
        self.Button_ResendEmail.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ConfirmacaoDeEmail = QPushButton('Confirmar')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_CodigoDeConfirmacao, 11, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ResendEmail, 13, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 13, 1, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignLeft)
        self.TextBox_CodigoDeConfirmacao.setFocus()

    def CreatePage8b(self):
        Email = self.TextBox_Email.text()
        NomeDeUsuario = self.TextBox_NomeDeUsuario.text()

        # Envio de email com o código
        def Thread(threadname, parametros):
            self.setCursor(Qt.CursorShape.WaitCursor)
            Email, NomeDeUsuario = parametros
            # Geração do código de confirmação
            self.CodigoDeConfirmacaoGerado = str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))
            self.EnviarEmailDeConfirmacao(Email, NomeDeUsuario, self.CodigoDeConfirmacaoGerado)
            self.unsetCursor()
            self.TextBox_CodigoDeConfirmacao.setFocus()
        _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario)))

        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Confirmação de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Mandamos para '+Email[:3]+'***@***'+Email[-4:]+' um código de confirmação da conta.')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg2 = QLabel('Insira no campo abaixo o código de confirmação:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_CodigoDeConfirmacao = QLineEdit()
        self.TextBox_CodigoDeConfirmacao.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportandoDadosExcel'].page_id))
        self.TextBox_CodigoDeConfirmacao.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ResendEmail = QPushButton("Reenviar email")
        self.Button_ResendEmail.pressed.connect(lambda: _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario))))
        self.Button_ResendEmail.setFont(self.font12)
        self.Button_ResendEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ResendEmail.setFixedHeight(int(self.frameGeometry().height()/10*.99))
        self.Button_ResendEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ResendEmail.setToolTip(r"Clique aqui se não recebeu o email")
        self.Button_ResendEmail.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ConfirmacaoDeEmail = QPushButton('Confirmar')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportandoDadosExcel'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_CodigoDeConfirmacao, 11, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ResendEmail, 13, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 13, 1, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignLeft)
        self.TextBox_CodigoDeConfirmacao.setFocus()

    def CreatePageImportFromExcel(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Importando dados do excel')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)

        self.OnButtonPressed('ImportFromExcel')

    def CreatePage9(self):
        try:
            self.ComboBox_Ativos.setEnabled(False)
            self.ComboBox_Ativos.deleteLater()
        except:pass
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

        self.Label_Titulo1 = QLabel('Perfil')
        self.Label_Titulo1.setStyleSheet('color: white')
        self.Label_Titulo1.setFont(self.font30)
        self.Label_Titulo1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Button_ProfilePhoto = QPushButton()
        self.Button_ProfilePhoto.pressed.connect(lambda: self.OnButtonPressed("ChangeProfilePhoto"))
        if os.path.exists(os.getcwd()+"\\images\\ProfilePhoto_"+self.User+".jpg"):
            self.Button_ProfilePhoto.setIcon(QIcon("./images/ProfilePhoto_"+self.User+".jpg"))
        else:
            self.Button_ProfilePhoto.setIcon(QIcon("./images/ProfilePhoto.jpg"))
        self.Button_ProfilePhoto.setFixedSize(int(self.frameGeometry().width()/8),int(self.frameGeometry().width()/8))
        self.Button_ProfilePhoto.setIconSize(QSize(int(self.frameGeometry().width()/8*.95),int(self.frameGeometry().width()/8*.95)))
        self.Button_ProfilePhoto.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ProfilePhoto.setToolTip(r"Clique aqui para escolher uma foto")
        self.Button_ProfilePhoto.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Label_UserEmail = QLabel()
        self.Label_UserEmail.setText(self.User+'\n'+self.Email)
        self.Label_UserEmail.setStyleSheet('color: white')
        self.Label_UserEmail.setFont(self.font12)
        self.Label_UserEmail.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Button_MudarEmail = QPushButton("Mudar o email")
        self.Button_MudarEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MudarEmail'].page_id))
        self.Button_MudarEmail.setStyleSheet('background-color: rgb(10, 10, 20); color: white')
        self.Button_MudarEmail.setFont(self.font12)
        self.Button_MudarEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.Button_MudarSenha = QPushButton("Mudar a senha")
        self.Button_MudarSenha.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MudarSenha'].page_id))
        self.Button_MudarSenha.setStyleSheet('background-color: rgb(10, 10, 20); color: white')
        self.Button_MudarSenha.setFont(self.font12)
        self.Button_MudarSenha.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.Button_MudarPath = QPushButton("Mudar o caminho")
        self.Button_MudarPath.pressed.connect(lambda: self.OnButtonPressed('Change UserPath'))
        self.Button_MudarPath.setStyleSheet('background-color: rgb(10, 10, 20); color: white')
        self.Button_MudarPath.setFont(self.font12)
        self.Button_MudarPath.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.Button_EndAccount = QPushButton('Encerrar a conta')
        self.Button_EndAccount.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmarEncerrarConta'].page_id))
        self.Button_EndAccount.setStyleSheet('background-color: rgb(20, 10, 10); color: white')
        self.Button_EndAccount.setFixedHeight(40)
        self.Button_EndAccount.setIconSize(QSize(35, 35))
        self.Button_EndAccount.setIcon(QIcon("./images/closeAccount_icon.png"))
        self.Button_EndAccount.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.Button_VersionInfo = QPushButton()
        self.Button_VersionInfo.pressed.connect(lambda: QMessageBox.about(self,'Informação', self.APPVersion+"\n\nCaminho do usuário:\n"+self.DBManager.UserPath+"/"+self.User+".db"))
        self.Button_VersionInfo.setIcon(QIcon("./images/Info.png"))
        self.Button_VersionInfo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_VersionInfo.setStyleSheet("QPushButton {background-color: black; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_VersionInfo.setToolTip(r"Versão")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 10, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo1, 0, 0, 1, 1, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ProfilePhoto, 2, 0, 2, 1, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_UserEmail, 4, 0, 1, 1, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_MudarEmail, 5, 0, 1, 1, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_MudarSenha, 6, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_MudarPath, 7, 0, 1, 1, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_EndAccount, 9, 0, 1, 1, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignLeft)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_VersionInfo, 9, 0, Qt.AlignmentFlag.AlignRight)

        self.InsertGridLayout(1, 3, 1, 17)

        self.Label_Titulo2 = QLabel('Exportar Base de Dados')
        self.Label_Titulo2.setStyleSheet('color: white')
        self.Label_Titulo2.setFont(self.font30)
        self.Label_Titulo2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Button_ExportDBToExcel = QPushButton()
        self.Button_ExportDBToExcel.pressed.connect(lambda: self.OnButtonPressed('ExportToExcel'))
        self.Button_ExportDBToExcel.setStyleSheet('QPushButton {background-color: rgb(0, 0, 0); color: white; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ExportDBToExcel.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))
        self.Button_ExportDBToExcel.setIconSize(QSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height())))
        self.Button_ExportDBToExcel.setIcon(QIcon("./images/export_to_excel_icon.png"))
        self.Button_ExportDBToExcel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ExportDBToExcel.setToolTip(r"Exportar base de dados no formato .xlsx")

        self.Button_ExportDBToDB = QPushButton()
        self.Button_ExportDBToDB.pressed.connect(lambda: self.OnButtonPressed('ExportToDB'))
        self.Button_ExportDBToDB.setStyleSheet('QPushButton {background-color: rgb(0, 0, 0); color: white; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}')
        self.Button_ExportDBToDB.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))
        self.Button_ExportDBToDB.setIconSize(QSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height())))
        self.Button_ExportDBToDB.setIcon(QIcon("./images/export_to_db_icon.png"))
        self.Button_ExportDBToDB.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ExportDBToDB.setToolTip(r"Exportar base de dados no formato .db")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_2, 0, 0, 1, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_3, 0, 0, 2, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Background_4, 0, 1, 2, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo2, 0, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ExportDBToExcel, 1, 0, 2, 1, Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ExportDBToDB, 1, 1, 2, 1, Qt.AlignmentFlag.AlignTop)

    def CreatePage14(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Alteração de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Seu email atual é o\n'+self.Email[:3]+'***@***'+self.Email[-4:])
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg2 = QLabel('Digite o seu novo email:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_Email = QLineEdit()
        self.TextBox_Email.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailPosMudanca'].page_id))
        self.TextBox_Email.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ConfirmacaoDeEmail = QPushButton('Seguinte')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ConfirmacaoEmailPosMudanca'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 8, 0, 1, 1, Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 9, 0, 1, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Email, 10, 0, 1, 1, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 12, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter)
        self.TextBox_Email.setFocus()

    def CreatePage15(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Alteração de senha')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_SenhaAtual = QLabel()
        self.Label_SenhaAtual.setStyleSheet('color: white')
        self.Label_SenhaAtual.setFont(self.font16)
        self.Label_SenhaAtual.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 24
        maximo = 43
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_SenhaAtual.setText('Insira a senha atual:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_SenhaAtual = QLineEdit()
        self.TextBox_SenhaAtual.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.TextBox_SenhaAtual.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_SenhaAtual.setEchoMode(QLineEdit.Password)

        self.Label_Senha1 = QLabel()
        self.Label_Senha1.setStyleSheet('color: white')
        self.Label_Senha1.setFont(self.font16)
        self.Label_Senha1.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 24
        maximo = 47
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha1.setText('Crie uma nova senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha1 = QLineEdit()
        self.TextBox_Senha1.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.TextBox_Senha1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha1.setEchoMode(QLineEdit.Password)

        self.Label_Senha2 = QLabel()
        self.Label_Senha2.setStyleSheet('color: white')
        self.Label_Senha2.setFont(self.font16)
        self.Label_Senha2.setAlignment(Qt.AlignmentFlag.AlignLeft)
        minimo = 23
        maximo = 43
        a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
        b = self.screen_width-(a/minimo)
        razao = (self.frameGeometry().width()-b)/a
        self.Label_Senha2.setText('Confirme a senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

        self.TextBox_Senha2 = QLineEdit()
        self.TextBox_Senha2.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.TextBox_Senha2.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.TextBox_Senha2.setEchoMode(QLineEdit.Password)

        self.Button_Alterar = QPushButton()
        self.Button_Alterar.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.Button_Alterar.setFont(self.font16)
        self.Button_Alterar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_Alterar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
        self.Button_Alterar.setIcon(QIcon("./images/log_in.png"))
        self.Button_Alterar.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Alterar.setStyleSheet("QPushButton {background-color: rgb(20, 120, 30)} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_Alterar.setToolTip(r"Alterar")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 1)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 3, 0, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_SenhaAtual, 7, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_SenhaAtual, 8, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha1, 9, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha1, 10, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Senha2, 11, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_Senha2, 12, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Alterar, 14, 0, 2, 1, Qt.AlignmentFlag.AlignCenter)
        self.TextBox_SenhaAtual.setFocus()

    def CreatePage16(self):
        MessageBox_Msg1 = QMessageBox()
        MessageBox_Msg1.setWindowTitle("Encerrar conta")
        MessageBox_Msg1.setText("Tem certeza que deseja encerrar a sua conta?\n\nNote que esse processo é irreversível!\n")
        MessageBox_Msg1.setIcon(QMessageBox.Warning)
        MessageBox_Msg1.setStandardButtons(QMessageBox.Yes|QMessageBox.Cancel)
        MessageBox_Msg1.setDefaultButton(QMessageBox.Cancel)
        MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))

        returnValue = MessageBox_Msg1.exec()
        if returnValue == QMessageBox.Yes:
            self.CreatePage(PAGE_BY_NAME['ConfirmacaoLogout'].page_id)

        self.unsetCursor()

    def CreatePage17a(self):
        Email = self.TextBox_Email.text().lower()
        NomeDeUsuario = self.DBManager.User
        # Envio de email com o código
        def Thread(threadname, parametros):
            self.setCursor(Qt.CursorShape.WaitCursor)
            Email, NomeDeUsuario = parametros
            # Geração do código de confirmação
            self.CodigoDeConfirmacaoGerado = str(random.randint(0, 9)) + str(random.randint(0, 9)) + str(random.randint(0, 9)) + str(random.randint(0, 9)) + str(random.randint(0, 9)) + str(random.randint(0, 9))
            self.EnviarEmailDeConfirmacao(Email, NomeDeUsuario, self.CodigoDeConfirmacaoGerado)
            self.unsetCursor()
            self.TextBox_CodigoDeConfirmacao.setFocus()
        _thread.start_new_thread(Thread, ('NiceThread', (Email, NomeDeUsuario)))

        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Confirmação de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Mandamos para '+Email+' um código de confirmação da conta.')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg2 = QLabel('Insira no campo abaixo o código de confirmação:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_CodigoDeConfirmacao = QLineEdit()
        self.TextBox_CodigoDeConfirmacao.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.TextBox_CodigoDeConfirmacao.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ResendEmail = QPushButton("Reenviar email")
        self.Button_ResendEmail.pressed.connect(lambda: _thread.start_new_thread(Thread, ('NiceThread', (Email, NomeDeUsuario))))
        self.Button_ResendEmail.setFont(self.font12)
        self.Button_ResendEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ResendEmail.setFixedHeight(int(self.frameGeometry().height()/10*.99))
        self.Button_ResendEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ResendEmail.setToolTip(r"Clique aqui se não recebeu o email")
        self.Button_ResendEmail.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ConfirmacaoDeEmail = QPushButton('Alterar')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil_'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_CodigoDeConfirmacao, 11, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ResendEmail, 13, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 13, 1, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignLeft)
        self.TextBox_CodigoDeConfirmacao.setFocus()

    def CreatePage17b(self):
        Email = self.Email
        NomeDeUsuario = self.User

        # Envio de email com o código
        def Thread(threadname, parametros):
            self.setCursor(Qt.CursorShape.WaitCursor)
            Email, NomeDeUsuario = parametros
            # Geração do código de confirmação
            self.CodigoDeConfirmacaoGerado = str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))+str(random.randint(0,9))
            self.EnviarEmailDeConfirmacao(Email, NomeDeUsuario, self.CodigoDeConfirmacaoGerado)
            self.unsetCursor()
            self.TextBox_CodigoDeConfirmacao.setFocus()
        _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario)))

        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Confirmação de email')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg1 = QLabel('Mandamos para '+Email[:3]+'***@***'+Email[-4:]+' um código.\nEssa etapa é só pra ter certeza que é você mesmo que está decidindo encerrar a conta.')
        self.Label_Msg1.setStyleSheet('color: white')
        self.Label_Msg1.setFont(self.font16)
        self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Label_Msg2 = QLabel('Insira no campo abaixo o código de confirmação:')
        self.Label_Msg2.setStyleSheet('color: white')
        self.Label_Msg2.setFont(self.font16)
        self.Label_Msg2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.TextBox_CodigoDeConfirmacao = QLineEdit()
        self.TextBox_CodigoDeConfirmacao.returnPressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Home'].page_id))
        self.TextBox_CodigoDeConfirmacao.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

        self.Button_ResendEmail = QPushButton("Reenviar email")
        self.Button_ResendEmail.pressed.connect(lambda: _thread.start_new_thread(Thread, ('NiceThread',(Email, NomeDeUsuario))))
        self.Button_ResendEmail.setFont(self.font12)
        self.Button_ResendEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ResendEmail.setFixedHeight(int(self.frameGeometry().height()/10*.99))
        self.Button_ResendEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ResendEmail.setToolTip(r"Clique aqui se não recebeu o email")
        self.Button_ResendEmail.setStyleSheet('QToolTip {background-color: black; color: white;border: black solid 1px}')

        self.Button_ConfirmacaoDeEmail = QPushButton('Encerrar conta')
        self.Button_ConfirmacaoDeEmail.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Home'].page_id))
        self.Button_ConfirmacaoDeEmail.setFont(self.font16)
        self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9*2/3))
        self.Button_ConfirmacaoDeEmail.setIcon(QIcon("./images/log_in.png"))
        self.Button_ConfirmacaoDeEmail.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ConfirmacaoDeEmail.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 20, 2)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 6, 0, 1, 2, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 8, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg2, 10, 0, 1, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
        self.F_GLayout[self.GCount-1].addWidget(self.TextBox_CodigoDeConfirmacao, 11, 0, 1, 2, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ResendEmail, 13, 0, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignRight)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_ConfirmacaoDeEmail, 13, 1, 2, 1, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignLeft)
        self.TextBox_CodigoDeConfirmacao.setFocus()

    def CreatePage45(self):
        self.Background_1 = QLabel()
        Background_1 = 'rgb(0, 0, 0)'
        self.Background_1.setStyleSheet("background-color: "+Background_1)

        self.Label_Titulo = QLabel('Inserção das cotações manualmente')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.Button_Update = QPushButton('Update')
        self.Button_Update.setFont(self.font22)
        self.Button_Update.setIconSize(QSize(int(self.frameGeometry().height() / 10 * 0.9), int(self.frameGeometry().height() / 10 * 0.9)))
        self.Button_Update.setIcon(QIcon("./images/update.png"))
        self.Button_Update.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Update.setStyleSheet("background-color: rgb(120, 120, 120)")
        self.Button_Update.pressed.connect(lambda: self.OnButtonPressed('RemoveUnusedAtivosFromCotacoes'))

        self.Button_Pronto = QPushButton('Pronto')
        self.Button_Pronto.setFont(self.font22)
        self.Button_Pronto.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_Pronto.setIcon(QIcon("./images/log_in.png"))
        self.Button_Pronto.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Pronto.setStyleSheet("background-color: rgb(20, 120, 30)")

        self.Button_Voltar = QPushButton('Voltar')
        self.Button_Voltar.setFont(self.font22)
        self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
        self.Button_Voltar.setIcon(QIcon("./images/voltar.png"))
        self.Button_Voltar.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Voltar.setStyleSheet("background-color: rgb(120, 20, 30)")
        self.Button_Voltar.pressed.connect(lambda: self.CreatePage(self.PageID))

        self.F_GLayout[self.GCount-1].addWidget(self.Background_1, 0, 0, 6, 4)
        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 0, 0, 1, 4, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Update, 1, 3, 1, 1, Qt.AlignmentFlag.AlignCenter)
        self.F_GLayout[self.GCount-1].addWidget(self.Button_Pronto, 2, 3, 2, 1, Qt.AlignmentFlag.AlignCenter)

        Ativos, Datas, Valores = self.DBManager.GetCotacoesManuais()
        if len(Ativos)>0:
            self.Button_Pronto.pressed.connect(lambda: self.OnButtonPressed('Atualizar Tabela de Cotações'))
            self.F_GLayout[self.GCount-1].addWidget(self.Button_Voltar, 4, 3, 2, 1, Qt.AlignmentFlag.AlignCenter)
            HHeader = ['Ativo',
                       'Última atualização',
                       'Cotação em '+self.DBManager.GetUserCoinCurrency()]
            self.Table_CotaçõesManuaisHeader = QTableWidget()
            self.Table_CotaçõesManuaisHeader.setVisible(False)
            self.Table_CotaçõesManuaisHeader.setShowGrid(False)
            self.Table_CotaçõesManuaisHeader.setFont(self.font20)
            self.Table_CotaçõesManuaisHeader.setStyleSheet('''QTableWidget {background-color: rgb(0, 0, 0);
                                                                            color: white;
                                                                            border: 1px solid rgba(0, 0, 0, 0);}
                                                              QTableView {border-top: 2px solid white;
                                                                          border-right: 2px dashed white;
                                                                          border-left: 2px dashed white;}''') # gridline-color: rgba(255, 255, 255, 0)
            self.Table_CotaçõesManuaisHeader.setRowCount(1)
            self.Table_CotaçõesManuaisHeader.setColumnCount(3)
            self.Table_CotaçõesManuaisHeader.verticalHeader().hide()
            self.Table_CotaçõesManuaisHeader.horizontalHeader().hide()

            celula0 = QTableWidgetItem(str(HHeader[0]))
            celula0.setFlags(Qt.ItemFlags(Qt.ItemFlag.ItemIsSelectable))
            celula0.setTextAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
            self.Table_CotaçõesManuaisHeader.setItem(0, 0, celula0)
            celula1 = QTableWidgetItem(str(HHeader[1]))
            celula1.setFlags(Qt.ItemFlags(Qt.ItemFlag.ItemIsSelectable))
            celula1.setTextAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
            self.Table_CotaçõesManuaisHeader.setItem(0, 1, celula1)
            celula2 = QTableWidgetItem(str(HHeader[2]))
            celula2.setFlags(Qt.ItemFlags(Qt.ItemFlag.ItemIsSelectable))
            celula2.setTextAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
            self.Table_CotaçõesManuaisHeader.setItem(0, 2, celula2)

            self.Table_CotaçõesManuaisHeader.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
            self.Table_CotaçõesManuaisHeader.setFixedHeight(int(self.frameGeometry().height()*1/20))
            self.Table_CotaçõesManuaisHeader.resizeColumnsToContents()

            self.Table_CotaçõesManuais = QTableWidget()
            self.Table_CotaçõesManuais.setVisible(False)
            self.Table_CotaçõesManuais.setShowGrid(False)
            self.Table_CotaçõesManuais.setFont(self.font16)
            self.Table_CotaçõesManuais.setStyleSheet('''QTableWidget {background-color: rgb(0, 0, 0);
                                                                      color: white;
                                                                      border: 1px solid rgba(0, 0, 0, 0);}
                                                        QTableView {border-bottom: 2px dashed white;
                                                                    border-right: 1px solid white;
                                                                    border-left: 1px solid white;}
                                                        QTableView::item {border-bottom: 1px dashed white;}''') # gridline-color: rgba(255, 255, 255, 0)
            self.Table_CotaçõesManuais.setRowCount(len(Datas))
            self.Table_CotaçõesManuais.setColumnCount(3)
            self.Table_CotaçõesManuais.verticalHeader().hide()
            self.Table_CotaçõesManuais.horizontalHeader().hide()

            for n, item in enumerate(Ativos):
                it = QTableWidgetItem(str(item))
                it.setFlags(Qt.ItemFlags(Qt.ItemFlag.ItemIsSelectable))
                it.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.Table_CotaçõesManuais.setItem(n, 0, it)

            for n, item in enumerate(Datas):
                it = QTableWidgetItem(str(item))
                it.setFlags(Qt.ItemFlags(Qt.ItemFlag.ItemIsSelectable))
                it.setTextAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
                item = datetime.strptime(item, "%Y-%m-%d %H:%M:%S")
                if datetime.now() - item <= timedelta(days=2): it.setForeground(QBrush(QColor('green')))
                elif datetime.now() - item <= timedelta(days=5): it.setForeground(QBrush(QColor('orange')))
                else: it.setForeground(QBrush(QColor('red')))
                self.Table_CotaçõesManuais.setItem(n, 1, it)

            for n, item in enumerate(Valores):
                it = QTableWidgetItem(str(item))
                it.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                if item <= 0: it.setForeground(QBrush(QColor('red')))
                self.Table_CotaçõesManuais.setItem(n, 2, it)

            self.data_45_1 = []
            for i, item in enumerate(Datas):
                self.data_45_1.append((Ativos[i], Datas[i], Valores[i]))

            self.Table_CotaçõesManuais.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
            self.Table_CotaçõesManuais.setFixedHeight(int(self.frameGeometry().height()*6/10))
            self.Table_CotaçõesManuais.resizeColumnsToContents()

            SizeCol0, SizeCol1, SizeCol2 = self.GetSizeOfTableColumns(self.data_45_1, HHeader)

            self.SetTableWidth_45_1(SizeCol0, SizeCol1, SizeCol2)

            self.F_GLayout[self.GCount-1].addWidget(self.Table_CotaçõesManuaisHeader, 1, 0, 1, 3, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
            self.F_GLayout[self.GCount-1].addWidget(self.Table_CotaçõesManuais, 2, 0, 3, 3, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        else:
            self.Label_Msg1 = QLabel('Legal!\nEstá tudo no automático pra você!\nNão há nada para fazer aqui :)')
            self.Label_Msg1.setStyleSheet('color: white')
            self.Label_Msg1.setFont(self.font24)
            self.Label_Msg1.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.F_GLayout[self.GCount-1].addWidget(self.Label_Msg1, 1, 0, 2, 3, Qt.AlignmentFlag.AlignCenter)

            self.Button_Pronto.pressed.connect(lambda: self.CreatePage(self.PageID))

            self.Button_Joinha = QPushButton()
            self.Button_Joinha.setFixedSize(300,300)
            self.Button_Joinha.setIconSize(QSize(295, 295))
            self.Button_Joinha.setStyleSheet('QPushButton {background-color: black; color: white; border: 1px solid black} QToolTip {background-color: black; color: white;border: black solid 1px}')
            self.Button_Joinha.setIcon(QIcon("./images/Joinha.png"))
            self.Button_Joinha.setToolTip(r"Ok")
            self.F_GLayout[self.GCount-1].addWidget(self.Button_Joinha, 3, 0, 2, 3, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        # self.DBManager.AtualizarCotacoes()

    def CreatePageChooseCurrency(self):
        self.Label_Titulo = QLabel('Escolha a sua moeda corrente')
        self.Label_Titulo.setStyleSheet('color: white')
        self.Label_Titulo.setFont(self.font30)
        self.Label_Titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.F_GLayout[self.GCount-1].addWidget(self.Label_Titulo, 0, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)

        self.ComboBox_Currency = QComboBox()
        self.ComboBox_Currency.setFont(self.font16)
        self.ComboBox_Currency.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.ComboBox_Currency.setStyleSheet("background-color: rgb(10, 10, 10) ; color: rgb(0, 255, 0);")
        # self.ComboBox_Currency.activated[str].connect(lambda pct: self.AtualizarPagina())
        for idx, coin in enumerate(self.DBManager.GetMoedasFiat()):
            self.ComboBox_Currency.addItem(coin)

        self.F_GLayout[self.GCount-1].addWidget(self.ComboBox_Currency, 1, 0, 4, 1, Qt.AlignmentFlag.AlignCenter)

    def CreatePageInfo1(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','    Quando um ativo tem o modo manual ativado,\nserá solicitada a sua cotação durante procedimentos\n           que atualizam a Tabela de Cotações.')

    def CreatePageInfo2(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Tipo?\n\nAqui se indica se foi realizada uma operação de compra ou de venda.')

    def CreatePageInfo3(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Data?\n\nAqui se indica quando a operação foi realizada.')

    def CreatePageInfo4(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Qqt (Quantidade)?\n\nAqui se indica quantos papeis do ativo foi comprado ou vendido nessa operação.')

    def CreatePageInfo5(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Preço?\n\nAqui se indica o preço unitário do ativo que foi comprada ou vendida nessa operação.')

    def CreatePageInfo6(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Corretagem?\n\nAqui se indica, em valores brutos, quanto a corretora cobrou para realizar essa operação.')

    def CreatePageInfo7(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Taxa B3?\n\nAqui se indica em valores brutos ou em porcentagem (com o simbolo "%") quanto de taxa que foi cobrada pela B3 para realizar essa operação.')

    def CreatePageInfo8(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Obervação?\n\nAqui se pode deixar qualquer comentário sobre essa operação. Ela não será levada em consideração em cálculo algum.')

    def CreatePageInfo9(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Conversão?\n\nAqui se indica a cotação da segunda moeda no par com relação á sua moeda corrente.\nExemplo: Se o par é BTCUSDT e a sua moeda corrente é BRL, então deve-se indicar o preço de USDTBRL no momento da operação.\nSe o par é BTCBRL e a sua moeda corrente é BRL, então deve-se inserir 1.')

    def CreatePageInfo10(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Moeda da Taxa?\n\nAqui se indica qual moeda foi usada para pagar a taxa. Se não houve taxa, pode deixar vazio.')

    def CreatePageInfo11(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Taxa?\n\nAqui se indica o valor cobrado na taxa, sem converter moedas. O valor será subtraído do seu estoque da Moeda da Taxa.')

    def CreatePageInfo12(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Preço?\n\nAqui se indica o preço unitário do ativo no momento da operação.\nA referência de preço é a mesma do par em questão.\nPor exemplo: Se o par é BTCUSDT e a sua moeda corrente BRL, indique o preço do BTC em USDT. Apenas ignore a sua moeda corrente neste momento.')

    def CreatePageInfo13(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Qqt (Quantidade)?\n\nAqui se indica quantas moedas (ou uma fração dela) foi operada.')

    def CreatePageInfo14(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Tipo?\n\nAqui se indica o que fez com a moeda em questão.\nSe COMPROU, se VENDEU.\nTambém é possível declarar se tal quantidade foi colocada ou retirada de bloqueio (STAKE ou UNSTAKE), se foi segurada ou liberada (HOLD ou UNHOLD), apenas para sua organização. É NECESSÁRIO declarar todos os DEPÓSITOS e SAQUES, assim como ganhos (DROP) e perdas (BURN).\nBurn pode ser multas, roubos, furtos, confisco etc.')

    def CreatePageInfo15(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que inserir em Par?\n\nAqui se indica qual a moeda ou moedas que foram operadas. ATENÇÃO na importãncia da ordem. Veja o seguinte exemplo:\nBTCUSDT COMPRA -> Significa diminuir o estoque de USDT e aumentar o estoque de BTC.\nEm operações de DEPÓSITO, SAQUE, STAKE, UNSTAKE, HOLD, UNHOLD, DROP e BURN admite-se somente uma moeda no par.')

    def CreatePageInfo16(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é nota de equilíbrio?\n\nNota de equilíbrio é um indicador que avalia a variedade da sua carteira.\nEla leva em consideração o volume nos diferentes\ntipos de ativos, sub-tipos e setores.')

    def CreatePageInfo17(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é Gasto Mensal?\n\nGasto Mensal é aproximadamente a sua despeza mensal.\nCom esse valor, calcular-se-á o valor\nque deve ser investido ou retirado de investimentos\npara manter uma reserva segura.')

    def CreatePageInfo18(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é Meses de Reserva?\n\nMeses de Reserva é o tempo que querer que\na sua reserva cubra seus Gastos Mensais em\ncaso de instabilidade econômica pessoal.')

    def CreatePageInfo19(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"O que é 'Aplicar'?\n\nÉ o valor calculado para se aplicar ou retirar de investimento.\nA conta é:\n(Patrimônio - MesesDeReserva * GastoMensal) - MontanteNasCorretoras")

    def CreatePageInfo20(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é Montante Aplicado?\n\nÉ a diferença entre a soma de depósitos e a soma de saques\nefetuados em cada corretora.')

    def CreatePageInfo21(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é Montante em Aplicação?\n\nÉ a diferença entre o patrimônio nas\ncorretoras e as suas contas-correntes.\nDesconsidera-se os bancos.')

    def CreatePageInfo22(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"O que é RNB?\n\nRendimento Nominal Bruto é o rendimento percentual\nsem considerar a tributação.\n\n(MontanteNasCorretoras - Investido) / Investido * 100 (%)\n\nMontanteNasCorretoras = SomaPorCorretora(Conta-Corrente + EstoqueAtivos*Cotação)\nInvestido = SomaPorCorretora(Depósitos totais - Saques totais)")

    def CreatePageInfo23(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação','O que é Patrimônio?\n\nÉ a soma de todos os valores declarados.\nConsidera-se as cotações adquiridas online\nou as cotações informadas na tabela manual\n(Atalho: tecla C).\nNão considera-se o desconto de tributação.')

    def CreatePageInfo24(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"                                             Ações e Negócios\n\nNada mais rentável do que negócios.\nAplicação convexa, limite de perda, ganhos infinitos.\n\nO que olhar:\nLucratividade, endividamento, preço, crescimento, governança corporativa.\n\nChecklist:\nP/L; PEG RATIO; P/VP; ROE; ROA; ROIC; MG. BRUTA; MG. LUCRO;\nDL/PL; DL/EBIT; LIQUIDEZ CORRENTE; DIVIDA BRUTA/EBIT;\nCAGR EBIT; CAGR LUCRO; SALDO DOS ACIONISTAS.")

    def CreatePageInfo25(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"                                                   Real Estate\n\nRendimentos mensais isentos de imposto de renda para pessoa física.\nFluxo de caixa, efeito bola de neve.\n\nO que olhar:\nTipo de fundo imobiliário, localização, vacância, inquilinos, rendimento por cotas.\n\nChecklist:\nP/VP; NÚMERO DE NEGÓCIOS; VACÂNCIA FINANCEIRA; VACÂNCIA\nFÍSICA; CAP RATE; DIVIDEND YIELD; VALOR DO M2/ALUGUEL.")

    def CreatePageInfo26(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"                                                   Caixa\n\nCaixa é a parcela da sua carteira utilizada para aproveitar oportunidades.\nSanidade mental em momentos de crise.\n\nO que olhar:\nAplicações conservadoras, de alta liquidez e baixa/média rentabilidade.\n\nCheclist:\nRATING/RISCO; PRÊMIO X BENCHMARK; PRAZO.")

    def CreatePageInfo27(self): MessageBox_Msg1 = QMessageBox.about(self,'Informação',"                                             Ativos Internacionais\n\nNada mais rentável do que negócios em dólar.\nProteção à crises locais.\n\nO que olhar:\nLucratividade, endividamento, preço, crescimento, governança corporativa.\n\nChecklist:\nP/L; PEG RATIO; P/VP; ROE; ROA; ROIC; MG. BRUTA; MG. LUCRO;\nDL/PL; DL/EBIT; LIQUIDEZ CORRENTE; DIVIDA BRUTA/EBIT;\nCAGR EBIT; CAGR LUCRO; SALDO DOS ACIONISTAS.\n\n                                                 Criptomoedas\n\nExposição de altíssimo risco.\nMuito volátil, aplicação convexa.\n\nDica de estratégia saudável:\n50 a 60% em BTC\n10% em ETH\n10% em BNB\nO restante divide-se nas pimentinhas.")

    def UpdatePage(self):
        if self.PageID== PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id:
            UserCoin = self.DBManager.GetCorretoraCoinCurrency()
            corretora = self.ComboBox_Corretoras.currentText()
            self.idxCorretora = self.ComboBox_Corretoras.currentIndex()
            self.Label_Title2.setText(corretora)
            self.TextBox_Msg2.setText(UserCoin+' ~'+str(self.DBManager.GetPatrimonioTotalCorretora()))
            Investido = round(self.DBManager.GetTotalInvestidoEmCorretora(corretora, "Bolsa"), 2)
            self.TextBox_Msg6.setText(UserCoin+' ~'+str(Investido))
            self.TextBox_Msg3.setText(UserCoin+' '+str(self.DBManager.GetValorEmContaCorrente()))
            self.TextBox_Msg4.setText(self.DBManager.GetDataUltimaOPRegistrada())
            valor = round(self.DBManager.GetUltimoDepositoOuSaqueRegistrado(corretora),2)
            self.TextBox_Msg5.setText(UserCoin+' '+str(valor))
            if valor >= 0: self.TextBox_Msg5.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else: self.TextBox_Msg5.setStyleSheet('QLineEdit {background-color: black; color: orange;}')
        elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id:
            UserCoin = self.DBManager.GetCorretoraCoinCurrency()
            corretora = self.ComboBox_Corretoras.currentText()
            self.Label_Title2.setText(corretora)
            self.TextBox_Msg2.setText(UserCoin+' ~'+str(self.DBManager.GetPatrimonioTotalCorretora()))
            Investido = round(self.DBManager.GetTotalInvestidoEmCorretora(corretora, "Cripto"), 2)
            self.TextBox_Msg6.setText(UserCoin+' ~'+str(Investido))
            self.TextBox_Msg3.setText(UserCoin+' '+str(self.DBManager.GetValorEmContaCorrente()))
            self.TextBox_Msg4.setText(self.DBManager.GetDataUltimaOPRegistrada())
            valor = self.DBManager.GetUltimoDepositoOuSaqueRegistrado()
            self.TextBox_Msg5.setText(UserCoin+' '+str(valor))
            if valor >= 0: self.TextBox_Msg5.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else: self.TextBox_Msg5.setStyleSheet('QLineEdit {background-color: black; color: orange;}')
        elif self.PageID== PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id:
            self.idxBanco = self.ComboBox_Bancos.currentIndex()
            self.Label_Title2.setText(self.ComboBox_Bancos.currentText())
            self.TextBox_Msg2.setText(self.DBManager.GetBancoCoinCurrency(self.ComboBox_Bancos.currentText())+' '+str(self.DBManager.GetValorEmContaCorrente_Banco(self.ComboBox_Bancos.currentText())))
            self.Label_CC.setText("Valor atualizado ("+self.DBManager.GetBancoCoinCurrency(self.ComboBox_Bancos.currentText())+")")
        elif self.PageID== PAGE_BY_NAME['RegistrosBolsa'].page_id:
            self.Label_Msg1.setText('Operações realizadas com '+self.ComboBox_Ativos.currentText())
            self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_23_1() # Table_Operacoes_Realizadas_com_AtivoHeader
            self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_23_2() # Table_Operacoes_Realizadas_com_Ativo (Criada com uma thread)
            self.idxAtivo = self.ComboBox_Ativos.currentIndex()
            self.TextBox_Msg2.setText(str(self.DBManager.GetEstoque()))
        elif self.PageID== PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id:
            self.ComboBox_Dia.clear()
            for idx, dia in enumerate(range(1,monthrange(int(self.ComboBox_Ano.currentText()),int(self.ComboBox_Mes.currentText()))[1]+1)):
                self.ComboBox_Dia.addItem(str(dia))
        elif self.PageID== PAGE_BY_NAME['AdicionarNovoAtivo'].page_id:
            self.ComboBox_SubtipoDeAtivo.clear()
            for idx, Subtipo in enumerate(self.DBManager.GetSubtiposDeAtivo()):
                self.ComboBox_SubtipoDeAtivo.addItem(Subtipo)
                try:
                    if Subtipo == self.TextBox_SubtipoDeAtivo.text(): self.idxSubtipoDeAtivo = idx
                except: pass
            if self.idxSubtipoDeAtivo < len(self.DBManager.GetSubtiposDeAtivo()):
                self.ComboBox_SubtipoDeAtivo.setCurrentIndex(self.idxSubtipoDeAtivo)
            self.ComboBox_SetorAtivo.clear()
            for idx, Setor in enumerate(self.DBManager.GetSetoresDeAtivo()):
                self.ComboBox_SetorAtivo.addItem(Setor)
                try:
                    if Setor == self.TextBox_SetorAtivo.text(): self.idxSetorAtivo = idx
                except: pass
            if self.idxSetorAtivo < len(self.DBManager.GetSetoresDeAtivo()):
                self.ComboBox_SetorAtivo.setCurrentIndex(self.idxSetorAtivo)
            if self.ComboBox_TipoDeAtivo.currentText() == "Real Estate":
                self.ComboBox_SetorAtivo.setCurrentIndex(self.ComboBox_SetorAtivo.count()-1)
        elif self.PageID== PAGE_BY_NAME['RenomearAtivo'].page_id:
            self.ComboBox_SubtipoDeAtivo.clear()
            for idx, Subtipo in enumerate(self.DBManager.GetSubtiposDeAtivo()):
                self.ComboBox_SubtipoDeAtivo.addItem(Subtipo)
                try:
                    if Subtipo == self.TextBox_SubtipoDeAtivo.text(): self.idxSubtipoDeAtivo = idx
                except: pass
            if self.idxSubtipoDeAtivo < len(self.DBManager.GetSubtiposDeAtivo()):
                self.ComboBox_SubtipoDeAtivo.setCurrentIndex(self.idxSubtipoDeAtivo)
            self.ComboBox_SetorAtivo.clear()
            for idx, Setor in enumerate(self.DBManager.GetSetoresDeAtivo()):
                self.ComboBox_SetorAtivo.addItem(Setor)
                try:
                    if Setor == self.TextBox_SetorAtivo.text(): self.idxSetorAtivo = idx
                except: pass
            if self.idxSetorAtivo < len(self.DBManager.GetSetoresDeAtivo()):
                self.ComboBox_SetorAtivo.setCurrentIndex(self.idxSetorAtivo)
            if self.ComboBox_TipoDeAtivo.currentText() == "Real Estate":
                self.ComboBox_SetorAtivo.setCurrentIndex(self.ComboBox_SetorAtivo.count()-1)
        elif self.PageID== PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id:
            self.ComboBox_Dia.clear()
            for idx, dia in enumerate(range(1,monthrange(int(self.ComboBox_Ano.currentText()),int(self.ComboBox_Mes.currentText()))[1]+1)):
                self.ComboBox_Dia.addItem(str(dia))
        elif self.PageID== PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id:
            self.ComboBox_Dia.clear()
            for idx, dia in enumerate(range(1,monthrange(int(self.ComboBox_Ano.currentText()),int(self.ComboBox_Mes.currentText()))[1]+1)):
                self.ComboBox_Dia.addItem(str(dia))

        elif self.PageID== PAGE_BY_NAME['AcoesNegocios'].page_id:
            UserCoin = self.DBManager.GetUserCoinCurrency()
            self.GraphWidget_MainGraph.deleteLater()
            if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_VisaoGeral()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_AtivoPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_AtivoPorSetor()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            self.HMI_ARCA.Custo = 0
            self.HMI_ARCA.Retorno = 0
            if self.ComboBox_Ativos.currentText() == "Todos":
                for ativo in self.HMI_ARCA.ativos:
                    self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Bolsa")
                    self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Bolsa") * self.DBManager.GetCotacao(ativo)
                coins = self.DBManager.GetAllAtivos_Cripto()
            elif self.ComboBox_Ativos.currentText() == "Criptos":
                coins = self.DBManager.GetAllAtivos_Cripto()
            else:
                self.HMI_ARCA.Custo = self.DBManager.GetCustoAtivo(self.ComboBox_Ativos.currentText(), "Bolsa")
                self.HMI_ARCA.Retorno = self.DBManager.GetEstoqueAtivo(self.ComboBox_Ativos.currentText(), "Bolsa") * self.DBManager.GetCotacao(self.ComboBox_Ativos.currentText())
            if self.ShowValues:
                self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
            else:
                self.TextBox_Custo.setText('Custo: X')
                self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
            if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
            self.GraphWidget_Subtipos.deleteLater()
            self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page46_Subtipos()
            self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

        elif self.PageID== PAGE_BY_NAME['RealEstate'].page_id:
            UserCoin = self.DBManager.GetUserCoinCurrency()
            self.GraphWidget_MainGraph.deleteLater()
            if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_VisaoGeral()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_AtivoPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_AtivoPorSetor()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            self.HMI_ARCA.Custo = 0
            self.HMI_ARCA.Retorno = 0
            if self.ComboBox_Ativos.currentText() == "Todos":
                for ativo in self.HMI_ARCA.ativos:
                    self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Bolsa")
                    self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Bolsa") * self.DBManager.GetCotacao(ativo)
                coins = self.DBManager.GetAllAtivos_Cripto()
            elif self.ComboBox_Ativos.currentText() == "Criptos":
                coins = self.DBManager.GetAllAtivos_Cripto()
            else:
                self.HMI_ARCA.Custo = self.DBManager.GetCustoAtivo(self.ComboBox_Ativos.currentText(), "Bolsa")
                self.HMI_ARCA.Retorno = self.DBManager.GetEstoqueAtivo(self.ComboBox_Ativos.currentText(), "Bolsa") * self.DBManager.GetCotacao(self.ComboBox_Ativos.currentText())
            if self.ShowValues:
                self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
            else:
                self.TextBox_Custo.setText('Custo: X')
                self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
            if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
            self.GraphWidget_Subtipos.deleteLater()
            self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page47_Subtipos()
            self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

        elif self.PageID== PAGE_BY_NAME['Caixa'].page_id:
            UserCoin = self.DBManager.GetUserCoinCurrency()
            self.GraphWidget_MainGraph.deleteLater()
            if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_VisaoGeral()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_AtivoPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_AtivoPorSetor()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            self.HMI_ARCA.Custo = 0
            self.HMI_ARCA.Retorno = 0
            if self.ComboBox_Ativos.currentText() == "Todos":
                for ativo in self.HMI_ARCA.ativos:
                    self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Bolsa")
                    self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Bolsa") * self.DBManager.GetCotacao(ativo)
                coins = self.DBManager.GetAllAtivos_Cripto()
            elif self.ComboBox_Ativos.currentText() == "Criptos":
                coins = self.DBManager.GetAllAtivos_Cripto()
            else:
                self.HMI_ARCA.Custo = self.DBManager.GetCustoAtivo(self.ComboBox_Ativos.currentText(), "Bolsa")
                self.HMI_ARCA.Retorno = self.DBManager.GetEstoqueAtivo(self.ComboBox_Ativos.currentText(), "Bolsa") * self.DBManager.GetCotacao(self.ComboBox_Ativos.currentText())
            if self.ShowValues:
                self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
            else:
                self.TextBox_Custo.setText('Custo: X')
                self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
            if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
            self.GraphWidget_Subtipos.deleteLater()
            self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page48_Subtipos()
            self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

        elif self.PageID== PAGE_BY_NAME['AtivosInternacionais'].page_id:
            UserCoin = self.DBManager.GetUserCoinCurrency()
            self.GraphWidget_MainGraph.deleteLater()
            if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_VisaoGeral()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_AtivoPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_AtivoPorSetor()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            self.HMI_ARCA.Custo = 0
            self.HMI_ARCA.Retorno = 0
            if self.ComboBox_Ativos.currentText() == "Todos":
                for ativo in self.HMI_ARCA.ativos:
                    self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Bolsa")
                    self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Bolsa") * self.DBManager.GetCotacao(ativo)
                coins = self.DBManager.GetAllAtivos_Cripto()
                for ativo in coins: self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Cripto")
                for ativo in coins: self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Cripto") * self.DBManager.GetCotacao(ativo)
            elif self.ComboBox_Ativos.currentText() == "Criptos":
                coins = self.DBManager.GetAllAtivos_Cripto()
                for ativo in coins: self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Cripto")
                for ativo in coins: self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Cripto") * self.DBManager.GetCotacao(ativo)
            else:
                self.HMI_ARCA.Custo = self.DBManager.GetCustoAtivo(self.ComboBox_Ativos.currentText(), "Bolsa")
                self.HMI_ARCA.Retorno = self.DBManager.GetEstoqueAtivo(self.ComboBox_Ativos.currentText(), "Bolsa") * self.DBManager.GetCotacao(self.ComboBox_Ativos.currentText())
            if self.ShowValues:
                self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
            else:
                self.TextBox_Custo.setText('Custo: X')
                self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
            if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
            self.GraphWidget_Subtipos.deleteLater()
            self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page49_Subtipos()
            self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

        elif self.PageID== PAGE_BY_NAME['CriptoARCA'].page_id:
            UserCoin = self.DBManager.GetUserCoinCurrency()
            self.GraphWidget_MainGraph.deleteLater()
            if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_VisaoGeral()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_AtivoPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            elif self.HMI_ARCA.MainGraphIsShowing == "Total de UserCoin por corretora":
                self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_TotalDeUserCoinPorCorretora()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

            self.HMI_ARCA.Custo = 0
            self.HMI_ARCA.Retorno = 0
            if self.ComboBox_Ativos.currentText() == "Todos":
                for ativo in self.HMI_ARCA.ativos:
                    self.HMI_ARCA.Custo += self.DBManager.GetCustoAtivo(ativo, "Cripto")
                    self.HMI_ARCA.Retorno += self.DBManager.GetEstoqueAtivo(ativo, "Cripto") * self.DBManager.GetCotacao(ativo)
            else:
                self.HMI_ARCA.Custo = self.DBManager.GetCustoAtivo(self.ComboBox_Ativos.currentText(), "Cripto")
                self.HMI_ARCA.Retorno = self.DBManager.GetEstoqueAtivo(self.ComboBox_Ativos.currentText(), "Cripto") * self.DBManager.GetCotacao(self.ComboBox_Ativos.currentText())
            if self.ShowValues:
                self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
            else:
                self.TextBox_Custo.setText('Custo: X')
                self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
            if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
            else:
                self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
            self.GraphWidget_Distribuicao.deleteLater()
            self.GraphWidget_Distribuicao = self.HMI_ARCA.CreateGraph_Page50_Distribuicao()
            self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Distribuicao, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

    def EnableAllButtons(self, condition = True):
        """Ferramentas"""
        if self.PageID== PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id:
            self.Button_Compra.setEnabled(condition)
            self.Button_Venda.setEnabled(condition)
            self.Button_LimparCampos.setEnabled(condition)
            self.Button_RegistrarOperacao.setEnabled(condition)
            self.Button_Info3.setEnabled(condition)
            self.Button_Info2.setEnabled(condition)
            self.Button_Info4.setEnabled(condition)
            self.Button_Info5.setEnabled(condition)
            self.Button_Info6.setEnabled(condition)
            self.Button_Info7.setEnabled(condition)
            self.Button_Info8.setEnabled(condition)
            self.Button_Perfil.setEnabled(condition)
            self.Button_ShowHideValues.setEnabled(condition)
            self.Button_Home.setEnabled(condition)
            self.Button_Return.setEnabled(condition)

    def GetSizeOfTableColumns(self, data, HHeader):
        coluna = []
        resposta = []
        if not len(data) > 0:
            aux = (' ',)
            for i in range(len(HHeader)-1):
                aux += (' ',)
            data.append(aux)
        for j in range(len(data[0])):
            col = []
            for i, linha in enumerate(data):
                col.append(str(linha[j]))
            col.append(HHeader[j])
            coluna.append(col)

        if self.PageIDAux== PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id:
            col = len(max(coluna[0], key=len))*16 # Ativo
            resposta.append(col)
            col = len(max(coluna[1], key=len))*16 # Data
            resposta.append(col)
            col = len(max(coluna[2], key=len))*16 # Cotação em CURRENCY
            resposta.append(col)

        elif self.PageID== PAGE_BY_NAME['ARCA'].page_id:
            col = len(max(coluna[0], key=len))*10 # Corretora
            resposta.append(col)
            col = len(max(coluna[1], key=len))*9 # Conta-corrente
            resposta.append(col)

        elif self.PageID in [PAGE_BY_NAME['RegistrosBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id]:
            col7 = int(self.frameGeometry().width())
            col = len(max(coluna[0], key=len))*10
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[1], key=len))*15
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[2], key=len))*15
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[3], key=len))*18
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[4], key=len))*12
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[5], key=len))*15
            col7 -= col
            resposta.append(col)
            col = len(max(coluna[6], key=len))*12
            col7 -= col
            resposta.append(col)
            col7 -= 44

            if not col7 >= len(max(coluna[7], key=len))*10:
                self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(7, col7)
                col7 = len(max(coluna[7], key=len))*10
            else:
                self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(7, col7)

            resposta.append(col7)

        elif self.PageID== PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id:
            col = len(max(coluna[0], key=len))*9 # Data
            resposta.append(col)
            col = len(max(coluna[1], key=len))*11 # Valores
            resposta.append(col)

        elif self.PageID in [PAGE_BY_NAME['RegistrosCripto'].page_id]:
            col8 = int(self.frameGeometry().width())
            col = len(max(coluna[0], key=len))*8
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[1], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[2], key=len))*13
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[3], key=len))*13
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[4], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[5], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[6], key=len))*10
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[7], key=len))*10
            col8 -= col
            resposta.append(col)
            col8 -= 45

            if not col8 >= len(max(coluna[8], key=len))*10:
                self.Table_Operacoes_RealizadasHeader.setColumnWidth(8, col8)
                col8 = len(max(coluna[8], key=len))*8.5
            else:
                self.Table_Operacoes_RealizadasHeader.setColumnWidth(8, col8)

            resposta.append(col8)

        elif self.PageID in [PAGE_BY_NAME['AlterarOperacaoCripto'].page_id, PAGE_BY_NAME['DeletarOperacaoCripto'].page_id]:
            col8 = int(self.frameGeometry().width())
            col = len(max(coluna[0], key=len))*8
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[1], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[2], key=len))*13
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[3], key=len))*13
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[4], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[5], key=len))*12
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[6], key=len))*10
            col8 -= col
            resposta.append(col)
            col = len(max(coluna[7], key=len))*10
            col8 -= col
            resposta.append(col)
            col8 -= 45

            if not col8 >= len(max(coluna[8], key=len))*10:
                self.Table_Operacoes_RealizadasHeader.setColumnWidth(8, col8)
                col8 = len(max(coluna[8], key=len))*8
            else:
                self.Table_Operacoes_RealizadasHeader.setColumnWidth(8, col8)

            resposta.append(col8)

        elif self.PageID== PAGE_BY_NAME['Tributacao'].page_id:
            if not self.DTeST_51 == "DTeST":
                if int(self.frameGeometry().width()*6/20*1.4) < 510:
                    col = len(max(coluna[0], key=len))*4 # MesAno
                    resposta.append(col)
                    col = len(max(coluna[1], key=len))*7 # Resultado Líquido
                    resposta.append(col)
                    col = len(max(coluna[2], key=len))*8 # Imposto devido
                    resposta.append(col)
                    col = len(max(coluna[3], key=len))*8 # Alíquota
                    resposta.append(col)
                    col = len(max(coluna[4], key=len))*7 # Lucro mínimo taxável
                    resposta.append(col)
                    col = len(max(coluna[5], key=len))*8 # Resultado bruto
                    resposta.append(col)
                    col = len(max(coluna[6], key=len))*8 # Prejuízo acumulado
                    resposta.append(col)
                    col = len(max(coluna[7], key=len))*7 # Resultado final
                    resposta.append(col)
                else:
                    col = len(max(coluna[0], key=len))*5 #
                    resposta.append(col)
                    col = len(max(coluna[1], key=len))*10 #
                    resposta.append(col)
                    col = len(max(coluna[2], key=len))*10 #
                    resposta.append(col)
                    col = len(max(coluna[3], key=len))*11 #
                    resposta.append(col)
                    col = len(max(coluna[4], key=len))*10 #
                    resposta.append(col)
                    col = len(max(coluna[5], key=len))*10 #
                    resposta.append(col)
                    col = len(max(coluna[6], key=len))*10 #
                    resposta.append(col)
                    col = len(max(coluna[7], key=len))*10 #
                    resposta.append(col)
            else:
                col = len(max(coluna[0], key=len))*6 #
                resposta.append(col)
                col = len(max(coluna[1], key=len))*10 #
                resposta.append(col)
                col = len(max(coluna[2], key=len))*10 #
                resposta.append(col)
                col = len(max(coluna[3], key=len))*10 #
                resposta.append(col)
                col = len(max(coluna[4], key=len))*10 #
                resposta.append(col)
                col = len(max(coluna[5], key=len))*10 #
                resposta.append(col)

        return resposta

    def SetTableWidth_45_1(self, SizeCol0, SizeCol1, SizeCol2):
            self.Table_CotaçõesManuais.setVisible(False)
            self.Table_CotaçõesManuaisHeader.setVisible(False)

            self.Table_CotaçõesManuais.adjustSize()
            self.Table_CotaçõesManuais.setColumnWidth(0, SizeCol0)
            self.Table_CotaçõesManuais.setColumnWidth(1, SizeCol1)
            self.Table_CotaçõesManuais.setColumnWidth(2, SizeCol2)

            width = self.Table_CotaçõesManuais.verticalHeader().width()
            width += self.Table_CotaçõesManuais.horizontalHeader().length()
            if self.Table_CotaçõesManuais.horizontalScrollBar().isVisible():
                width += self.Table_CotaçõesManuais.horizontalScrollBar().width()
            width += self.Table_CotaçõesManuais.frameWidth() * 2
            self.Table_CotaçõesManuais.setFixedWidth(width)

            self.Table_CotaçõesManuaisHeader.adjustSize()
            self.Table_CotaçõesManuaisHeader.setColumnWidth(0, SizeCol0)
            self.Table_CotaçõesManuaisHeader.setColumnWidth(1, SizeCol1)
            self.Table_CotaçõesManuaisHeader.setColumnWidth(2, SizeCol2)

            self.Table_CotaçõesManuais.setVisible(True)
            self.Table_CotaçõesManuaisHeader.setVisible(True)

    def EnviarEmailDeConfirmacao(self,Email,NomeDeUsuario,CodigoDeConfirmacaoGerado):
        import smtplib, ssl

        smtp_server = "smtp.gmail.com"
        port = 587  # For starttls

        sender_email = "confirmacaodeemailfinancas@gmail.com"
        password = "SenhaDasMinhasFinancas2021"

        # Create a secure SSL context
        context = ssl.create_default_context()

        # Try to log in to server and send email
        try:
            server = smtplib.SMTP(smtp_server,port)
            server.ehlo() # Can be omitted
            server.starttls(context=context) # Secure the connection
            server.ehlo() # Can be omitted
            server.login(sender_email, password)

            # Send email here
            message = ("Subject: Confirmação de email\n\nOlá "+NomeDeUsuario+"\n\nEste é o seu codigo de verifição de email:\n\n"+CodigoDeConfirmacaoGerado+
                       "\n\n------------------------------------\nEmail Automático do APP Finanças para Confirmação de Email").encode('utf-8').strip()
            receiver_email = Email
            server.sendmail(sender_email, receiver_email, message)
            server.quit()
        except Exception as e:
            # print(e) # Print any error messages
            try:server.quit() # type: ignore[attr-defined]
            except:pass

    def ClearPage(self):
        if self.VersionUpdate:
            self.VersionUpdate = False
            MessageBox_Msg1 = QMessageBox()
            MessageBox_Msg1.setWindowTitle("Atualização disponível")
            MessageBox_Msg1.setText("Esta versão é a "+self.APPVersion+".\nExiste uma versão mais recente disponível ("+self.OnlineVersion+").\nDeseja atualizar agora?\nTambém é possível acessar\nhttps://github.com/CaioPorta/ARCA/tree/main/dist\npara atualizar manualmente.")
            MessageBox_Msg1.setIcon(QMessageBox.Warning)
            MessageBox_Msg1.setStandardButtons(QMessageBox.No | QMessageBox.Yes)
            MessageBox_Msg1.setDefaultButton(QMessageBox.Yes)
            MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
            returnValue = MessageBox_Msg1.exec()
            if returnValue == QMessageBox.Yes:
                self.LW = LoadingWindow.LoadingWindow(self)
                self.LW.show()
                self.VersionChecker.StartThread_UpdateVersion()
                while self.VersionChecker.InProgress:
                    self.LW.Label_Titulo.setText(self.VersionChecker.Title)
                    self.LW.pbar.setValue(self.VersionChecker.Progress)
                    time.sleep(0.2)
                self.LW.close()
            MessageBox_Msg1 = QMessageBox()
            MessageBox_Msg1.setWindowTitle("Reinicialização")
            MessageBox_Msg1.setText("Reinicialização da ARCA necessária.\nUm atalho foi criado na área de tabalho.\nClique em OK para reiniciar.")
            MessageBox_Msg1.setIcon(QMessageBox.Warning)
            MessageBox_Msg1.setStandardButtons(QMessageBox.OK)
            MessageBox_Msg1.setDefaultButton(QMessageBox.OK)
            MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
            returnValue = MessageBox_Msg1.exec()
            # Close APP
            self.DBManager.Disconnect()
            currdir = os.getcwd()
            os.startfile(currdir + "\\ARCA.exe")
            sys.exit()
            QCoreApplication.quit()

        try: # Cabeçalho
            self.Button_Return.deleteLater()
            self.Button_Home.deleteLater()
            self.Button_ShowHideValues.deleteLater()
            self.Label_Patrimonio.deleteLater()
            self.TextBox_Patrimonio.deleteLater()
            self.Label_Rendimento.deleteLater()
            self.TextBox_Rendimento.deleteLater()
            self.Button_Sair.deleteLater()
            self.Button_AttCotacoes.deleteLater()
            self.Button_AttCotacoesManuais.deleteLater()
            self.Button_Perfil.deleteLater()
            self.Button_Currency.deleteLater()
        except:pass
        try: self.GLayout.removeItem(self.HBoxLayout_Header)
        except:pass

        if self.PageID == "11" and self.PageIDAux == '':
            try:
                self.Button_Msg3.deleteLater()
                self.TextBox_MontanteEmAplicacao.deleteLater()
                self.HBoxLayout_Montantes.removeItem(self.HBoxLayout_Montantes1)
                self.Button_Msg4.deleteLater()
                self.TextBox_MontanteAplicado.deleteLater()
                self.HBoxLayout_Montantes.removeItem(self.HBoxLayout_Montantes2)
                self.F_GLayout[0].removeItem(self.HBoxLayout_Montantes)

                self.Label_Msg9.deleteLater()
                self.Label_Msg8.deleteLater()
                self.HBoxLayout_Reserva.removeItem(self.HBoxLayout_Reserva1)
                self.Button_Msg5.deleteLater()
                self.TextBox_GastoMensal.deleteLater()
                self.HBoxLayout_Reserva.removeItem(self.HBoxLayout_Reserva2)
                self.Button_Msg6.deleteLater()
                self.TextBox_MesesDeReserva.deleteLater()
                self.HBoxLayout_Reserva.removeItem(self.HBoxLayout_Reserva3)
                self.Button_Msg7.deleteLater()
                self.TextBox_Aplicar.deleteLater()
                self.HBoxLayout_Reserva.removeItem(self.HBoxLayout_Reserva4)
                self.F_GLayout[0].removeItem(self.HBoxLayout_Reserva)

                self.Label_Subtitulo1_.deleteLater()
                self.GraphWidget_AcoesENegocios.deleteLater()
                self.Label_Subtitulo2_.deleteLater()
                self.GraphWidget_RealEstate.deleteLater()
                self.Label_Subtitulo3_.deleteLater()
                self.GraphWidget_Caixa.deleteLater()
                self.Label_Subtitulo4_.deleteLater()
                self.GraphWidget_AtivosInternacionais.deleteLater()
                self.Label_Subtitulo5_.deleteLater()
                self.GraphWidget_Especifica.deleteLater()
                self.HBoxLayout_Graficos_Subtipos.removeItem(self.VBoxLayout_Graficos_Subtipos_AcoesENegocios)
                self.HBoxLayout_Graficos_Subtipos.removeItem(self.VBoxLayout_Graficos_Subtipos_RealEstate)
                self.HBoxLayout_Graficos_Subtipos.removeItem(self.VBoxLayout_Graficos_Subtipos_Caixa)
                self.HBoxLayout_Graficos_Subtipos.removeItem(self.VBoxLayout_Graficos_Subtipos_AtivosInternacionais)
                self.HBoxLayout_Graficos_Subtipos.removeItem(self.VBoxLayout_Graficos_Subtipos_Especifica)
                self.F_GLayout[0].removeItem(self.HBoxLayout_Graficos_Subtipos)

                self.Label_Subtitulo1.deleteLater()
                self.Label_Subtitulo2.deleteLater()
                self.Label_Subtitulo3.deleteLater()
                self.Label_Subtitulo4.deleteLater()
                self.Label_Subtitulo5.deleteLater()
                self.Button_AcoesENegociosInvisivel.deleteLater()
                self.Button_RealEstateInvisivel.deleteLater()
                self.Button_CaixaInvisivel.deleteLater()
                self.Button_AcoesInternacionaisInvisivel.deleteLater()
                self.Button_EspecificaInvisivel.deleteLater()
                self.HBoxLayout_Graficos_Subtipos_Invisiveis.removeItem(self.VBoxLayout_Graficos_Subtipos_AcoesENegociosInvisiveis)
                self.HBoxLayout_Graficos_Subtipos_Invisiveis.removeItem(self.VBoxLayout_Graficos_Subtipos_RealEstateInvisiveis)
                self.HBoxLayout_Graficos_Subtipos_Invisiveis.removeItem(self.VBoxLayout_Graficos_Subtipos_CaixaInvisiveis)
                self.HBoxLayout_Graficos_Subtipos_Invisiveis.removeItem(self.VBoxLayout_Graficos_Subtipos_AtivosInternacionaisInvisiveis)
                self.HBoxLayout_Graficos_Subtipos_Invisiveis.removeItem(self.VBoxLayout_Graficos_Subtipos_EspecificaInvisiveis)
                self.F_GLayout[0].removeItem(self.HBoxLayout_Graficos_Subtipos_Invisiveis)
            except Exception as e:print(e) # Debug
            
        elif self.PageID == "23" and self.PageIDAux == '':
            try:
                self.Label_Msg2.deleteLater()
                self.TextBox_Msg2.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Ativo)
                self.F_GLayout[0].removeItem(self.VBoxLayout_Ativo)
            except:pass
        elif self.PageID == "24" and self.PageIDAux == '':
            try:
                self.Button_Calendario.deleteLater()
                self.Button_Relogio.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Data)
            except:pass
        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id] and self.PageIDAux == '':
            try:
                self.Button_Calendario.deleteLater()
                self.Button_Relogio.deleteLater()
                self.Button_Info3.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Data)
                self.Button_Compra.deleteLater()
                self.Button_Venda.deleteLater()
                self.Button_Desdobramento.deleteLater()
                self.Button_Grupamento.deleteLater()
                self.Button_Bonificacao.deleteLater()
                self.Button_Info2.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Tipo)
                self.TextBox_Qqt.deleteLater()
                self.Button_Info4.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Qqt)
                self.TextBox_Preco.deleteLater()
                self.Button_Info5.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Preco)
                self.TextBox_Corretagem.deleteLater()
                self.Button_Info6.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Corretagem)
                self.TextBox_TaxaB3.deleteLater()
                self.Button_Info7.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_TaxaB3)
                self.TextBox_Obs.deleteLater()
                self.Button_Info8.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Obs)
            except: pass
        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id, PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id] and self.PageIDAux == '':
            try:
                self.Button_Calendario.deleteLater()
                self.Button_Relogio.deleteLater()
                self.Button_Info3.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Data)
                self.Button_Compra.deleteLater()
                self.Button_Info2.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Tipo)
                self.TextBox_Qqt.deleteLater()
                self.Button_Info4.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Qqt)
                self.TextBox_Preco.deleteLater()
                self.Button_Info5.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Preco)
                self.TextBox_Corretagem.deleteLater()
                self.Button_Info6.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Corretagem)
                self.TextBox_TaxaB3.deleteLater()
                self.Button_Info7.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_TaxaB3)
                self.TextBox_Obs.deleteLater()
                self.Button_Info8.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Obs)
            except: pass
        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id] and self.PageIDAux == '':
            try:
                self.Button_Calendario.deleteLater()
                self.Button_Relogio.deleteLater()
                self.Button_Info3.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Data)
                self.Button_Compra.deleteLater()
                self.Button_Venda.deleteLater()
                self.Button_Deposito.deleteLater()
                self.Button_Saque.deleteLater()
                self.Button_Drop.deleteLater()
                self.Button_Burn.deleteLater()
                self.Button_Stake.deleteLater()
                self.Button_Unstake.deleteLater()
                self.Button_Hold.deleteLater()
                self.Button_Unhold.deleteLater()
                self.Button_Info14.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Tipo)
                self.TextBox_Par_Esquerda.deleteLater()
                self.Label_Msg12.deleteLater()
                self.TextBox_Par_Direita.deleteLater()
                self.Button_Info15.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Par)
                self.TextBox_Qqt.deleteLater()
                self.Button_Info13.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Qqt)
                self.TextBox_Preco.deleteLater()
                self.Button_Info12.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Preco)
                self.TextBox_Taxa.deleteLater()
                self.Button_Info11.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Taxa)
                self.TextBox_MoedaDaTaxa.deleteLater()
                self.Button_Info10.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_MoedaDaTaxa)
                self.TextBox_Conversao.deleteLater()
                self.Button_BuscarConversao.deleteLater()
                self.Button_Info9.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Conversao)
                self.TextBox_Obs.deleteLater()
                self.Button_Info8.deleteLater()
                self.F_GLayout[0].removeItem(self.HBoxLayout_Obs)
            except: pass

        for i in range(self.GCount):
            while self.F_GLayout[i].count(): # Remove and close every widget from the sub Layout
                item = self.F_GLayout[i].takeAt(0)
                w = item.widget()
                if w is not None:
                    w.close()
            self.GLayout.removeItem(self.F_GLayout[i]) # Delete each sub Layout
            self.GCount -= 1

        try:
            for i in reversed(range(self.GLayout.count())): # Close any remaining direct widget child of the main Layout
                w = self.GLayout.itemAt(i).widget()
                if w is not None:
                    w.close()
        except:pass

    def InsertGridLayout(self, row=1, column=0, panRow=1, panColumn=20): # Adiciona um sub-GridLayout no Grid Principal
        self.F_GLayout.append(QGridLayout())
        self.GCount += 1
        self.GLayout.addLayout(self.F_GLayout[self.GCount-1], row, column, panRow, panColumn)

    def AtualizarCotacoes(self, whatever): 
        """
            Header
        """
        self.DBManager.AtualizarCotacoes()

    def PutHeader(self):
        self.Background_Header = QLabel()
        Background_Header = 'rgb(20, 20, 40)'
        self.Background_Header.setStyleSheet("background-color: "+Background_Header)
        self.Background_Header.setFixedHeight(50)

        self.Button_Return = QPushButton()
        self.Button_Return.setFixedSize(40,40)
        self.Button_Return.setIconSize(QSize(35, 35))
        self.Button_Return.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Return.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_Return.setIcon(QIcon("./images/return_icon.png"))
        self.Button_Return.setToolTip(r"Voltar")

        self.Button_Home = QPushButton()
        self.Button_Home.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
        self.Button_Home.setFixedSize(40,40)
        self.Button_Home.setIconSize(QSize(35, 35))
        self.Button_Home.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Home.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_Home.setIcon(QIcon("./images/home_icon.png"))
        self.Button_Home.setToolTip(r"Início")

        self.Button_ShowHideValues = QPushButton()
        self.Button_ShowHideValues.setToolTip(r"Mostrar ou ocultar valores")
        self.Button_ShowHideValues.pressed.connect(lambda: self.OnButtonPressed('ShowHideValues'))
        self.Button_ShowHideValues.setFixedSize(40,40)
        self.Button_ShowHideValues.setIconSize(QSize(35, 35))
        self.Button_ShowHideValues.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_ShowHideValues.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        if not self.ShowValues: self.Button_ShowHideValues.setIcon(QIcon("./images/iconClosedEye.png"))
        else: self.Button_ShowHideValues.setIcon(QIcon("./images/iconOpenEye.png"))

        self.Label_Patrimonio = QPushButton('Patrimônio:')
        self.Label_Patrimonio.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Info23'].page_id))
        self.Label_Patrimonio.setStyleSheet('background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none; alignment: right')
        self.Label_Patrimonio.setFont(self.font14)

        self.TextBox_Patrimonio = QLineEdit()
        self.TextBox_Patrimonio.setFont(self.font14)
        self.TextBox_Patrimonio.setEnabled(False)
        self.TextBox_Patrimonio.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if isinstance(self.Patrimonio,float):
            self.TextBox_Patrimonio.setText(self.DBManager.GetUserCoinCurrency()+str(self.Patrimonio))
            self.TextBox_Patrimonio.setStyleSheet('QLineEdit {background-color: '+Background_Header+'; color: green; border: 1px solid '+Background_Header+'}')
        else:
            self.TextBox_Patrimonio.setText(str(self.Patrimonio))
            self.TextBox_Patrimonio.setStyleSheet('QLineEdit {background-color: '+Background_Header+'; color: orange; border: 1px solid '+Background_Header+'}')
        if self.ShowValues: self.TextBox_Patrimonio.setEchoMode(QLineEdit.Normal)
        else: self.TextBox_Patrimonio.setEchoMode(QLineEdit.Password)

        self.Label_Rendimento = QPushButton('RNB%:')
        self.Label_Rendimento.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Info22'].page_id))
        self.Label_Rendimento.setStyleSheet('background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none; alignment: right')
        self.Label_Rendimento.setFont(self.font14)

        self.TextBox_Rendimento = QLineEdit()
        self.TextBox_Rendimento.setFont(self.font14)
        self.TextBox_Rendimento.setEnabled(False)
        self.TextBox_Rendimento.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if isinstance(self.Rendimento, float):
            self.TextBox_Rendimento.setText(str(self.Rendimento)+'%')
            if self.Rendimento >= 0: self.TextBox_Rendimento.setStyleSheet('QLineEdit {background-color: '+Background_Header+'; color: green; border: 1px solid '+Background_Header+'}')
            else: self.TextBox_Rendimento.setStyleSheet('QLineEdit {background-color: '+Background_Header+'; color: red; border: 1px solid '+Background_Header+'}')
        else:
            self.TextBox_Rendimento.setText(str(self.Rendimento))
            self.TextBox_Rendimento.setStyleSheet('QLineEdit {background-color: '+Background_Header+'; color: orange; border: 1px solid '+Background_Header+'}')

        self.Button_Sair = QPushButton()
        self.Button_Sair.setToolTip(r"Sair")
        self.Button_Sair.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Home'].page_id))
        self.Button_Sair.setFixedSize(40,40)
        self.Button_Sair.setIconSize(QSize(35, 35))
        self.Button_Sair.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Sair.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_Sair.setIcon(QIcon("./images/exit_icon.png"))

        self.Button_AttCotacoesManuais = QPushButton()
        self.Button_AttCotacoesManuais.setToolTip(r"Atualizar cotações manuais (C)")
        self.Button_AttCotacoesManuais.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id))
        self.Button_AttCotacoesManuais.setFixedSize(40,40)
        self.Button_AttCotacoesManuais.setIconSize(QSize(35, 35))
        self.Button_AttCotacoesManuais.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_AttCotacoesManuais.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_AttCotacoesManuais.setIcon(QIcon("./images/iconeAdjustDB.png"))

        self.Button_AttCotacoes = QLabel()
        self.Button_AttCotacoes.mousePressEvent = self.AtualizarCotacoes
        self.Button_AttCotacoes.setStyleSheet("QToolTip {background-color: black; color: white;border: black solid 1px}")
        self.Button_AttCotacoes.setToolTip(r"Atualizar cotações")
        self.Movie_AttCotacoes = QMovie("./images/Updating.gif")
        self.Movie_AttCotacoes.setScaledSize(QSize(50, 50))
        self.Button_AttCotacoes.setFixedSize(50,50)
        self.Button_AttCotacoes.setMovie(self.Movie_AttCotacoes)
        self.Movie_AttCotacoes.jumpToFrame(0)
        if self.AtualizarCotacoes_is_running: self.Movie_AttCotacoes.start()
        else: self.Button_AttCotacoes.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.Button_Perfil = QPushButton()
        self.Button_Perfil.setToolTip(r"Perfil e ferramentas")
        self.Button_Perfil.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil'].page_id))
        self.Button_Perfil.setFixedSize(40,40)
        self.Button_Perfil.setIconSize(QSize(35, 35))
        self.Button_Perfil.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Perfil.setStyleSheet("QPushButton {background-color: "+Background_Header+"; border: none; outline: none;} QToolTip {background-color: black; color: white;border: black solid 1px}")
        try:
            user = str(self.User or "")
            if os.path.exists(os.path.join(os.getcwd(), "images", "ProfilePhoto_"+user+".jpg")):
                self.Button_Perfil.setIcon(QIcon("./images/ProfilePhoto_"+user+".jpg"))
            else:
                self.Button_Perfil.setIcon(QIcon("./images/ProfilePhoto.jpg"))
        except: self.Button_Perfil.setIcon(QIcon("./images/ProfilePhoto.jpg"))

        self.Button_Currency = QPushButton('Moeda corrente: '+self.DBManager.GetUserCoinCurrency())
        self.Button_Currency.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EscolhaMoeda'].page_id))
        self.Button_Currency.setFixedHeight(40)
        self.Button_Currency.setIconSize(QSize(35, 35))
        self.Button_Currency.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.Button_Currency.setStyleSheet("background-color: "+Background_Header+" ; color: rgb(255, 255, 255); border: none; outline: none;")
        self.Button_Currency.setIcon(QIcon("./images/iconeAdjustDB.jpg"))

        self.HBoxLayout_Header = QHBoxLayout()

        if self.PageID== PAGE_BY_NAME['Home'].page_id: pass # Essa não tem cabeçalho

        elif self.PageIDAux== PAGE_BY_NAME['Perfil'].page_id:
            if self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id, PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]: self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosBolsa'].page_id))
            elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id]: self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosCripto'].page_id))
            else: self.Button_Return.pressed.connect(lambda: self.CreatePage(self.PageID))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)
            self.HMI_ARCA.Flag_RecalcularGraficos = True

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Currency)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageIDAux== PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id:
            if self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id, PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]: self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosBolsa'].page_id))
            elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id]: self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosCripto'].page_id))
            else: self.Button_Return.pressed.connect(lambda: self.CreatePage(self.PageID))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)
            self.HMI_ARCA.Flag_RecalcularGraficos = True

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageIDAux in ['14', '15', '17a', '17b', 'ChooseCurrency']:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Perfil'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID== PAGE_BY_NAME['AuxilioSenha'].page_id or self.PageID== PAGE_BY_NAME['ImportarUsuario'].page_id or self.PageID== PAGE_BY_NAME['CriarUsuario'].page_id or self.PageID== PAGE_BY_NAME['AlteracaoSenha'].page_id:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Home'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID in [PAGE_BY_NAME['ImportacaoUsuario'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportarUsuario'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID== PAGE_BY_NAME['AnaliseMercado'].page_id:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['Home'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID== PAGE_BY_NAME['RecuperacaoEmail'].page_id:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AuxilioSenha'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID== PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['CriarUsuario'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID== PAGE_BY_NAME['MinhaCarteira'].page_id:
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Sair, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['ARCA'].page_id, PAGE_BY_NAME['Desempenho'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AcoesNegocios'].page_id, PAGE_BY_NAME['RealEstate'].page_id, PAGE_BY_NAME['Caixa'].page_id, PAGE_BY_NAME['AtivosInternacionais'].page_id, PAGE_BY_NAME['CriptoARCA'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ARCA'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id, PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id, PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoes'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id, PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id, PAGE_BY_NAME['RegistrosBolsa'].page_id, PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id, PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AdicionarNovoAtivo'].page_id, PAGE_BY_NAME['RenomearAtivo'].page_id, PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosBolsa'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['NaoImplementada31a'].page_id, PAGE_BY_NAME['NaoImplementada32a'].page_id, '33a', PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AdicionarNovoAtivo'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['NaoImplementada31b'].page_id, PAGE_BY_NAME['NaoImplementada32b'].page_id, '33b', PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RenomearAtivo'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AdicionarCorretoraCripto'].page_id, PAGE_BY_NAME['RenomearCorretoraCripto'].page_id, PAGE_BY_NAME['RegistrosCripto'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id, PAGE_BY_NAME['DeletarOperacaoCripto'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['RegistrosCripto'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in ['42']:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in ['34c', '35c']:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['IdeiaAbandonada'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AnaliseMercadoCaio'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['AnaliseMercado'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoesManuais, Qt.AlignmentFlag.AlignRight)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['EdicaoNegociacoes'].page_id, PAGE_BY_NAME['AnaliseMercadoDup'].page_id, PAGE_BY_NAME['Tributacao'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['AdicionarNovoBanco'].page_id,'BancosDelete',PAGE_BY_NAME['RenomearBanco'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_AttCotacoes, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Home, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_ShowHideValues, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Patrimonio)
            self.HBoxLayout_Header.addWidget(self.TextBox_Patrimonio, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Label_Rendimento)
            self.HBoxLayout_Header.addWidget(self.TextBox_Rendimento, Qt.AlignmentFlag.AlignLeft)
            self.HBoxLayout_Header.addWidget(self.Button_Perfil, Qt.AlignmentFlag.AlignRight)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20)

        elif self.PageID in [PAGE_BY_NAME['ImportacaoUsuario'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportarUsuario'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

        elif self.PageID in [PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id]:
            self.Button_Return.pressed.connect(lambda: self.CreatePage(PAGE_BY_NAME['ImportacaoUsuario'].page_id))
            self.GLayout.addWidget(self.Background_Header, 0, 0, 1, 20)

            self.HBoxLayout_Header.addWidget(self.Button_Return, Qt.AlignmentFlag.AlignLeft)
            self.GLayout.addLayout(self.HBoxLayout_Header, 0, 0, 1, 20, Qt.AlignmentFlag.AlignLeft)

    def OnButtonPressed(self, ButtonPressed):
        if ButtonPressed == "ShowHideValues":
            self.HMI_ARCA.Flag_RecalcularGraficos = True
            if self.ShowValues:
                self.ShowValues = not self.ShowValues
                self.Button_ShowHideValues.setIcon(QIcon("./images/iconClosedEye.png"))
                self.TextBox_Patrimonio.setEchoMode(QLineEdit.Password)
            else:
                self.ShowValues = not self.ShowValues
                self.Button_ShowHideValues.setIcon(QIcon("./images/iconOpenEye.png"))
                self.TextBox_Patrimonio.setEchoMode(QLineEdit.Normal)

            if self.PageID== PAGE_BY_NAME['ARCA'].page_id: # ARCA
                try:
                    if self.ShowValues:
                        self.TextBox_Aplicar.setEchoMode(QLineEdit.Normal)
                        self.TextBox_GastoMensal.setEchoMode(QLineEdit.Normal)
                        self.TextBox_GastoMensal.setEnabled(True)
                        self.TextBox_MontanteAplicado.setEchoMode(QLineEdit.Normal)
                        self.TextBox_MontanteEmAplicacao.setEchoMode(QLineEdit.Normal)
                    else:
                        self.TextBox_Aplicar.setEchoMode(QLineEdit.Password)
                        self.TextBox_GastoMensal.setEchoMode(QLineEdit.Password)
                        self.TextBox_GastoMensal.setEnabled(False)
                        self.TextBox_MontanteAplicado.setEchoMode(QLineEdit.Password)
                        self.TextBox_MontanteEmAplicacao.setEchoMode(QLineEdit.Password)
                except: pass
                try:
                    self.GraphWidget_Carteira.deleteLater()
                    if self.HMI_ARCA.CarteiraGraph_id == 'pie': self.GraphWidget_Carteira = self.HMI_ARCA.CreateGraph_Page11_Carteira_pie()
                    else: self.GraphWidget_Carteira = self.HMI_ARCA.CreateGraph_Page11_Carteira_bar()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Carteira, 2, 2, 2, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
                    self.Button_CarteiraInvisivel.deleteLater()
                    self.Button_CarteiraInvisivel = QPushButton()
                    self.Button_CarteiraInvisivel.pressed.connect(lambda: self.HMI_ARCA.OnButtonPressed('Change Carteira Graph'))
                    self.Button_CarteiraInvisivel.setStyleSheet('background-color: rgba(0, 0, 0, 0); color: white; border: 1px solid rgba(0, 0, 0, 0); border: none; outline: none;')
                    if self.frameGeometry().width() / self.frameGeometry().height() < 1.9577: proporcao = 1 / 6
                    elif self.frameGeometry().width() / self.frameGeometry().height() < 2.6202: proporcao = 1 / 8
                    else: proporcao = 1 / 10
                    self.GraphWidget_Carteira.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_CarteiraInvisivel.setFixedSize(int(self.frameGeometry().height()*proporcao),int(self.frameGeometry().height()*proporcao))
                    self.Button_CarteiraInvisivel.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                    self.F_GLayout[self.GCount-1].addWidget(self.Button_CarteiraInvisivel, 2, 2, 2, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom)
                except: pass
                try:
                    self.HMI_ARCA.Table_ContasCorrente.deleteLater()
                    self.HMI_ARCA.Table_ContasCorrente = QTableWidget()
                    self.HMI_ARCA.Table_ContasCorrente.setShowGrid(False)
                    self.HMI_ARCA.Table_ContasCorrente.setFont(self.font10)
                    self.HMI_ARCA.Table_ContasCorrente.setStyleSheet('''QTableWidget {background-color: rgb(0, 0, 0);
                                                                                      color: white;
                                                                                      border: 1px solid rgba(0, 0, 0, 0);}
                                                                        QTableView {border-bottom: 0px dashed white;
                                                                                    border-right: 0px solid white;
                                                                                    border-left: 0px solid white;}
                                                                        QTableView::item {border-bottom: 0.5px dashed white;}''') # gridline-color: rgba(255, 255, 255, 0)
                    self.HMI_ARCA.Table_ContasCorrente.verticalHeader().hide()
                    self.HMI_ARCA.Table_ContasCorrente.horizontalHeader().hide()
                    self.F_GLayout[self.GCount-1].addWidget(self.HMI_ARCA.Table_ContasCorrente, 3, 4, 2, 2, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
                    self.HMI_ARCA.CreateTable_11_2() # Table_ContasCorrente (Criada com uma thread)
                except: pass

            elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id: # BolsaPage
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg5.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg6.setEchoMode(QLineEdit.Normal)
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg5.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg6.setEchoMode(QLineEdit.Password)

            elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id: # CriptomoedasPage
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg5.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg6.setEchoMode(QLineEdit.Normal)
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg5.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg6.setEchoMode(QLineEdit.Password)

            elif self.PageID== PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id: # BancosPage
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal)
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password)

            elif self.PageID== PAGE_BY_NAME['RegistrosBolsa'].page_id: # RegistrosPage
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal) # Estoque
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password) # Estoque
                self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_23_2() # Table

            elif self.PageID== PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id: # Depositos e Saques Page
                if self.ShowValues:
                    self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_24_2() # Table
                else:
                    self.HMI_Trades.HMI_Trades_Bolsa.CreateTable_24_2() # Table

            elif self.PageID== PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id: # Conta-corrente Page
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal)
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password)

            elif self.PageID== PAGE_BY_NAME['RegistrosCripto'].page_id:
                self.HMI_Trades.HMI_Trades_Criptomoedas.CreateTable_40_2() # Table

            elif self.PageID == "46":
                if self.ShowValues:
                    UserCoin = self.DBManager.GetUserCoinCurrency()
                    self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                    self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
                else:
                    self.TextBox_Custo.setText('Custo: X')
                    self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
                if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
                else:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')

                self.GraphWidget_MainGraph.deleteLater()
                if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_VisaoGeral()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_AtivoPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page46_MainGraph_AtivoPorSetor()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

                self.GraphWidget_Subtipos.deleteLater()
                self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page46_Subtipos()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

            elif self.PageID == "47":
                if self.ShowValues:
                    UserCoin = self.DBManager.GetUserCoinCurrency()
                    self.TextBox_Custo.setText('Custo: '+UserCoin+' '+str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                    self.TextBox_Retorno.setText('Retorno: '+UserCoin+' '+str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
                else:
                    self.TextBox_Custo.setText('Custo: X')
                    self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
                if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
                else:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')

                self.GraphWidget_MainGraph.deleteLater()
                if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_VisaoGeral()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_AtivoPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page47_MainGraph_AtivoPorSetor()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

                self.GraphWidget_Subtipos.deleteLater()
                self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page47_Subtipos()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

            elif self.PageID == "48":
                if self.ShowValues:
                    UserCoin = self.DBManager.GetUserCoinCurrency()
                    self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                    self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
                else:
                    self.TextBox_Custo.setText('Custo: X')
                    self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
                if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
                else:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')

                self.GraphWidget_MainGraph.deleteLater()
                if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_VisaoGeral()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_AtivoPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page48_MainGraph_AtivoPorSetor()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

                self.GraphWidget_Subtipos.deleteLater()
                self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page48_Subtipos()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

            elif self.PageID == "49":
                if self.ShowValues:
                    UserCoin = self.DBManager.GetUserCoinCurrency()
                    self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                    self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
                else:
                    self.TextBox_Custo.setText('Custo: X')
                    self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
                if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
                else:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')

                self.GraphWidget_MainGraph.deleteLater()
                if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_VisaoGeral()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_AtivoPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por setor":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page49_MainGraph_AtivoPorSetor()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

                self.GraphWidget_Subtipos.deleteLater()
                self.GraphWidget_Subtipos = self.HMI_ARCA.CreateGraph_Page49_Subtipos()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Subtipos, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

            elif self.PageID == "50":
                if self.ShowValues:
                    UserCoin = self.DBManager.GetUserCoinCurrency()
                    self.TextBox_Custo.setText('Custo: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Custo, 2):.2f}'))
                    self.TextBox_Retorno.setText('Retorno: ' + UserCoin + ' ' + str(f'{round(self.HMI_ARCA.Retorno, 2):.2f}'))
                else:
                    self.TextBox_Custo.setText('Custo: X')
                    self.TextBox_Retorno.setText('Retorno: '+str(round((self.HMI_ARCA.Retorno-self.HMI_ARCA.Custo)/self.HMI_ARCA.Custo*100,1))+'%X')
                if self.HMI_ARCA.Retorno >= self.HMI_ARCA.Custo:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: green;}')
                else:
                    self.TextBox_Retorno.setStyleSheet('QLineEdit {background-color: black; color: red;}')
                self.GraphWidget_MainGraph.deleteLater()
                if self.HMI_ARCA.MainGraphIsShowing == "Visão Geral":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_VisaoGeral()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Ativo por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_AtivoPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Total de UserCoin por corretora":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_TotalDeUserCoinPorCorretora()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 2, 1, 5, 1, Qt.AlignmentFlag.AlignCenter)
                elif self.HMI_ARCA.MainGraphIsShowing == "Desempenho do ativo":
                    self.GraphWidget_MainGraph = self.HMI_ARCA.CreateGraph_Page50_MainGraph_DesempenhoDoAtivo()
                    self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_MainGraph, 1, 1, 6, 1, Qt.AlignmentFlag.AlignCenter)

                self.GraphWidget_Distribuicao.deleteLater()
                self.GraphWidget_Distribuicao = self.HMI_ARCA.CreateGraph_Page50_Distribuicao()
                self.F_GLayout[self.GCount-1].addWidget(self.GraphWidget_Distribuicao, 7, 0, 3, 3, Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignBottom)

            elif self.PageID== PAGE_BY_NAME['Tributacao'].page_id: # Tributação Page
                if self.ShowValues:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Normal)
                    self.TextBox_Msg4.setEchoMode(QLineEdit.Normal)
                else:
                    self.TextBox_Msg2.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg3.setEchoMode(QLineEdit.Password)
                    self.TextBox_Msg4.setEchoMode(QLineEdit.Password)
                self.HMI_Tributacao.CreateTable_51_2()

        elif ButtonPressed == 'Atualizar Tabela de Cotações':
            for row in range(self.Table_CotaçõesManuais.rowCount()):
                if not str(self.data_45_1[row][2]) == str(self.Table_CotaçõesManuais.item(row, 2).text()):
                    # Apenas atualizar os ativos que são diferentes do início
                    self.DBManager.UpdateCotacao(self.data_45_1[row][0], self.Table_CotaçõesManuais.item(row, 2).text())
            self.DBManager.AtualizarCotacoes()

            self.CreatePage(self.PageID)

        elif ButtonPressed == 'RemoveUnusedAtivosFromCotacoes':
            self.DBManager.RemoveUnusedAtivosFromCotacoes()
            self.CreatePage("45")

        elif ButtonPressed == 'Path Padrão':
            self.Button_PathPadrao.setText("PADRÃO")
            self.Button_PathEspecifico.setText("específico")
            self.TextBox_Path.setText("")
            self.Button_PathEspecifico.setStyleSheet("background-color: black; color: white;")
            self.Button_PathPadrao.setStyleSheet("background-color: green; color: white;")

        elif ButtonPressed == 'Path Específico':
            if not self.filedialogIsOpen:
                root = tkinter.Tk()
                root.withdraw() # Used to hide tkinter window
                self.filedialogIsOpen = True
                Path = filedialog.askdirectory() # Select folder path
                self.filedialogIsOpen = False
                try:
                    if len(Path)>0:
                        self.Button_PathPadrao.setText("padrão")
                        self.Button_PathEspecifico.setText("ESPECÍFICO")
                        self.TextBox_Path.setText(Path)
                        self.Button_PathEspecifico.setStyleSheet("background-color: green; color: white;")
                        self.Button_PathPadrao.setStyleSheet("background-color: black; color: white;")
                except:pass

        elif ButtonPressed == "Change UserPath":
            def UpdateUserPath(UserName, PathNovo):
                currdir = os.getcwd()
                conn = sqlite3.connect(currdir+'\\Users.db')
                cursor = conn.cursor()
                cursor.execute("UPDATE Usuários SET Path = (?) Where Usuário = (?)", [(PathNovo), UserName])
                conn.commit()
                conn.close()
            if not self.filedialogIsOpen:
                root = tkinter.Tk()
                root.withdraw() # Used to hide tkinter window
                self.filedialogIsOpen = True
                Path = filedialog.askdirectory() # Select folder path
                self.filedialogIsOpen = False
                try:
                    if len(Path) > 0 and not self.DBManager.UserPath == Path:
                        self.DBManager.Disconnect()
                        UpdateUserPath(self.User, Path)
                        copyfile(self.DBManager.UserPath+"/"+self.User+'.db', Path+"/"+self.User+'.db')
                        os.remove(self.DBManager.UserPath+"/"+self.User+'.db')
                        self.DBManager.UserPath = Path
                        self.DBManager.ConnectToDB(Path+"\\"+self.User+".db")
                except Exception as e: print(e)

        elif ButtonPressed == "ChangeProfilePhoto":
            root = tkinter.Tk()
            root.withdraw() # Used to hide tkinter window
            currdir = os.getcwd() # Get current directory
            if not self.filedialogIsOpen:
                self.filedialogIsOpen = True
                DB_Path = filedialog.askopenfilename(parent=root, title='Selecione a sua foto', filetypes=[("Arquivos JPG", ".jpg")]) # Select folder path
                self.setCursor(Qt.CursorShape.WaitCursor)
                self.filedialogIsOpen = False
                if len(DB_Path)>0:
                    try:
                        copyfile(DB_Path,currdir+"\\images\\ProfilePhoto_"+self.User+'.jpg')
                        im = Image.open(".\\images\\ProfilePhoto_"+self.User+'.jpg')
                        img_width, img_height = im.size
                        crop_width = min(im.size)
                        crop_height = min(im.size)
                        im.crop(((img_width - crop_width) // 2,
                                 (img_height - crop_height) // 2,
                                 (img_width + crop_width) // 2,
                                 (img_height + crop_height) // 2)).save(".\\images\\ProfilePhoto_"+self.User+'.jpg', quality=95)
                    except: pass
                self.unsetCursor()
                self.CreatePage(PAGE_BY_NAME['Perfil'].page_id)

        elif ButtonPressed == "ExportToExcel":
            if not self.filedialogIsOpen:
                MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Para continuar a exportação,\nSALVE seu trabalho de todas as planilhas EXCEL abertas.')
                root = tkinter.Tk()
                root.withdraw() # Used to hide tkinter window
                self.filedialogIsOpen = True
                DB_Path = filedialog.askdirectory() # Select folder path
                self.setCursor(Qt.CursorShape.WaitCursor)
                self.filedialogIsOpen = False
                try:
                    if len(DB_Path)>0:
                        agora = datetime.now().strftime("%Y %m %d")
                        FileName = self.User+"_database_"+agora+'.xlsx'
                        workbook = xlsxwriter.Workbook(DB_Path+"/"+FileName)
                        conn = sqlite3.connect(self.User+'.db')
                        tables, cursor = self.DBManager.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
                        tables = list(map(lambda x: x[0], tables))
                        for table in tables[1:]:
                            try: worksheet = workbook.add_worksheet(name=table[0:31])
                            except Exception as e:print(e)

                            CONTENT, cursor = self.DBManager.GetDataDB('SELECT * FROM '+table)
                            headers = list(map(lambda x: x[0], cursor.description))
                            row1 = []
                            if len(CONTENT)>0: row1 = CONTENT[0]
                            else: worksheet.write(0, 0, "Nada declarado aqui")
                            for column_number, item in enumerate(row1):
                                worksheet.write(0, column_number, headers[column_number])

                            for row_number, row in enumerate(CONTENT):
                                for column_number, item in enumerate(row):
                                    try: worksheet.write(row_number+1, column_number, item)
                                    except Exception as e:print(e)
                        workbook.close()

                        excel = win32.gencache.EnsureDispatch('Excel.Application')
                        wb = excel.Workbooks.Open(DB_Path+"/"+FileName)
                        for table in tables[1:]:
                            ws = wb.Worksheets(table[0:31])
                            ws.Columns.AutoFit()
                        wb.Save()
                        wb.Close(True)
                        # excel.Application.Quit() # Bugado
                        os.startfile(DB_Path+"/"+FileName)
                except Exception as e:
                    print(e)
                    try:workbook.close()
                    except Exception as e: print(e)
                    try:wb.Close(True)
                    except Exception as e:print(e)
                finally: self.unsetCursor()

        elif ButtonPressed == "ExportToDB":
            root = tkinter.Tk()
            root.withdraw() # use to hide tkinter window
            currdir = os.getcwd() # Get current directory
            if not self.filedialogIsOpen:
                self.filedialogIsOpen = True
                DB_Path = filedialog.askdirectory(parent=root, initialdir=currdir, title='Selecione a pasta para salvar seu backup') # Select folder path
                self.filedialogIsOpen = False
                if len(DB_Path)>0:
                    try:
                        copyfile(currdir+"\\"+self.User+'.db', DB_Path+"\\"+self.User+' Database '+str(datetime.now().strftime("%Y %m %d %H %M %S"))+'.db')
                        MessageBox_Msg1 = QMessageBox.about(self,'Informação','Exportação bem sucedida.')
                    except: MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Exportação mal sucedida.')

        elif ButtonPressed == "ImportFromDB":
            def TrocaUserName(NomeVelho, NomeNovo):
                self.DBManager.ModifyDB("UPDATE Usuários SET Usuário = (?) Where Usuário = (?)", [(NomeNovo), NomeVelho])

            def TrocaUserEmail(EmailVelho, EmailNovo):
                self.DBManager.ModifyDB("UPDATE Usuários SET Email = (?) Where Email = (?)", [(EmailNovo), EmailVelho])

            def UpdateUserPath(UserName, PathNovo):
                currdir = os.getcwd()
                conn = sqlite3.connect(currdir+'/Users.db')
                cursor = conn.cursor()
                cursor.execute("UPDATE Usuários SET Path = (?) Where Usuário = (?)", [(PathNovo), UserName])
                conn.commit()
                conn.close()

            root = tkinter.Tk()
            root.withdraw() # use to hide tkinter window
            currdir = os.getcwd() # Get current directory
            if not self.filedialogIsOpen:
                self.filedialogIsOpen = True
                file_path = filedialog.askopenfilename(filetypes=[("DB files", "*.db")])
                self.filedialogIsOpen = False
                if len(file_path)>0:
                    try:
                        conn = sqlite3.connect(file_path)
                        cursor = conn.cursor()
                        corretoras = list(cursor.execute("SELECT * FROM Corretoras"))
                        TableNames = list(cursor.execute("SELECT name FROM sqlite_master WHERE type='table';"))
                        TableNames = list(map(lambda x: x[0],TableNames))
                        if not ("TiposDeAtivo" in TableNames and
                                "SubtiposDeAtivo" in TableNames and
                                "Setores" in TableNames and
                                "Bolsa" in TableNames and
                                "Cotações" in TableNames and
                                "MoedasFiat" in TableNames and
                                "TributaçãoDTBolsa" in TableNames and
                                "TributaçãoSTBolsa" in TableNames and
                                "TributaçãoDTCripto" in TableNames and
                                "TributaçãoSTCripto" in TableNames): raise ValueError("Faltam dados,")

                        retorno = list(cursor.execute("SELECT * FROM Perfil"))
                        UserName = str(retorno[0][0])
                        UserEmail = str(retorno[0][2])
                        UserPath = os.path.split(file_path)[0]

                        conn.close()

                        # Verificar se usuário já existe
                        self.DBManager.CriarDB('Users.db') # Create Usuários.db IF NOT EXISTS
                        self.DBManager.ConnectToDB('Users.db') # Connect to Users.db
                        self.DBManager.CreateTableInCurrentDB('Usuários', [('Usuário', 'TEXT'), ('Email', 'TEXT'), ('Path', 'TEXT')]) # Create Table Usuários IF NOT EXISTS

                        retorno, cursor = self.DBManager.GetDataDB("SELECT * FROM Usuários")
                        retorno = list(filter(lambda x: x[0]==UserName or x[1]==UserEmail, retorno))

                        if len(retorno) > 0: # Usuário já está aqui dentro do programa.
                            # Escolher com qual db quer ficar.
                            MessageBox_Msg1 = QMessageBox()
                            MessageBox_Msg1.setWindowTitle("Escolha um")
                            if retorno[0][0] == UserName and retorno[0][1] == UserEmail: MessageBox_Msg1.setText("Já existe um usuário com esse nome e email na base de dados.\nDeseja substitui-lo?")
                            if retorno[0][0] == UserName: MessageBox_Msg1.setText("Já existe um usuário com esse nome na base de dados.\nDeseja substitui-lo?")
                            if retorno[0][1] == UserEmail: MessageBox_Msg1.setText("Já existe um usuário com esse email na base de dados.\nDeseja substitui-lo?")
                            MessageBox_Msg1.setIcon(QMessageBox.Warning)
                            MessageBox_Msg1.setStandardButtons(QMessageBox.Yes|QMessageBox.No|QMessageBox.Cancel)
                            MessageBox_Msg1.setDefaultButton(QMessageBox.No)
                            MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
                            returnValue = MessageBox_Msg1.exec()

                            if returnValue == QMessageBox.No: raise ValueError("Usuário já existe.")
                            elif returnValue == QMessageBox.Cancel: raise ValueError("Operação cancelada.")
                            elif returnValue == QMessageBox.Yes:
                                Flag_TrocaUserName = False
                                Flag_TrocaUserEmail = False
                                # Se diferente, escolher qual UserName manter
                                if not retorno[0][0] == UserName:
                                    MessageBox_Msg1 = QMessageBox()
                                    MessageBox_Msg1.setWindowTitle("Escolha um")
                                    MessageBox_Msg1.setText("Os nomes de usuário são diferentes.\nPressione 'Yes' para escolher o nome "+retorno[0][0]+" ou\npressione 'No' para escolher '"+UserName+"'.\n'Cancel' cancela a importação.")
                                    MessageBox_Msg1.setIcon(QMessageBox.Warning)
                                    MessageBox_Msg1.setStandardButtons(QMessageBox.Yes|QMessageBox.No|QMessageBox.Cancel)
                                    MessageBox_Msg1.setDefaultButton(QMessageBox.No)
                                    MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
                                    returnValue = MessageBox_Msg1.exec()

                                    if returnValue == QMessageBox.Cancel: raise ValueError("Operação cancelada.")
                                    elif returnValue == QMessageBox.Yes: UserName = retorno[0][0]
                                    elif returnValue == QMessageBox.No: Flag_TrocaUserName = True

                                # Se diferente, escolher qual UserEmail manter
                                if not retorno[0][1] == UserEmail:
                                    MessageBox_Msg1 = QMessageBox()
                                    MessageBox_Msg1.setWindowTitle("Escolha um")
                                    MessageBox_Msg1.setText("Os emails de usuário são diferentes.\nPressione 'Yes' para escolher o email "+retorno[0][1]+" ou\npressione 'No' para escolher '"+UserEmail+"'.\n'Cancel' cancela a importação.")
                                    MessageBox_Msg1.setIcon(QMessageBox.Warning)
                                    MessageBox_Msg1.setStandardButtons(QMessageBox.Yes|QMessageBox.No|QMessageBox.Cancel)
                                    MessageBox_Msg1.setDefaultButton(QMessageBox.No)
                                    MessageBox_Msg1.setWindowIcon(QIcon(".\\images\\logoARCA.png"))
                                    returnValue = MessageBox_Msg1.exec()

                                    if returnValue == QMessageBox.Cancel: raise ValueError("Operação cancelada.")
                                    elif returnValue == QMessageBox.Yes: pass
                                    elif returnValue == QMessageBox.No: Flag_TrocaUserEmail = True

                                if Flag_TrocaUserName: TrocaUserName(retorno[0][0], UserName)
                                if Flag_TrocaUserEmail: TrocaUserEmail(retorno[0][1], UserEmail)
                                UpdateUserPath(UserName, UserPath)
                                try:os.remove(os.path.split(file_path)[0]+"\\"+UserName+".db")
                                except:pass
                                os.rename(file_path, os.path.split(file_path)[0]+"\\"+UserName+".db")

                        else: # Usuário nunca esteve nessa versão do programa
                            # Adicionar Usuário e Email
                            self.DBManager.AddRowInCurrentDB('Usuários', [('Usuário',UserName), ('Email',UserEmail), ('Path', UserPath)])
                        # Disconnect from Users.db
                        self.DBManager.Disconnect()

                        MessageBox_Msg1 = QMessageBox.about(self,'Informação','Importação bem sucedida.\nBem-vindo de volta '+UserName+'.\nAcesse suas informações entrando\npela página inicial.')
                        self.CreatePage("0")
                    except Exception as msg:
                        if "Usuário já existe." in repr(msg):
                            self.DBManager.Disconnect()
                            MessageBox_Msg1 = QMessageBox.about(self,'Informação','Importação cancelada.\n'+str(msg))
                        elif "Operação cancelada." in repr(msg):
                            self.DBManager.Disconnect()
                            MessageBox_Msg1 = QMessageBox.about(self,'Informação','Importação cancelada.')
                        else:
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Importação mal sucedida.\n'+str(msg)+'\nArquivo fora do formato padrão\nOU\nusuário já existe.')

        elif ButtonPressed == "ImportFromExcel":
            root = tkinter.Tk()
            root.withdraw() # use to hide tkinter window
            currdir = os.getcwd() # Get current directory
            if not self.filedialogIsOpen:
                self.filedialogIsOpen = True
                Excel_file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
                self.filedialogIsOpen = False
                if len(Excel_file_path)>0:
                    try:
                        # Abre excel
                        workbook = load_workbook(filename=Excel_file_path)
                        # Verifica se tem as folhas base
                        TableNames = workbook.sheetnames
                        corretoras = []
                        if not ("Bolsa" in TableNames and
                                "Cotações" in TableNames and
                                "Corretoras" in TableNames and
                                "Bancos" in TableNames): raise ValueError('''Faltam dados básicos.\nVerifique se consta as seguintes folhas no arquivo excel:\n
                                                                             01 - Bolsa\n
                                                                             02 - Cotações\n
                                                                             03 - Corretoras\n
                                                                             04 - Bancos''')
                        for sheet in TableNames: # Get corretoras
                            if "¨Bolsa¨DepSaq" in sheet:
                                corretora = sheet.replace("¨Bolsa¨DepSaq","")
                                corretora = corretora.replace("¨","")
                                corretoras.append(corretora+"¨Bolsa")
                            elif "OPs¨" in sheet and "¨Cripto¨Bruto" in sheet:
                                corretora = sheet.replace("¨Cripto¨Bruto","")
                                corretora = corretora.replace("OPs¨","")
                                corretoras.append(corretora+"¨Cripto")

                        # Verificar se tem a mesma quantidade de corretoras encontradas nas folhas também na folha de corretoras
                        CorretorasFromCorretoras = list(map(lambda cell: cell.value, workbook["Corretoras"]["A"]))[1:]
                        for corretora in corretoras:
                            if not corretora in CorretorasFromCorretoras: raise ValueError("Faltam dados.\n"+corretora+" possui folha Bruto, mas não consta na folha Corretoras.")
                        for corretora in CorretorasFromCorretoras:
                            if not corretora in corretoras: raise ValueError("Faltam dados.\n"+corretora+" consta na folha Corretoras, mas não possui a folha Bruto.")
                        if (any(CorretorasFromCorretoras.count(element) > 1 for element in CorretorasFromCorretoras) or
                            any(corretoras.count(element) > 1 for element in corretoras)):
                            raise ValueError("Há uma corretora duplicada.")

                        CorretorasFromCorretorasA = list(map(lambda cell: cell.value, workbook["Corretoras"]["A"]))[1:]
                        CorretorasFromCorretorasB = list(map(lambda cell: cell.value, workbook["Corretoras"]["B"]))[1:]
                        CorretorasFromCorretorasC = list(map(lambda cell: cell.value, workbook["Corretoras"]["C"]))[1:]
                        CorretorasFromCorretoras = []
                        for idx in range(len(CorretorasFromCorretorasA)):
                            if CorretorasFromCorretorasA[idx] != None or CorretorasFromCorretorasB[idx] != None or CorretorasFromCorretorasC[idx] != None:
                                CorretorasFromCorretoras.append((CorretorasFromCorretorasA[idx], CorretorasFromCorretorasB[idx], CorretorasFromCorretorasC[idx]))

                        UserName = self.TextBox_NomeDeUsuario.text()
                        UserPswd = self.TextBox_Senha1.text()
                        UserEmail = self.TextBox_Email.text().lower()
                        UserCoin = self.ComboBox_Currency.currentText().upper()
                        UserPath = self.TextBox_Path.text()
                        currdir = os.getcwd() # Get current directory
                        if UserPath == '': UserPath = currdir

                        # Import basis

                        # Create DB
                        try:
                            self.DBManager.User = UserName; self.DBManager.Senha = UserPswd; self.DBManager.Email = UserEmail; self.DBManager.UserPath = UserPath

                            # Create Usuários.db IF NOT EXISTS
                            self.DBManager.CriarDB(currdir+'\\Users.db')
                            # Connect to Users.db
                            self.DBManager.ConnectToDB(currdir+'\\Users.db')
                            # Create Table Usuários IF NOT EXISTS
                            self.DBManager.CreateTableInCurrentDB('Usuários', [('Usuário', 'TEXT'), ('Email', 'TEXT'), ('Path', 'TEXT')])
                            # Adicionar Usuário e Email
                            self.DBManager.AddRowInCurrentDB('Usuários', [('Usuário',UserName), ('Email',UserEmail), ('Path', UserPath)])
                            # Disconnect from Users.db
                            self.DBManager.Disconnect()

                            # Criar user.db
                            self.DBManager.CriarDB(UserPath+"\\"+UserName+'.db')
                            # Connect to User.db
                            self.DBManager.ConnectToDB(UserPath+"\\"+UserName+'.db')
                            # Create Table Perfil
                            self.DBManager.CreateTableInCurrentDB('Perfil', [('Usuário', 'TEXT'), ('Senha','TEXT'), ('Email', 'TEXT'), ('TaxaB3Per','REAL'), ('MoedaCorrente','TEXT'), ('GastoMensal', 'REAL'), ('MesesDeReserva', 'REAL')])
                            # Adicionar Usuário, Senha, Email, TaxaB3Per = 0.03%
                            self.DBManager.AddRowInCurrentDB('Perfil', [('Usuário',UserName), ('Senha',UserPswd), ('Email',UserEmail), ('TaxaB3Per',0.03), ('MoedaCorrente',UserCoin), ('GastoMensal', 0), ('MesesDeReserva', 6)])
                            # Create Table Perfil_TiposDeAtivos
                            self.DBManager.CreateTableInCurrentDB('TiposDeAtivo', [('TipoDeAtivo', 'TEXT')])
                            # Adicionar os Tipos básicos
                            if "TiposDeAtivo" in TableNames: TiposDeAtivo = list(map(lambda cell: cell.value, workbook["TiposDeAtivo"]["A"]))[1:]
                            else: TiposDeAtivos = self.DBManager.TiposDeAtivosBasicos
                            for TipoDeAtivo in TiposDeAtivo:
                                self.DBManager.AddRowInCurrentDB('TiposDeAtivo', [('TipoDeAtivo', TipoDeAtivo)])
                            # Create Table Perfil_SubtipoDeAtivos
                            self.DBManager.CreateTableInCurrentDB('SubtiposDeAtivo', [('TipoDeAtivo', 'TEXT'),('SubtipoDeAtivo', 'TEXT')])
                            # Adicionar os Subtipos básicos
                            if "SubtiposDeAtivo" in TableNames:
                                SubtiposDeAtivoA = list(map(lambda cell: cell.value, workbook["SubtiposDeAtivo"]["A"]))[1:]
                                SubtiposDeAtivoB = list(map(lambda cell: cell.value, workbook["SubtiposDeAtivo"]["B"]))[1:]
                                SubtiposDeAtivo = []
                                for idx in range(len(SubtiposDeAtivoA)):
                                    if SubtiposDeAtivoA[idx] != None or SubtiposDeAtivoB[idx] != None:
                                        SubtiposDeAtivo.append((SubtiposDeAtivoA[idx], SubtiposDeAtivoB[idx]))
                            else: SubtiposDeAtivo = self.DBManager.SubtiposDeAtivosBasicos
                            for item in SubtiposDeAtivo:
                                TipoDeAtivo = item[0]
                                SubtipoDeAtivo = item[1]
                                self.DBManager.AddRowInCurrentDB('SubtiposDeAtivo', [('TiposDeAtivo', TipoDeAtivo),('SubtipoDeAtivo', SubtipoDeAtivo)])
                            # Create Table Setores
                            self.DBManager.CreateTableInCurrentDB('Setores', [('Setor', 'TEXT')])
                            # Adicionar os Setores básicos
                            if "Setores" in TableNames: Setores = list(map(lambda cell: cell.value, workbook["Setores"]["A"]))[1:]
                            else: Setores = self.DBManager.SetoresBasicos
                            for Setor in Setores:
                                self.DBManager.AddRowInCurrentDB('Setores', [('Setor', Setor)])
                            # Create Table Bolsa
                            self.DBManager.CreateTableInCurrentDB('Bolsa', [('Ativo', 'TEXT'),('TipoDeAtivo', 'TEXT'),('SubtipoDeAtivo', 'TEXT'),('Setor', 'TEXT')])
                            BolsaA = list(map(lambda cell: cell.value, workbook["Bolsa"]["A"]))[1:]
                            BolsaB = list(map(lambda cell: cell.value, workbook["Bolsa"]["B"]))[1:]
                            BolsaC = list(map(lambda cell: cell.value, workbook["Bolsa"]["C"]))[1:]
                            BolsaD = list(map(lambda cell: cell.value, workbook["Bolsa"]["D"]))[1:]
                            Bolsa = []
                            for idx in range(len(BolsaA)):
                                if BolsaA[idx] != None or BolsaB[idx] != None or BolsaC[idx] != None or BolsaD[idx] != None:
                                    Bolsa.append((BolsaA[idx], BolsaB[idx], BolsaC[idx], BolsaD[idx]))
                            # Create Table Cotações
                            self.DBManager.CreateTableInCurrentDB('Cotações', [('Modo', 'TEXT'),('DataDeAtualização', 'DATETIME'),('Ativo', 'TEXT'),('Cotação', 'REAL')])
                            if not UserCoin == "USD": self.DBManager.AddRowInCurrentDB('Cotações', [('Modo', 'Auto'),('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),('Ativo', 'USD'),('Cotação', 0.)])
                            CotacoesA = list(map(lambda cell: cell.value, workbook["Cotações"]["A"]))[1:]
                            CotacoesB = list(map(lambda cell: cell.value, workbook["Cotações"]["B"]))[1:]
                            CotacoesC = list(map(lambda cell: cell.value, workbook["Cotações"]["C"]))[1:]
                            CotacoesD = list(map(lambda cell: cell.value, workbook["Cotações"]["D"]))[1:]
                            Cotacoes = []
                            for idx in range(len(CotacoesA)):
                                if CotacoesA[idx] != None or CotacoesB[idx] != None or CotacoesC[idx] != None or CotacoesD[idx] != None:
                                    Cotacoes.append((CotacoesA[idx], CotacoesB[idx], CotacoesC[idx], CotacoesD[idx]))
                            # Create Table Tributação
                            self.DBManager.CreateTableInCurrentDB('TributaçãoDTBolsa', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
                            self.DBManager.CreateTableInCurrentDB('TributaçãoSTBolsa', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
                            self.DBManager.CreateTableInCurrentDB('TributaçãoDTCripto', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
                            self.DBManager.CreateTableInCurrentDB('TributaçãoSTCripto', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
                            # Create Table Corretoras
                            self.DBManager.CreateTableInCurrentDB('Corretoras', [('Corretora', 'TEXT'),('MoedaCorrente', 'TEXT'),('ContaCorrente', 'REAL')])
                            CorretorasA = list(map(lambda cell: cell.value, workbook["Corretoras"]["A"]))[1:]
                            CorretorasB = list(map(lambda cell: cell.value, workbook["Corretoras"]["B"]))[1:]
                            CorretorasC = list(map(lambda cell: cell.value, workbook["Corretoras"]["C"]))[1:]
                            Corretoras = []
                            for idx in range(len(CorretorasA)):
                                if CorretorasA[idx] != None or CorretorasB[idx] != None or CorretorasC[idx] != None:
                                    Corretoras.append((CorretorasA[idx], CorretorasB[idx], CorretorasC[idx]))
                            # Create Table Bancos
                            self.DBManager.CreateTableInCurrentDB('Bancos', [('Banco', 'TEXT'),('MoedaCorrente', 'TEXT'),('ContaCorrente', 'REAL')])
                            BancosA = list(map(lambda cell: cell.value, workbook["Bancos"]["A"]))[1:]
                            BancosB = list(map(lambda cell: cell.value, workbook["Bancos"]["B"]))[1:]
                            BancosC = list(map(lambda cell: cell.value, workbook["Bancos"]["C"]))[1:]
                            Bancos = []
                            for idx in range(len(BancosA)):
                                if BancosA[idx] != None or BancosB[idx] != None or BancosC[idx] != None:
                                    Bancos.append((BancosA[idx], BancosB[idx], BancosC[idx]))
                            for banco in Bancos:
                                self.DBManager.AddRowInCurrentDB('Bancos', [('Banco', banco[0]), ('MoedaCorrente', banco[1]), ('ContaCorrente', banco[2])])
                            # Create Table MoedasFiat
                            self.DBManager.CreateTableInCurrentDB('MoedasFiat', [('MoedaFiat', 'TEXT')])
                            if "MoedasFiat" in TableNames: MoedasFiat = list(map(lambda cell: cell.value, workbook["MoedasFiat"]["A"]))[1:]
                            else: MoedasFiat = self.DBManager.series_BasicInfo_MoedasFiat
                            for Moeda in MoedasFiat:
                                self.DBManager.AddRowInCurrentDB('MoedasFiat', [('MoedaFiat', Moeda)])
                        except:
                            print("Problema na criação da DB.")
                            raise ValueError("Houve algum problema na criação da DB.\nVerifique os dados na tabela a ser importada\ne tente novamente.")

                        if "Tickers" in TableNames:
                            Tickers = list(map(lambda cell: cell.value, workbook["Tickers"]["A"]))[1:]
                            self.DBManager.SetAllTickers(Tickers)
                        else:
                            print("Getting all tickers online")
                            self.YahooFinance.GetAllTickers()

                        for corretora, MoedaCorrente, ContaCorrente in CorretorasFromCorretoras:
                            if "¨Bolsa" in corretora:
                                BolsaOuCripto = "Bolsa"
                                Corretora = corretora.replace("¨Bolsa","")
                                self.DBManager.AddRowInCurrentDB('Corretoras', [('Corretora', Corretora+"¨"+BolsaOuCripto),('MoedaCorrente', MoedaCorrente),('ContaCorrente', ContaCorrente)])
                                # Create Table DepósitosESaques
                                self.DBManager.CreateTableInCurrentDB("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", [('Data', 'DATETIME'),('Valor', 'REAL')])
                                # Importar ¨DepSaq
                                DepSaqA = list(map(lambda cell: cell.value, workbook["¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq"]["A"]))[1:]
                                DepSaqB = list(map(lambda cell: cell.value, workbook["¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq"]["B"]))[1:]
                                DepSaq = []
                                for idx in range(len(DepSaqA)):
                                    if DepSaqA[idx] != None or DepSaqB[idx] != None:
                                        DepSaq.append((DepSaqA[idx], DepSaqB[idx]))
                                for info in DepSaq:
                                    self.DBManager.AddRowInCurrentDB("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", [('Data', info[0]),('Valor', info[1])])

                            elif "¨Cripto" in corretora:
                                BolsaOuCripto = "Cripto"
                                Corretora = corretora.replace("¨Cripto","")
                                self.DBManager.AddRowInCurrentDB('Corretoras', [('Corretora', Corretora+"¨"+BolsaOuCripto),('MoedaCorrente', MoedaCorrente),('ContaCorrente', ContaCorrente)])

                                TableName = str('OPs'+'¨'+Corretora+'¨'+BolsaOuCripto)
                                TableNameBruto = TableName+'¨Bruto'
                                TableNameRefinado = TableName+'¨Refinado'

                                self.DBManager.CreateTableInCurrentDB(TableNameRefinado, [('Observação', 'TEXT'),
                                                                                          ('Resultado', 'REAL'),
                                                                                          ('Data', 'DATETIME'),
                                                                                          ('Tipo', 'TEXT'),
                                                                                          ('ParEsquerdo', 'TEXT'),
                                                                                          ('ParDireito', 'TEXT'),
                                                                                          ('Preço', 'REAL'),
                                                                                          ('Qqt', 'REAL'),
                                                                                          ('Taxa', 'REAL'),
                                                                                          ('MoedaDaTaxa', 'TEXT'),
                                                                                          ('Conversão', 'REAL')])

                                self.DBManager.CreateTableInCurrentDB(TableNameBruto, [('Observação', 'TEXT'),
                                                                                       ('Data', 'DATETIME'),
                                                                                       ('Tipo', 'TEXT'),
                                                                                       ('ParEsquerdo', 'TEXT'),
                                                                                       ('ParDireito', 'TEXT'),
                                                                                       ('Preço', 'REAL'),
                                                                                       ('Qqt', 'REAL'),
                                                                                       ('Taxa', 'REAL'),
                                                                                       ('MoedaDaTaxa', 'TEXT'),
                                                                                       ('Conversão', 'REAL')])

                        AtivosInseridos = []
                        for sheet in TableNames:
                            if "OPs¨" in sheet and "¨Bolsa¨Bruto" in sheet:
                                try:
                                    ativo = sheet.replace("OPs¨","").replace("¨Bolsa¨Bruto","")
                                    ativo = ativo[0:ativo.find("¨")]
                                    corretora = sheet.replace("OPs¨","").replace("¨Bolsa¨Bruto","").replace(ativo+"¨","")
                                    ModoManualAtivo = [item[0] for item in Cotacoes if item[2] == ativo][0]
                                    if not ModoManualAtivo == 'Manual': ativo = ativo.upper()
                                    if ativo not in AtivosInseridos:
                                        self.DBManager.AddRowInCurrentDB('Bolsa', [('Ativo', ativo.replace(" ","_")),
                                                                                   ('TipoDeAtivo', [item[1] for item in Bolsa if item[0] == ativo][0]),
                                                                                   ('SubtipoDeAtivo', [item[2] for item in Bolsa if item[0] == ativo][0]),
                                                                                   ('Setor', [item[3] for item in Bolsa if item[0] == ativo][0])])
                                        self.DBManager.AddRowInCurrentDB('Cotações', [('Modo', ModoManualAtivo),
                                                                                      ('DataDeAtualização', [item[1] for item in Cotacoes if item[2] == ativo][0]),
                                                                                      ('Ativo', ativo),
                                                                                      ('Cotação', [item[3] for item in Cotacoes if item[2] == ativo][0])])
                                        AtivosInseridos.append(ativo)
                                    TableName = str('OPs¨'+ativo.replace(" ","_")+
                                                    '¨'+corretora.replace(" ","_")+
                                                    '¨Bolsa')
                                    TableNameBruto = TableName+'¨Bruto'; TableNameDT = TableName+'¨DT'; TableNameST = TableName+'¨ST'
                                    self.DBManager.CreateTableInCurrentDB(TableNameDT, [('Data', 'DATETIME'),
                                                                                        ('Tipo', 'TEXT'),
                                                                                        ('Qqt', 'INTEGER'),
                                                                                        ('Preço', 'REAL'),
                                                                                        ('Corretagem', 'REAL'),
                                                                                        ('TaxaB3Per', 'REAL'),
                                                                                        ('TaxaB3', 'REAL'),
                                                                                        ('Obs', 'TEXT'),
                                                                                        ('Estoque', 'INTEGER'),
                                                                                        ('CustoDaOperação', 'REAL'),
                                                                                        ('CustoTotal', 'REAL'),
                                                                                        ('CustoMédio', 'REAL'),
                                                                                        ('Resultado', 'REAL')])
                                    self.DBManager.CreateTableInCurrentDB(TableNameST, [('Data', 'DATETIME'),
                                                                                        ('Tipo', 'TEXT'),
                                                                                        ('Qqt', 'INTEGER'),
                                                                                        ('Preço', 'REAL'),
                                                                                        ('Corretagem', 'REAL'),
                                                                                        ('TaxaB3Per', 'REAL'),
                                                                                        ('TaxaB3', 'REAL'),
                                                                                        ('Obs', 'TEXT'),
                                                                                        ('Estoque', 'INTEGER'),
                                                                                        ('CustoDaOperação', 'REAL'),
                                                                                        ('CustoTotal', 'REAL'),
                                                                                        ('CustoMédio', 'REAL'),
                                                                                        ('Resultado', 'REAL')])
                                    self.DBManager.CreateTableInCurrentDB(TableNameBruto, [('Data', 'DATETIME'),
                                                                                           ('Tipo', 'TEXT'),
                                                                                           ('Qqt', 'INTEGER'),
                                                                                           ('Preço', 'REAL'),
                                                                                           ('Corretagem', 'REAL'),
                                                                                           ('TaxaB3Per', 'REAL'),
                                                                                           ('TaxaB3', 'REAL'),
                                                                                           ('Obs', 'TEXT'),
                                                                                           ('Estoque', 'INTEGER'),
                                                                                           ('CustoDaOperação', 'REAL'),
                                                                                           ('CustoTotal', 'REAL'),
                                                                                           ('CustoMédio', 'REAL'),
                                                                                           ('Resultado', 'REAL')])
                                    DadosA = list(map(lambda cell: cell.value, workbook[TableNameBruto]["A"]))[1:]
                                    DadosB = list(map(lambda cell: cell.value, workbook[TableNameBruto]["B"]))[1:]
                                    DadosC = list(map(lambda cell: cell.value, workbook[TableNameBruto]["C"]))[1:]
                                    DadosD = list(map(lambda cell: cell.value, workbook[TableNameBruto]["D"]))[1:]
                                    DadosE = list(map(lambda cell: cell.value, workbook[TableNameBruto]["E"]))[1:]
                                    DadosF = list(map(lambda cell: cell.value, workbook[TableNameBruto]["F"]))[1:]
                                    DadosG = list(map(lambda cell: cell.value, workbook[TableNameBruto]["G"]))[1:]
                                    DadosH = list(map(lambda cell: cell.value, workbook[TableNameBruto]["H"]))[1:]
                                    DadosI = list(map(lambda cell: cell.value, workbook[TableNameBruto]["I"]))[1:]
                                    DadosJ = list(map(lambda cell: cell.value, workbook[TableNameBruto]["J"]))[1:]
                                    DadosK = list(map(lambda cell: cell.value, workbook[TableNameBruto]["K"]))[1:]
                                    DadosL = list(map(lambda cell: cell.value, workbook[TableNameBruto]["L"]))[1:]
                                    DadosM = list(map(lambda cell: cell.value, workbook[TableNameBruto]["M"]))[1:]
                                    Dados = []
                                    for idx in range(len(DadosA)):
                                        if DadosA[idx] != None:
                                            Dados.append((DadosA[idx], DadosB[idx], DadosC[idx], DadosD[idx], DadosE[idx], DadosF[idx], DadosG[idx], DadosH[idx], DadosI[idx],DadosJ[idx], DadosK[idx], DadosL[idx], DadosM[idx]))
                                    for row in Dados:
                                        Obs = ''
                                        if row[7] != None: Obs = row[7]
                                        self.DBManager.AddRowInCurrentDB(TableNameBruto, [('Data', row[0]),
                                                                                          ('Tipo', row[1]),
                                                                                          ('Qqt', row[2]),
                                                                                          ('Preço', row[3]),
                                                                                          ('Corretagem', row[4]),
                                                                                          ('TaxaB3Per', row[5]),
                                                                                          ('TaxaB3', row[6]),
                                                                                          ('Obs', Obs),
                                                                                          ('Estoque', row[8]),
                                                                                          ('CustoDaOperação', row[9]),
                                                                                          ('CustoTotal', row[10]),
                                                                                          ('CustoMédio', row[11]),
                                                                                          ('Resultado', row[12])])
                                        if not 'Fundos Imobiliários' == [item[2] for item in Bolsa if item[0] == ativo][0]:
                                            self.DBManager.AddRowInCurrentDB(TableNameST, [('Data', row[0]),
                                                                                           ('Tipo', row[1]),
                                                                                           ('Qqt', row[2]),
                                                                                           ('Preço', row[3]),
                                                                                           ('Corretagem', row[4]),
                                                                                           ('TaxaB3Per', row[5]),
                                                                                           ('TaxaB3', row[6]),
                                                                                           ('Obs', Obs),
                                                                                           ('Estoque', row[8]),
                                                                                           ('CustoDaOperação', row[9]),
                                                                                           ('CustoTotal', row[10]),
                                                                                           ('CustoMédio', row[11]),
                                                                                           ('Resultado', row[12])])
                                    # Separar DT e ST se não for FII. Se for FII fazer só pra DT
                                    if not 'Fundos Imobiliários' == [item[2] for item in Bolsa if item[0] == ativo][0]:
                                        self.DBManager.SepararDTeST(TableName)
                                        self.DBManager.CalcularCelsAutomatizadas(TableNameBruto)
                                        self.DBManager.CalcularCelsAutomatizadas(TableNameDT)
                                        self.DBManager.CalcularCelsAutomatizadas(TableNameST)
                                    else:
                                        self.DBManager.CopiarBrutoPraDT(TableName)
                                        self.DBManager.CalcularCelsAutomatizadas(TableNameBruto)
                                        self.DBManager.CalcularCelsAutomatizadas(TableNameDT)
                                except: raise ValueError("Verifique se a tabela de cotações contém\ntodos os ativos a serem processados.")

                            elif "OPs¨" in sheet and "¨Cripto¨Bruto" in sheet:
                                def ThereIsAnotherOPWithTheSameDate(TableName, data):
                                    Table_Inicial, cursor = self.DBManager.GetDataDB("SELECT rowid, * FROM "+TableName+"¨Bruto")
                                    if "¨Bolsa" in TableName:
                                        aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
                                    else:
                                        aux = list(filter(lambda x: datetime.strptime(x[2],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
                                    if len(aux)>0: return True
                                    return False

                                corretora = sheet.replace("OPs¨","").replace("¨Cripto¨Bruto","")
                                TableName = str('OPs'+
                                                '¨'+corretora.replace(" ","_")+
                                                '¨Cripto')
                                TableNameBruto = TableName+'¨Bruto'
                                TableNameRefinado = TableName+'¨Refinado'
                                DadosA = list(map(lambda cell: cell.value, workbook[TableNameBruto]["A"]))[1:]
                                DadosB = list(map(lambda cell: cell.value, workbook[TableNameBruto]["B"]))[1:]
                                DadosC = list(map(lambda cell: cell.value, workbook[TableNameBruto]["C"]))[1:]
                                DadosD = list(map(lambda cell: cell.value, workbook[TableNameBruto]["D"]))[1:]
                                DadosE = list(map(lambda cell: cell.value, workbook[TableNameBruto]["E"]))[1:]
                                DadosF = list(map(lambda cell: cell.value, workbook[TableNameBruto]["F"]))[1:]
                                DadosG = list(map(lambda cell: cell.value, workbook[TableNameBruto]["G"]))[1:]
                                DadosH = list(map(lambda cell: cell.value, workbook[TableNameBruto]["H"]))[1:]
                                DadosI = list(map(lambda cell: cell.value, workbook[TableNameBruto]["I"]))[1:]
                                DadosJ = list(map(lambda cell: cell.value, workbook[TableNameBruto]["J"]))[1:]
                                Dados = []
                                for idx in range(len(DadosA)):
                                    if DadosC[idx] != None:
                                        Obs = ''
                                        ParDireito = ''
                                        Conversao = 1
                                        if DadosA[idx] != None: Obs = DadosA[idx]
                                        if DadosE[idx] != None: ParDireito = DadosE[idx]
                                        if DadosJ[idx] != None: Conversao = DadosJ[idx]
                                        Dados.append((Obs, DadosB[idx], DadosC[idx], DadosD[idx], ParDireito, DadosF[idx], DadosG[idx], DadosH[idx], DadosI[idx], Conversao))

                                for row in Dados:
                                    if not isinstance(row[1], datetime): data = datetime.strptime(row[1], '%Y-%m-%d %H:%M:%S')
                                    else: data = row[1]
                                    if ThereIsAnotherOPWithTheSameDate(TableName, data): raise ValueError("Há uma operação na mesma data.\nVerifique em "+TableNameBruto+" no momento "+data.strftime("%d/%m/%Y %H:%M:%S")+"\ne tente novamente.")
                                    if data > datetime.now(): raise ValueError("Há uma operação ocorrendo no futuro.\nArrume isso em "+TableNameBruto+" no momento "+data.strftime("%d/%m/%Y %H:%M:%S")+"\ne tente novamente.")

                                    Taxa = 0; MoedaDaTaxa = UserCoin; Conversao = 1; ParDireito = ''

                                    if row[7]>0: Taxa = round(row[7],8)
                                    if len(row[8])>0: MoedaDaTaxa = row[8]
                                    if row[9]>0: Conversao = round(row[9],8)
                                    if len(row[4])>0: ParDireito = row[4]

                                    Obs = ''
                                    if row[0] != None: Obs = row[0]
                                    self.DBManager.AddRowInCurrentDB(TableNameBruto, [('Observação', Obs),
                                                                                      ('Data', data),
                                                                                      ('Tipo', row[2]),
                                                                                      ('ParEsquerdo', row[3]),
                                                                                      ('ParDireito', ParDireito),
                                                                                      ('Preço', round(row[5],8)),
                                                                                      ('Qqt', round(row[6],8)),
                                                                                      ('Taxa', Taxa),
                                                                                      ('MoedaDaTaxa', MoedaDaTaxa),
                                                                                      ('Conversão', Conversao)])

                                self.DBManager.CalcularCelsAutomatizadas_CriptoRefinado(TableName)

                                def GetRowId(corretora):
                                    retorno, cursor = self.DBManager.GetDataDB("SELECT rowid, * FROM Corretoras")
                                    retorno = list(filter(lambda x: str(x).find(corretora+"¨Cripto")>-1, retorno))
                                    retorno = retorno[0][0]
                                    return str(retorno)
                                # Update Conta Corrente em Table ContaCorrente_Corretora_BolsaOuCripto
                                Valor = self.DBManager.GetEstoque(ativo = UserCoin, corretora = corretora, BolsaOuCripto = "Cripto")
                                self.DBManager.ModifyDB("UPDATE Corretoras SET ContaCorrente = (?) Where rowid = "+GetRowId(corretora), [(Valor)])

                                # Verificar se os dois ativos estão na Cotações (DB). Se não estiverem, coloque e atualize a cotação se for encontrado online.
                                def AtivoExisteNaTabelaDeCotacoes(ativo):
                                    Table, cursor = self.DBManager.GetDataDB("SELECT * FROM Cotações")
                                    aux = list(filter(lambda x: x[2]==ativo, Table))
                                    if len(aux)>0: return True
                                    else: return False
                                def AtivoExisteNaFolhaDeCotacoes(ativo, Cotacoes):
                                    try:
                                        Cotacao = [item[3] for item in Cotacoes if item[2] == ativo][0]
                                        if Cotacao>0: return True
                                        else: return False
                                    except: pass

                                TableBruto, cursor = self.DBManager.GetDataDB("SELECT * FROM "+TableNameBruto)
                                ListaComParesDaEsquerda = [row[3] for row in TableBruto]
                                ListaComParesDaDireita = [row[4] for row in TableBruto]
                                ListaDeMoedas = ListaComParesDaEsquerda
                                ListaDeMoedas.extend(ListaComParesDaDireita)
                                ListaDeMoedas = list(map(lambda coin: coin.upper(), ListaDeMoedas))
                                ListaDeMoedas = list(dict.fromkeys(ListaDeMoedas))
                                try:ListaDeMoedas.remove('')
                                except:pass
                                try:ListaDeMoedas.remove(None)
                                except:pass
                                qqtMoedasNovas = 0

                                for coin in ListaDeMoedas:
                                    if (not coin == UserCoin and
                                        not AtivoExisteNaTabelaDeCotacoes(coin) and
                                        not AtivoExisteNaFolhaDeCotacoes(coin, Cotacoes)):
                                        qqtMoedasNovas += 1
                                if qqtMoedasNovas == 1: MessageBox_Msg1 = QMessageBox.about(self,'Aviso',"Identificamos uma nova moeda na base de dados proveniente da\n"+TableNameBruto+".\nA operação seguinte pode levar alguns minutos,\npois irá buscar online a cotação atual da moeda.\nNÃO FECHE O PROGRAMA DURANTE O PROCESSO SEGUINTE!")
                                elif qqtMoedasNovas > 1: MessageBox_Msg1 = QMessageBox.about(self,'Aviso',"Identificamos novas moedas na base de dados ("+str(qqtMoedasNovas)+") proveniente da\n"+TableNameBruto+".\nA operação seguinte pode levar alguns minutos,\npois irá buscar online a cotação atual de cada moeda.\nNÃO FECHE O PROGRAMA DURANTE O PROCESSO SEGUINTE!")

                                thread_list = []
                                for coin in ListaDeMoedas:
                                    thread_list.append(BP(ThreadName='Thread_GetCotacaoCripto_FromExcelImportation',
                                                          HMI=self,
                                                          ativo=coin,
                                                          currency=UserCoin,
                                                          Cotacoes=Cotacoes))

                                for thread in thread_list: thread.start()
                                for thread in thread_list: thread.join()

                        # self.DBManager.CalcularTributacao() # Via thread
                        self.HMI_Tributacao.CalcularTributacao_SemThread() # Via sequencial, mas tem que comentar as linhas que tem self.HMI.DBManager.LW... em HMI_Tributação.py # Debug
                        self.DBManager.UpdatePatrimonioRendimento()

                        MessageBox_Msg1 = QMessageBox.about(self,'Informação','Importação bem sucedida.\nBem-vindo de volta '+UserName+'\nAcesse sua conta entrando pela página inicial.')
                    except Exception as msg:
                        if "Operação cancelada." in repr(msg):
                            self.DBManager.Disconnect()
                            MessageBox_Msg1 = QMessageBox.about(self,'Informação','Importação cancelada.')
                        else:
                            try:
                                self.DBManager.DeleteUserDB()
                            except:
                                self.DBManager.Disconnect()
                                print("Problema ao cancelar o processo...\nArquivo de usuário pode ter sido criado, mas deve estar corrompido.")
                            MessageBox_Msg1 = QMessageBox.about(self,'Aviso','Importação mal sucedida.\n(Arquivo fora do formato esperado)\n'+str(msg))
                    finally:
                        self.CreatePage("0")

        elif ButtonPressed == "Abrir Calendário":
            if not self.OutraJanelaAberta:
                self.Window_Calendario = Calendario(self)
                self.Window_Calendario.Abrir()
            elif self.CalendarWindowOpen:
                self.Window_Calendario.close()
                self.Window_Calendario.show()
            elif self.ClockWindowOpen:
                self.Window_Relogio.close()
                self.Window_Relogio.show()

        elif ButtonPressed == "Abrir Relógio":
            if not self.OutraJanelaAberta:
                self.Window_Relogio = Relogio(self)
                self.Window_Relogio.Abrir()
            elif self.CalendarWindowOpen:
                self.Window_Calendario.close()
                self.Window_Calendario.show()
            elif self.ClockWindowOpen:
                self.Window_Relogio.close()
                self.Window_Relogio.show()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            if self.PageIDAux in ['9', '45']:
                if self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id, PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]: self.CreatePage(PAGE_BY_NAME['RegistrosBolsa'].page_id)
                elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id]: self.CreatePage(PAGE_BY_NAME['RegistrosCripto'].page_id)
                else: self.CreatePage(self.PageID)
            elif self.PageIDAux in ['14', '15', '17a', '17b', 'ChooseCurrency']:
                self.CreatePage(PAGE_BY_NAME['Perfil'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AuxilioSenha'].page_id, PAGE_BY_NAME['ImportarUsuario'].page_id, PAGE_BY_NAME['CriarUsuario'].page_id, PAGE_BY_NAME['AnaliseMercado'].page_id, PAGE_BY_NAME['AlteracaoSenha'].page_id]:
                self.CreatePage(PAGE_BY_NAME['Home'].page_id)
            elif self.PageID in [PAGE_BY_NAME['RecuperacaoEmail'].page_id]:
                self.CreatePage(PAGE_BY_NAME['AuxilioSenha'].page_id)
            elif self.PageID in [PAGE_BY_NAME['ConfirmacaoEmailCriar'].page_id]:
                self.CreatePage(PAGE_BY_NAME['CriarUsuario'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AnaliseMercadoCaio'].page_id]:
                self.CreatePage(PAGE_BY_NAME['AnaliseMercado'].page_id)
            elif self.PageID in [PAGE_BY_NAME['EdicaoNegociacoes'].page_id, PAGE_BY_NAME['ARCA'].page_id, PAGE_BY_NAME['AnaliseMercadoDup'].page_id, PAGE_BY_NAME['Desempenho'].page_id, PAGE_BY_NAME['Tributacao'].page_id]:
                self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AcoesNegocios'].page_id, PAGE_BY_NAME['RealEstate'].page_id, PAGE_BY_NAME['Caixa'].page_id, PAGE_BY_NAME['AtivosInternacionais'].page_id, PAGE_BY_NAME['CriptoARCA'].page_id]:
                self.CreatePage(PAGE_BY_NAME['ARCA'].page_id)
            elif self.PageID in [PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id, PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id, PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id]:
                self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoes'].page_id)
            elif self.PageID in['BancosAdd','BancosRename']:
                self.CreatePage(PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id, PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id, PAGE_BY_NAME['RegistrosBolsa'].page_id, PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id, PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AdicionarNovoAtivo'].page_id, PAGE_BY_NAME['RenomearAtivo'].page_id, PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id, PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id, PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['RegistrosBolsa'].page_id)
            elif self.PageID in [PAGE_BY_NAME['NaoImplementada31a'].page_id, PAGE_BY_NAME['NaoImplementada32a'].page_id, '33a', PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['AdicionarNovoAtivo'].page_id)
            elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AlterarNovaOperacaoManualBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id)
            elif self.PageID in [PAGE_BY_NAME['NaoImplementada31b'].page_id, PAGE_BY_NAME['NaoImplementada32b'].page_id, '33b', PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id, PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id]:
                self.CreatePage(PAGE_BY_NAME['RenomearAtivo'].page_id)
            elif self.PageID in [PAGE_BY_NAME['AdicionarCorretoraCripto'].page_id, PAGE_BY_NAME['RenomearCorretoraCripto'].page_id, PAGE_BY_NAME['RegistrosCripto'].page_id]:
                self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id)
            elif self.PageID in [PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id, PAGE_BY_NAME['AlterarOperacaoCripto'].page_id, PAGE_BY_NAME['DeletarOperacaoCripto'].page_id]:
                self.CreatePage(PAGE_BY_NAME['RegistrosCripto'].page_id)
            elif self.PageID in ['42']:
                self.CreatePage(PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id)
            elif self.PageID in ['34c', '35c']:
                self.CreatePage(PAGE_BY_NAME['IdeiaAbandonada'].page_id)
            elif self.PageID in [PAGE_BY_NAME['ImportacaoUsuario'].page_id]:
                self.CreatePage(PAGE_BY_NAME['ImportarUsuario'].page_id)
            elif self.PageID in [PAGE_BY_NAME['ConfirmacaoEmailImportar'].page_id]:
                self.CreatePage(PAGE_BY_NAME['ImportacaoUsuario'].page_id)
        elif key == Qt.Key_H: self.OnButtonPressed('ShowHideValues')
        elif key == Qt.Key_P: self.CreatePage(PAGE_BY_NAME['Perfil'].page_id)
        elif key == Qt.Key_C: self.CreatePage(PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id)
        elif key == Qt.Key_M: self.CreatePage(PAGE_BY_NAME['MinhaCarteira'].page_id)
        elif key == Qt.Key_N: self.CreatePage(PAGE_BY_NAME['EdicaoNegociacoes'].page_id)
        elif key == Qt.Key_T: self.CreatePage(PAGE_BY_NAME['Tributacao'].page_id)
        elif key == Qt.Key_A: self.CreatePage(PAGE_BY_NAME['ARCA'].page_id)
        elif key == Qt.Key_D: self.CreatePage(PAGE_BY_NAME['Desempenho'].page_id)

    #%% Resizing HMI
    def eventFilter(self, obj, event): # Função pra redimensionar alguns elementos do IHM dinamicamente
        if event.type() == QEvent.Resize:
            try:
                if self.PageIDAux== PAGE_BY_NAME['Perfil'].page_id:
                    self.Button_ProfilePhoto.setFixedSize(int(self.frameGeometry().width()/8),int(self.frameGeometry().width()/8))
                    self.Button_ProfilePhoto.setIconSize(QSize(int(self.frameGeometry().width()/8*.95),int(self.frameGeometry().width()/8*.95)))

                    self.Button_ExportDBToDB.setFixedSize(int(self.frameGeometry().width()*15/20/2),int(self.frameGeometry().height()-160))
                    self.Button_ExportDBToDB.setIconSize(QSize(int(self.frameGeometry().width()*15/20/2*.98),int(self.frameGeometry().height())))

                    self.Button_ExportDBToExcel.setFixedSize(int(self.frameGeometry().width()*15/20/2),int(self.frameGeometry().height()-160))
                    self.Button_ExportDBToExcel.setIconSize(QSize(int(self.frameGeometry().width()*15/20/2*.98),int(self.frameGeometry().height())))

                elif self.PageIDAux== PAGE_BY_NAME['InsercaoCotacoesManuais'].page_id:
                    HHeader = ['Ativo',
                               'Última atualização',
                               'Cotação em '+self.DBManager.GetUserCoinCurrency()]
                    SizeCol0, SizeCol1, SizeCol2 = self.GetSizeOfTableColumns(self.data_45_1, HHeader)
                    self.SetTableWidth_45_1(SizeCol0, SizeCol1, SizeCol2)
                    self.Table_CotaçõesManuais.setFixedHeight(int(self.frameGeometry().height()*6/10))

                elif self.PageID== PAGE_BY_NAME['Home'].page_id: # Home Page Not Logged In
                    self.Button_Mercado.setFixedSize(int(self.frameGeometry().width()*3/4*.9),int(self.frameGeometry().height()/4*.95))
                    self.Movie_Mercado.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*3/4*.90),int(self.frameGeometry().height()*3/4*.95), Qt.KeepAspectRatio))
                    self.TextBox_NomeDeUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.TextBox_Senha.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_LogIn.setFixedSize(int(self.frameGeometry().width()/3*0.9),int(self.frameGeometry().height()/10))
                    self.Button_LogIn.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_MercadoInvisivel.setFixedSize(int(self.frameGeometry().width()*3/4*.90),int(self.frameGeometry().height()*3/4*.95))

                elif self.PageID== PAGE_BY_NAME['MinhaCarteira'].page_id:
                    self.Movie_Negociações.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
                    self.Button_Negociações.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_NegociaçõesInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))

                    self.Movie_Tributacao.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
                    self.Button_Tributacao.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_TributacaoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))

                    self.Movie_ARCA.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
                    self.Button_ARCA.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_ARCAInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20))

                    self.Movie_Desempenho.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20), Qt.KeepAspectRatio))
                    self.Button_Desempenho.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_DesempenhoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.80),int(self.frameGeometry().height()/5*.95-20))

                    self.Movie_Mercado.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
                    self.Button_Mercado.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_MercadoInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110))

                elif self.PageID== PAGE_BY_NAME['ImportarUsuario'].page_id:
                    self.Button_ExportDBToExcel.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))
                    self.Button_ExportDBToDB.setFixedSize(int(self.frameGeometry().width()*2/5),int(self.frameGeometry().height()-160))

                elif self.PageID== PAGE_BY_NAME['CriarUsuario'].page_id:
                    minimo = 24
                    maximo = 36
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_NomeDeUsuario.setText('Nome de usuário:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    minimo = 19
                    maximo = 21
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_Email.setText('Email:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    minimo = 19
                    maximo = 21
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_Senha1.setText('Senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    minimo = 24
                    maximo = 39
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_Senha2.setText('Confirme a senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    self.TextBox_NomeDeUsuario.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.TextBox_Email.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                    self.TextBox_Senha1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.TextBox_Senha2.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                    self.Button_ConfirmacaoDeEmail.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_ConfirmacaoDeEmail.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoes'].page_id:
                    self.Button_TradesCriptomoedasInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))
                    self.Button_TradesCriptomoedas.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Movie_TradesCriptomoedas.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160), Qt.KeepAspectRatio))
                    self.Button_TradesBolsaInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))
                    self.Button_TradesBolsa.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Movie_TradesBolsa.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160), Qt.KeepAspectRatio))
                    self.Button_BancosInvisivel.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160))
                    self.Button_Bancos.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Movie_Bancos.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-160), Qt.KeepAspectRatio))

                elif self.PageID== PAGE_BY_NAME['EditacaoContasCorrentesBancos'].page_id:
                    self.Button_AtuatizarCC.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AtuatizarCC.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['AdicionarNovoBanco'].page_id:
                    self.Button_AdicionarBanco.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AdicionarBanco.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['RenomearBanco'].page_id:
                    self.Button_RenomearBanco.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RenomearBanco.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['ARCA'].page_id:
                    if self.frameGeometry().width()/self.frameGeometry().height() < 1.9577: proporcao = 1/6
                    elif self.frameGeometry().width()/self.frameGeometry().height() < 2.6202: proporcao = 1/8
                    else: proporcao = 1/10

                    self.Button_CarteiraInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_AcoesENegociosInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_RealEstateInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_CaixaInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_AcoesInternacionaisInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.Button_EspecificaInvisivel.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_Carteira.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_AcoesENegocios.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_RealEstate.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_Caixa.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_AtivosInternacionais.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))
                    self.GraphWidget_Especifica.setFixedSize(int(self.frameGeometry().width()*proporcao),int(self.frameGeometry().width()*proporcao))

                    self.TextBox_MontanteNasCorretoras.setFixedWidth(int(self.frameGeometry().width()/6))
                    self.TextBox_MontanteAplicado.setFixedWidth(int(self.frameGeometry().width()/6))

                    self.TextBox_GastoMensal.setFixedWidth(int(self.frameGeometry().width()/10))
                    self.TextBox_MesesDeReserva.setFixedWidth(int(self.frameGeometry().width()/20))
                    self.TextBox_Aplicar.setFixedWidth(int(self.frameGeometry().width()/10))

                    self.Table_ContasCorrente.setFixedHeight(int(self.frameGeometry().height()*3/10))

                elif self.PageID== PAGE_BY_NAME['Desempenho'].page_id:
                    self.Movie_Grafico2.setScaledSize(QSize().scaled(int(self.frameGeometry().width()),int(self.frameGeometry().height()/5*.95), Qt.KeepAspectRatio))
                    self.Movie_Grafico1.setScaledSize(QSize().scaled(int(self.frameGeometry().width()),int(self.frameGeometry().height()/5*.95), Qt.KeepAspectRatio))

                elif self.PageID in [PAGE_BY_NAME['AnaliseMercado'].page_id,PAGE_BY_NAME['AnaliseMercadoDup'].page_id]:
                    self.Movie_Mercado1.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
                    self.Button_Mercado1.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_MercadoInvisivel1.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110))
                    self.Movie_Mercado2.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
                    self.Button_Mercado2.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_MercadoInvisivel2.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110))
                    self.Movie_Mercado3.setScaledSize(QSize().scaled(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110), Qt.KeepAspectRatio))
                    self.Button_Mercado3.setFixedSize(int(self.frameGeometry().width()/3*.96),int(self.frameGeometry().height()/5))
                    self.Button_MercadoInvisivel3.setFixedSize(int(self.frameGeometry().width()/3*.98),int(self.frameGeometry().height()*4/5-110))
                    if self.frameGeometry().width() < self.screen_width*0.7:
                        self.Button_Mercado1.setFont(self.font20)
                        self.Button_Mercado2.setFont(self.font20)
                        self.Button_Mercado3.setFont(self.font20)
                    else:
                        self.Button_Mercado1.setFont(self.font24)
                        self.Button_Mercado2.setFont(self.font24)
                        self.Button_Mercado3.setFont(self.font24)

                elif self.PageID== PAGE_BY_NAME['MudarSenha'].page_id:
                    minimo = 23
                    maximo = 43
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_SenhaAtual.setText('Insira a senha atual:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    minimo = 33
                    maximo = 47
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_Senha1.setText('Crie uma nova senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

                    minimo = 21
                    maximo = 38
                    a = (int(self.screen_width*0.5))/((1/minimo)-(1/maximo))
                    b = self.screen_width-(a/minimo)
                    razao = (self.frameGeometry().width()-b)/a
                    self.Label_Senha2.setText('Confirme a senha:'+str((' ')*int(self.frameGeometry().width()*razao)))

                elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoesBolsa'].page_id:
                    self.Movie_AlterarOPBolsa.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*7/10*.95-30), Qt.KeepAspectRatio))
                    self.Button_AlterarOPBolsaInvisivel.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*7/10*.95))
                    self.Button_AlterarOPBolsa.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*1/10*.95))
                    self.Movie_DepositosESaquesBolsa.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*3/10*.95-30), Qt.KeepAspectRatio))
                    self.Button_DepositosESaquesBolsaInvisivel.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*3/10*.95))
                    self.Button_DepositosESaquesBolsa.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*1/10*.95))
                    self.Movie_ContaCorrenteBolsa.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*3/10*.95-30), Qt.KeepAspectRatio))
                    self.Button_ContaCorrenteBolsaInvisivel.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*3/10*.95))
                    self.Button_ContaCorrenteBolsa.setFixedSize(int(self.frameGeometry().width()*12/20/2),int(self.frameGeometry().height()*1/10*.95))

                elif self.PageID== PAGE_BY_NAME['EdicaoNegociacoesCripto'].page_id:
                    self.Movie_AlterarOPCriptomoedas.setScaledSize(QSize().scaled(int(self.frameGeometry().width()*12/20),int(self.frameGeometry().height()*7/10*.95-60), Qt.KeepAspectRatio))
                    self.Button_AlterarOPCriptomoedasInvisivel.setFixedSize(int(self.frameGeometry().width()*12/20),int(self.frameGeometry().height()*7/10*.95))
                    self.Button_AlterarOPCriptomoedas.setFixedSize(int(self.frameGeometry().width()*12/20),int(self.frameGeometry().height()*1/10*.95))

                elif self.PageID== PAGE_BY_NAME['AdicionarCorretoraBolsa'].page_id:
                    self.TextBox_NovaCorretora.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_AdicionarCorretora.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AdicionarCorretora.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID == PAGE_BY_NAME['ConfirmarDeletarCorretoraBolsa'].page_id:pass

                elif self.PageID== PAGE_BY_NAME['RenomearCorretoraBolsa'].page_id:
                    self.TextBox_NovoNomeCorretora.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_RenomearCorretora.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RenomearCorretora.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['RegistrosBolsa'].page_id:
                    HHeader = ['Data',
                               'Tipo',
                               'Qqt',
                               'Preço',
                               'Corretagem',
                               'Taxa B3%',
                               'Taxa B3',
                               'Obs']
                    SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5,SizeCol6,SizeCol7 = self.GetSizeOfTableColumns(self.HMI_Trades.HMI_Trades_Bolsa.data_23_1, HHeader)

                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setFixedHeight(int(self.frameGeometry().height()*1/20))
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.adjustSize()
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(6, SizeCol6)

                    self.Table_Operacoes_Realizadas_com_Ativo.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Realizadas_com_Ativo.setFixedHeight(int(self.frameGeometry().height()*6/20*1.4))
                    self.Table_Operacoes_Realizadas_com_Ativo.resizeColumnsToContents()
                    self.Table_Operacoes_Realizadas_com_Ativo.adjustSize()
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(7, SizeCol7)

                elif self.PageID== PAGE_BY_NAME['InformarDepositosSaqBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Registrar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Registrar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Table_DepositosESaques.setFixedHeight(int(self.frameGeometry().height()*5/20*1.4))

                elif self.PageID== PAGE_BY_NAME['SaldoContaCorrenteBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Atualizar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Atualizar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['AdicionarNovoAtivo'].page_id:
                    self.TextBox_NomeNovoAtivo.setFixedWidth(int(self.frameGeometry().width()/8*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['RenomearAtivo'].page_id:
                    self.TextBox_NovoNomeAtivo.setFixedWidth(int(self.frameGeometry().width()/8*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['InformarNovaOperacaoBolsa'].page_id:
                    self.TextBox_Qqt.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Preco.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Corretagem.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_TaxaB3.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Obs.setFixedWidth(int(self.frameGeometry().width()*4/7*0.9))
                    self.Button_LimparCampos.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_RegistrarOperacao.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RegistrarOperacao.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['AlterarOperacoesBolsa'].page_id:
                    HHeader = ['Data',
                               'Tipo',
                               'Qqt',
                               'Preço',
                               'Corretagem',
                               'Taxa B3%',
                               'Taxa B3',
                               'Obs']
                    SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5,SizeCol6,SizeCol7 = self.GetSizeOfTableColumns(self.HMI_Trades.HMI_Trades_Bolsa.data_23_1, HHeader)

                    self.Table_Operacoes_SelecionadasHeader.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_SelecionadasHeader.setFixedHeight(int(self.frameGeometry().height()*1/20))
                    self.Table_Operacoes_SelecionadasHeader.adjustSize()
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_SelecionadasHeader.setColumnWidth(7, SizeCol7)

                    self.Table_Operacoes_Selecionadas.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Selecionadas.setFixedHeight(int(self.frameGeometry().height()*1/20))
                    self.Table_Operacoes_Selecionadas.resizeColumnsToContents()
                    self.Table_Operacoes_Selecionadas.adjustSize()
                    self.Table_Operacoes_Selecionadas.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_Selecionadas.setColumnWidth(7, SizeCol7)

                    self.Button_LimparCampos.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_RegistrarOperacao.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RegistrarOperacao.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.TextBox_Qqt.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Preco.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Corretagem.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_TaxaB3.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Obs.setFixedWidth(int(self.frameGeometry().width()*4/7*0.9))

                elif self.PageID== PAGE_BY_NAME['DeletarOperacoesBolsa'].page_id:
                    HHeader = ['Data',
                               'Tipo',
                               'Qqt',
                               'Preço',
                               'Corretagem',
                               'Taxa B3%',
                               'Taxa B3',
                               'Obs']
                    SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5,SizeCol6,SizeCol7 = self.GetSizeOfTableColumns(self.HMI_Trades.HMI_Trades_Bolsa.data_23_1, HHeader)

                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setFixedHeight(int(self.frameGeometry().height()*1/20))
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.adjustSize()
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_Realizadas_com_AtivoHeader.setColumnWidth(7, SizeCol7)

                    self.Table_Operacoes_Realizadas_com_Ativo.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Realizadas_com_Ativo.setFixedHeight(int(self.frameGeometry().height()*6/20*1.4))
                    self.Table_Operacoes_Realizadas_com_Ativo.resizeColumnsToContents()
                    self.Table_Operacoes_Realizadas_com_Ativo.adjustSize()
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_Realizadas_com_Ativo.setColumnWidth(7, SizeCol7)

                    self.Button_Cancelar.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_DeletarOperacoes.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_DeletarOperacoes.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['NaoImplementada31a'].page_id:
                    self.TextBox_NovoTipoDeAtivo.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['NaoImplementada31b'].page_id:
                    self.TextBox_NovoTipoDeAtivo.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['NaoImplementada32a'].page_id:
                    self.TextBox_NovoSubtipoDeAtivo.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['NaoImplementada32b'].page_id:
                    self.TextBox_NovoSubtipoDeAtivo.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID == PAGE_BY_NAME['33a'].page_id:
                    self.TextBox_NovoTipoSetor.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID == PAGE_BY_NAME['33b'].page_id:
                    self.TextBox_NovoSetor.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['CotacaoEncontradaBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_AtivarModoManual.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AtivarModoManual.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Info1.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Info1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['CotacaoEncontradaManualBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_AtivarModoManual.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AtivarModoManual.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Seguinte.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Seguinte.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Info1.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Info1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['CotacaoNaoEncontradaBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_AtivarModoManual.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AtivarModoManual.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Info1.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))

                elif self.PageID== PAGE_BY_NAME['CotacaoNaoEncontradaManualBolsa'].page_id:
                    self.Button_Voltar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Voltar.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_AtivarModoManual.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_AtivarModoManual.setFixedWidth(int(self.frameGeometry().width()/3*0.9))
                    self.Button_Info1.setFixedWidth(int(self.frameGeometry().width()/3*0.9))

                elif self.PageID== PAGE_BY_NAME['InformarNovaOperacaoManualBolsa'].page_id:
                    self.TextBox_Modo.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Qqt.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Preco.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Corretagem.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_TaxaB3.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Obs.setFixedWidth(int(self.frameGeometry().width()*4/7*0.9))
                    self.Button_LimparCampos.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_RegistrarOperacao.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RegistrarOperacao.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['RegistrosCripto'].page_id:
                    HHeader = ['Data',
                               'Par',
                               'Tipo',
                               'Preço',
                               'Qqt',
                               'Taxa',
                               'Moeda da taxa',
                               'Conversão',
                               'Obs']
                    SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5,SizeCol6,SizeCol7,SizeCol8 = self.GetSizeOfTableColumns(self.HMI_Trades.HMI_Trades_Criptomoedas.data_40_1, HHeader)

                    self.Table_Operacoes_RealizadasHeader.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_RealizadasHeader.setFixedHeight(int(self.frameGeometry().height()*1/20))
                    self.Table_Operacoes_RealizadasHeader.adjustSize()
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_RealizadasHeader.setColumnWidth(7, SizeCol7)

                    self.Table_Operacoes_Realizadas.setSizeAdjustPolicy(QAbstractScrollArea.AdjustToContents)
                    self.Table_Operacoes_Realizadas.setFixedHeight(int(self.frameGeometry().height()*6/20*1.4))
                    self.Table_Operacoes_Realizadas.resizeColumnsToContents()
                    self.Table_Operacoes_Realizadas.adjustSize()
                    self.Table_Operacoes_Realizadas.setColumnWidth(0, SizeCol0)
                    self.Table_Operacoes_Realizadas.setColumnWidth(1, SizeCol1)
                    self.Table_Operacoes_Realizadas.setColumnWidth(2, SizeCol2)
                    self.Table_Operacoes_Realizadas.setColumnWidth(3, SizeCol3)
                    self.Table_Operacoes_Realizadas.setColumnWidth(4, SizeCol4)
                    self.Table_Operacoes_Realizadas.setColumnWidth(5, SizeCol5)
                    self.Table_Operacoes_Realizadas.setColumnWidth(6, SizeCol6)
                    self.Table_Operacoes_Realizadas.setColumnWidth(7, SizeCol7)
                    self.Table_Operacoes_Realizadas.setColumnWidth(8, SizeCol8)

                elif self.PageID== PAGE_BY_NAME['InformarNovaOperacaoCripto'].page_id:
                    self.TextBox_Par_Esquerda.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Par_Direita.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Qqt.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Preco.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Taxa.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_MoedaDaTaxa.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Conversao.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.Button_BuscarConversao.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Obs.setFixedWidth(int(self.frameGeometry().width()*4/7*0.9))
                    self.Button_LimparCampos.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_RegistrarOperacao.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RegistrarOperacao.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['AlterarOperacaoCripto'].page_id:
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreateTable_43_1() # Table_Operacoes_SelecionadasHeader
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreateTable_43_2() # Table_Operacoes_Selecionadas (Mostra apenas o item selecionado)

                    self.TextBox_Par_Esquerda.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Par_Direita.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Qqt.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Preco.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Taxa.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_MoedaDaTaxa.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Conversao.setFixedWidth(int(self.frameGeometry().width()/7*0.9))
                    self.TextBox_Obs.setFixedWidth(int(self.frameGeometry().width()*4/7*0.9))
                    self.Button_LimparCampos.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_RegistrarOperacao.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_RegistrarOperacao.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['DeletarOperacaoCripto'].page_id:
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreateTable_44_1() # Table_Operacoes_SelecionadasHeader
                    self.HMI_Trades.HMI_Trades_Criptomoedas.CreateTable_44_2() # Table_Operacoes_Selecionadas (Mostra apenas o item selecionado)

                    self.Button_Cancelar.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_Cancelar.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))
                    self.Button_DeletarOperacoes.setIconSize(QSize(int(self.frameGeometry().height()/10*0.9),int(self.frameGeometry().height()/10*0.9)))
                    self.Button_DeletarOperacoes.setFixedSize(int(self.frameGeometry().width()*2/10*0.9),int(self.frameGeometry().width()*1/10*0.9))

                elif self.PageID== PAGE_BY_NAME['Tributacao'].page_id:
                    self.Table_Tributacao.setFixedHeight(int(self.frameGeometry().height()*6/20*1.4))
                    if not self.DTeST_51 == "DTeST":
                        HHeader = ['Mês/Ano',
                                   'Resultado líquido',
                                   'Imposto devido',
                                   'Alíquota',
                                   'Lucro mínimo taxável',
                                   'Resultado bruto',
                                   'Prejuízo acumulado',
                                   'Resultado final']

                        if int(self.frameGeometry().width()*6/20*1.4) < 510:
                            self.Table_Tributacao_Header.setFont(self.font10)
                            self.Table_Tributacao.setFont(self.font10)
                        else:
                            self.Table_Tributacao_Header.setFont(self.font14)
                            self.Table_Tributacao.setFont(self.font14)
                    else:
                        HHeader = ['Mês/Ano',
                                   'Resultado líquido',
                                   'Imposto devido',
                                   'Resultado bruto',
                                   'Prejuízo acumulado',
                                   'Resultado final']
                    if not self.DTeST_51 == "DTeST":
                        SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5,SizeCol6,SizeCol7 = self.GetSizeOfTableColumns(self.HMI_Tributacao.data_51_1, HHeader)

                        self.Table_Tributacao_Header.adjustSize()
                        self.Table_Tributacao_Header.setColumnWidth(0, SizeCol0)
                        self.Table_Tributacao_Header.setColumnWidth(1, SizeCol1)
                        self.Table_Tributacao_Header.setColumnWidth(2, SizeCol2)
                        self.Table_Tributacao_Header.setColumnWidth(3, SizeCol3)
                        self.Table_Tributacao_Header.setColumnWidth(4, SizeCol4)
                        self.Table_Tributacao_Header.setColumnWidth(5, SizeCol5)
                        self.Table_Tributacao_Header.setColumnWidth(6, SizeCol6)
                        self.Table_Tributacao_Header.setColumnWidth(7, SizeCol7)

                        self.Table_Tributacao.adjustSize()
                        self.Table_Tributacao.setColumnWidth(0, SizeCol0)
                        self.Table_Tributacao.setColumnWidth(1, SizeCol1)
                        self.Table_Tributacao.setColumnWidth(2, SizeCol2)
                        self.Table_Tributacao.setColumnWidth(3, SizeCol3)
                        self.Table_Tributacao.setColumnWidth(4, SizeCol4)
                        self.Table_Tributacao.setColumnWidth(5, SizeCol5)
                        self.Table_Tributacao.setColumnWidth(6, SizeCol6)
                        self.Table_Tributacao.setColumnWidth(7, SizeCol7)
                    else:
                        SizeCol0,SizeCol1,SizeCol2,SizeCol3,SizeCol4,SizeCol5 = self.GetSizeOfTableColumns(self.HMI_Tributacao.data_51_1, HHeader)

                        self.Table_Tributacao_Header.adjustSize()
                        self.Table_Tributacao_Header.setColumnWidth(0, SizeCol0)
                        self.Table_Tributacao_Header.setColumnWidth(1, SizeCol1)
                        self.Table_Tributacao_Header.setColumnWidth(2, SizeCol2)
                        self.Table_Tributacao_Header.setColumnWidth(3, SizeCol3)
                        self.Table_Tributacao_Header.setColumnWidth(4, SizeCol4)
                        self.Table_Tributacao_Header.setColumnWidth(5, SizeCol5)

                        self.Table_Tributacao.adjustSize()
                        self.Table_Tributacao.setColumnWidth(0, SizeCol0)
                        self.Table_Tributacao.setColumnWidth(1, SizeCol1)
                        self.Table_Tributacao.setColumnWidth(2, SizeCol2)
                        self.Table_Tributacao.setColumnWidth(3, SizeCol3)
                        self.Table_Tributacao.setColumnWidth(4, SizeCol4)
                        self.Table_Tributacao.setColumnWidth(5, SizeCol5)

            except:pass
        return False

#%% APP starter
class graphical_thread():
    def __init__(self,):
        self.mIHM = None
        self.app = None
        self.DBManager = DBManager
        self.AtualizarCotacoes_is_running = False

    def run(self,):
        self.app = QApplication(sys.argv)
        self.app.setStyle("fusion")
        try:
            self.mIHM = IHMmain()
            self.mIHM.initialize()
            self.app.exec_()
            if not getattr(self.DBManager, "CalcularTributacao_is_running", False) or self.AtualizarCotacoes_is_running:
                self.mIHM.DBManager.Disconnect()
            else:
                while getattr(self.DBManager, "CalcularTributacao_is_running", False) or self.AtualizarCotacoes_is_running:
                    pass
                self.mIHM.DBManager.Disconnect()
        except Exception as error:
            if self.mIHM is not None and getattr(self.mIHM, "DBManager", None) is not None:
                self.mIHM.DBManager.Disconnect()
            self.app.quit()
            sys.exit()
            QCoreApplication.quit()
            print('Erro crítico: \n' + repr(error))

# mgraphical_thread = graphical_thread() # Debug
# mgraphical_thread.run() # Debug