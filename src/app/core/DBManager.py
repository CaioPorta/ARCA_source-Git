# -*- coding: utf-8 -*-
"""
Created on Sun Sep  5 01:44:04 2021

@author: Caio Moreira Porta
"""
from src.app.core.logger_setup import logger

import os
from os.path import exists
import copy
from datetime import datetime, timedelta
import pandas as pd
import sqlite3
import traceback

from threading import RLock, Thread
from functools import wraps


def _com_thread_lock(funcao):
    """Serializa a sequência inteira no ThreadLock do DBManager.

    O lock é reentrante (RLock): métodos compostos que chamam
    GetDataDB/ModifyDB/ConnectToDB/Disconnect seguram o lock do
    início ao fim, então outra thread não troca o slot ativo
    (self.conn) nem fecha a conexão no meio da sequência.
    """
    @wraps(funcao)
    def wrapper(self, *args, **kwargs):
        with self.ThreadLock:
            return funcao(self, *args, **kwargs)
    return wrapper

from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtCore import QObject


class DBManager:
    def __init__(self, SetoresBasicos, QuoteRequest:QObject | None):
        self.QuoteRequest = QuoteRequest

        # Create a ThreadLock to avoid multiple threads accessing DB at the same time, risking double writting or reading dynamic data. 
        self.ThreadLock = RLock()

        self.series_BasicInfo_TiposDeAtivos = pd.Series(['Ações e Negócios',
                                                         'Real Estate',
                                                         'Caixa',
                                                         'Ativos Internacionais'])
        self.series_BasicInfo_SubtiposDeAtivos = pd.Series([('Ações e Negócios','Ações Nacionais'),
                                                            ('Ações e Negócios','Fundos de investimentos: Ações e Negócios'),
                                                            ('Real Estate','Fundos Imobiliários'),
                                                            ('Real Estate','Terrenos'),
                                                            ('Real Estate','Construções'),
                                                            ('Caixa','Renda Fixa'),
                                                            ('Caixa','Tesouro Direto e Títulos Públicos'),
                                                            ('Caixa','Previdência Privada'),
                                                            ('Caixa','COE'),
                                                            ('Caixa','Fundos de Investimento: Renda Fixa'),
                                                            ('Ativos Internacionais','BDR'),
                                                            ('Ativos Internacionais','Fundos de Investimento: Ações Internacionais')])
        self.series_BasicInfo_Setores = pd.Series(SetoresBasicos)
        self.series_BasicInfo_MoedasFiat = pd.Series(['CNY','USD','EUR','JPY','INR','RUB','GBP','CHF','KRW','MXN','CAD',
                                                      'BRL','AUD','SAR','HKD','TWD','TRY','SGD','SEK','ZAR','ILS'])

        self.CalcularTributacao_is_running = False

        self.SumContasCorrentes = 0

        self.conn = None
        self._connected_db = None
        # Dois slots de conexão: o banco do usuário (único) e o Users.db,
        # que é a exceção e pode ficar aberto em paralelo ao do usuário.
        # self.conn/_connected_db apontam sempre para o slot ativo, porque
        # os chamadores usam self.conn logo após ConnectToDB.
        self._user_conn = None
        self._user_db = None
        self._users_conn = None
        self._users_db = None
        self.User = None
        self.UserPath = None
        self.Email = None
        self.Senha = None

    def __str__(self):
        def chk_conn(conn):
            try:
               conn.cursor()
               return True
            except Exception as e:
               logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
               return False

        with self.ThreadLock:
            conectado = chk_conn(self.conn)
        if conectado: return "Conectado a base de dados: " + str(self.User) + ".db"
        else: return "Nenhuma base de dados conectada"

    #%% Sobre o Usuário

    @_com_thread_lock
    def CriarNovoPerfil(self, user, senha, email, moedacorrente, userpath=''): # Cria e conecta
        try:
            if len(user)==0 or len(senha)==0 or len(email)==0 or len(moedacorrente)==0: 
                return False
            self.User = user
            self.Senha = senha
            self.Email = email.lower()
            self.UserPath = userpath
            currdir = os.getcwd() # Get current directory
            if self.UserPath == '': self.UserPath = currdir

            # Create Usuários.db IF DOES NOT EXIST
            self.CriarDB(currdir+'\\Users.db')
            # Connect to Users.db
            self.ConnectToDB(currdir+'\\Users.db')
            # Create Table Usuários IF DOES NOT EXIST
            self.CreateTableInCurrentDB('Usuários', [('Usuário', 'TEXT'), ('Email', 'TEXT'), ('Path', 'TEXT')])
            # Adicionar Usuário e Email
            self.AddRowInCurrentDB('Usuários', [('Usuário',self.User), ('Email',self.Email), ('Path', self.UserPath)])
            # Disconnect from Users.db
            self.Disconnect()

            # Criar user.db
            self.CriarDB(self.UserPath+"\\"+self.User+'.db')
            # Connect to User.db
            self.ConnectToDB(self.UserPath+"\\"+self.User+'.db')
            # Create Table Perfil
            self.CreateTableInCurrentDB('Perfil', [('Usuário', 'TEXT'), ('Senha','TEXT'), ('Email', 'TEXT'), ('TaxaB3Per','REAL'), ('MoedaCorrente','TEXT'), ('GastoMensal', 'REAL'), ('MesesDeReserva', 'REAL')])
            # Adicionar Usuário, Senha, Email, TaxaB3Per = 0.03%
            self.AddRowInCurrentDB('Perfil', [('Usuário',self.User), ('Senha',self.Senha), ('Email',self.Email), ('TaxaB3Per',0.03), ('MoedaCorrente',moedacorrente), ('GastoMensal', 0), ('MesesDeReserva', 6)])
            # Create Table Perfil_TiposDeAtivos
            self.CreateTableInCurrentDB('TiposDeAtivo', [('TipoDeAtivo', 'TEXT')])
            # Adicionar os Tipos básicos
            for TipoDeAtivo in self.series_BasicInfo_TiposDeAtivos:
                self.AddRowInCurrentDB('TiposDeAtivo', [('TipoDeAtivo', TipoDeAtivo)])
            # Create Table Perfil_SubtipoDeAtivos
            self.CreateTableInCurrentDB('SubtiposDeAtivo', [('TipoDeAtivo', 'TEXT'),('SubtipoDeAtivo', 'TEXT')])
            # Adicionar os Subtipos básicos
            for item in self.series_BasicInfo_SubtiposDeAtivos:
                TipoDeAtivo = item[0]
                SubtipoDeAtivo = item[1]
                self.AddRowInCurrentDB('SubtiposDeAtivo', [('TiposDeAtivo', TipoDeAtivo),('SubtipoDeAtivo', SubtipoDeAtivo)])
            # Create Table Setores
            self.CreateTableInCurrentDB('Setores', [('Setor', 'TEXT')])
            # Adicionar os Setores básicos
            for Setor in self.series_BasicInfo_Setores:
                self.AddRowInCurrentDB('Setores', [('Setor', Setor)])
            # Create Table Bolsa
            self.CreateTableInCurrentDB('Bolsa', [('Ativo', 'TEXT'),('TipoDeAtivo', 'TEXT'),('SubtipoDeAtivo', 'TEXT'),('Setor', 'TEXT')])
            # Create Table Cotações
            self.CreateTableInCurrentDB('Cotações', [('Modo', 'TEXT'),('DataDeAtualização', 'DATETIME'),('Ativo', 'TEXT'),('Cotação', 'REAL')])
            if not moedacorrente == "USD": self.AddRowInCurrentDB('Cotações', [('Modo', 'Auto'),('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),('Ativo', 'USD'),('Cotação', 0.)])
            # Create Table Tributação
            self.CreateTableInCurrentDB('TributaçãoDTBolsa', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
            self.CreateTableInCurrentDB('TributaçãoSTBolsa', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
            self.CreateTableInCurrentDB('TributaçãoDTCripto', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
            self.CreateTableInCurrentDB('TributaçãoSTCripto', [('MesAno', 'DATETIME'),('Resultado', 'REAL'),('PrejuizoAcumulado', 'REAL'),('ResultadoFinal', 'REAL'),('Alíquota', 'REAL'),('LucroMínimoTaxável', 'REAL'),('ImpostoDevido', 'REAL'),('ResultadoLíquido', 'REAL')])
            # Create Table Corretoras
            self.CreateTableInCurrentDB('Corretoras', [('Corretora', 'TEXT'),('MoedaCorrente', 'TEXT'),('ContaCorrente', 'REAL')])
            # Create Table Bancos
            self.CreateTableInCurrentDB('Bancos', [('Banco', 'TEXT'),('MoedaCorrente', 'TEXT'),('ContaCorrente', 'REAL')])
            # Create Table MoedasFiat
            self.CreateTableInCurrentDB('MoedasFiat', [('MoedaFiat', 'TEXT')])
            for Moeda in self.series_BasicInfo_MoedasFiat:
                self.AddRowInCurrentDB('MoedasFiat', [('MoedaFiat', Moeda)])

            return True
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            return e, traceback.format_exception(None, e, e.__traceback__)

    @_com_thread_lock
    def CheckIfEmailExists(self, EmailToCheck):
        Exists = False
        EmailToCheck = EmailToCheck.lower()
        conn = None
        try:
            currdir = os.getcwd() # Get current directory
            conn = sqlite3.connect(currdir+'\\Users.db')
            retorno = list(conn.execute("SELECT Usuário, Path FROM Usuários WHERE Email = (?)",[(EmailToCheck)]))
            for user, UserPath in retorno:
                if exists(UserPath+"\\"+user+".db"):
                    Exists = True
                else:
                    Exists = "Arquivo não encontrado"
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            if conn is not None: conn.close()
        return Exists

    @_com_thread_lock
    def CheckIfUserExists(self, UserToCheck):
        Exists = False
        conn = None
        try:
            currdir = os.getcwd() # Get current directory
            conn = sqlite3.connect(currdir+'\\Users.db')
            retorno = list(conn.execute("SELECT Usuário FROM Usuários WHERE Usuário = (?)",[(UserToCheck)]))
            logger.debug(f"retorno {retorno}")
            for row in retorno:
                retorno = list(conn.execute("SELECT Path FROM Usuários WHERE Usuário = (?)",[(UserToCheck)]))
                UserPath = retorno[0][0]
                file_exists = exists(UserPath+"\\"+UserToCheck+".db")
                if file_exists:
                    Exists = True
                else:
                    # logger.debug("usuário ta na user.db mas nao tem o arquivo.db")
                    Exists = "Arquivo não encontrado"
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            if conn is not None: conn.close()
        return Exists

    def ChangePassword(self, NewPassword):
        # Propaga o resultado do ModifyDB: False = senha não gravada.
        return self.ModifyDB("UPDATE Perfil SET Senha = (?)", [(NewPassword)])

    def ChangeEmail(self, NewEmail): # Ninguém chama essa por enquanto, mas já funciona
        NewEmail = NewEmail.lower()
        if not self.CheckIfEmailExists(NewEmail):
            return self.ModifyDB("UPDATE Perfil SET Email = (?)", [(NewEmail)])
        return False

    @_com_thread_lock
    def GetUserPathByUserName(self, user):
        currdir = os.getcwd()
        self.ConnectToDB(currdir+'\\Users.db')
        retorno, _ = self.GetDataDB("SELECT Path FROM Usuários WHERE Usuário = (?)", [(user)])
        self.Disconnect()
        # Usuário sem registro no Users.db: None em vez de IndexError,
        # para o chamador decidir (ex.: GetPasswdByUser retorna "").
        if len(retorno) == 0:
            return None
        return retorno[0][0]

    @_com_thread_lock
    def GoodPassword(self, user, senha):
        UserPath = self.GetUserPathByUserName(user)
        if UserPath is None:
            return False
        self.ConnectToDB(UserPath+"\\"+user+".db")
        retorno, _ = self.GetDataDB("SELECT * FROM Perfil")
        if retorno[0][1] == senha:
            self.Disconnect()
            return True
        else:
            self.Disconnect()
            return False

    @_com_thread_lock
    def DeleteUserDB(self):
        # Retorna True quando a conta foi deletada (sucesso). Nao e o
        # estado de login (LoggedIn): apos deletar, o chamador deve
        # deslogar explicitamente.
        # Fecha os dois slots: Disconnect() só fecha o ativo, e se o
        # Users.db estiver ativo o banco do usuário continua aberto no
        # outro slot, bloqueando o os.remove no Windows (WinError 32).
        self.Disconnect()
        self.Disconnect()
        os.remove(self.UserPath+"\\"+self.User+".db")
        currdir = os.getcwd()
        self.ConnectToDB(currdir+'\\Users.db')
        self.ModifyDB("DELETE FROM Usuários WHERE Usuário = (?)",[self.User])
        self.Disconnect()
        return True

    @_com_thread_lock
    def ConnectTo(self, user, senha):
        # Se senha correta, connect
        resposta = self.CheckIfUserExists(user)
        if resposta == "Arquivo não encontrado":
            return "Arquivo não existe"
        elif resposta:
            Resposta = self.GoodPassword(user, senha)
            if Resposta == "Arquivo não existe":
                return "Arquivo não existe"
            elif Resposta:
                self.User = user
                self.Email = self.GetEmailByUser(user)
                self.UserPath = self.GetUserPathByUserName(user)
                self.ConnectToDB(self.UserPath+"\\"+user+".db")
                return True
        return False

    @_com_thread_lock
    def ConnectToDB(self, DB):
        # Não permitir múltiplas conexões de banco de usuário na mesma
        # instância de DBManager: se já está conectado neste banco, mantém
        # a conexão atual (False); trocar de usuário fecha a conexão
        # anterior antes, senão ela fica aberta até o GC coletar os ciclos
        # de traceback das exceções engolidas em GetDataDB/ModifyDB, e no
        # Windows o arquivo .db não pode ser apagado enquanto isso
        # (PermissionError WinError 32 no teardown).
        # Exceção: o Users.db é o único banco que permite acesso paralelo.
        # Conectar nele não fecha a conexão do usuário (e vice-versa): os
        # dois slots coexistem, self.conn só muda para o slot ativo, e o
        # Disconnect() fecha o ativo e restaura o outro como ativo.
        db_path = os.path.normcase(os.path.abspath(DB))
        if self.conn is not None and getattr(self, "_connected_db", None) == db_path:
            return False
        if os.path.basename(db_path).lower() == "users.db":
            slot_conn, slot_db = "_users_conn", "_users_db"
        else:
            slot_conn, slot_db = "_user_conn", "_user_db"
        conn = getattr(self, slot_conn, None)
        if conn is not None and getattr(self, slot_db, None) != db_path:
            try:
                conn.close()
            except Exception:
                pass
            conn = None
        if conn is None:
            conn = sqlite3.connect(DB, check_same_thread=False)
            setattr(self, slot_conn, conn)
            setattr(self, slot_db, db_path)
        self.conn = conn
        self._connected_db = db_path
        # self.PersistenceDB() # ideia abandonada
        return True

    @_com_thread_lock
    def Disconnect(self): # Só será desconectada se a CalcularTributacao_is_running estiver em FALSE, condição imposta lá na thread principal
        # Fecha a conexão ativa; se o outro slot (Users.db em paralelo, ou
        # o banco do usuário) ainda estiver aberto, ele volta a ser o ativo.
        try:
            if self.conn is not None:
                active = self.conn
                if getattr(self, "_users_conn", None) is active:
                    self._users_conn = None
                    self._users_db = None
                    self.conn = getattr(self, "_user_conn", None)
                    self._connected_db = getattr(self, "_user_db", None)
                elif getattr(self, "_user_conn", None) is active:
                    self._user_conn = None
                    self._user_db = None
                    self.conn = getattr(self, "_users_conn", None)
                    self._connected_db = getattr(self, "_users_db", None)
                else:
                    self.conn = None
                    self._connected_db = None
                active.close()

            currdir = os.getcwd() # Bug Fix
            if self.UserPath is not None and self.User is not None and self.UserPath.replace("/","\\") != currdir and exists(currdir+"\\"+self.User+".db"):
                # Verificar se tem uma "self.User"+.db na currdir
                os.remove(currdir+"\\"+self.User+".db")

        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: 
            return False  # Set self.LoggedIn as False
        
    # def PersistenceDB(self): #ideia abandonada
    #     logger.debug("running PersistenceDB")
    #     tabelas = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", self.conn)['name']
    #     df_tabelas = pd.DataFrame({'nomes':[]})
    #     df_TabelasBrutoBolsa = pd.DataFrame({'nomes':[]})
    #     df_TabelasBrutoCripto = pd.DataFrame({'nomes':[]})
    #     for tabela in tabelas:
    #         df_tabelas = pd.concat([df_tabelas, pd.DataFrame([{'nomes':tabela}])], ignore_index=True)
    #         if "¨Bolsa¨Bruto" in tabela:
    #             df_TabelasBrutoBolsa=pd.concat([df_TabelasBrutoBolsa, pd.DataFrame([{'nomes':tabela.replace("¨Bruto","¨ST")}])], ignore_index=True)
    #             df_TabelasBrutoBolsa=pd.concat([df_TabelasBrutoBolsa, pd.DataFrame([{'nomes':tabela.replace("¨Bruto","¨DT")}])], ignore_index=True)
    #         elif "¨Cripto¨Bruto" in tabela:
    #             df_TabelasBrutoCripto=pd.concat([df_TabelasBrutoCripto, pd.DataFrame([{'nomes':tabela.replace("¨Bruto","¨Refinado")}])], ignore_index=True)
    #     # logger.debug("df_TabelasBrutoBolsa ", df_TabelasBrutoBolsa)
    #     # logger.debug("df_TabelasBrutoCripto ", df_TabelasBrutoCripto)
    #     logger.debug("df_tabelas ", df_tabelas)
        
    #     for tabela in df_TabelasBrutoBolsa['nomes']:
    #         logger.debug(tabela, " is in df? ", df_tabelas['nomes'].isin([tabela]))
    #         if df_tabelas['nomes'].isin([tabela]).all():
    #             logger.debug(tabela, 'contém apenas valores False')

    #%% Adições

    def AtivoExisteNaTabelaDeCotacoes(self, ativo):
        Table, _ = self.GetDataDB("SELECT * FROM Cotações")
        aux = list(filter(lambda x: x[2]==ativo, Table))
        return len(aux) > 0
    
    def BancoExists(self, Banco):
        retorno, _ = self.GetDataDB("SELECT * FROM Bancos")
        retorno = list(filter(lambda x: str("¨"+Banco+"¨").lower() == str(x[0]).lower(), retorno))
        return len(retorno) > 0

    def AddBanco(self, Banco: str, MoedaCorrente:str, Modo:str | None, Cotacao: str | None):
        
        if self.BancoExists(Banco): return False
        
        self.AddRowInCurrentDB('Bancos', [('Banco', "¨"+Banco+"¨"),('MoedaCorrente', MoedaCorrente),('ContaCorrente', 0)])

        if Modo is not None:
            self.AddRowInCurrentDB('Cotações', [('Modo', Modo),
                                                ('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),
                                                ('Ativo', MoedaCorrente),
                                                ('Cotação', Cotacao)])
        return True

    def CorretoraExists(self, corretora: str, BolsaOuCripto: str):
        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras")
        retorno = list(filter(lambda x: str(corretora+"¨"+BolsaOuCripto).lower() == str(x[0]).lower(), retorno))
        return len(retorno) > 0
    
    def AddCorretora(self, BolsaOuCripto: str, Corretora: str, MoedaCorrente: str):
        # Adicionar linha na Table Corretoras: Nome da corretora e coin currency
        if self.CorretoraExists(Corretora, BolsaOuCripto):
            return False
        if BolsaOuCripto == 'Bolsa':
            self.AddRowInCurrentDB('Corretoras', [('Corretora', Corretora+"¨"+BolsaOuCripto),('MoedaCorrente', MoedaCorrente),('ContaCorrente', 0)])
            # Create Table DepósitosESaques
            self.CreateTableInCurrentDB("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", [('Data', 'DATETIME'),('Valor', 'REAL')])

        elif BolsaOuCripto == 'Cripto':
            self.AddRowInCurrentDB('Corretoras', [('Corretora', Corretora+"¨"+BolsaOuCripto),('MoedaCorrente', MoedaCorrente),('ContaCorrente', 0)])

            TableName = str('OPs'+'¨'+Corretora+'¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'
            TableNameRefinado = TableName+'¨Refinado'

            self.CreateTableInCurrentDB(TableNameRefinado, [('Observação', 'TEXT'),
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

            self.CreateTableInCurrentDB(TableNameBruto, [('Observação', 'TEXT'),
                                                        ('Data', 'DATETIME'),
                                                        ('Tipo', 'TEXT'),
                                                        ('ParEsquerdo', 'TEXT'),
                                                        ('ParDireito', 'TEXT'),
                                                        ('Preço', 'REAL'),
                                                        ('Qqt', 'REAL'),
                                                        ('Taxa', 'REAL'),
                                                        ('MoedaDaTaxa', 'TEXT'),
                                                        ('Conversão', 'REAL')])
        return True

    def AddAtivo(self, ativo, ModoManualAtivo, TipoDeAtivo, SubtipoDeAtivo, Setor, Cotacao, Corretora, BolsaOuCripto):
        try:
            # Adicionar linha na Table Bolsa
            if not ModoManualAtivo:
                ativo = ativo.upper()
            retorno, _ = self.GetDataDB("SELECT * FROM Bolsa")
            retorno = list(filter(lambda x: str(x[0]).find(ativo.replace(" ","_"))>-1, retorno))
            if len(retorno) == 0:
                logger.info(f"Add ativo: {ativo}")
                self.AddRowInCurrentDB("Bolsa", [('Ativo', ativo.replace(" ","_")),
                                                 ('TipoDeAtivo', TipoDeAtivo),
                                                 ('SubtipoDeAtivo', SubtipoDeAtivo),
                                                 ('Setor', Setor)])

                # Adicionar linha na Table Cotações: Se modo manual, add 0 à cotação
                # Cotacao = 0.
                # try:
                #     if not ModoManualAtivo:
                #         self.AddRowInCurrentDB('Cotações', [('Modo',"Loading"),('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),('Ativo', ativo),('Cotação', 0.)])
                #         if self.QuoteRequest is not None: self.QuoteRequest.stock_requested.emit(ativo, self.GetUserCoinCurrency())
                # except Exception as e:
                    # logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
                self.AddRowInCurrentDB('Cotações', [('Modo', "Manual" if ModoManualAtivo else "Auto"),
                                                    ('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),
                                                    ('Ativo', ativo),
                                                    ('Cotação', Cotacao)])

            TableName = str('OPs¨'+ativo.replace(" ","_")+
                            '¨'+Corretora+
                            '¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'
            TableNameDT = TableName+'¨DT'
            TableNameST = TableName+'¨ST'
            self.CreateTableInCurrentDB(TableNameDT, [('Data', 'DATETIME'),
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
            self.CreateTableInCurrentDB(TableNameST, [('Data', 'DATETIME'),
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
            self.CreateTableInCurrentDB(TableNameBruto, [('Data', 'DATETIME'),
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
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")

    def AddOperacao_Bolsa(self,
                    Corretora: str,
                    data: datetime,
                    Preco_text: str,
                    Qqt_text: str,
                    ativo: str,
                    TipoDeOperacao: str,
                    TaxaB3_text: str,
                    Corretagem_text: str,
                    Obs_text: str="",
                    ):
        def ThereIsAnotherOPWithTheSameDate(TableName, data):
            Table_Inicial, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName+"¨Bruto")
            if "¨Bolsa" in TableName:
                aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
            else:
                aux = list(filter(lambda x: datetime.strptime(x[2],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
            return len(aux) > 0
        try:
            # Adicionar linha na Table OPs_Ativo_Corretora_Bolsa_DT. (Add novos dados. Células de cálculo automatizado, inserir zero)
            BolsaOuCripto = "Bolsa"
            need_CalcularTributacao = False
            
            TableName = str('OPs¨'+ativo+
                            '¨'+Corretora+
                            '¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'
            TableNameDT = TableName+'¨DT'
            TableNameST = TableName+'¨ST'
            
            if "%" in TaxaB3_text:
                TaxaB3Per = float(TaxaB3_text.replace("%",""))
                TaxaB3 = round(TaxaB3Per/100*int(Qqt_text)*float(Preco_text),2)
            else:
                TaxaB3 = float(TaxaB3_text)
                TaxaB3Per = round(TaxaB3/int(Qqt_text)/float(Preco_text)*100,2)

            if ThereIsAnotherOPWithTheSameDate(TableName, data): return False, need_CalcularTributacao
            if data > datetime.now(): return False, need_CalcularTributacao

            # if TipoDeOperacao in ["Compra", "Venda"]:
            self.AddRowInCurrentDB(TableNameBruto, [('Data', data),
                                                    ('Tipo', TipoDeOperacao),
                                                    ('Qqt', int(Qqt_text)),
                                                    ('Preço', float(Preco_text)),
                                                    ('Corretagem', float(Corretagem_text)),
                                                    ('TaxaB3Per', TaxaB3Per),
                                                    ('TaxaB3', TaxaB3),
                                                    ('Obs', Obs_text),
                                                    ('Estoque', 'NULL'),
                                                    ('CustoDaOperação', TaxaB3+float(Corretagem_text)),
                                                    ('CustoTotal', 'NULL'),
                                                    ('CustoMédio', 'NULL'),
                                                    ('Resultado', 'NULL')])
            if 'Fundos Imobiliários' != self.GetSubtipoDeAtivoDeAtivo(ativo):
                self.AddRowInCurrentDB(TableNameST, [('Data', data),
                                                    ('Tipo', TipoDeOperacao),
                                                    ('Qqt', int(Qqt_text)),
                                                    ('Preço', float(Preco_text)),
                                                    ('Corretagem', float(Corretagem_text)),
                                                    ('TaxaB3Per', TaxaB3Per),
                                                    ('TaxaB3', TaxaB3),
                                                    ('Obs', Obs_text),
                                                    ('Estoque', 'NULL'),
                                                    ('CustoDaOperação', TaxaB3+float(Corretagem_text)),
                                                    ('CustoTotal', 'NULL'),
                                                    ('CustoMédio', 'NULL'),
                                                    ('Resultado', 'NULL')])
            # else:
            #     if TipoDeOperacao == "Desdobramento":
            #         self.AddRowInCurrentDB(TableNameBruto, [('Data', data),
            #                                                 ('Tipo', "Venda"),
            #                                                 ('Qqt', int(self.GetEstoque(BolsaOuCripto, corretora, ativo))), # Vende tudo
            #                                                 ('Preço', float(self.GetPrecoMedio(ativo,
            #                                                                                    Corretora,
            #                                                                                    BolsaOuCripto))), # Ao preço médio anterior
            #                                                 ('Corretagem', 0), # 0
            #                                                 ('TaxaB3Per', 0), # 0
            #                                                 ('TaxaB3', 0), # 0
            #                                                 ('Obs', Obs_text),
            #                                                 ('Estoque', 'NULL'),
            #                                                 ('CustoDaOperação', 0), # 0
            #                                                 ('CustoTotal', 'NULL'),
            #                                                 ('CustoMédio', 'NULL'),
            #                                                 ('Resultado', 'NULL')])
            #         self.AddRowInCurrentDB(TableNameBruto, [('Data', data),
            #                                                 ('Tipo', "Compra"),
            #                                                 ('Qqt', int(Qqt_text)), # Compra tudo
            #                                                 ('Preço', float(Preco_text)),
            #                                                 ('Corretagem', float(Corretagem_text)), # 0
            #                                                 ('TaxaB3Per', TaxaB3Per), # 0
            #                                                 ('TaxaB3', TaxaB3), # 0
            #                                                 ('Obs', Obs_text),
            #                                                 ('Estoque', 'NULL'),
            #                                                 ('CustoDaOperação', TaxaB3+float(Corretagem_text)), # 0
            #                                                 ('CustoTotal', 'NULL'),
            #                                                 ('CustoMédio', 'NULL'),
            #                                                 ('Resultado', 'NULL')])
            #         if not 'Fundos Imobiliários' == self.GetSubtipoDeAtivoDeAtivo(ativo):
            #             self.AddRowInCurrentDB(TableNameST, [('Data', data),
            #                                                 ('Tipo', TipoDeOperacao),
            #                                                 ('Qqt', int(Qqt_text)),
            #                                                 ('Preço', float(Preco_text)),
            #                                                 ('Corretagem', float(Corretagem_text)),
            #                                                 ('TaxaB3Per', TaxaB3Per),
            #                                                 ('TaxaB3', TaxaB3),
            #                                                 ('Obs', Obs_text),
            #                                                 ('Estoque', 'NULL'),
            #                                                 ('CustoDaOperação', TaxaB3+float(Corretagem_text)),
            #                                                 ('CustoTotal', 'NULL'),
            #                                                 ('CustoMédio', 'NULL'),
            #                                                 ('Resultado', 'NULL')])
            #             self.AddRowInCurrentDB(TableNameST, [('Data', data),
            #                                                 ('Tipo', TipoDeOperacao),
            #                                                 ('Qqt', int(Qqt_text)),
            #                                                 ('Preço', float(Preco_text)),
            #                                                 ('Corretagem', float(Corretagem_text)),
            #                                                 ('TaxaB3Per', TaxaB3Per),
            #                                                 ('TaxaB3', TaxaB3),
            #                                                 ('Obs', Obs_text),
            #                                                 ('Estoque', 'NULL'),
            #                                                 ('CustoDaOperação', TaxaB3+float(Corretagem_text)),
            #                                                 ('CustoTotal', 'NULL'),
            #                                                 ('CustoMédio', 'NULL'),
            #                                                 ('Resultado', 'NULL')])

            # Separar DT e ST se não for FII. Se for FII fazer só pra DT
            if 'Fundos Imobiliários' != self.GetSubtipoDeAtivoDeAtivo(ativo):
                self.SepararDTeST(TableName)
                # Calcular todas as células automatizadas e fazer update pra cada célula
                self.CalcularCelsAutomatizadas(TableNameBruto)
                self.CalcularCelsAutomatizadas(TableNameDT)
                self.CalcularCelsAutomatizadas(TableNameST)
            else:
                self.CopiarBrutoPraDT(TableName)
                # Calcular todas as células automatizadas e fazer update pra cada célula
                self.CalcularCelsAutomatizadas(TableNameBruto)
                self.CalcularCelsAutomatizadas(TableNameDT)
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            return False, need_CalcularTributacao

        need_CalcularTributacao = True
        return True, need_CalcularTributacao

    def AddOperacao_Cripto(self,
                           Corretora: str,
                           data: datetime,
                           Preco_text: str,
                           Qqt_text: str,
                           ativo: str,
                           TipoDeOperacao: str,
                           Taxa_text: str,
                           MoedaDaTaxa_text: str,
                           Conversao_text: str,
                           Par_Esquerda_text: str,
                           Par_Direita_text: str,
                           Obs_text: str="",
                           ):
        def ThereIsAnotherOPWithTheSameDate(TableName, data):
            Table_Inicial, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName+"¨Bruto")
            if "¨Bolsa" in TableName:
                aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
            else:
                aux = list(filter(lambda x: datetime.strptime(x[2],"%Y-%m-%d %H:%M:%S") == data, Table_Inicial))
            return len(aux) > 0
        
        try:
            need_CalcularTributacao = False
            BolsaOuCripto = "Cripto"
            TableName = str('OPs'+
                            '¨'+Corretora+
                            '¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'

            if (ThereIsAnotherOPWithTheSameDate(TableName, data) or
                data > datetime.now()
                ):
                return False, need_CalcularTributacao

            Taxa = 0
            MoedaDaTaxa = self.GetUserCoinCurrency()
            Conversao = 1

            if len(Taxa_text)>0: Taxa = round(float(Taxa_text),8)
            if len(MoedaDaTaxa_text)>0: MoedaDaTaxa = MoedaDaTaxa_text
            if len(Conversao_text)>0: Conversao = round(float(Conversao_text),8)

            self.AddRowInCurrentDB(TableNameBruto, [('Observação', Obs_text if Obs_text != '' else " "),
                                                    ('Data', data),
                                                    ('Tipo', TipoDeOperacao),
                                                    ('ParEsquerdo', Par_Esquerda_text),
                                                    ('ParDireito', Par_Direita_text),
                                                    ('Preço', round(float(Preco_text),8)),
                                                    ('Qqt', round(float(Qqt_text),8)),
                                                    ('Taxa', Taxa),
                                                    ('MoedaDaTaxa', MoedaDaTaxa),
                                                    ('Conversão', Conversao)])
            self.CalcularCelsAutomatizadas_CriptoRefinado(TableName)
            self.UpdateContaCorrente_Cripto(Corretora)

            # Verificar se os dois ativos estão na Cotações. Se não estiverem, coloque e atualize a cotação se for encontrado online.
            def AtivoExisteNaTabelaDeCotacoes(ativo):
                Table, _ = self.GetDataDB("SELECT * FROM Cotações")
                aux = list(filter(lambda x: x[2]==ativo, Table))
                return len(aux) > 0

            JaFezOPopUp = False

            ativo = Par_Esquerda_text
            if (ativo != self.GetUserCoinCurrency() and
                not ativo in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"] and
                not AtivoExisteNaTabelaDeCotacoes(ativo)
                ):
                if self.QuoteRequest is not None:
                    self.QuoteRequest.message_requested.emit('Aviso',"Identificamos uma nova moeda na base de dados("+ativo+").\nA operação seguinte pode levar alguns minutos,\npois irá buscar online a cotação atual dessa moeda.\nNÃO FECHE O PROGRAMA DURANTE O PROCESSO SEGUINTE!")
                JaFezOPopUp = True
                self.AddRowInCurrentDB('Cotações', [('Modo', "Loading"),
                                                    ('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),
                                                    ('Ativo', ativo),
                                                    ('Cotação', 0.)])
                if self.QuoteRequest is not None:
                    self.QuoteRequest.cripto_requested.emit(ativo, self.GetUserCoinCurrency())
            ativo = Par_Direita_text
            if ativo != self.GetUserCoinCurrency() and not ativo in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"] and not AtivoExisteNaTabelaDeCotacoes(ativo) and not ativo == "":
                if not JaFezOPopUp and self.QuoteRequest is not None:
                    self.QuoteRequest.message_requested.emit('Aviso',"Identificamos uma nova moeda na base de dados("+ativo+").\nA operação seguinte pode levar alguns minutos,\npois irá buscar online a cotação atual dessa moeda.\nNÃO FECHE O PROGRAMA DURANTE O PROCESSO SEGUINTE!")
                self.AddRowInCurrentDB('Cotações', [('Modo', "Loading"),
                                                    ('DataDeAtualização', datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")),
                                                    ('Ativo', ativo),
                                                    ('Cotação', 0.)])
                if self.QuoteRequest is not None:
                    self.QuoteRequest.cripto_requested.emit(ativo, self.GetUserCoinCurrency())
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            return False, need_CalcularTributacao

        need_CalcularTributacao = True
        return True, need_CalcularTributacao

    def AddDepositoOuSaque(self, Data, Valor, BolsaOuCripto: str, Corretora: str):
        # Verificar se já tem movimentação nessa data. Se sim, return False
        def ThereIsAnotherOPWithTheSameDate(TableName, data):
            Table, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName)
            aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S") == data, Table))
            return len(aux) > 0
        if ThereIsAnotherOPWithTheSameDate("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", Data):
            return False
        # Adicionar linha nova: (Data, Valor)
        self.AddRowInCurrentDB("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", [('Data', Data),('Valor', Valor)])
        self.SortByDate("¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq", BolsaOuCripto)

        retorno, _ = self.GetDataDB("SELECT * FROM ¨"+Corretora+"¨"+BolsaOuCripto+"¨DepSaq")
        if len(retorno)==1: self.ModifyDB("VACUUM")
        
        return True

    #%% Updates
    def UpdateEmail(self, Email):
        Email = Email.lower()
        currdir = os.getcwd()
        # Update TaxaB3Per em Table Perfil
        self.ModifyDB("UPDATE Perfil SET Email = (?)", [(Email)])
        self.Disconnect()

        self.ConnectToDB(currdir + '\\Users.db')
        self.ModifyDB("UPDATE Usuários SET Email = (?) WHERE Usuário = (?)", [Email, self.User])
        # Disconnect from Users.db
        self.Disconnect()

        self.ConnectToDB(self.UserPath + "\\" + self.User + '.db')
        self.Email = Email
        return Email

    def UpdateTaxa(self, TaxaB3Per):
        # Update TaxaB3Per em Table Perfil
        self.ModifyDB("UPDATE Perfil SET TaxaB3Per = (?)", [(TaxaB3Per)])

    def UpdateContaCorrente_Banco(self, Banco: str, CC_text: str):
        def GetRowId(Banco):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM Bancos")
            retorno = list(filter(lambda x: str(x).find("¨"+Banco+"¨")>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)
        # Update Conta Corrente em Table ContaCorrente_Corretora_BolsaOuCripto
        Valor = float(CC_text)
        self.ModifyDB("UPDATE Bancos SET ContaCorrente = (?) Where rowid = "+GetRowId(Banco), [(Valor)])

        return True

    def UpdateContaCorrente(self, CCAtualizada_text: str, Corretora: str):
        def GetRowId(corretora):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM Corretoras")
            retorno = list(filter(lambda x: str(x).find(corretora)>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)
        # Update Conta Corrente em Table ContaCorrente_Corretora_BolsaOuCripto
        Valor = float(CCAtualizada_text)
        self.ModifyDB("UPDATE Corretoras SET ContaCorrente = (?) Where rowid = "+GetRowId(Corretora), [(Valor)])
        return True

    def UpdateContaCorrente_Cripto(self, corretora = ''):
        def GetRowId(corretora):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM Corretoras")
            retorno = list(filter(lambda x: str(x).find(corretora+"¨Cripto")>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)
        # Update Conta Corrente em Table ContaCorrente_Corretora_BolsaOuCripto
        Valor = self.GetEstoque(BolsaOuCripto = "Cripto", corretora = corretora, ativo = self.GetUserCoinCurrency())
        self.ModifyDB("UPDATE Corretoras SET ContaCorrente = (?) Where rowid = "+GetRowId(corretora), [(Valor)])

    def Update_GastoMensal(self, Valor):
        self.ModifyDB("UPDATE Perfil SET GastoMensal = (?)", [(Valor)])

    def Update_MesesDeReserva(self, Valor):
        self.ModifyDB("UPDATE Perfil SET MesesDeReserva = (?)", [(Valor)])

    @_com_thread_lock
    def UpdateCotacao(self, ativo, Valor, BolsaOuCripto):
        def AtivoIsStillInDB(ativo):
            retorno, _ = self.GetDataDB("SELECT Ativo FROM Cotações Where Ativo = (?)",[(ativo)])
            return len(retorno) > 0
        # Update Cotação
        try:
            Data = datetime.strptime(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "%Y-%m-%d %H:%M:%S")
            ativo = ativo.replace(" ","_")
            if AtivoIsStillInDB(ativo): # Evita BUG quando threads diferentes mexem no mesmo ativo
                # Exemplo: Thread main deleta ativo da tabela enquanto thread de AtualizarCotações tenta update o valor do ativo que acabou de ser deletado: BUG
                self.ModifyDB("UPDATE Cotações SET Cotação = (?) Where Ativo = (?)", [(float(Valor)), ativo])
                self.ModifyDB("UPDATE Cotações SET DataDeAtualização = (?) Where Ativo = (?)", [(Data), ativo])

        except (AttributeError, TypeError, ValueError) as e:
            logger.warning("UpdateCotacao falhou para %s (%s): %s", ativo, BolsaOuCripto, e)
            if BolsaOuCripto == "Cripto":
                self.AddRowInCurrentDB('Cotações', [('Modo', "Auto"),
                                                    ('DataDeAtualização', Data),
                                                    ('Ativo', ativo+"-USD"),
                                                    ('Cotação', Valor)])

    def SetQuoteFromFetch(self, ativo, Cotacao):
        # Called from a background thread by YahooFinance after a signal-triggered fetch.
        # Only updates rows still marked 'Loading' so we never overwrite a manual/other value.
        try:
            if Cotacao > 0:
                self.ModifyDB("UPDATE Cotações SET Cotação=(?), Modo='Auto', DataDeAtualização=(?) WHERE Ativo=(?) AND Modo='Loading'", [float(Cotacao), datetime.now(), ativo])
            else:
                self.ModifyDB("UPDATE Cotações SET Modo='Manual', Cotação=0 WHERE Ativo=(?) AND Modo='Loading'", [ativo])
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")

    def RemoveUnusedAtivosFromCotacoes(self):
        AtivosDaTabelaCotacoes = []
        AtivosSendoUtilizados = []

        try:
            AtivosSendoUtilizados = self.GetAllAtivos()

            retorno, _ = self.GetDataDB("SELECT Ativo FROM Cotações")
            AtivosDaTabelaCotacoes = list(map(lambda x: x[0], retorno))

            for ativo in AtivosDaTabelaCotacoes:
                if ativo not in AtivosSendoUtilizados and not ativo == "USD" and not ativo == self.GetUserCoinCurrency():
                    self.ModifyDB("DELETE FROM Cotações WHERE Ativo = (?)", [(ativo)])
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            self.ModifyDB("VACUUM")

    #%% Renames
    def RenameAtivo(self,
                    NomeAntigo: str,
                    NomeNovo: str,
                    TipoDeAtivo: str,
                    SubtipoDeAtivo: str,
                    Setor: str,
                    Modo: str,
                    Corretora: str,
                    BolsaOuCripto: str
                    ):
        def GetRowId(Table, ativo):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM "+Table)
            retorno = list(filter(lambda x: str(x).find(ativo)>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)
        # Alter all Tables e linhas que contêm "Ativo"
        try:
            ID = GetRowId('Bolsa', NomeAntigo)
            if NomeAntigo != NomeNovo: self.ModifyDB("UPDATE Bolsa SET Ativo = (?) Where rowid = "+ID, [(NomeNovo)])
            self.ModifyDB("UPDATE Bolsa SET TipoDeAtivo = (?) Where rowid = "+ID, [(TipoDeAtivo)])
            self.ModifyDB("UPDATE Bolsa SET SubtipoDeAtivo = (?) Where rowid = "+ID, [(SubtipoDeAtivo)])
            self.ModifyDB("UPDATE Bolsa SET Setor = (?) Where rowid = "+ID, [(Setor)])

            # Update Table Cotações
            if Modo == "Auto": NomeNovo = NomeNovo.upper()
            IDc = GetRowId('Cotações',NomeAntigo)
            DataDeAtualizacao = datetime.strptime(datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "%d/%m/%Y %H:%M:%S")
            Cotacao = 0.
            buscar_cotacao = Modo == "Auto" and self.QuoteRequest is not None
            if Modo == "Auto":
                # Sem bus de cotação, Loading nunca seria resolvido.
                Modo = "Loading" if buscar_cotacao else "Manual"
            self.ModifyDB("UPDATE Cotações SET Modo = (?) Where rowid = "+IDc, [(Modo)])
            self.ModifyDB("UPDATE Cotações SET DataDeAtualização = (?) Where rowid = "+IDc, [(DataDeAtualizacao)])
            if NomeAntigo != NomeNovo:
                self.ModifyDB("UPDATE Cotações SET Ativo = (?) Where rowid = "+IDc, [(NomeNovo)])
            self.ModifyDB("UPDATE Cotações SET Cotação = (?) Where rowid = "+IDc, [(Cotacao)])
            # Emitir só depois de gravar Loading/nome novo: se o fetch
            # voltar rápido, SetQuoteFromFetch precisa casar a linha.
            if buscar_cotacao:
                self.QuoteRequest.stock_requested.emit(NomeNovo, self.GetUserCoinCurrency())

            TableNameAntiga = str('OPs¨'+NomeAntigo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨Bruto')
            TableNameNova = str('OPs¨'+NomeNovo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨Bruto')
            if NomeAntigo != NomeNovo: self.ModifyDB("ALTER TABLE "+TableNameAntiga+" RENAME TO "+TableNameNova)


            TableNameAntiga = str('OPs¨'+NomeAntigo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨DT')
            TableNameNova = str('OPs¨'+NomeNovo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨DT')
            if NomeAntigo != NomeNovo: self.ModifyDB("ALTER TABLE "+TableNameAntiga+" RENAME TO "+TableNameNova)


            TableNameAntiga = str('OPs¨'+NomeAntigo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨ST')
            TableNameNova = str('OPs¨'+NomeNovo+
                                '¨'+Corretora+
                                '¨'+BolsaOuCripto+
                                '¨ST')
            if NomeAntigo != NomeNovo: self.ModifyDB("ALTER TABLE "+TableNameAntiga+" RENAME TO "+TableNameNova)

            return True
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            return False

    def RenameCorretora(self, BolsaOuCripto: str, NewCorretoraName: str, OldCorretoraName: str):
        def GetRowId(Table, corretora):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM "+Table)
            retorno = list(filter(lambda x: str(x).find(corretora)>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)

        NewCorretoraName = NewCorretoraName.replace(" ","_")
        OldCorretoraName = OldCorretoraName.replace(" ","_")

        if self.CorretoraExists(NewCorretoraName, BolsaOuCripto):
            return False
        # Alter all Tables e linhas que contêm "OldCorretoraName"
        # Update Corretora em Table Corretoras
        self.ModifyDB("UPDATE Corretoras SET Corretora = (?) Where rowid = "+GetRowId('Corretoras',OldCorretoraName), [(NewCorretoraName+"¨"+BolsaOuCripto)])
        # Alter all Tables que contêm "OPs_Ativo_Corretora_BolsaOuCripto"
        retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        tables = list(map(lambda x: x[0], retorno))
        tables = list(filter(lambda x: x.find("¨"+OldCorretoraName+"¨")>-1, tables))
        for TableNameAntiga in tables:
            TableNameNova = TableNameAntiga.replace(OldCorretoraName, NewCorretoraName)
            self.ModifyDB("ALTER TABLE "+TableNameAntiga+" RENAME TO "+TableNameNova)
        return True

    def RenameBanco(self, NewBancoName: str, OldBancoName: str):
        def GetRowId(Table,Banco):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM "+Table)
            retorno = list(filter(lambda x: str(x).find("¨"+Banco+"¨")>-1, retorno))
            retorno = retorno[0][0]
            return str(retorno)
        def BancoExists(Banco):
            retorno, _ = self.GetDataDB("SELECT * FROM Bancos")
            retorno = list(filter(lambda x: str("¨"+Banco+"¨").lower() == str(x[0]).lower(), retorno))
            return len(retorno) > 0

        NewBancoName = NewBancoName.replace(" ","_")
        OldBancoName = OldBancoName.replace(" ","_")

        if BancoExists(NewBancoName): return False
        # Update Corretora em Table Corretoras
        self.ModifyDB("UPDATE Bancos SET Banco = (?) Where rowid = "+GetRowId('Bancos',OldBancoName), [("¨"+NewBancoName+"¨")])
        return True

    #%% Alterações

    def AlterSetores(self, Setores):
        Table_Inicial, _ = self.GetDataDB("SELECT * FROM Setores")
        Table_Inicial = list(map(lambda x: x[0],Table_Inicial))
        if not Table_Inicial == Setores:
            self.ModifyDB("DROP TABLE Setores")
            self.ModifyDB("VACUUM")
            # Create Table Setores
            self.CreateTableInCurrentDB('Setores', [('Setor', 'TEXT')])
            # Adicionar os Setores básicos
            for Setor in Setores:
                self.AddRowInCurrentDB('Setores', [('Setor', Setor)])
            return True
        return False

    def AlterOperacao(self, BolsaOuCripto: str, Corretora: str, ativo, Item, Data, Tipo, Qqt, Preco, Corretagem, TaxaB3, TaxaB3Per, Obs):
        def ThereIsAnotherOPWithTheSameDate(TableName, data, rowid):
            data = datetime.strptime(data,"%Y/%m/%d %H:%M:%S")
            Table_Inicial, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName+"¨Bruto")
            aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S") == data and rowid != x[0], Table_Inicial))
            return len(aux) > 0
        Corretora = Corretora.replace(" ","_")
        ativo = ativo.replace(" ","_")
        TableName = str('OPs¨'+ativo +
                        '¨'+Corretora+
                        '¨'+BolsaOuCripto)
        TableNameBruto = TableName+'¨Bruto'
        TableNameDT = TableName+'¨DT'
        TableNameST = TableName+'¨ST'
        # Item é a posição da operação no Bruto (0 = primeira),
        # como a HMI calcula (len(tabela)-selecionada-1); o rowid
        # dessa posição não é Item+1 com buraco nos rowids.
        Item = self._RowIdDaOperacaoNaPosicao(TableNameBruto, Item)
        if Item is None: return False

        # Verifica se tem outra operação nessa mesma data
        deuruim = ThereIsAnotherOPWithTheSameDate(TableName, Data, Item)
        if deuruim: return False
        if datetime.strptime(Data, '%Y/%m/%d %H:%M:%S') > datetime.now(): return False
        # Update linha em Table OPs_Ativo_Corretora_Bolsa_DT ou ST, DEPENDE da DATA.
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Data = (?) WHERE rowid = "+str(Item), [(datetime.strptime(Data, '%Y/%m/%d %H:%M:%S'))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Tipo = (?) WHERE rowid = "+str(Item), [(Tipo)])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Qqt = (?) WHERE rowid = "+str(Item), [(int(Qqt))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Preço = (?) WHERE rowid = "+str(Item), [(float(Preco))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Corretagem = (?) WHERE rowid = "+str(Item), [(float(Corretagem))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET TaxaB3 = (?) WHERE rowid = "+str(Item), [(float(TaxaB3))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET TaxaB3Per = (?) WHERE rowid = "+str(Item), [(float(TaxaB3Per))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Obs = (?) WHERE rowid = "+str(Item), [(Obs)])

        # Separar DT e ST se não for FII. Se for FII fazer só pra DT
        if 'Fundos Imobiliários' != self.GetSubtipoDeAtivoDeAtivo(ativo):
            self.SepararDTeST(TableName, AcabouDeAdd = False)
            # Calcular todas as células automatizadas e fazer update pra cada célula
            self.CalcularCelsAutomatizadas(TableNameBruto)
            self.CalcularCelsAutomatizadas(TableNameDT)
            self.CalcularCelsAutomatizadas(TableNameST)
        else:
            self.CopiarBrutoPraDT(TableName)
            # Calcular todas as células automatizadas e fazer update pra cada célula
            self.CalcularCelsAutomatizadas(TableNameBruto)
            self.CalcularCelsAutomatizadas(TableNameDT)
        return True # DeuBom and need_CalcularTributacao

    def AlterOperacao_Cripto(self, BolsaOuCripto: str, Corretora: str, Item, Data, Tipo, ParEsquerdo, ParDireito, Qqt, Preco, Taxa, MoedaDaTaxa, Conversao, Obs):
        def ThereIsAnotherOPWithTheSameDate(TableName, data, rowid):
            data = datetime.strptime(data,"%Y/%m/%d %H:%M:%S")
            Table_Inicial, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName+"¨Bruto")
            aux = list(filter(lambda x: datetime.strptime(x[2],"%Y-%m-%d %H:%M:%S") == data and rowid != x[0], Table_Inicial))
            return len(aux) > 0
        Corretora = Corretora.replace(" ","_")
        TableName = str('OPs¨'+Corretora+
                        '¨'+BolsaOuCripto)
        TableNameBruto = TableName+'¨Bruto'
        # Item é a posição da operação no Bruto (0 = primeira),
        # como a HMI calcula (len(tabela)-selecionada-1); o rowid
        # dessa posição não é Item+1 com buraco nos rowids.
        Item = self._RowIdDaOperacaoNaPosicao(TableNameBruto, Item)
        if Item is None: return False

        # Verifica se tem outra operação nessa mesma data
        deuruim = ThereIsAnotherOPWithTheSameDate(TableName, Data, Item)
        if deuruim: return False
        if datetime.strptime(Data, '%Y/%m/%d %H:%M:%S') > datetime.now(): return False
        # Update linha em Table OPs_Ativo_Corretora_Bolsa_DT ou ST, DEPENDE da DATA.
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Data = (?) WHERE rowid = "+str(Item), [(datetime.strptime(Data, '%Y/%m/%d %H:%M:%S'))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Tipo = (?) WHERE rowid = "+str(Item), [(Tipo)])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET ParEsquerdo = (?) WHERE rowid = "+str(Item), [(ParEsquerdo)])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET ParDireito = (?) WHERE rowid = "+str(Item), [(ParDireito)])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Qqt = (?) WHERE rowid = "+str(Item), [(float(Qqt))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Preço = (?) WHERE rowid = "+str(Item), [(float(Preco))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Taxa = (?) WHERE rowid = "+str(Item), [(float(Taxa))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET MoedaDaTaxa = (?) WHERE rowid = "+str(Item), [(MoedaDaTaxa)])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Conversão = (?) WHERE rowid = "+str(Item), [(float(Conversao))])
        self.ModifyDB("UPDATE "+TableNameBruto+" SET Observação = (?) WHERE rowid = "+str(Item), [(Obs)])

        # Separar DT e ST se não for FII. Se for FII fazer só pra DT
        self.CalcularCelsAutomatizadas_CriptoRefinado(TableName)
        self.UpdateContaCorrente_Cripto(Corretora)
        return True

    #%% Deletes

    def DeleteBanco(self, Banco):
        try:
            Banco = Banco.replace(" ","_")
            self.ModifyDB("DELETE FROM Bancos WHERE Banco = (?)",[("¨"+Banco+"¨")])
            self.ModifyDB("VACUUM")
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            logger.error('Erro deletando banco')
        return True

    def DeleteCorretora(self, BolsaOuCripto: str, corretora: str):
        def GetRowId(BolsaOuCripto: str, corretora: str):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM Corretoras")
            retorno = list(filter(lambda x: str(corretora+"¨"+BolsaOuCripto).lower() == str(x[1]).lower(), retorno))
            retorno = retorno[0][0]
            return retorno
        def GetRowId2(TableName, ativo):
            retorno, _ = self.GetDataDB("SELECT rowid, * FROM "+TableName)
            retorno = list(filter(lambda x: str(x).find(ativo)>-1, retorno))
            retorno = retorno[0][0]
            return retorno
        # Delete corretora em Table Corretoras, Cotações, Bolsa, vacuum e todas as tabelas que contêm tal corretora no nome
        try:
            corretora = corretora.replace(" ","_")
            rowid = GetRowId(BolsaOuCripto, corretora)
            self.ModifyDB("DELETE FROM Corretoras WHERE rowid = "+str(rowid))
            self.ModifyDB("VACUUM")

            # Delete all Tables que contêm "Corretora_BolsaOuCripto"
            retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
            AllTables = list(map(lambda x: x[0], retorno))
            Tables = list(filter(lambda x: x.find("¨"+corretora+"¨"+BolsaOuCripto)>-1,AllTables))
            AtivosDeletados = list(filter(lambda x: x.find("OPs¨")>-1 and x.find("¨Bolsa¨Bruto")>-1, Tables))
            AtivosDeletados = list(map(lambda x: x.replace("¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto","").replace("OPs¨",""), AtivosDeletados))
            for table in Tables:
                self.ModifyDB("DROP TABLE "+table)

            retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
            AllTables = list(map(lambda x: x[0], retorno))
            for ativo in AtivosDeletados:
                if not ativo in AllTables:
                    self.ModifyDB("DELETE FROM Bolsa WHERE Ativo = (?)",[(ativo)])
                    self.ModifyDB("VACUUM")
                    self.ModifyDB("DELETE FROM Cotações WHERE Ativo = (?)",[(ativo)])
                    self.ModifyDB("VACUUM")
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        return True

    def _RowIdDaOperacaoNaPosicao(self, TableNameBruto, Item):
        # Posição no Bruto (0 = primeira linha, ordem de rowid)
        # para rowid real; None se a posição não existe, para o
        # chamador abortar em vez de alterar outra operação.
        retorno, _ = self.GetDataDB(
            "SELECT rowid FROM "+TableNameBruto+" ORDER BY rowid")
        rowids = [row[0] for row in retorno]
        if not 0 <= Item < len(rowids):
            logger.warning(
                "AlterOperacao abortado: posição %s fora do "
                "Bruto com %s linhas (%s)",
                Item, len(rowids), TableNameBruto)
            return None
        return rowids[Item]

    def _RowIdsDasLinhasSelecionadas(self, TableNameBruto, Items,
                                     table_data, BolsaOuCripto):
        # A posição da linha na tela não identifica a operação:
        # a tabela de registros é o Bruto invertido, no modo
        # DTeST é ST+DT concatenado e invertido, e um buraco nos
        # rowids quebra len(table_data)-índice. Resolver pelo
        # conteúdo da linha selecionada (table_data[Item]),
        # casando com a linha do Bruto no mesmo formato que
        # GetAllOperacoes devolve. Sem casamento, abortar sem
        # apagar nada em vez de apagar outra operação.
        if any(not 0 <= Item < len(table_data) for Item in Items):
            logger.warning(
                "DeleteOperacao abortado: índice selecionado fora "
                "da tabela (%s de %s linhas, %s)",
                Items, len(table_data), TableNameBruto)
            return None
        retorno, _ = self.GetDataDB(
            "SELECT rowid, * FROM "+TableNameBruto+" ORDER BY rowid")
        linhas = []
        for row in retorno:
            bruto = row[1:]
            if BolsaOuCripto == "Bolsa":
                exibida = tuple(bruto[:8])
            elif BolsaOuCripto == "DepSaq":
                exibida = tuple(bruto)
            else:
                exibida = (bruto[1],
                           bruto[3]+"/"+bruto[4] if bruto[4] != ''
                           else bruto[3],
                           bruto[2], bruto[5], bruto[6], bruto[7],
                           bruto[8], bruto[9], bruto[0])
            linhas.append((row[0], exibida))
        rowids = []
        for Item in Items:
            alvo = list(table_data[Item])
            # No modo DTeST a observação ganha prefixo DT;/ST;
            if isinstance(alvo[-1], str):
                for prefixo in ("DT; ", "ST; "):
                    if alvo[-1].startswith(prefixo):
                        alvo[-1] = alvo[-1][len(prefixo):]
            alvo = tuple(alvo)
            # A observação não identifica a operação (pode vir
            # com prefixo DT;/ST; ou divergir entre tela e
            # Bruto): casar sem a última coluna. Em DepSaq a
            # última coluna é o valor, então casar a linha toda.
            if BolsaOuCripto == "DepSaq":
                candidatos = [rowid for rowid, exibida in linhas
                              if exibida == alvo]
            else:
                candidatos = [rowid for rowid, exibida in linhas
                              if exibida[:-1] == alvo[:-1]]
            if not candidatos:
                logger.warning(
                    "DeleteOperacao abortado: linha selecionada "
                    "não encontrada no Bruto (%s, %s)",
                    alvo, TableNameBruto)
                return None
            # Linhas idênticas: a n-ésima ocorrência na tela
            # (de cima para baixo) é a n-ésima de trás para
            # frente no Bruto, pois a tela é invertida.
            if BolsaOuCripto == "DepSaq":
                ocorrencia = sum(
                    1 for linha in table_data[:Item+1]
                    if tuple(linha) == tuple(table_data[Item]))
            else:
                ocorrencia = sum(
                    1 for linha in table_data[:Item+1]
                    if tuple(linha)[:-1]
                    == tuple(table_data[Item])[:-1])
            rowids.append(candidatos[::-1][
                min(ocorrencia, len(candidatos)) - 1])
        return rowids

    def DeleteOperacao(self, Items, table_data, Corretora: str, BolsaOuCripto: str, ativo: str | None = None):
        need_CalcularTributacao = False
        if BolsaOuCripto == "Bolsa":
            # Delete linha
            if ativo is None:
                return False, need_CalcularTributacao
            TableName = str('OPs¨'+
                        ativo +
                        '¨'+Corretora+
                        '¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'
            TableNameDT = TableName+'¨DT'
            TableNameST = TableName+'¨ST'
            Items = self._RowIdsDasLinhasSelecionadas(
                TableNameBruto, Items, table_data, BolsaOuCripto)
            if Items is None:
                return False, need_CalcularTributacao

            for Item in Items:
                self.ModifyDB("DELETE FROM "+TableNameBruto+" WHERE rowid = "+str(Item))

            # Verificar: Se Table vazia, DROP Table, senão: Vacuum
            retornoBruto, _ = self.GetDataDB("SELECT * FROM "+TableNameBruto)
            if len(retornoBruto)>0:
                self.ModifyDB("VACUUM")
                # Separar DT e ST se não for FII. Se for FII fazer só pra DT
                if 'Fundos Imobiliários' != self.GetSubtipoDeAtivoDeAtivo(ativo):
                    self.SepararDTeST(TableName, AcabouDeAdd = False)
                    # Calcular todas as células automatizadas e fazer update pra cada célula
                    self.CalcularCelsAutomatizadas(TableNameDT)
                    self.CalcularCelsAutomatizadas(TableNameST)
                else:
                    self.CopiarBrutoPraDT(ativo)
                    # Calcular todas as células automatizadas e fazer update pra cada célula
                    self.CalcularCelsAutomatizadas(TableNameDT)
                
                need_CalcularTributacao = True
                
                return True, need_CalcularTributacao
            else:
                self.ModifyDB("DROP TABLE "+TableNameBruto)
                self.ModifyDB("DROP TABLE "+TableNameST)
                self.ModifyDB("DROP TABLE "+TableNameDT)
                retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
                ativos = list(map(lambda x: x[0], retorno))
                ativos = list(filter(lambda x: x.find(ativo)>-1,ativos))
                if not len(ativos)>0:
                    self.ModifyDB("DELETE FROM Bolsa WHERE Ativo = (?)",[(ativo)])
                    self.ModifyDB("VACUUM")
                    self.ModifyDB("DELETE FROM Cotações WHERE Ativo = (?)",[(ativo)])
                    self.ModifyDB("VACUUM")
                return True, need_CalcularTributacao

        elif BolsaOuCripto == "Cripto":
            # Delete linha
            TableName = str('OPs¨'+Corretora+
                            '¨'+BolsaOuCripto)
            TableNameBruto = TableName+'¨Bruto'
            Items = self._RowIdsDasLinhasSelecionadas(
                TableNameBruto, Items, table_data, BolsaOuCripto)
            if Items is None:
                return False, need_CalcularTributacao

            for Item in Items:
                self.ModifyDB("DELETE FROM "+TableNameBruto+" WHERE rowid = "+str(Item))

            # Verificar: Se Table não vazia: Vacuum
            retornoBruto, _ = self.GetDataDB("SELECT * FROM "+TableNameBruto)
            if len(retornoBruto)>0: self.ModifyDB("VACUUM")
            self.CalcularCelsAutomatizadas_CriptoRefinado(TableName)
            self.UpdateContaCorrente_Cripto(Corretora)
            need_CalcularTributacao = True
            
        return True, need_CalcularTributacao

    def DeleteDepositoOuSaque(self, BolsaOuCripto, Corretora, Items, data_24_1):
        # Delete linha: a tabela mostra DepSaq invertido (mais
        # recente primeiro), então resolver o rowid real de cada
        # linha selecionada, como em DeleteOperacao.
        TableName = "¨"+Corretora.replace(" ","_")+'¨'+BolsaOuCripto+"¨DepSaq"
        Items = self._RowIdsDasLinhasSelecionadas(
            TableName, Items, data_24_1, "DepSaq")
        if Items is None:
            return False

        Table, _ = self.GetDataDB("SELECT * FROM "+TableName)
        if Table:
            for Item in Items: self.ModifyDB("DELETE FROM "+TableName+" WHERE rowid = "+str(Item))
            # Se Table com conteúdo: Vacuum
            retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
            if len(retorno)>0: self.ModifyDB("VACUUM")
            return True
        return False

    #%% Gets

    def GetBancos(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Bancos")
        bancos = list(map(lambda x: x[0], retorno))
        bancos = list(map(lambda x: x[0].replace("_"," "), retorno))
        bancos = list(map(lambda x: x[0].replace("¨",""), retorno))
        return bancos

    def GetAllCorretoras(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras")
        corretoras = list(map(lambda x: x[0], retorno))
        corretoras = list(filter(lambda x: "¨Bolsa" in x or "¨Cripto" in x, corretoras))
        corretoras = list(map(lambda Broker: Broker.replace("¨Bolsa",""), corretoras))
        corretoras = list(map(lambda Broker: Broker.replace("¨Cripto",""), corretoras))
        return corretoras

    def GetAllCorretoras_ComBolsaOuCripto(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras")
        corretoras = list(map(lambda x: x[0], retorno))
        corretorasBolsa = list(filter(lambda x: "¨Bolsa" in x, corretoras))
        corretorasCripto = list(filter(lambda x: "¨Cripto" in x, corretoras))
        return corretorasBolsa, corretorasCripto

    def GetCorretoras(self, BolsaOuCripto: str):
        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras")
        corretoras = list(map(lambda x: x[0], retorno))
        if BolsaOuCripto == "Bolsa":
            corretoras = list(filter(lambda x: "¨Bolsa" in x, corretoras))
            corretoras = list(map(lambda Broker: Broker.replace("¨Bolsa",""), corretoras))
        else:
            corretoras = list(filter(lambda x: "¨Cripto" in x, corretoras))
            corretoras = list(map(lambda Broker: Broker.replace("¨Cripto",""), corretoras))
        corretoras = list(map(lambda x: x.replace("_"," "), corretoras))
        return corretoras

    def GetAtivos(self, corretora, BolsaOuCripto):
        corretora = corretora.replace(" ","_")
        Ativos = []

        if BolsaOuCripto == "Bolsa":
            tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
            tabelas = list(map(lambda x: x[0], tabelas))
            tabelas = list(filter(lambda x: x.find("¨"+corretora+'¨'+BolsaOuCripto)>-1, tabelas))
            Ativos = list(filter(lambda x: not "¨ST" in x, tabelas))
            Ativos = list(filter(lambda x: not "¨DT" in x, Ativos))
            Ativos = list(filter(lambda x: not "¨DepSaq" in x, Ativos))
            Ativos = list(map(lambda x: x.replace('¨'+corretora+'¨'+BolsaOuCripto+'¨Bruto',''), Ativos))
            Ativos = list(map(lambda x: x.replace('OPs¨',''), Ativos))

        elif BolsaOuCripto == "Cripto":
            try:
                if len(corretora)>0:
                    TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                    _, description = self.GetDataDB("SELECT * FROM "+TableName)
                    headers = list(map(lambda x: x[0], description))[13:]
                    for idx, head in enumerate(headers):
                        if (idx+1) % 5 == 0:
                            Ativos.append(head.replace("PreçoMédioDe¨",""))
                else:
                    Ativos = []
            except (TypeError, AttributeError) as e:
                logger.debug("GetAtivos Cripto sem tabela Refinado em %s: %s", corretora, e)
                Ativos = []
        Ativos = list(map(lambda x: x.replace("_"," "), Ativos))
        return sorted(Ativos)

    def GetAllAtivos(self):
        Ativos = []
        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        corretorasBolsa = list(map(lambda corretora: corretora.replace("¨Bolsa",""), corretorasBolsa))
        corretorasCripto = list(map(lambda corretora: corretora.replace("¨Cripto",""), corretorasCripto))
        for corretora in corretorasBolsa:
            Ativos.extend(self.GetAtivos(corretora, "Bolsa"))
        for corretora in corretorasCripto:
            Ativos.extend(self.GetAtivos(corretora, "Cripto"))
        Ativos = list(set(Ativos))
        return sorted(Ativos)

    def GetAllAtivos_Cripto(self):
        Ativos = []
        _, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        corretorasCripto = list(map(lambda corretora: corretora.replace("¨Cripto",""), corretorasCripto))
        for corretora in corretorasCripto:
            try: Ativos.extend(self.GetAtivos(corretora, "Cripto"))
            except Exception as e:
                logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        Ativos = list(set(Ativos))
        return sorted(Ativos)

    def GetAllAtivosPorCorretora_Cripto(self, corretora):
        AtivosEstoque = []
        Ativos = []

        _, description = self.GetDataDB("SELECT * FROM OPs¨" + corretora + "¨Cripto¨Refinado")
        headers = list(map(lambda x: x[0], description))

        for col in headers:
            if "EstoqueDe¨" in col:
                Ativos.append(col.replace("EstoqueDe¨",""))
        Ativos = sorted(Ativos)
        for ativo in Ativos:
            AtivosEstoque.append((ativo, self.GetEstoque("Cripto", corretora, ativo)))
        return AtivosEstoque

    def GetAllAtivos_Bolsa(self):
        Ativos = []
        corretorasBolsa, _ = self.GetAllCorretoras_ComBolsaOuCripto()
        corretorasBolsa = list(map(lambda corretora: corretora.replace("¨Bolsa",""), corretorasBolsa))
        for corretora in corretorasBolsa:
            try: Ativos.extend(self.GetAtivos(corretora, "Bolsa"))
            except Exception as e:
                logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        Ativos = list(set(Ativos))
        return Ativos

    def GetAllAtivosPorTipoDeAtivo_Bolsa(self, TipoDeAtivo):
        Ativos = []
        Volume = []

        corretorasBolsa, _ = self.GetAllCorretoras_ComBolsaOuCripto()
        corretorasBolsa = list(map(lambda corretora: corretora.replace("¨Bolsa",""), corretorasBolsa))

        retorno, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?)",[(TipoDeAtivo)])
        Ativos = list(map(lambda x: x[0], retorno))
        for ativo in Ativos:
            estoque_ativo = 0
            for corretora in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨Bolsa¨Bruto")
                    estoque_ativo += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretora, e)
            cotacao_ativo = self.GetCustoAtivo(ativo, "Bolsa")
            Volume.append(estoque_ativo * cotacao_ativo)

        # Ordenar BDR
        ParaOrdenar = []
        for i, ativo in enumerate(Ativos):
            if Volume[i] > 0: ParaOrdenar.append((ativo, Volume[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Ativos = list(map(lambda tup: tup[0], Ordenado))
        Volume = list(map(lambda tup: tup[1], Ordenado))

        return Ativos, Volume

    def GetTiposDeAtivo(self):
        retorno, _ = self.GetDataDB("SELECT * FROM TiposDeAtivo")
        TiposDeATivo = list(map(lambda x: x[0], retorno))
        return TiposDeATivo

    def GetSubtiposDeAtivo(self, TipoDeAtivo):
        retorno, _ = self.GetDataDB("SELECT * FROM SubtiposDeAtivo")
        retorno = list(filter(lambda x: str(x).find(TipoDeAtivo)>-1, retorno))
        subtipos = list(map(lambda x: x[1], retorno))
        return subtipos

    def GetSetoresDeAtivo(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Setores")
        Setores = list(map(lambda x: x[0], retorno))
        return Setores

    def GetSetorDeAtivo(self, ativo):
        retorno, _ = self.GetDataDB("SELECT * FROM Bolsa")
        Setor = ''
        if len(retorno)>0:
            Setor = list(filter(lambda x: str(x).find(ativo)>-1, retorno))
            if len(Setor) > 0: Setor = Setor[0][3]
            else: Setor = ''
        return Setor

    def GetTipoDeAtivoDeAtivo(self, ativo):
        retorno, _ = self.GetDataDB("SELECT * FROM Bolsa")
        TipoDeAtivo = ''
        if len(retorno)>0:
            TipoDeAtivo = list(filter(lambda x: str(x).find(ativo)>-1, retorno))
            if len(TipoDeAtivo) > 0: TipoDeAtivo = TipoDeAtivo[0][1]
            else: TipoDeAtivo = ''
        return TipoDeAtivo

    def GetSubtipoDeAtivoDeAtivo(self, ativo):
        retorno, _ = self.GetDataDB("SELECT * FROM Bolsa")
        SubtipoDeAtivo = ''
        if len(retorno)>0:
            SubtipoDeAtivo = list(filter(lambda x: str(x).find(ativo)>-1, retorno))
            if len(SubtipoDeAtivo) > 0: SubtipoDeAtivo = SubtipoDeAtivo[0][2]
            else: SubtipoDeAtivo = ''
        return SubtipoDeAtivo

    def GetAtivosDaTabelaBolsa(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Bolsa")
        Ativos = []
        if len(retorno)>0:
            Ativos = list(map(lambda x: x[0], retorno))
        return Ativos

    def GetCustosDasOperacoes(self, ativo: str, corretora: str, BolsaOuCripto: str):
        CustoDaOperacao = 0
        ativo = ativo.replace(" ","_")
        corretora = corretora.replace(" ","_")

        if BolsaOuCripto == "Bolsa" and len(ativo)>0:
            try:
                retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                Corretagem = retorno[-1][4]
                TaxaB3 = retorno[-1][6]
                CustoDaOperacao = Corretagem + TaxaB3
                if CustoDaOperacao == "NULL":
                    CustoDaOperacao = 0
            except (IndexError, TypeError, ValueError) as e:
                logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                CustoDaOperacao = 0
        return CustoDaOperacao

    def GetCustoDeOperacao(self, BolsaOuCripto: str, corretora: str, ativo: str, idx_operação = -1): # Alguém vai precisar disso?
        CustoDaOperacao = 0
        if BolsaOuCripto == "Cripto":
            TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
            retorno, description = self.GetDataDB("SELECT * FROM "+TableName)
            # (O custo da operação é a taxa em currency) Pra saber a taxa da operação em currency, deve-se:
                # 1) pego o valor da taxa
                # 2) pego a moeda da taxa
                # 3) acho o preço médio da operação da moeda da taxa
                # 4) taxa em currency = valor da taxa * preço médio da moeda da taxa
            ValorDaTaxa = retorno[idx_operação][8]
            MoedaDaTaxa = retorno[idx_operação][9]
            headers = list(map(lambda x: x[0], description))
            idxCol_PM_MoedaDaTaxa = headers.index("PreçoMédioDe¨"+ativo)
            PrecoMedioDaMoedaDaTaxa = retorno[idx_operação][idxCol_PM_MoedaDaTaxa]
            CustoDaOperacao = ValorDaTaxa * PrecoMedioDaMoedaDaTaxa
        return CustoDaOperacao

    def GetEstoque(self, BolsaOuCripto: str, corretora: str, ativo: str):
        estoque = 0.
        ativo = ativo.replace(" ","_")
        corretora = corretora.replace(" ","_")

        if BolsaOuCripto == "Bolsa":
            if len(ativo)>0 and len(corretora)>0:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨Bolsa¨Bruto")
                    estoque = retorno[-1][8]
                    if estoque == "NULL":
                        estoque = 0.
                except (IndexError, TypeError, ValueError) as e:
                    logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                    estoque = 0.

        elif BolsaOuCripto == "Cripto":
            try:
                retorno, description = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨Cripto¨Refinado")
                headers = list(map(lambda x: x[0], description))
                for col in ("EstoqueDe¨"+ativo, "HoldDe¨"+ativo, "StakeDe¨"+ativo):
                    if col not in headers:
                        return 0.
                estoque = 0.
                estoque += retorno[-1][headers.index("EstoqueDe¨"+ativo)]
                estoque += retorno[-1][headers.index("HoldDe¨"+ativo)]
                estoque += retorno[-1][headers.index("StakeDe¨"+ativo)]
            except Exception as e:
                logger.error(e, traceback.format_exception(None, e, e.__traceback__))
        return estoque

    def GetEstoqueAtivo(self, ativo: str, BolsaOuCripto: str):
        estoque = 0.
        ativo = ativo.replace(" ","_")

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()

        if BolsaOuCripto == "Bolsa":
            for corretoraBolsa in corretorasBolsa:
                retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretoraBolsa+"¨Bruto")
                try:
                    if retorno[-1][8] != "NULL":
                        estoque += retorno[-1][8]
                except Exception as e:
                    logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")

        elif BolsaOuCripto == "Cripto":
            for corretoraCripto in corretorasCripto:
                retorno, description = self.GetDataDB("SELECT * FROM OPs¨"+corretoraCripto+"¨Refinado")
                headers = list(map(lambda x: x[0], description))
                try:
                    column = headers.index("EstoqueDe¨"+ativo)
                    if retorno[-1][column] != "NULL":
                        estoque += retorno[-1][column] # Trade
                    # column = headers.index("HoldDe¨"+ativo)
                    if retorno[-1][column+1] != "NULL":
                        estoque += retorno[-1][column+1] # Hold
                    # column = headers.index("StakeDe¨"+ativo)
                    if retorno[-1][column+2] != "NULL":
                        estoque += retorno[-1][column+2] # Stake
                except Exception as e:
                    logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        return estoque

    def GetCusto(self, ativo: str, corretora: str, BolsaOuCripto: str):
        custo = 0.
        ativo = ativo.replace(" ","_")
        corretora = corretora.replace(" ","_")

        if BolsaOuCripto == "Bolsa":
            if len(ativo)>0 and len(corretora)>0:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                    custo = retorno[-1][10]
                except (IndexError, TypeError, ValueError) as e:
                    logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                    custo = 0.

        elif BolsaOuCripto == "Cripto":
            try:
                TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                retorno, description = self.GetDataDB("SELECT * FROM "+TableName)
                headers = list(map(lambda x: x[0], description))
                column = headers.index("CustoDe¨"+ativo)
                custo = retorno[-1][column]
            except (IndexError, TypeError, ValueError) as e:
                logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                custo = 0.
        return custo

    def GetCustoAtivo(self, ativo: str, BolsaOuCripto: str): # É a soma do custo do ativo em todas as corretoras
        custo = 0.
        ativo = ativo.replace(" ","_")
        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        if BolsaOuCripto == "Bolsa":
            for corretora in corretorasBolsa:
                corretora = corretora.replace("¨Bolsa","")
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                    custo += retorno[-1][10]
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretora, e)

        elif BolsaOuCripto == "Cripto":
            for corretora in corretorasCripto:
                corretora = corretora.replace("¨Cripto","")
                try:
                    TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                    retorno, description = self.GetDataDB("SELECT * FROM "+TableName)
                    headers = list(map(lambda x: x[0], description))
                    column = headers.index("CustoDe¨"+ativo)
                    custo += retorno[-1][column]
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretora, e)
        return custo

    def GetPrecoMedio(self, ativo: str, corretora: str, BolsaOuCripto: str):
        PM = 1.
        ativo = ativo.replace(" ","_")
        corretora = corretora.replace(" ","_")

        if BolsaOuCripto == "Bolsa":
            if len(ativo)>0 and len(corretora)>0:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                    PM = retorno[-1][11]
                except (IndexError, TypeError, ValueError) as e:
                    logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                    PM = 0.

        elif BolsaOuCripto == "Cripto":
            try:
                TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                retorno, description = self.GetDataDB("SELECT * FROM "+TableName)
                headers = list(map(lambda x: x[0], description))
                column = headers.index("PreçoMédioDe¨"+ativo)
                PM = retorno[-1][column]
            except (IndexError, TypeError, ValueError) as e:
                logger.debug("Sem dados para %s em %s (%s): %s", ativo, corretora, BolsaOuCripto, e)
                PM = 0.
        return PM

    def GetAllOperacoes(self, BolsaOuCripto: str, corretora: str | None, ativo: str | None, DTeST: str):
        # ativo=None e o chamador cripto (operacoes por corretora,
        # sem ativo); corretora=None equivale a nenhuma corretora.
        corretora = (corretora or "").replace(" ","_")
        ativo = (ativo or "").replace(" ","_")
        retorno = []
        if BolsaOuCripto == "Bolsa":
            try:
                if len(ativo)>0:
                    if DTeST in ("Bruto", ""):
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                        retorno = []
                        for row in retornoAux: retorno.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
                    elif DTeST == "DTeST":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨ST")
                        retorno = []
                        for row in retornoAux: retorno.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6],"ST; "+row[7]))
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨DT")
                        for row in retornoAux: retorno.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6],"DT; "+row[7]))
                    elif DTeST == "DT":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨DT")
                        retorno = []
                        for row in retornoAux: retorno.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
                    elif DTeST == "ST":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨ST")
                        retorno = []
                        for row in retornoAux: retorno.append((row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
                    if not len(retorno)>0: retorno = [('00-00-0000 00:00:00','VAZIO','0','0','0','0','0',' ')]
                else: retorno = [('00-00-0000 00:00:00','VAZIO','0','0','0','0','0',' ')]
                return retorno
            except Exception as e:
                logger.warning("GetAllOperacoes Bolsa falhou (%s em %s): %s", ativo, corretora, e)
                return [('00-00-0000 00:00:00','VAZIO','0','0','0','0','0',' ')]

        elif BolsaOuCripto == "Cripto":
            try:
                if len(corretora)>0:
                    if DTeST in ("Bruto", ""):
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                        retorno = []
                        for row in retornoAux:
                            retorno.append((row[1], # Data
                                            row[3]+"/"+row[4] if row[4] != '' else row[3], # Par
                                            row[2], # Tipo
                                            row[5], # Preço
                                            row[6], # Quantidade
                                            row[7], # Taxa
                                            row[8], # Moeda da taxa
                                            row[9], # Conversão
                                            row[0])) # Observação
                    elif DTeST == "DTeST":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨DT")
                        retorno = []
                        for row in retornoAux:
                            retorno.append((row[2], # Data
                                            row[4]+"/"+row[5], # Par
                                            row[3], # Tipo
                                            row[6], # Preço
                                            row[7], # Quantidade
                                            row[8], # Taxa
                                            row[9], # Moeda da taxa
                                            row[10], # Conversão
                                            "DT; "+row[0])) # Observação
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨ST")
                        retorno = []
                        for row in retornoAux:
                            retorno.append((row[2], # Data
                                            row[4]+"/"+row[5], # Par
                                            row[3], # Tipo
                                            row[6], # Preço
                                            row[7], # Quantidade
                                            row[8], # Taxa
                                            row[9], # Moeda da taxa
                                            row[10], # Conversão
                                            "ST; "+row[0])) # Observação
                    elif DTeST == "DT":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨DT")
                        retorno = []
                        for row in retornoAux:
                            retorno.append((row[2], # Data
                                            row[4]+"/"+row[5], # Par
                                            row[3], # Tipo
                                            row[6], # Preço
                                            row[7], # Quantidade
                                            row[8], # Taxa
                                            row[9], # Moeda da taxa
                                            row[10], # Conversão
                                            row[0])) # Observação
                    elif DTeST == "ST":
                        retornoAux, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨ST")
                        retorno = []
                        for row in retornoAux:
                            retorno.append((row[2], # Data
                                            row[4]+"/"+row[5], # Par
                                            row[3], # Tipo
                                            row[6], # Preço
                                            row[7], # Quantidade
                                            row[8], # Taxa
                                            row[9], # Moeda da taxa
                                            row[10], # Conversão
                                            row[0])) # Observação
                    if not len(retorno)>0: retorno = [('00-00-0000 00:00:00','VAZIO','VAZIO','0','0','0','VAZIO','0',' ')]
                else:
                    retorno = [('00-00-0000 00:00:00','VAZIO','VAZIO','0','0','0','VAZIO','0',' ')]
                return retorno
            except Exception as e:
                return [('00-00-0000 00:00:00','erro','VAZIO','0','0','0','VAZIO','0',' ')]

    def GetImpostoDevidoDeDTUltimoMes(self):
        retorno = []
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-2])
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-2])
        if len(retorno) > 0: return sum(retorno)
        else: return 0

    def GetResultadoLiquidoUltimoMes(self):
        retorno = []
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-1])
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-1])
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-1])
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0: retorno.append(aux[-1][-1])
        if len(retorno) > 0: return sum(retorno)
        else: return 0

    def GetResultadoGeralLiquido(self):
        retorno = []
        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0:
            for row in aux:
                retorno.append(row[1])
                retorno.append(-row[6])

        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0:
            for row in aux:
                retorno.append(row[1])
                retorno.append(-row[6])

        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0:
            for row in aux:
                retorno.append(row[1])
                retorno.append(-row[6])

        aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
        if len(aux) > 0:
            for row in aux:
                retorno.append(row[1])
                retorno.append(-row[6])

        if len(retorno) > 0:
            return round(sum(retorno),2)
        else:
            return 0

    def GetMoedasFiat(self):
        MoedasFiat = []
        retorno, _ = self.GetDataDB("SELECT * FROM MoedasFiat")
        MoedasFiat = list(map(lambda x: x[0], retorno))
        return MoedasFiat

    def GetAllTributacoes(self, DTeST_51, CriptoeB3_51):
        retorno = []
        if 'ST' in DTeST_51:
            if 'B3' in CriptoeB3_51:
                aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
                if len(aux) > 0:
                    if DTeST_51 != "DTeST": # Tamanho 8: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Alíquota', 'Lucro mínimo taxável', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[4], row[5], row[1], row[2], row[3]))
                    else: # Tamanho 6: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[1], row[2], row[3]))
                    retorno.append(aux2)
            if 'Cripto' in CriptoeB3_51:
                aux, _ = self.GetDataDB("SELECT * FROM TributaçãoSTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
                if len(aux) > 0:
                    if DTeST_51 != "DTeST": # Tamanho 8: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Alíquota', 'Lucro mínimo taxável', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[4], row[5], row[1], row[2], row[3]))
                    else: # Tamanho 6: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[1], row[2], row[3]))
                    retorno.append(aux2)
        if 'DT' in DTeST_51:
            if 'B3' in CriptoeB3_51:
                aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTBolsa") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
                if len(aux) > 0:
                    if DTeST_51 != "DTeST": # Tamanho 8: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Alíquota', 'Lucro mínimo taxável', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[4], row[5], row[1], row[2], row[3]))
                    else: # Tamanho 6: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[1], row[2], row[3]))
                    retorno.append(aux2)
            if 'Cripto' in CriptoeB3_51:
                aux, _ = self.GetDataDB("SELECT * FROM TributaçãoDTCripto") # 'Mês/Ano', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final', 'Alíquota', 'Lucro mínimo taxável', 'Imposto devido', 'Resultado líquido'
                if len(aux) > 0:
                    if DTeST_51 != "DTeST": # Tamanho 8: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Alíquota', 'Lucro mínimo taxável', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[4], row[5], row[1], row[2], row[3]))
                    else: # Tamanho 6: 'Mês/Ano', 'Resultado líquido', 'Imposto devido', 'Resultado bruto', 'Prejuízo acumulado', 'Resultado final'
                        aux2 = []
                        for row in aux: aux2.append((row[0], row[7], row[6], row[1], row[2], row[3]))
                    retorno.append(aux2)
        if len(retorno) > 0:
            retornoAux = retorno
            retorno = retornoAux[0]
            # Somar as colunas das linhas que têm o mesmo indice
            for i, table in enumerate(retornoAux):
                if i == 0:pass
                else:
                    if len(table[0]) == 8:
                        for j, row in enumerate(table):
                            C0 = retorno[j][0]
                            C1 = retorno[j][1] + row[1]
                            C2 = retorno[j][2] + row[2]
                            C3 = retorno[j][3]
                            C4 = retorno[j][4]
                            C5 = retorno[j][5] + row[5]
                            C6 = retorno[j][6] + row[6]
                            C7 = retorno[j][7] + row[7]
                            retorno[j] = (C0,C1,C2,C3,C4,C5,C6,C7)
                    elif len(table[0]) == 6:
                        for j, row in enumerate(table):
                            C0 = retorno[j][0]
                            C1 = retorno[j][1] + row[1]
                            C2 = retorno[j][2] + row[2]
                            C3 = retorno[j][3] + row[3]
                            C4 = retorno[j][4] + row[4]
                            C5 = retorno[j][5] + row[5]
                            retorno[j] = (C0,C1,C2,C3,C4,C5)
            return retorno
        else:
            if DTeST_51 != "DTeST": # Tamanho 8
                return [(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),0,0,0,0,0,0,0)]
            return [(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),0,0,0,0,0)] # Tamanho 6

    def GetModoCotacao(self, ativo: str):
        ativo = ativo.replace(" ","_")
        Modo = 'Manual'
        try:
            ativo = ativo.replace(" ","_")
            retorno, _ = self.GetDataDB("SELECT Modo FROM Cotações WHERE Ativo = (?)",[(ativo)])
            Modo = retorno[0][0]
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: return Modo

    def GetUserCoinCurrency(self, LoggedIn: bool = True):
        if not LoggedIn: return ''
        retorno, _ = self.GetDataDB("SELECT MoedaCorrente FROM Perfil")
        # Sem linha de Perfil (sem conexão ou banco sem a tabela):
        # moeda vazia com warning, em vez de IndexError com traceback
        # no chamador (ex.: UpdatePatrimonioRendimento deslogado).
        # O GetDataDB já loga ERROR quando falta conexão.
        if len(retorno) == 0:
            logger.warning(
                "GetUserCoinCurrency: nenhuma linha de Perfil; "
                "retornando moeda vazia")
            return ''
        MoedaCorrente = retorno[0][0]
        return MoedaCorrente

    def GetCorretoraCoinCurrency(self, BolsaOuCripto: str, corretora: str):
        corretora = corretora.replace(" ","_")
        Corretora = corretora + "¨" + BolsaOuCripto
        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras WHERE Corretora = (?)",[(Corretora)])
        MoedaCorrente = ''
        for row in retorno:
            MoedaCorrente = str(row[1])
        return MoedaCorrente

    def GetBancoCoinCurrency(self, banco):
        banco = banco.replace(" ","_")
        MoedaCorrente = ''
        retorno, _ = self.GetDataDB("SELECT MoedaCorrente FROM Bancos WHERE Banco = (?)",[("¨"+banco+"¨")])
        if len(retorno)>0: MoedaCorrente = retorno[0][0]
        return str(MoedaCorrente)

    def GetCotacao(self, ativo):
        if ativo == self.GetUserCoinCurrency(): return 1
        ativo = ativo.replace(" ","_")
        if ativo in ["BUSD", "USDT", "USDC", "USDP", "TUSD"]: ativo = "USD"
        cotacao = 0
        retorno, _ = self.GetDataDB("SELECT Cotação FROM Cotações WHERE Ativo = (?)",[(ativo)])
        if len(retorno)>0: cotacao = retorno[0][0]
        if cotacao == 0.: cotacao = -1
        return cotacao

    def GetPatrimonioTotalCorretora(self, corretora, BolsaOuCripto):
        corretora = corretora.replace(" ","_")
        Patrimonio = 0.
        if BolsaOuCripto == "Bolsa":
            try:
                # Pegar valor em conta-corrente
                Patrimonio = float(self.GetValorEmContaCorrente("Bolsa", corretora))
                # Para cada ativo faça:
                # Pegar estoque, multiplicar pela cotação atual, somar ao resultado
                ativos = self.GetAtivos(corretora, BolsaOuCripto)
                for ativo in ativos:
                    Estoque = float(self.GetEstoque(BolsaOuCripto, corretora, ativo))
                    Cotacao = self.GetCotacao(ativo)
                    if not (Cotacao > 0. and Estoque >= 0.): return -1
                    Patrimonio += Estoque*Cotacao
                    # Patrimonio -= self.GetCustosDasOperacoes(ativo,
                    #                                          corretora,
                    #                                          BolsaOuCripto,
                    #                                          )
            except Exception as e:
                logger.warning("GetPatrimonioTotalCorretora Bolsa falhou em %s: %s", corretora, e)
                Patrimonio = -2

        elif BolsaOuCripto == "Cripto":
            try:
                ativos = self.GetAtivos(corretora, BolsaOuCripto)
                for ativo in ativos:
                    Estoque = float(self.GetEstoque(BolsaOuCripto, corretora, ativo))
                    if ativo == self.GetUserCoinCurrency(): Cotacao = 1.
                    else: Cotacao = self.GetCotacao(ativo)
                    if Cotacao == -1: return -1
                    Patrimonio += Estoque*Cotacao
            except Exception as e:
                logger.warning("GetPatrimonioTotalCorretora Cripto falhou em %s: %s", corretora, e)
                Patrimonio = -2
        return round(Patrimonio, 2)

    def GetTotalInvestidoEmCorretora(self, corretora, BolsaOuCripto):
        corretora = corretora.replace(" ","_")
        Investido = 0

        if BolsaOuCripto == "Bolsa":
            retorno, _ = self.GetDataDB("SELECT * FROM ¨"+corretora+"¨"+BolsaOuCripto+"¨DepSaq")
            retorno = [x[1] for x in retorno]
            Investido = sum(retorno)
        elif BolsaOuCripto == "Cripto":
            # Soma todos os custos da última linha da tabela de ¨Refinado
            headers, _ = self.GetDataDB("PRAGMA table_info(OPs¨"+corretora+"¨"+BolsaOuCripto+"¨Refinado)")
            headers = list(map(lambda x: x[1],headers))
            idxs = list(filter(lambda x: x[1].find("CustoDe¨")>-1, enumerate(headers)))
            idxs = list(map(lambda x: x[0], idxs))
            conteudo, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨Refinado")
            for idx in idxs:
                Investido += conteudo[-1][idx]
        return Investido

    def GetAllContasCorrente(self):
        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        resposta = []
        self.SumContasCorrentes = 0
        for corretora in corretorasBolsa:
            corretora = corretora.replace("¨Bolsa","")
            valor = self.GetValorEmContaCorrente("Bolsa", corretora)
            resposta.append((corretora, valor))
            self.SumContasCorrentes += valor
        for corretora in corretorasCripto:
            corretora = corretora.replace("¨Cripto","")
            valor = self.GetValorEmContaCorrente("Cripto", corretora)
            resposta.append((corretora, valor))
            self.SumContasCorrentes += valor
        for banco in self.GetBancos():
            valor = self.GetValorEmContaCorrente_Banco(banco)
            currency = self.GetBancoCoinCurrency(banco)
            if currency != self.GetUserCoinCurrency():
                valor = valor*self.GetCotacao(currency)
            resposta.append((banco, round(valor,2)))
            self.SumContasCorrentes += valor
        return resposta

    def GetValorEmContaCorrente(self, BolsaOuCripto: str, corretora: str):
        corretora = corretora.replace(" ","_")
        valor = 0.

        retorno, _ = self.GetDataDB("SELECT * FROM Corretoras")
        for row in retorno:
            if corretora+"¨"+BolsaOuCripto in row[0]:
                # currency = row[1]
                valor = float(row[2])
                # if not currency == self.GetUserCoinCurrency():
                #     valor = valor*self.GetCotacao(currency)
        return round(valor, 2)

    def GetValorEmContaCorrente_Banco(self, Banco: str):
        Banco = Banco.replace(" ","_")
        retorno, _ = self.GetDataDB("SELECT * FROM Bancos")
        valor = 0.
        for row in retorno:
            if "¨"+Banco+"¨" in row[0]:
                valor = float(row[2])
        return round(valor, 2)

    def GetDataUltimaOPRegistrada(self, BolsaOuCripto: str, corretora: str):
        corretora = corretora.replace(" ","_")
        ativos = self.GetAtivos(BolsaOuCripto, corretora)
        folha = []
        for ativo in ativos: folha.append(self.GetAllOperacoes(BolsaOuCripto,
                                                               corretora,
                                                               ativo,
                                                               'Bruto',
                                                               ))
        datas = []
        for OPs in folha:
            for OP in OPs: datas.append(OP[0])
        if len(datas)>0: return max(datas)
        else: return "Não há nenhum registro"

    def GetDepositosESaques(self, BolsaOuCripto: str, corretora: str):
        retorno = 0
        corretora = corretora.replace(" ","_")
        if len(corretora)>0:
            retorno, _ = self.GetDataDB("SELECT * FROM ¨"+corretora+"¨"+BolsaOuCripto+"¨DepSaq")
            if len(retorno)>0: return retorno[::-1]
        return [(datetime.now().strftime('%Y-%m-%d %H:%M:%S'),0)]

    def GetUltimoDepositoOuSaqueRegistrado(self, BolsaOuCripto: str, corretora: str):
        valor = 0
        corretora = corretora.replace(" ","_")
        if len(corretora)>0:
            if BolsaOuCripto == "Bolsa":
                retorno, _ = self.GetDataDB("SELECT * FROM ¨"+corretora+"¨"+BolsaOuCripto+"¨DepSaq")
                valor = 0
                for row in retorno:
                    valor = float(row[1])
            elif BolsaOuCripto == "Cripto":
                # Pegar último depósito feito da tabela
                retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto")
                UserCoin = self.GetUserCoinCurrency()
                retorno = list(filter(lambda x: ("Depósito" in x[2] or "Saque" in x[2]) and x[3] == UserCoin, retorno))
                if len(retorno)>0:
                    Qqt = retorno[-1][6]
                    Conversão = retorno[-1][9]
                    Volume = Conversão * Qqt
                    valor = Volume
                    if retorno[-1][2] == "Saque": valor = -valor
        return valor

    def GetTaxaB3Per(self):
        retorno, _ = self.GetDataDB("SELECT TaxaB3Per FROM Perfil")
        retorno = retorno[0][0]
        return str(retorno)+'%'

    def GetCotacoesManuais(self):
        retorno, _ = self.GetDataDB("SELECT * FROM Cotações WHERE Modo=(?)",[("Manual")])
        ativos = []
        datas = []
        cotacoes = []
        for row in retorno:
            datas.append(row[1])
            ativos.append(row[2].replace("_"," "))
            cotacoes.append(row[3])
        AtivosDaBolsa = self.GetAtivosDaTabelaBolsa()
        ListOfTuples1 = []
        for idx, ativo in enumerate(ativos):
            if ativo in AtivosDaBolsa:
                ListOfTuples1.append((ativos[idx], datas[idx], cotacoes[idx]))
        ListOfTuples1 = sorted(ListOfTuples1, key=lambda x: x[0])

        ListOfTuples2 = []
        for idx, ativo in enumerate(ativos):
            if not ativo in AtivosDaBolsa:
                ListOfTuples2.append((ativos[idx], datas[idx], cotacoes[idx]))
        ListOfTuples2 = sorted(ListOfTuples2, key=lambda x: x[0])
        ListOfTuples = ListOfTuples1
        ListOfTuples.extend(ListOfTuples2)

        ativos = list(map(lambda x: x[0],ListOfTuples))
        datas = list(map(lambda x: x[1],ListOfTuples))
        cotacoes = list(map(lambda x: x[2],ListOfTuples))

        return ativos, datas, cotacoes

    @_com_thread_lock
    def GetEmailByUser(self, User):
        Email = ""
        try:
            currdir = os.getcwd() # Get current directory
            conn = sqlite3.connect(currdir+'\\Users.db')
            retorno = list(conn.execute("SELECT * FROM Usuários WHERE Usuário = (?)",[(User)]))
            for row in retorno:
                Email = row[1]
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            conn.close()
            return Email

    @_com_thread_lock
    def GetUserByEmail(self, Email):
        User = ""
        try:
            currdir = os.getcwd() # Get current directory
            conn = sqlite3.connect(currdir+'\\Users.db')
            retorno = list(conn.execute("SELECT * FROM Usuários WHERE Email = (?)",[(Email.lower())]))
            for row in retorno:
                User = row[0]
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            conn.close()
            return User

    @_com_thread_lock
    def GetPasswdByUser(self, User):
        Passwd = ""
        conn = None
        try:
            # O banco do usuário fica no Path registrado no Users.db,
            # que pode diferir do cwd (ex.: cofre/OneDrive/removível).
            # Abrir "<usuario>.db" relativo ao cwd criava um banco
            # vazio ali e quebrava com "no such table: Perfil".
            UserPath = self.GetUserPathByUserName(User)
            if UserPath is None:
                logger.warning(
                    "GetPasswdByUser: usuário %s sem registro no "
                    "Users.db", User)
                return Passwd
            db_path = UserPath+"\\"+User+".db"
            if not exists(db_path):
                logger.warning(
                    "GetPasswdByUser: arquivo do usuário %s não "
                    "encontrado no Path registrado", User)
                return Passwd
            conn = sqlite3.connect(db_path)
            retorno = list(conn.execute("SELECT * FROM Perfil WHERE Usuário = (?)", [(User)]))
            for row in retorno:
                Passwd = row[1]
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            if conn is not None: conn.close()
        return Passwd

    def GetMesesDeReserva(self):
        retorno, _ = self.GetDataDB("SELECT MesesDeReserva FROM Perfil")
        return retorno[0][0]

    def GetGastoMensal(self):
        retorno, _ = self.GetDataDB("SELECT GastoMensal FROM Perfil")
        return retorno[0][0]

    def GetMontanteNasCorretoras(self):
        Patrimonio = 0.
        try:
            corretoras = self.GetCorretoras("Bolsa")
            for corretora in corretoras:
                PatrimonioAux = self.GetPatrimonioTotalCorretora(corretora, "Bolsa")
                logger.debug(f"corretora: {corretora}, PatrimonioAux:{PatrimonioAux}")
                if PatrimonioAux == -1: return -2
                Patrimonio += PatrimonioAux
            corretoras = self.GetCorretoras("Cripto")
            for corretora in corretoras:
                PatrimonioAux = self.GetPatrimonioTotalCorretora(corretora, "Cripto")
                logger.debug(f"corretora: {corretora}, PatrimonioAux:{PatrimonioAux}")
                if PatrimonioAux == -1: return -2
                Patrimonio += PatrimonioAux
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
            return -1
        return round(Patrimonio, 2)

    def GetMontanteAplicado(self):
        # É a diferença entre a soma de todos os depósitos e a soma de todos os saques
        Soma = 0

        retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        tables = list(map(lambda x: x[0], retorno))
        tables = list(filter(lambda x: x.find("¨DepSaq")>-1, tables))
        for corretoraDepSaq in tables: # Para Bolsa
            retorno, _ = self.GetDataDB("SELECT * FROM "+corretoraDepSaq)
            valores = list(map(lambda x: x[1], retorno))
            Soma += sum(valores)
        retorno, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        tables = list(map(lambda x: x[0], retorno))
        tables = list(filter(lambda x: x.find("¨Cripto¨Refinado")>-1, tables))
        for corretoraCriptoRefinado in tables: # Para Criptomoedas
            retorno, _ = self.GetDataDB("SELECT * FROM "+corretoraCriptoRefinado)
            DepositoRows = list(filter(lambda x: x[3].find("Depósito")>-1, retorno))
            SaqueRows = list(filter(lambda x: x[3].find("Saque")>-1, retorno))
            depositos = list(map(lambda x: x[12], DepositoRows))
            Soma += sum(depositos)
            saques = list(map(lambda x: x[12], SaqueRows))
            Soma -= sum(saques)
            corretora = corretoraCriptoRefinado.replace("¨Cripto¨Refinado","").replace("OPs¨","")
            Soma -= self.GetValorEmContaCorrente("Cripto", corretora)
        return Soma

    def GetDataForAcoesENegocios(self): # Desenvolver
        Volume_Acoes = 0.
        Volume_Fundos = 0.

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ações e Negócios","Ações Nacionais"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Acoes = -1.
                    break
                Volume_Acoes += Estoque * Cotacao
            if Volume_Acoes == -1: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ações e Negócios","Fundos de investimentos: Ações e Negócios"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Fundos = -1.
                    break
                Volume_Fundos += Estoque * Cotacao
            if Volume_Fundos == -1.: break

        return Volume_Acoes, Volume_Fundos

    def GetDataForRealEstate(self): # Desenvolver
        Volume_Terras = 0.
        Volume_Predios = 0.
        Volume_Fundos = 0.

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Real Estate","Terrenos"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Terras = -1.
                    break
                Volume_Terras += Estoque * Cotacao
            if Volume_Terras == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Real Estate","Construções"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Predios = -1.
                    break
                Volume_Predios += Estoque * Cotacao
            if Volume_Predios == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Real Estate","Fundos Imobiliários"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Fundos = -1.
                    break
                Volume_Fundos += Estoque * Cotacao
            if Volume_Fundos == -1.: break

        return Volume_Terras, Volume_Predios, Volume_Fundos

    def GetDataForCaixa(self): # Desenvolver
        Volume_RF = 0.
        Volume_TD_TP = 0.
        Volume_PP = 0.
        Volume_COE = 0.
        Volume_Fundos = 0.

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Caixa","Renda Fixa"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_RF = -1.
                    break
                Volume_RF += Estoque * Cotacao
            if Volume_RF == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Caixa","Tesouro Direto e Títulos Públicos"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_TD_TP = -1.
                    break
                Volume_TD_TP += Estoque * Cotacao
            if Volume_TD_TP == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Caixa","Previdência Privada"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_PP = -1.
                    break
                Volume_PP += Estoque * Cotacao
            if Volume_PP == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Caixa","COE"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_COE = -1.
                    break
                Volume_COE += Estoque * Cotacao
            if Volume_COE == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Caixa","Fundos de Investimento: Renda Fixa"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Fundos = -1.
                    break
                Volume_Fundos += Estoque * Cotacao
            if Volume_Fundos == -1.: break

        return Volume_RF, Volume_TD_TP, Volume_PP, Volume_COE, Volume_Fundos

    def GetDataForAtivosInternacionais(self): # Desenvolver
        Volume_BDR = 0.
        Volume_Fundos = 0.

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ativos Internacionais","BDR"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_BDR = -1.
                    break
                Volume_BDR += Estoque * Cotacao
            if Volume_BDR == -1.: break

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ativos Internacionais","Fundos de Investimento: Ações Internacionais"])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                Compras, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Compra")])
                Compras = list(map(lambda x: x[0],Compras))
                Vendas, _ = self.GetDataDB("SELECT Qqt FROM "+TableName+" WHERE Tipo = (?)",[("Venda")])
                Vendas = list(map(lambda x: x[0],Vendas))
                Estoque = sum(Compras) - sum(Vendas)
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    Volume_Fundos = -1.
                    break
                Volume_Fundos += Estoque * Cotacao
            if Volume_Fundos == -1.: break

        return Volume_BDR, Volume_Fundos

    def GetDataForCriptomoedas(self):
        Volume_Top1 = 0.
        Volume_Top2 = 0.
        Volume_Top3 = 0.
        Volume_Outras = 0.

        # Pegar o estoque de cada moeda, independente da corretora

        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        TableNamesCriptoRefinado = list(filter(lambda x: x.find("¨Cripto¨Refinado")>-1 and x.find("OPs¨")>-1, Tabelas))
        Coins = []
        for TableName in TableNamesCriptoRefinado:
            retorno, _ = self.GetDataDB("SELECT ParEsquerdo, ParDireito FROM "+TableName)
            for i, pair in enumerate(retorno):
                Coins.extend(retorno[i])
        Coins = list(dict.fromkeys(Coins))
        Coins = list(filter(lambda x: not x=="" and not x==self.GetUserCoinCurrency(), Coins))

        Volume_Coins = []
        for coin in Coins:
            Volume = 0.
            for TableName in TableNamesCriptoRefinado:
                try:
                    retorno, _ = self.GetDataDB("SELECT EstoqueDe¨"+coin+" FROM "+TableName)
                    Estoque = retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT HoldDe¨"+coin+" FROM "+TableName)
                    Estoque += retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT StakeDe¨"+coin+" FROM "+TableName)
                    Estoque += retorno[-1][0]
                    Cotacao = self.GetCotacao(coin)
                    if Estoque < 0. or Cotacao <= 0.:
                        Volume = -1.
                        break
                    Volume += Estoque * Cotacao
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", coin, TableName, e)
            Volume_Coins.append((coin,Volume))
            if Volume == -1.:
                Volume_Coins = []
                break

        if len(Volume_Coins)>=1:
            Volume_Coins = sorted(Volume_Coins, key=lambda tup: tup[1], reverse=True)
            Volume_Top1 = round(Volume_Coins[0][1], 8)
        if len(Volume_Coins)>=2: Volume_Top2 = round(Volume_Coins[1][1], 8)
        if len(Volume_Coins)>=3: Volume_Top3 = round(Volume_Coins[2][1], 8)
        if len(Volume_Coins)>=4: Volume_Outras = round(sum([tup[1] for tup in Volume_Coins[3:]]), 8)

        return Volume_Top1, Volume_Top2, Volume_Top3, Volume_Outras

    def GetDataLabelsForCriptomoedas(self):
        Label_Top1 = ''
        Label_Top2 = ''
        Label_Top3 = ''

        # Pegar o estoque de cada moeda, independente da corretora

        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        TableNamesCriptoRefinado = list(filter(lambda x: x.find("¨Cripto¨Refinado")>-1 and x.find("OPs¨")>-1, Tabelas))
        Coins = []
        for TableName in TableNamesCriptoRefinado:
            retorno, _ = self.GetDataDB("SELECT ParEsquerdo, ParDireito FROM "+TableName)
            for i, pair in enumerate(retorno):
                Coins.extend(retorno[i])
        Coins = list(dict.fromkeys(Coins))
        Coins = list(filter(lambda x: not x=="" and not x==self.GetUserCoinCurrency(), Coins))

        Label_Coins = []
        for coin in Coins:
            Volume = 0.
            for TableName in TableNamesCriptoRefinado:
                try:
                    retorno, _ = self.GetDataDB("SELECT EstoqueDe¨"+coin+" FROM "+TableName)
                    Estoque = retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT HoldDe¨"+coin+" FROM "+TableName)
                    Estoque += retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT StakeDe¨"+coin+" FROM "+TableName)
                    Estoque += retorno[-1][0]
                    Cotacao = self.GetCotacao(coin)
                    if Estoque < 0. or Cotacao <= 0.:
                        Volume = -1.
                        break
                    Volume += Estoque * Cotacao
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", coin, TableName, e)
            Label_Coins.append((coin,Volume))
            if Volume == -1.:
                Label_Coins = []
                break

        if len(Label_Coins)>=1:
            Label_Coins = sorted(Label_Coins, key=lambda tup: tup[1])
            Label_Top1 = Label_Coins[-1][0]
        if len(Label_Coins)>=2: Label_Top2 = Label_Coins[-2][0]
        if len(Label_Coins)>=3: Label_Top3 = Label_Coins[-3][0]

        return Label_Top1, Label_Top2, Label_Top3

    def GetDetailedDataForCriptomoedas(self):
        Labels = []
        Volumes = []

        # Pegar o estoque de cada moeda, independente da corretora

        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        TableNamesCriptoRefinado = list(filter(lambda x: x.find("¨Cripto¨Refinado")>-1 and x.find("OPs¨")>-1, Tabelas))
        Coins = []
        for TableName in TableNamesCriptoRefinado:
            retorno, _ = self.GetDataDB("SELECT ParEsquerdo, ParDireito FROM "+TableName)
            for i, pair in enumerate(retorno):
                Coins.extend(retorno[i])
        Coins = list(dict.fromkeys(Coins))
        Coins = list(filter(lambda x: not x=="", Coins))

        Volume_Coins = []
        for coin in Coins:
            flag = 0.
            VolumeTrade = 0.
            VolumeHold = 0.
            VolumeStake = 0.
            for TableName in TableNamesCriptoRefinado:
                try:
                    retorno, _ = self.GetDataDB("SELECT EstoqueDe¨"+coin+" FROM "+TableName)
                    EstoqueTrade = retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT HoldDe¨"+coin+" FROM "+TableName)
                    EstoqueHold = retorno[-1][0]
                    retorno, _ = self.GetDataDB("SELECT StakeDe¨"+coin+" FROM "+TableName)
                    EstoqueStake = retorno[-1][0]
                    Cotacao = self.GetCotacao(coin)
                    if EstoqueTrade < 0. or EstoqueHold < 0. or EstoqueStake < 0. or Cotacao <= 0.:
                        flag = -1.
                        break
                    VolumeTrade += EstoqueTrade * Cotacao
                    VolumeHold += EstoqueHold * Cotacao
                    VolumeStake += EstoqueStake * Cotacao
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", coin, TableName, e)
            Volume_Coins.append((coin,(VolumeTrade,VolumeHold,VolumeStake)))
            if flag == -1.:
                Volume_Coins = []
                break

        if len(Volume_Coins) > 0:
            Volume_Coins = sorted(Volume_Coins, key=lambda tup: tup[1][0]+tup[1][1]+tup[1][2])
            Labels = list(map(lambda tup: tup[0], Volume_Coins))
            Volumes = list(map(lambda tup: tup[1], Volume_Coins))

        return Labels, Volumes

    def GetDetailedDataForCriptomoedas_AtivoPorCorretora(self, coin):
        Labels = [] # Corretoras
        Volumes = []

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        corretoras = list(map(lambda corretora: corretora.replace("¨Cripto",""), corretorasCripto))
        corretoras = sorted(corretoras)
        Labels = corretoras

        # Pegar o estoque da moeda em cada corretora

        flag = 0.
        for corretora in corretoras:
            Volume = 0.
            try:
                retorno, _ = self.GetDataDB("SELECT EstoqueDe¨"+coin+" FROM OPs¨"+corretora+"¨Cripto¨Refinado")
                EstoqueTrade = retorno[-1][0]
                retorno, _ = self.GetDataDB("SELECT HoldDe¨"+coin+" FROM OPs¨"+corretora+"¨Cripto¨Refinado")
                EstoqueHold = retorno[-1][0]
                retorno, _ = self.GetDataDB("SELECT StakeDe¨"+coin+" FROM OPs¨"+corretora+"¨Cripto¨Refinado")
                EstoqueStake = retorno[-1][0]
                Cotacao = self.GetCotacao(coin)
                if EstoqueTrade < 0. or EstoqueHold < 0. or EstoqueStake < 0. or Cotacao <= 0.:
                    flag = -1.
                    break
                Volume = EstoqueTrade * Cotacao
                Volume += EstoqueHold * Cotacao
                Volume += EstoqueStake * Cotacao
            except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                logger.debug("Sem dados de %s em %s: %s", coin, corretora, e)
            Volumes.append(Volume)

        if flag == -1.:
            Volumes = []
            Labels = []

        return Labels, Volumes

    def GetDetailedDataForCriptomoedas_TotalDeUserCoinPorCorretora(self):
        Labels = [] # Corretoras
        Volumes = []

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        corretoras = list(map(lambda corretora: corretora.replace("¨Cripto",""), corretorasCripto))
        corretoras = sorted(corretoras)
        Labels = corretoras

        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        TableNamesCriptoRefinado = list(filter(lambda x: x.find("¨Cripto¨Refinado")>-1 and x.find("OPs¨")>-1, Tabelas))
        Coins = []
        for TableName in TableNamesCriptoRefinado:
            retorno, _ = self.GetDataDB("SELECT ParEsquerdo, ParDireito FROM "+TableName)
            for i, pair in enumerate(retorno):
                Coins.extend(retorno[i])
        Coins = list(dict.fromkeys(Coins))
        Coins = list(filter(lambda x: not x=="" and not x==self.GetUserCoinCurrency(), Coins))

        # Pegar o estoque da moeda em cada corretora

        flag = 0.
        for corretora in corretoras:
            Volume = 0.
            for coin in Coins:
                try:
                    retorno, _ = self.GetDataDB("SELECT CustoDe¨"+coin+" FROM OPs¨"+corretora+"¨Cripto¨Refinado")
                    CustoDe = retorno[-1][0]
                    if CustoDe < 0.:
                        flag = -1.
                        break
                    Volume += CustoDe
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", coin, corretora, e)
            Volumes.append(Volume)

            if flag == -1.:
                Volumes = []
                Labels = []
                break

        return Labels, Volumes

    def GetDetailedDataForAtivosInternacionais(self):
        Labels_BDR=[]
        Labels_Fundos=[]
        Values_BDR=[]
        Values_Fundos=[]
        Setores_BDR=[]
        Setores_Fundos=[]

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ativos Internacionais", "BDR"])
        Labels_BDR = list(map(lambda x: x[0], retorno))
        Setores_BDR = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",["Ativos Internacionais", "Fundos de Investimento: Ações Internacionais"])
        Labels_Fundos = list(map(lambda x: x[0], retorno))
        Setores_Fundos = list(map(lambda x: x[1], retorno))

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()

        for ativo in Labels_BDR:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretoraBolsa+"¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_BDR.append(estoque*cotacao)
            else: return [''], [''], [0], [0], [''], ['']

        for ativo in Labels_Fundos:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretoraBolsa+"¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Fundos.append(estoque*cotacao)
            else: return [''], [''], [0], [0], [''], ['']

        # Ordenar BDR
        ParaOrdenar = []
        for i, BDR in enumerate(Labels_BDR):
            if Values_BDR[i] > 0: ParaOrdenar.append((BDR, Values_BDR[i], Setores_BDR[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_BDR = list(map(lambda tup: tup[0], Ordenado))
        Values_BDR = list(map(lambda tup: tup[1], Ordenado))
        Setores_BDR = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Fundos
        ParaOrdenar = []
        for i, Fundos in enumerate(Labels_Fundos):
            if Values_Fundos[i] > 0: ParaOrdenar.append((Fundos, Values_Fundos[i], Setores_Fundos[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Fundos = list(map(lambda tup: tup[0], Ordenado))
        Values_Fundos = list(map(lambda tup: tup[1], Ordenado))
        Setores_Fundos = list(map(lambda tup: tup[2], Ordenado))

        return Labels_BDR, Labels_Fundos, Values_BDR, Values_Fundos, Setores_BDR, Setores_Fundos

    def GetDetailedDataForCaixa(self):
        Labels_RF = []
        Labels_TDTP = []
        Labels_PP = []
        Labels_COE = []
        Labels_Fundos = []
        Values_RF = []
        Values_TDTP = []
        Values_PP = []
        Values_COE = []
        Values_Fundos = []
        Setores_RF = []
        Setores_TDTP = []
        Setores_PP = []
        Setores_COE = []
        Setores_Fundos = []

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Caixa", "Renda Fixa"])
        Labels_RF = list(map(lambda x: x[0], retorno))
        Setores_RF = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Caixa", "Tesouro Direto e Títulos Públicos"])
        Labels_TDTP = list(map(lambda x: x[0], retorno))
        Setores_TDTP = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Caixa", "Previdência Privada"])
        Labels_PP = list(map(lambda x: x[0], retorno))
        Setores_PP = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Caixa", "COE"])
        Labels_COE = list(map(lambda x: x[0], retorno))
        Setores_COE = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Caixa", "Fundos de Investimento: Renda Fixa"])
        Labels_Fundos = list(map(lambda x: x[0], retorno))
        Setores_Fundos = list(map(lambda x: x[1], retorno))

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()

        for ativo in Labels_RF:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_RF.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [''], [''],
                        [0], [0], [0], [0], [0],
                        [''], [''], [''], [''], [''])

        for ativo in Labels_TDTP:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_TDTP.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [''], [''],
                        [0], [0], [0], [0], [0],
                        [''], [''], [''], [''], [''])

        for ativo in Labels_PP:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_PP.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [''], [''],
                        [0], [0], [0], [0], [0],
                        [''], [''], [''], [''], [''])

        for ativo in Labels_COE:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_COE.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [''], [''],
                        [0], [0], [0], [0], [0],
                        [''], [''], [''], [''], [''])

        for ativo in Labels_Fundos:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Fundos.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [''], [''],
                        [0], [0], [0], [0], [0],
                        [''], [''], [''], [''], [''])

        # Ordenar Renda Fixa
        ParaOrdenar = []
        for i, RF in enumerate(Labels_RF):
            if Values_RF[i] > 0: ParaOrdenar.append((RF, Values_RF[i], Setores_RF[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_RF = list(map(lambda tup: tup[0], Ordenado))
        Values_RF = list(map(lambda tup: tup[1], Ordenado))
        Setores_RF = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Tesouro Direto e Títulos Públicos
        ParaOrdenar = []
        for i, TDTP in enumerate(Labels_TDTP):
            if Values_TDTP[i] > 0: ParaOrdenar.append((TDTP, Values_TDTP[i], Setores_TDTP[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_TDTP = list(map(lambda tup: tup[0], Ordenado))
        Values_TDTP = list(map(lambda tup: tup[1], Ordenado))
        Setores_TDTP = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Previdência Privada
        ParaOrdenar = []
        for i, PP in enumerate(Labels_PP):
            if Values_PP[i] > 0: ParaOrdenar.append((PP, Values_PP[i], Setores_PP[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_PP = list(map(lambda tup: tup[0], Ordenado))
        Values_PP = list(map(lambda tup: tup[1], Ordenado))
        Setores_PP = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar COE
        ParaOrdenar = []
        for i, COE in enumerate(Labels_COE):
            if Values_COE[i] > 0: ParaOrdenar.append((COE, Values_COE[i], Setores_COE[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_COE = list(map(lambda tup: tup[0], Ordenado))
        Values_COE = list(map(lambda tup: tup[1], Ordenado))
        Setores_COE = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Fundos
        ParaOrdenar = []
        for i, Fundos in enumerate(Labels_Fundos):
            if Values_Fundos[i] > 0: ParaOrdenar.append((Fundos, Values_Fundos[i], Setores_Fundos[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Fundos = list(map(lambda tup: tup[0], Ordenado))
        Values_Fundos = list(map(lambda tup: tup[1], Ordenado))
        Setores_Fundos = list(map(lambda tup: tup[2], Ordenado))

        return Labels_RF, Labels_TDTP, Labels_PP, Labels_COE, Labels_Fundos, Values_RF, Values_TDTP, Values_PP, Values_COE, Values_Fundos, Setores_RF, Setores_TDTP, Setores_PP, Setores_COE, Setores_Fundos

    def GetDetailedDataForRealEstate(self):
        Labels_Terrenos = []
        Labels_Construcoes = []
        Labels_Fundos = []
        Values_Terrenos = []
        Values_Construcoes = []
        Values_Fundos = []
        Setores_Terrenos = []
        Setores_Construcoes = []
        Setores_Fundos = []

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Real Estate", "Terrenos"])
        Labels_Terrenos = list(map(lambda x: x[0], retorno))
        Setores_Terrenos = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Real Estate", "Construções"])
        Labels_Construcoes = list(map(lambda x: x[0], retorno))
        Setores_Construcoes = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Real Estate", "Fundos Imobiliários"])
        Labels_Fundos = list(map(lambda x: x[0], retorno))
        Setores_Fundos = list(map(lambda x: x[1], retorno))

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()

        for ativo in Labels_Terrenos:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Terrenos.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [0], [0], [0],
                        [''], [''], [''])

        for ativo in Labels_Construcoes:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Construcoes.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [0], [0], [0],
                        [''], [''], [''])

        for ativo in Labels_Fundos:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Fundos.append(estoque * cotacao)
            else:
                return ([''], [''], [''], [0], [0], [0],
                        [''], [''], [''])

        # Ordenar Terrenos
        ParaOrdenar = []
        for i, Terrenos in enumerate(Labels_Terrenos):
            if Values_Terrenos[i] > 0: ParaOrdenar.append((Terrenos, Values_Terrenos[i], Setores_Terrenos[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Terrenos = list(map(lambda tup: tup[0], Ordenado))
        Values_Terrenos = list(map(lambda tup: tup[1], Ordenado))
        Setores_Terrenos = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Construcoes
        ParaOrdenar = []
        for i, Construcoes in enumerate(Labels_Construcoes):
            if Values_Construcoes[i] > 0: ParaOrdenar.append((Construcoes, Values_Construcoes[i], Setores_Construcoes[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Construcoes = list(map(lambda tup: tup[0], Ordenado))
        Values_Construcoes = list(map(lambda tup: tup[1], Ordenado))
        Setores_Construcoes = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Fundos
        ParaOrdenar = []
        for i, Fundos in enumerate(Labels_Fundos):
            if Values_Fundos[i] > 0: ParaOrdenar.append((Fundos, Values_Fundos[i], Setores_Fundos[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Fundos = list(map(lambda tup: tup[0], Ordenado))
        Values_Fundos = list(map(lambda tup: tup[1], Ordenado))
        Setores_Fundos = list(map(lambda tup: tup[2], Ordenado))

        return Labels_Terrenos, Labels_Construcoes, Labels_Fundos, Values_Terrenos, Values_Construcoes, Values_Fundos, Setores_Terrenos, Setores_Construcoes, Setores_Fundos

    def GetDetailedDataForAcoesENegocios(self):
        Labels_AN = []
        Labels_Fundos = []
        Values_AN = []
        Values_Fundos = []
        Setores_AN = []
        Setores_Fundos = []

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Ações e Negócios", "Ações Nacionais"])
        Labels_AN = list(map(lambda x: x[0], retorno))
        Setores_AN = list(map(lambda x: x[1], retorno))

        retorno, _ = self.GetDataDB("SELECT Ativo, Setor FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)", ["Ações e Negócios", "Fundos de investimentos: Ações e Negócios"])
        Labels_Fundos = list(map(lambda x: x[0], retorno))
        Setores_Fundos = list(map(lambda x: x[1], retorno))

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()

        for ativo in Labels_AN:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_AN.append(estoque * cotacao)
            else:
                return [''], [''], [0], [0], [''], ['']

        for ativo in Labels_Fundos:
            estoque = 0
            for corretoraBolsa in corretorasBolsa:
                try:
                    retorno, _ = self.GetDataDB("SELECT * FROM OPs¨" + ativo + "¨" + corretoraBolsa + "¨Bruto")
                    estoque += retorno[-1][8]
                except (IndexError, TypeError, ValueError) as e:
                    # Não tem esse ativo nessa corretora
                    logger.debug("Sem dados de %s em %s: %s", ativo, corretoraBolsa, e)
            cotacao = self.GetCotacao(ativo)
            if cotacao > 0 and estoque >= 0:
                Values_Fundos.append(estoque * cotacao)
            else:
                return [''], [''], [0], [0], [''], ['']

        # Ordenar AN
        ParaOrdenar = []
        for i, AN in enumerate(Labels_AN):
            if Values_AN[i] > 0: ParaOrdenar.append((AN, Values_AN[i], Setores_AN[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_AN = list(map(lambda tup: tup[0], Ordenado))
        Values_AN = list(map(lambda tup: tup[1], Ordenado))
        Setores_AN = list(map(lambda tup: tup[2], Ordenado))

        # Ordenar Fundos
        ParaOrdenar = []
        for i, Fundos in enumerate(Labels_Fundos):
            if Values_Fundos[i] > 0: ParaOrdenar.append((Fundos, Values_Fundos[i], Setores_Fundos[i]))
        Ordenado = sorted(ParaOrdenar, key=lambda tup: tup[1])
        Labels_Fundos = list(map(lambda tup: tup[0], Ordenado))
        Values_Fundos = list(map(lambda tup: tup[1], Ordenado))
        Setores_Fundos = list(map(lambda tup: tup[2], Ordenado))

        return Labels_AN, Labels_Fundos, Values_AN, Values_Fundos, Setores_AN, Setores_Fundos

    def GetDetailedData_AtivoPorCorretora(self, ativo):
        Labels = [] # Corretoras
        Volumes = []

        corretorasBolsa, corretorasCripto = self.GetAllCorretoras_ComBolsaOuCripto()
        corretoras = list(map(lambda corretora: corretora.replace("¨Bolsa",""), corretorasBolsa))
        corretoras = sorted(corretoras)
        Labels = corretoras

        # Pegar o estoque do ativo em cada corretora

        flag = 0.
        for corretora in corretoras:
            Volume = 0.
            try:
                retorno, _ = self.GetDataDB("SELECT * FROM OPs¨"+ativo+"¨"+corretora+"¨Bolsa¨Bruto")
                Estoque = retorno[-1][8]
                Cotacao = self.GetCotacao(ativo)
                if Estoque < 0. or Cotacao <= 0.:
                    flag = -1.
                    break
                Volume = Estoque * Cotacao
            except (IndexError, TypeError, ValueError) as e:  # Não tem esse ativo/moeda nessa corretora
                logger.debug("Sem dados de %s em %s: %s", ativo, corretora, e)
            Volumes.append(Volume)

        if flag == -1.:
            Volumes = []
            Labels = []

        return Labels, Volumes

    def GetDataFor(self, TipoDeAtivo, SubtipoDeAtivo):
        Volume_Top1 = 0.
        Volume_Top2 = 0.
        Volume_Top3 = 0.
        Volume_Outras = 0.
        Label_Top1 = '...'
        Label_Top2 = '...'
        Label_Top3 = '...'
        VolumeELabel_Acoes = []

        Ativos, _ = self.GetDataDB("SELECT Ativo FROM Bolsa WHERE TipoDeAtivo = (?) AND SubtipoDeAtivo = (?)",[TipoDeAtivo, SubtipoDeAtivo])
        Ativos = list(map(lambda x: x[0],Ativos))
        Tabelas, _ = self.GetDataDB("SELECT name FROM sqlite_master WHERE type='table';")
        Tabelas = list(map(lambda x: x[0],Tabelas))
        for ativo in Ativos:
            Estoque = 0
            TableNamesDoAtivo = list(filter(lambda x: x.find("¨Bolsa¨Bruto")>-1 and x.find("OPs¨"+ativo)>-1, Tabelas))
            for TableName in TableNamesDoAtivo:
                retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
                # Ativo sem operação: tabela existe, mas vazia;
                # estoque é 0, não IndexError.
                if len(retorno) > 0: Estoque += retorno[-1][8]
            Cotacao = self.GetCotacao(ativo)
            if Estoque < 0. or Cotacao <= 0.:
                VolumeELabel_Acoes = -1.
                break
            VolumeELabel_Acoes.append((ativo, Estoque * Cotacao))

        if not VolumeELabel_Acoes == -1:
            sorted_by_volume = sorted(VolumeELabel_Acoes, key=lambda tup: tup[1], reverse=True)
            if len(sorted_by_volume)>0:
                Label_Top1 = sorted_by_volume[0][0]
                Volume_Top1 = sorted_by_volume[0][1]
            if len(sorted_by_volume)>1:
                Label_Top2 = sorted_by_volume[1][0]
                Volume_Top2 = sorted_by_volume[1][1]
            if len(sorted_by_volume)>2:
                Label_Top3 = sorted_by_volume[2][0]
                Volume_Top3 = sorted_by_volume[2][1]
            if len(sorted_by_volume)>3:
                Volume_Outras = sum(volume for label, volume in sorted_by_volume[3:])

        return Volume_Top1, Volume_Top2, Volume_Top3, Volume_Outras, Label_Top1, Label_Top2, Label_Top3

    def GetAllTickers(self):
        retornoBruto, _ = self.GetDataDB("SELECT * FROM Tickers")
        retorno = list(map(lambda x: x[0], retornoBruto))
        return retorno

    #%% Sets

    def SetAllTickers(self, AllTickers):
        try:
            self.ThreadLock.acquire()
            self.CreateTableInCurrentDB('Tickers', [('Ticker', 'TEXT')])
            self.ModifyDB("DELETE FROM Tickers")
            self.ModifyDB("VACUUM")
            ListOfTuples = [(ticker,) for ticker in AllTickers]
            cursor = self.conn.cursor()
            cursor.executemany('INSERT INTO Tickers VALUES(?);', ListOfTuples)
            self.conn.commit()
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: self.ThreadLock.release()
        logger.debug(f"{self.GetAllTickers()}") # Debug

    #%% Funções auxiliares

    @_com_thread_lock
    def CriarDB(self, DB):
        conn = sqlite3.connect(DB)
        conn.close()
        currdir = os.getcwd() # Get current directory
        try:
            if os.path.split(DB)[0] == currdir:
                os.popen('attrib +h '+os.path.split(DB)[1]) # Torna o arquivo oculto na pasta do APP
            else:
                os.popen('attrib +h '+DB) # Torna o arquivo oculto na pasta do APP
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")

    def CreateTableInCurrentDB(self, TableName, ContentType):
        Header = ''
        for item in ContentType: Header += str(item[0])+' '+str(item[1])+","
        Header = Header[:-1]
        self.ModifyDB("CREATE TABLE IF NOT EXISTS "+TableName+" ("+Header+")")
        return True

    def AddRowInCurrentDB(self, TableName, Content):
        # Calcular a quantidade de colunas
        ColCount = ''
        for i in range(len(Content)): ColCount += "?,"
        ColCount = ColCount[:-1]

        # Colocar cada linha de conteúdo em um tuple
        rowcontent = ('¨First¨Column¨Disconsider',)
        for item in range(len(Content)):
            if rowcontent[0]=='¨First¨Column¨Disconsider': rowcontent = (Content[item][1],)
            else: rowcontent += (Content[item][1],)

        self.ModifyDB("INSERT INTO "+TableName+" VALUES ("+ColCount+")", rowcontent)
        return True

    def SortByDate(self, TableName, BolsaOuCripto: str):
        try:
            self.ModifyDB("ALTER TABLE "+TableName+" RENAME TO "+TableName+"¨NotSorted") # Transforma a tabela antiga na auxiliar
            if "OPs¨" in TableName:
                if BolsaOuCripto == "Bolsa":
                    self.CreateTableInCurrentDB(TableName, [('Data', 'DATETIME'),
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
                                                            ('Resultado', 'REAL')]) # Cria Nova Tabela pra ser a ordenada
                elif BolsaOuCripto == "Cripto":
                    self.CreateTableInCurrentDB(TableName, [('Observação', 'TEXT'),
                                                            ('Data', 'DATETIME'),
                                                            ('Tipo', 'TEXT'),
                                                            ('ParEsquerdo', 'TEXT'),
                                                            ('ParDireito', 'TEXT'),
                                                            ('Preço', 'REAL'),
                                                            ('Qqt', 'REAL'),
                                                            ('Taxa', 'REAL'),
                                                            ('MoedaDaTaxa', 'TEXT'),
                                                            ('Conversão', 'REAL')])
            elif "¨DepSaq" in TableName:
                self.CreateTableInCurrentDB(TableName, [('Data', 'DATETIME'),('Valor', 'REAL')])
            SortedTable, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨NotSorted ORDER BY Data ASC")
            content = []
            for row in SortedTable:
                oneRowTupleNotInShape = row
                oneRowListOfTuples = []
                for item in oneRowTupleNotInShape: oneRowListOfTuples.append(('',item))
                content.append(oneRowListOfTuples)
            for row in content: self.AddRowInCurrentDB(TableName, row)
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: 
            self.ModifyDB("DROP TABLE "+TableName+"¨NotSorted") # Deleta a tabela antiga

    def SepararDTeST(self, TableName, AcabouDeAdd = True):
        def OPEhAMaisRecenteDeTodas(OP, OPs):
            if "¨Bolsa" in TableName: aux = list(filter(lambda x: datetime.strptime(x[0],"%Y-%m-%d %H:%M:%S")>datetime.strptime(OP[0],"%Y-%m-%d %H:%M:%S"), OPs))
            elif "¨Cripto" in TableName: aux = list(filter(lambda x: datetime.strptime(x[1],"%Y-%m-%d %H:%M:%S")>datetime.strptime(OP[1],"%Y-%m-%d %H:%M:%S"), OPs))
            if len(aux)>0: return False
            return True
        def RedefinirDTeST(datas, TableDTeST_sorted):
            if "¨Bolsa" in TableName:
                NovaDT_Reposta = []
                NovaST_Reposta = []
                # Para cada data, começando da mais antiga pra mais recente, faça:
                logger.debug(f"{datas}")
                for Data in datas:
                    # Identificar DT
                    OPsNaData = []
                    for OP in TableDTeST_sorted:
                        if Data in OP[0]: OPsNaData.append(OP)
                    if ("Compra" in (i[1] for i in OPsNaData)) and ("Venda" in (i[1] for i in OPsNaData)): # Pode ter tido DT
                        ListaDeIdxDeOPsDeCompraNaData = [(i, item) for i, item in enumerate(OPsNaData) if item[1] == "Compra"]
                        ListaDeIdxDeOPsDeVendaNaData = [(i, item) for i, item in enumerate(OPsNaData) if item[1] == "Venda"]
                        ListaDeIdxDeOPsDeCompraNaData_Variavel = copy.deepcopy(ListaDeIdxDeOPsDeCompraNaData)
                        ListaDeIdxDeOPsDeVendaNaData_Variavel = copy.deepcopy(ListaDeIdxDeOPsDeVendaNaData)
                        for idx, aux in enumerate(ListaDeIdxDeOPsDeVendaNaData):
                            i, V = aux
                            logger.debug(f"{idx}")
                            ComprasDoDT = 0
                            VendasNoDT = V[2]
                            PassePraProximaOPDeVenda = False
                            for j, C in ListaDeIdxDeOPsDeCompraNaData:
                                if PassePraProximaOPDeVenda: break
                                elif i>j: # Se nessa mesma data teve compra antes da venda, houve DT
                                    doing = True
                                    while doing:
                                        if len(ListaDeIdxDeOPsDeCompraNaData_Variavel) > 0:
                                            ComprasDoDT += ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][2] # Quantidade de Ações Compradas No mesmo dia antes dessa venda
                                            # Caso mais que suficiente
                                            if ComprasDoDT > VendasNoDT: # Split essa compra em ST e DT
                                                # Calcula a proporção
                                                diferenca = ComprasDoDT - VendasNoDT
                                                ComprasDoDT -= diferenca
                                                proporcao = (ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][2]-diferenca)/ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][2]
                                                # Adiciona a proporção ao DT, op de compra e de venda
                                                AoDT = (ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][0], # Data
                                                        ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][1], # Tipo
                                                        int(round(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][2]*proporcao,0)), # Qqt
                                                        ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][3], # Preço
                                                        round(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][4]*proporcao,2), # Corretagem
                                                        ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][5], # TaxaB3Per
                                                        round(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][6]*proporcao,2), # TaxaB3
                                                        ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][7], # Obs
                                                        'NULL', # Estoque
                                                        round(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][4]*proporcao,2) + round(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1][6]*proporcao,2), # Custo da operação
                                                        'NULL', # Custo total
                                                        'NULL', # Custo Médio
                                                        'NULL',) # Resultado
                                                aux = list(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1])
                                                aux[2] = int(round(aux[2]*(1-proporcao),0))
                                                aux[4] = round(float(aux[4])*(1-proporcao),2)
                                                aux[6] = round(float(aux[6])*(1-proporcao),2)
                                                aux[9] = round(aux[4],2) + round(aux[6],2)
                                                ListaDeIdxDeOPsDeCompraNaData_Variavel[0]=(ListaDeIdxDeOPsDeCompraNaData_Variavel[0][0], tuple(aux))
                                                doing = False
                                                PassePraProximaOPDeVenda = True
                                                # Adiciona uma parte em DT e a outra em ST
                                                logger.debug(f"{Split}")
                                                logger.debug("ComprasDoDT > VendasNoDT, Add ao DT:\n", tuple(AoDT),"\ne:\n",V)
                                                AoDT = tuple(AoDT)
                                                NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                       ('Tipo', AoDT[1]),
                                                                       ('Qqt', AoDT[2]),
                                                                       ('Preço', AoDT[3]),
                                                                       ('Corretagem', AoDT[4]),
                                                                       ('TaxaB3Per', AoDT[5]),
                                                                       ('TaxaB3', AoDT[6]),
                                                                       ('Obs', AoDT[7]),
                                                                       ('Estoque', AoDT[8]),
                                                                       ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                       ('CustoTotal', AoDT[10]),
                                                                       ('CustoMédio', AoDT[11]),
                                                                       ('Resultado', AoDT[12])])
                                                # (Não faz pop)
                                                AoDT = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                                NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                       ('Tipo', AoDT[1]),
                                                                       ('Qqt', AoDT[2]),
                                                                       ('Preço', AoDT[3]),
                                                                       ('Corretagem', AoDT[4]),
                                                                       ('TaxaB3Per', AoDT[5]),
                                                                       ('TaxaB3', AoDT[6]),
                                                                       ('Obs', AoDT[7]),
                                                                       ('Estoque', AoDT[8]),
                                                                       ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                       ('CustoTotal', AoDT[10]),
                                                                       ('CustoMédio', AoDT[11]),
                                                                       ('Resultado', AoDT[12])])
                                                ListaDeIdxDeOPsDeVendaNaData_Variavel.pop(0)
                                            # Caso suficiente
                                            elif ComprasDoDT == VendasNoDT: # Caso perfeito
                                                # Adiciona ListaDeIdxDeOPsDeCompraNaData_Variavel[0] e V ao DT
                                                # pop ListaDeIdxDeOPsDeCompraNaData_Variavel[0] da lista ListaDeIdxDeOPsDeCompraNaData_Variavel
                                                logger.debug("Add ao DT:\n",ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1],"\ne:\n",V)
                                                AoDT = ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1]
                                                NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                       ('Tipo', AoDT[1]),
                                                                       ('Qqt', AoDT[2]),
                                                                       ('Preço', AoDT[3]),
                                                                       ('Corretagem', AoDT[4]),
                                                                       ('TaxaB3Per', AoDT[5]),
                                                                       ('TaxaB3', AoDT[6]),
                                                                       ('Obs', AoDT[7]),
                                                                       ('Estoque', AoDT[8]),
                                                                       ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                       ('CustoTotal', AoDT[10]),
                                                                       ('CustoMédio', AoDT[11]),
                                                                       ('Resultado', AoDT[12])])
                                                ListaDeIdxDeOPsDeCompraNaData_Variavel.pop(0)
                                                AoDT = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                                NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                       ('Tipo', AoDT[1]),
                                                                       ('Qqt', AoDT[2]),
                                                                       ('Preço', AoDT[3]),
                                                                       ('Corretagem', AoDT[4]),
                                                                       ('TaxaB3Per', AoDT[5]),
                                                                       ('TaxaB3', AoDT[6]),
                                                                       ('Obs', AoDT[7]),
                                                                       ('Estoque', AoDT[8]),
                                                                       ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                       ('CustoTotal', AoDT[10]),
                                                                       ('CustoMédio', AoDT[11]),
                                                                       ('Resultado', AoDT[12])])
                                                ListaDeIdxDeOPsDeVendaNaData_Variavel.pop(0)
                                                doing = False
                                                PassePraProximaOPDeVenda = True
                                            # Caso insuficiente
                                            else:
                                                logger.debug("Add ao DT:\n",ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1])
                                                if len(ListaDeIdxDeOPsDeCompraNaData_Variavel) == 1 or datetime.strptime(ListaDeIdxDeOPsDeCompraNaData_Variavel[1][1][0],"%Y-%m-%d %H:%M:%S")>datetime.strptime(V[0],"%Y-%m-%d %H:%M:%S"): # Se é a ultima tentativa e ainda assim é insuficiente # Split venda: houve uma parte em DT e outra em ST
                                                    AoDT = ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1]
                                                    NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                           ('Tipo', AoDT[1]),
                                                                           ('Qqt', AoDT[2]),
                                                                           ('Preço', AoDT[3]),
                                                                           ('Corretagem', AoDT[4]),
                                                                           ('TaxaB3Per', AoDT[5]),
                                                                           ('TaxaB3', AoDT[6]),
                                                                           ('Obs', AoDT[7]),
                                                                           ('Estoque', AoDT[8]),
                                                                           ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                           ('CustoTotal', AoDT[10]),
                                                                           ('CustoMédio', AoDT[11]),
                                                                           ('Resultado', AoDT[12])])
                                                    # Adiciona PARCIALMENTE ListaDeIdxDeOPsDeCompraNaData_Variavel[0] ao DT
                                                    # pop ListaDeIdxDeOPsDeCompraNaData_Variavel[0] da lista ListaDeIdxDeOPsDeCompraNaData_Variavel
                                                    ListaDeIdxDeOPsDeCompraNaData_Variavel.pop(0)
                                                    AoDT = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                                    diferenca = VendasNoDT - ComprasDoDT
                                                    proporcao = (ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1][2]-diferenca)/ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1][2]
                                                    NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                           ('Tipo', AoDT[1]),
                                                                           ('Qqt', int(round(AoDT[2]*proporcao,0))),
                                                                           ('Preço', AoDT[3]),
                                                                           ('Corretagem', round(AoDT[4]*proporcao,2)),
                                                                           ('TaxaB3Per', AoDT[5]),
                                                                           ('TaxaB3', round(AoDT[6]*proporcao,2)),
                                                                           ('Obs', AoDT[7]),
                                                                           ('Estoque', AoDT[8]),
                                                                           ('CustoDaOperação', round(AoDT[4]*proporcao,2)+round(AoDT[6]*proporcao,2)),
                                                                           ('CustoTotal', AoDT[10]),
                                                                           ('CustoMédio', AoDT[11]),
                                                                           ('Resultado', AoDT[12])])
                                                    AoST = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                                    NovaST_Reposta.append([('Data', AoST[0]),
                                                                           ('Tipo', AoST[1]),
                                                                           ('Qqt', int(round(AoST[2]*(1-proporcao),0))),
                                                                           ('Preço', AoST[3]),
                                                                           ('Corretagem', round(AoST[4]*(1-proporcao),2)),
                                                                           ('TaxaB3Per', AoST[5]),
                                                                           ('TaxaB3', round(AoST[6]*(1-proporcao),2)),
                                                                           ('Obs', AoST[7]),
                                                                           ('Estoque', AoST[8]),
                                                                           ('CustoDaOperação', round(AoST[4]*(1-proporcao),2)+round(AoST[6]*(1-proporcao),2)),
                                                                           ('CustoTotal', AoST[10]),
                                                                           ('CustoMédio', AoST[11]),
                                                                           ('Resultado', AoST[12])])
                                                    ListaDeIdxDeOPsDeVendaNaData_Variavel.pop(0)
                                                    doing = False
                                                    PassePraProximaOPDeVenda = True

                                                else:
                                                    AoDT = ListaDeIdxDeOPsDeCompraNaData_Variavel[0][1]
                                                    NovaDT_Reposta.append([('Data', AoDT[0]),
                                                                           ('Tipo', AoDT[1]),
                                                                           ('Qqt', AoDT[2]),
                                                                           ('Preço', AoDT[3]),
                                                                           ('Corretagem', AoDT[4]),
                                                                           ('TaxaB3Per', AoDT[5]),
                                                                           ('TaxaB3', AoDT[6]),
                                                                           ('Obs', AoDT[7]),
                                                                           ('Estoque', AoDT[8]),
                                                                           ('CustoDaOperação', AoDT[4]+AoDT[6]),
                                                                           ('CustoTotal', AoDT[10]),
                                                                           ('CustoMédio', AoDT[11]),
                                                                           ('Resultado', AoDT[12])])
                                                    # Adiciona totalmente ListaDeIdxDeOPsDeCompraNaData_Variavel[0] ao DT
                                                    # pop ListaDeIdxDeOPsDeCompraNaData_Variavel[0] da lista ListaDeIdxDeOPsDeCompraNaData_Variavel
                                                    ListaDeIdxDeOPsDeCompraNaData_Variavel.pop(0)
                                                    # Continua buscando no While
                                        else: # Restante que configura ST
                                            # Adiciona totalmente ListaDeIdxDeOPsDeVendaNaData[i] ao ST
                                            logger.debug("Add ao ST:\n",V)
                                            if len(ListaDeIdxDeOPsDeVendaNaData_Variavel) > 0:
                                                AoST = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                                NovaST_Reposta.append([('Data', AoST[0]),
                                                                       ('Tipo', AoST[1]),
                                                                       ('Qqt', AoST[2]),
                                                                       ('Preço', AoST[3]),
                                                                       ('Corretagem', AoST[4]),
                                                                       ('TaxaB3Per', AoST[5]),
                                                                       ('TaxaB3', AoST[6]),
                                                                       ('Obs', AoST[7]),
                                                                       ('Estoque', AoST[8]),
                                                                       ('CustoDaOperação', AoST[4]+AoST[6]),
                                                                       ('CustoTotal', AoST[10]),
                                                                       ('CustoMédio', AoST[11]),
                                                                       ('Resultado', AoST[12])])
                                                ListaDeIdxDeOPsDeVendaNaData_Variavel.pop(0)
                                            doing = False
                                else: # Houve ST
                                    logger.debug("else; Add ao ST:\n",V)
                                    if len(ListaDeIdxDeOPsDeVendaNaData_Variavel) > 0:
                                        AoST = ListaDeIdxDeOPsDeVendaNaData_Variavel[0][1]
                                        NovaST_Reposta.append([('Data', AoST[0]),
                                                               ('Tipo', AoST[1]),
                                                               ('Qqt', AoST[2]),
                                                               ('Preço', AoST[3]),
                                                               ('Corretagem', AoST[4]),
                                                               ('TaxaB3Per', AoST[5]),
                                                               ('TaxaB3', AoST[6]),
                                                               ('Obs', AoST[7]),
                                                               ('Estoque', AoST[8]),
                                                               ('CustoDaOperação', AoST[4]+AoST[6]),
                                                               ('CustoTotal', AoST[10]),
                                                               ('CustoMédio', AoST[11]),
                                                               ('Resultado', AoST[12])])
                                        ListaDeIdxDeOPsDeVendaNaData_Variavel.pop(0)
                                    PassePraProximaOPDeVenda = True
                        for OP in ListaDeIdxDeOPsDeCompraNaData_Variavel:
                            # Add OPs de compra restante em ST pois não são DT
                            logger.debug("Add ao ST:\n",OP[1])
                            AoST = OP[1]
                            NovaST_Reposta.append([('Data', AoST[0]),
                                                   ('Tipo', AoST[1]),
                                                   ('Qqt', AoST[2]),
                                                   ('Preço', AoST[3]),
                                                   ('Corretagem', AoST[4]),
                                                   ('TaxaB3Per', AoST[5]),
                                                   ('TaxaB3', AoST[6]),
                                                   ('Obs', AoST[7]),
                                                   ('Estoque', AoST[8]),
                                                   ('CustoDaOperação', AoST[4]+AoST[6]),
                                                   ('CustoTotal', AoST[10]),
                                                   ('CustoMédio', AoST[11]),
                                                   ('Resultado', AoST[12])])
                        if len(ListaDeIdxDeOPsDeVendaNaData) == idx:
                            for OP in ListaDeIdxDeOPsDeVendaNaData_Variavel:
                                # Add OPs de compra restante em ST pois não são DT
                                logger.debug("Add ao ST:\n",OP[1])
                                AoST = OP[1]
                                NovaST_Reposta.append([('Data', AoST[0]),
                                                       ('Tipo', AoST[1]),
                                                       ('Qqt', AoST[2]),
                                                       ('Preço', AoST[3]),
                                                       ('Corretagem', AoST[4]),
                                                       ('TaxaB3Per', AoST[5]),
                                                       ('TaxaB3', AoST[6]),
                                                       ('Obs', AoST[7]),
                                                       ('Estoque', AoST[8]),
                                                       ('CustoDaOperação', AoST[4]+AoST[6]),
                                                       ('CustoTotal', AoST[10]),
                                                       ('CustoMédio', AoST[11]),
                                                       ('Resultado', AoST[12])])

                    else: # Com certeza todas essas OPs são ST
                        for OP in OPsNaData:
                            AoST = OP
                            NovaST_Reposta.append([('Data', AoST[0]),
                                                   ('Tipo', AoST[1]),
                                                   ('Qqt', AoST[2]),
                                                   ('Preço', AoST[3]),
                                                   ('Corretagem', AoST[4]),
                                                   ('TaxaB3Per', AoST[5]),
                                                   ('TaxaB3', AoST[6]),
                                                   ('Obs', AoST[7]),
                                                   ('Estoque', AoST[8]),
                                                   ('CustoDaOperação', AoST[4]+AoST[6]),
                                                   ('CustoTotal', AoST[10]),
                                                   ('CustoMédio', AoST[11]),
                                                   ('Resultado', AoST[12])])
                return NovaDT_Reposta, NovaST_Reposta

            elif "¨Cripto" in TableName:
                NovaDT_Reposta = []
                NovaST_Reposta = []
                # Para cada data, começando da mais antiga pra mais recente, faça:
                for Data in datas:
                    # Identificar DT
                    OPsNaData = []
                    for OP in TableDTeST_sorted:
                        if Data in OP[0]:
                            OPsNaData.append(OP)
                return [],[],[]

        NovaDT_Reposta = []
        NovaST_Reposta = []

        self.SortByDate(TableName+"¨Bruto", "Bolsa")
        TableBruto_Inicial, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨Bruto")
        TableDT_Inicial, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨DT")
        TableST_Inicial, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨ST")
        TableDTeST_Iniciais = []
        if len(TableST_Inicial)>0: TableDTeST_Iniciais.extend(TableST_Inicial)
        if len(TableDT_Inicial)>0: TableDTeST_Iniciais.extend(TableDT_Inicial)
        # TableDTeST_sorted = sorted(TableBruto_Inicial, key=lambda sub: (datetime.strptime(sub[0],"%Y-%m-%d %H:%M:%S"), sub[1]))
        aux = [t[0][:-9] for t in TableBruto_Inicial]
        datas = list(dict.fromkeys(aux))
        logger.debug('vetor datas:%s', datas)

        if AcabouDeAdd:
            OPAdded = TableBruto_Inicial[-1]
            logger.debug(100*'-'+"\n\nOPAdded:\n",OPAdded)
            if OPAdded[1] == "Compra":
                if not OPEhAMaisRecenteDeTodas(OPAdded, TableBruto_Inicial): # Reescrever tabelas DT e ST: executar procedimento completo
                    OPsNaData = []
                    for OP in TableBruto_Inicial:
                        if OPAdded[0][:-9] in OP[0]:
                            OPsNaData.append(OP)
                    if ("Compra" in (i[1] for i in OPsNaData)) and ("Venda" in (i[1] for i in OPsNaData)):
                        NovaDT_Reposta, NovaST_Reposta = RedefinirDTeST(datas, TableBruto_Inicial)

            else: # Venda # Reescrever tabelas DT e ST: executar procedimento completo
                OPsNaData = []
                for OP in TableBruto_Inicial:
                    if OPAdded[0][:-9] in OP[0]:
                        OPsNaData.append(OP)
                if ("Compra" in (i[1] for i in OPsNaData)) and ("Venda" in (i[1] for i in OPsNaData)):
                    NovaDT_Reposta, NovaST_Reposta = RedefinirDTeST(datas, TableBruto_Inicial)
        else:
            NovaDT_Reposta, NovaST_Reposta = RedefinirDTeST(datas, TableBruto_Inicial)

        if not (len(NovaDT_Reposta) == 0 and len(NovaST_Reposta) == 0): # Overwrite tables
            logger.debug("\nOverwirting...\n") # Debug
            logger.debug("DT:\n") # Debug
            self.ModifyDB("DROP TABLE "+TableName+"¨DT")
            self.CreateTableInCurrentDB(TableName+"¨DT", [('Data', 'DATETIME'),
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
            for row in NovaDT_Reposta:
                logger.debug(row) # Debug
                # Overwrite DT
                self.AddRowInCurrentDB(TableName+"¨DT", row)

            logger.debug("ST:\n") # Debug

            self.ModifyDB("DROP TABLE "+TableName+"¨ST")
            self.CreateTableInCurrentDB(TableName+"¨ST", [('Data', 'DATETIME'),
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
            for row in NovaST_Reposta:
                logger.debug(row) # Debug
                # Overwrite ST
                self.AddRowInCurrentDB(TableName+"¨ST", row)

        # if "¨Cripto" in TableName:
        #     NovaDT_Reposta = []
        #     NovaST_Reposta = []
        #
        #     self.SortByDate(TableName+"¨Bruto", "Cripto")
        #     TableBruto_Inicial, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨Bruto")
        #     # TableDTeST_sorted = sorted(TableBruto_Inicial, key=lambda sub: (datetime.strptime(sub[1],"%Y-%m-%d %H:%M:%S"), sub[1]))
        #     aux = [t[1][:-9] for t in TableBruto_Inicial]
        #     datas = list(dict.fromkeys(aux))
        #     logger.debug('vetor datas:',datas)
        #     NovaDT_Reposta, NovaST_Reposta, HEADER = RedefinirDTeST(datas, TableBruto_Inicial)

        #
        #     self.ModifyDB("DROP TABLE "+TableName+"¨DT")
        #     self.CreateTableInCurrentDB(TableName+"¨DT", [HEADER])
        #     for row in NovaDT_Reposta:
        #         logger.debug("DT: ", row) # Debug
        #         # Overwrite DT
        #         self.AddRowInCurrentDB(TableName+"¨DT", row)

        #
        #     self.ModifyDB("DROP TABLE "+TableName+"¨ST")
        #     self.CreateTableInCurrentDB(TableName+"¨ST", [HEADER])
        #     for row in NovaDT_Reposta:
        #         logger.debug("ST: ", row) # Debug
        #         # Overwrite DT
        #         self.AddRowInCurrentDB(TableName+"¨ST", row)

    def CopiarBrutoPraDT(self, TableName):
        self.SortByDate(TableName+"¨Bruto", "Bolsa")
        self.ModifyDB("DROP TABLE "+TableName+"¨DT") # Deleta a tabela antiga
        self.CreateTableInCurrentDB(TableName+"¨DT", [('Data', 'DATETIME'),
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
        content = []
        TableBruto, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨Bruto")
        for row in TableBruto:
            content.append([('Data', row[0]),
                            ('Tipo', row[1]),
                            ('Qqt', row[2]),
                            ('Preço', row[3]),
                            ('Corretagem', row[4]),
                            ('TaxaB3Per', row[5]),
                            ('TaxaB3', row[6]),
                            ('Obs', row[7]),
                            ('Estoque', row[8]),
                            ('CustoDaOperação', row[9]),
                            ('CustoTotal', row[10]),
                            ('CustoMédio', row[11]),
                            ('Resultado', row[12])])
        for row in content:
            logger.debug(row) # Debug
            self.AddRowInCurrentDB(TableName+"¨DT", row)

    def CalcularCelsAutomatizadas(self, TableName):
        try:
            self.ModifyDB("ALTER TABLE "+TableName+" RENAME TO "+TableName+"¨NA") # Transforma a tabela antiga na auxiliar
            self.CreateTableInCurrentDB(TableName, [('Data', 'DATETIME'),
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
                                                    ('Resultado', 'REAL')]) # Cria Nova Tabela pra ser a ordenada
            TableNotAnswered, _ = self.GetDataDB("SELECT * FROM "+TableName+"¨NA")
            content = []
            for i, row in enumerate(TableNotAnswered):
                if row[1] == "Compra":
                    if i == 0:
                        Estoque = row[2]
                        CustoTotal = row[9]
                        if not "Bonificação;" in row[7]: CustoTotal += row[2]*row[3]
                        CustoMedio = CustoTotal/Estoque if not Estoque == 0 else 0
                        Resultado = "NULL"
                        content.append([('Data', row[0]),
                                        ('Tipo', row[1]),
                                        ('Qqt', row[2]),
                                        ('Preço', row[3]),
                                        ('Corretagem', row[4]),
                                        ('TaxaB3Per', row[5]),
                                        ('TaxaB3', row[6]),
                                        ('Obs', row[7]),
                                        ('Estoque', Estoque),
                                        ('CustoDaOperação', round(row[4]+row[6],2)),
                                        ('CustoTotal', CustoTotal),
                                        ('CustoMédio', CustoMedio),
                                        ('Resultado', Resultado)])
                    else:
                        Estoque = content[i-1][8][1]+row[2]
                        CustoTotal = content[i-1][10][1]+row[9]+row[2]*row[3]
                        CustoMedio = CustoTotal/Estoque if not Estoque == 0 else 0
                        Resultado = "NULL"
                        content.append([('Data', row[0]),
                                        ('Tipo', row[1]),
                                        ('Qqt', row[2]),
                                        ('Preço', row[3]),
                                        ('Corretagem', row[4]),
                                        ('TaxaB3Per', row[5]),
                                        ('TaxaB3', row[6]),
                                        ('Obs', row[7]),
                                        ('Estoque', Estoque),
                                        ('CustoDaOperação', round(row[4]+row[6],2)),
                                        ('CustoTotal', CustoTotal),
                                        ('CustoMédio', CustoMedio),
                                        ('Resultado', Resultado)])
                else: # Venda
                    if i == 0: # Nunca deve acontecer
                        Estoque = -row[2]
                        CustoTotal = row[9]-row[2]*row[3]
                        CustoMedio = CustoTotal/Estoque if not Estoque == 0 else 0
                        Resultado = "NULL"
                        content.append([('Data', row[0]),
                                        ('Tipo', row[1]),
                                        ('Qqt', row[2]),
                                        ('Preço', row[3]),
                                        ('Corretagem', row[4]),
                                        ('TaxaB3Per', row[5]),
                                        ('TaxaB3', row[6]),
                                        ('Obs', row[7]),
                                        ('Estoque', Estoque),
                                        ('CustoDaOperação', round(row[4]+row[6],2)),
                                        ('CustoTotal', CustoTotal),
                                        ('CustoMédio', CustoMedio),
                                        ('Resultado', Resultado)])
                    else:
                        Estoque = content[i-1][8][1]-row[2]
                        CustoTotal = content[i-1][10][1]-row[2]*content[i-1][11][1]
                        CustoMedio = CustoTotal/Estoque if not Estoque == 0 else 0
                        Resultado = row[2]*(row[3]-content[i-1][11][1])-row[9]
                        content.append([('Data', row[0]),
                                        ('Tipo', row[1]),
                                        ('Qqt', row[2]),
                                        ('Preço', row[3]),
                                        ('Corretagem', row[4]),
                                        ('TaxaB3Per', row[5]),
                                        ('TaxaB3', row[6]),
                                        ('Obs', row[7]),
                                        ('Estoque', Estoque),
                                        ('CustoDaOperação', round(row[4]+row[6],2)),
                                        ('CustoTotal', CustoTotal),
                                        ('CustoMédio', CustoMedio),
                                        ('Resultado', round(Resultado, 2))])
            logger.debug(TableName) # Debug
            for row in content:
                logger.debug(row) # Debug
                self.AddRowInCurrentDB(TableName, row)
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally:
            self.ModifyDB("DROP TABLE "+TableName+"¨NA") # Deleta a tabela antiga

    def CalcularCelsAutomatizadas_CriptoRefinado(self, TableName):
        TableNameBruto = TableName+"¨Bruto"
        TableNameRefinado = TableName+"¨Refinado"
        corretora = TableName.replace("OPs¨","").replace("¨Cripto","")

        self.SortByDate(TableNameBruto, "Cripto")

        Observacao_idx = 0
        Resultado_idx = 1
        Data_idx = 2
        Tipo_idx = 3
        ParEsquerdo_idx = 4
        ParDireito_idx = 5
        Preco_idx = 6
        Quantidade_idx = 7
        Taxa_idx = 8
        MoedaDaTaxa_idx = 9
        Conversao_idx = 10
        CotacaoMoedaCorrente_idx = 11
        Volume_idx = 12
        # 1) Criar as primeiras colunas padrões:   # ('Observação', 'TEXT'),
                                                   # ('Resultado', 'REAL'),
                                                   # ('Data', 'DATETIME'),
                                                   # ('Tipo', 'TEXT'),
                                                   # ('ParEsquerdo', 'TEXT'),
                                                   # ('ParDireito', 'TEXT'),
                                                   # ('Preço', 'REAL'),
                                                   # ('Qqt', 'REAL'),
                                                   # ('Taxa', 'REAL'),
                                                   # ('MoedaDaTaxa', 'TEXT'),
                                                   # ('Conversão', 'REAL'),
                                                   # ('Cotação¨'+MoedaCorrente, 'REAL'),
                                                   # ('Volume', 'REAL')
        # 2) Pegar quantas moedas existem
        # 3) Criar para cada moeda um conjunto de 3 colunas: 'Estoque de '; 'Custo de '; 'Preço Médio de ' exceto para MoedaCorrente
        # 4) Para cada operação faça:
            # 4.1) Copiar a linha anterior numa linha auxiliar
            # 4.2) Somar ou Subtrair os efeitos da operação nas colunas correspondentes
            # 4.3) Escrever linha auxiliar na tabela

        # 1)
        MoedaCorrente = self.GetCorretoraCoinCurrency("Cripto", corretora)
        Header = [('Observação', 'TEXT'),
                  ('Resultado', 'REAL'),
                  ('Data', 'DATETIME'),
                  ('Tipo', 'TEXT'),
                  ('ParEsquerdo', 'TEXT'),
                  ('ParDireito', 'TEXT'),
                  ('Preço', 'REAL'),
                  ('Qqt', 'REAL'),
                  ('Taxa', 'REAL'),
                  ('MoedaDaTaxa', 'TEXT'),
                  ('Conversão', 'REAL'),
                  ('Cotação¨'+MoedaCorrente, 'REAL'),
                  ('Volume', 'REAL')]
        # 2)
        TableBruto, _ = self.GetDataDB("SELECT * FROM "+TableNameBruto)
        ListaComParesDaEsquerda = [row[3] for row in TableBruto]
        ListaComParesDaDireita = [row[4] for row in TableBruto]
        ListaDeMoedas = ListaComParesDaEsquerda
        ListaDeMoedas.extend(ListaComParesDaDireita)
        ListaDeMoedas = list(dict.fromkeys(ListaDeMoedas))
        if '' in ListaDeMoedas:
            ListaDeMoedas.remove('')
        if None in ListaDeMoedas:
            ListaDeMoedas.remove(None)
        logger.debug("Moedas encontradas: %s", ListaDeMoedas) # Debug
        # 3)
        for coin in ListaDeMoedas:
            Header.append(('EstoqueDe¨'+coin,'REAL'))
            Header.append(('HoldDe¨'+coin, 'REAL'))
            Header.append(('StakeDe¨'+coin, 'REAL'))
            Header.append(('CustoDe¨'+coin,'REAL'))
            Header.append(('PreçoMédioDe¨'+coin,'REAL'))
        self.ModifyDB("DROP TABLE "+TableNameRefinado)
        self.ModifyDB("VACUUM")
        self.CreateTableInCurrentDB(TableNameRefinado, Header)
        # 4.1)
        if len(TableBruto) > 0: primeiraData = datetime.strptime(TableBruto[0][1], '%Y-%m-%d %H:%M:%S') - timedelta(seconds=1)
        else: primeiraData = datetime.now()
        row = [('Observação', 'NASCIMENTO'),
               ('Resultado', 0),
               ('Data', primeiraData), # Um segundo antes da primeira operação
               ('Tipo', 'EMPTY'),
               ('ParEsquerdo', ''),
               ('ParDireito', ''),
               ('Preço', 0),
               ('Qqt', 0),
               ('Taxa', 0),
               ('MoedaDaTaxa', ''),
               ('Conversão', 0),
               ('Cotação¨'+MoedaCorrente, 0),
               ('Volume', 0)] # Primeira linha é especial
        for coin in ListaDeMoedas:
            row.append(('EstoqueDe¨'+coin, 0))
            row.append(('HoldDe¨'+coin, 0))
            row.append(('StakeDe¨'+coin, 0))
            row.append(('CustoDe¨'+coin, 0))
            row.append(('PreçoMédioDe¨'+coin, 0))
        logger.debug(row) #Debug
        self.AddRowInCurrentDB(TableNameRefinado, row)
        for op in TableBruto:
            # 4.2) Somar ou Subtrair os efeitos da operação nas colunas correspondentes
            row[Observacao_idx] = ('Observação', op[0]) # Observação
            row[Resultado_idx] = ('Resultado', 0) # Resultado, a ser redefinido se preciso for
            row[Data_idx] = ('Data', op[1]) # Data
            row[ParEsquerdo_idx] = ('ParEsquerdo', op[3]) # ParEsquerdo
            row[ParDireito_idx] = ('ParDireito', op[4]) # ParDireito
            row[Tipo_idx] = ('Tipo', op[2]) # Tipo
            row[Preco_idx] = ('Preço', op[5]) # Preço
            row[Quantidade_idx] = ('Quantidade', op[6]) # Quantidade
            row[Taxa_idx] = ('Taxa', op[7]) # Taxa
            row[MoedaDaTaxa_idx] = ('MoedaDaTaxa', op[8]) # MoedaDaTaxa
            row[Conversao_idx] = ('Conversão', op[9]) # Conversão
            row[CotacaoMoedaCorrente_idx] = ('Cotação¨'+MoedaCorrente, row[Conversao_idx][1]*row[Preco_idx][1]) # Cotação MoedaCorrente
            row[Volume_idx] = ('Volume', row[CotacaoMoedaCorrente_idx][1]*row[Quantidade_idx][1]) # Volume

            if row[Tipo_idx][1] == "Compra":
                # 4.2.1) Aumenta Estoque de ParEsquerdo
                # 4.2.2) Diminui Estoque de ParDireito
                # 4.2.3) Aumenta proporcionalmente o Custo de ParEsquerdo
                # 4.2.4) Diminui proporcionalmente o Custo de ParDireito
                # 4.2.5) Calcula Preço Médio ParEsquerdo
                # 4.2.6) Calcula Preço Médio ParDireito

                EstoqueEsquerda_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                HoldEsquerda_idx = EstoqueEsquerda_idx + 1; StakeEsquerda_idx = HoldEsquerda_idx + 1; CustoEsquerda_idx = StakeEsquerda_idx + 1; PrecoMedioEsquerda_idx = CustoEsquerda_idx + 1
                EstoqueDireita_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParDireito_idx][1]][0]
                HoldDireita_idx = EstoqueDireita_idx + 1; StakeDireita_idx = HoldDireita_idx + 1; CustoDireita_idx = StakeDireita_idx + 1; PrecoMedioDireita_idx = CustoDireita_idx + 1
                # 4.2.1)
                row[EstoqueEsquerda_idx] = (row[EstoqueEsquerda_idx][0], round(row[EstoqueEsquerda_idx][1] + row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                EstoqueDireitaAntiga = row[EstoqueDireita_idx][1]
                row[EstoqueDireita_idx] = (row[EstoqueDireita_idx][0], round(row[EstoqueDireita_idx][1] - row[Quantidade_idx][1] * row[Preco_idx][1], 8)) # Estoque
                # 4.2.3)
                if not EstoqueDireitaAntiga == 0:
                    proporcao = (EstoqueDireitaAntiga - row[EstoqueDireita_idx][1]) / EstoqueDireitaAntiga
                else:
                    proporcao = 0
                CustoEsquerdaAntiga = row[CustoEsquerda_idx][1]
                row[CustoEsquerda_idx] = (row[CustoEsquerda_idx][0], round(row[CustoEsquerda_idx][1] + proporcao*row[CustoDireita_idx][1], 8)) # Custo
                # 4.2.4)
                row[CustoDireita_idx] = (row[CustoDireita_idx][0], round(row[CustoDireita_idx][1] - (row[CustoEsquerda_idx][1] - CustoEsquerdaAntiga), 8)) # Custo
                # 4.2.5)
                if row[EstoqueEsquerda_idx][1] > 0:
                    row[PrecoMedioEsquerda_idx] = (row[PrecoMedioEsquerda_idx][0], round(row[CustoEsquerda_idx][1]/(row[EstoqueEsquerda_idx][1]+row[HoldEsquerda_idx][1]+row[StakeEsquerda_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedioEsquerda_idx] = (row[PrecoMedioEsquerda_idx][0], 0) # Preço Médio
                # 4.2.6)
                if (row[EstoqueDireita_idx][1]+row[HoldDireita_idx][1]+row[StakeDireita_idx][1]) > 0:
                    row[PrecoMedioDireita_idx] = (row[PrecoMedioDireita_idx][0], round(row[CustoDireita_idx][1]/(row[EstoqueDireita_idx][1]+row[HoldDireita_idx][1]+row[StakeDireita_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedioDireita_idx] = (row[PrecoMedioDireita_idx][0], 0) # Preço Médio

            elif row[Tipo_idx][1] == "Venda":
                # 4.2.1) Diminui Estoque de ParEsquerdo
                # 4.2.2) Aumenta Estoque de ParDireito
                # 4.2.3) Diminui Custo de ParEsquerdo
                # 4.2.4) Aumenta Custo de ParDireito
                # 4.2.5) Calcula Preço Médio ParEsquerdo
                # 4.2.6) Calcula Preço Médio ParDireito

                EstoqueEsquerda_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                HoldEsquerda_idx = EstoqueEsquerda_idx + 1; StakeEsquerda_idx = HoldEsquerda_idx + 1; CustoEsquerda_idx = StakeEsquerda_idx + 1; PrecoMedioEsquerda_idx = CustoEsquerda_idx + 1
                EstoqueDireita_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParDireito_idx][1]][0]
                HoldDireita_idx = EstoqueDireita_idx + 1; StakeDireita_idx = HoldDireita_idx + 1; CustoDireita_idx = StakeDireita_idx + 1; PrecoMedioDireita_idx = CustoDireita_idx + 1
                # 4.2.1)
                EstoqueEsquerdaAntiga = row[EstoqueEsquerda_idx][1]
                row[EstoqueEsquerda_idx] = (row[EstoqueEsquerda_idx][0], round(row[EstoqueEsquerda_idx][1] - row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                EstoqueDireitaAntiga = row[EstoqueDireita_idx][1]
                row[EstoqueDireita_idx] = (row[EstoqueDireita_idx][0], round(row[EstoqueDireita_idx][1] + row[Quantidade_idx][1] * row[Preco_idx][1], 8)) # Estoque
                # 4.2.4)
                if not EstoqueEsquerdaAntiga == 0:
                    proporcao = (EstoqueEsquerdaAntiga - row[EstoqueEsquerda_idx][1]) / EstoqueEsquerdaAntiga
                else:
                    proporcao = 0
                CustoDireitaAntiga = row[CustoDireita_idx][1]
                row[CustoDireita_idx] = (row[CustoDireita_idx][0], round(row[CustoDireita_idx][1] + proporcao*row[CustoEsquerda_idx][1], 8)) # Custo
                # 4.2.3)
                row[CustoEsquerda_idx] = (row[CustoEsquerda_idx][0], round(row[CustoEsquerda_idx][1] - (row[CustoDireita_idx][1] - CustoDireitaAntiga), 8)) # Custo
                # 4.2.5)
                if row[EstoqueDireita_idx][1] > 0:
                    row[PrecoMedioDireita_idx] = (row[PrecoMedioDireita_idx][0], round(row[CustoDireita_idx][1]/(row[EstoqueDireita_idx][1]+row[HoldDireita_idx][1]+row[StakeDireita_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedioDireita_idx] = (row[PrecoMedioDireita_idx][0], 0) # Preço Médio
                # 4.2.6)
                if (row[EstoqueEsquerda_idx][1]+row[HoldEsquerda_idx][1]+row[StakeEsquerda_idx][1]) > 0:
                    row[PrecoMedioEsquerda_idx] = (row[PrecoMedioEsquerda_idx][0], round(row[CustoEsquerda_idx][1]/(row[EstoqueEsquerda_idx][1]+row[HoldEsquerda_idx][1]+row[StakeEsquerda_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedioEsquerda_idx] = (row[PrecoMedioEsquerda_idx][0], 0) # Preço Médio

            elif row[Tipo_idx][1] == "Depósito":
                # 4.2.1) Aumenta Estoque de ParEsquerdo
                # 4.2.2) Calcula Custo de ParEsquerdo
                # 4.2.3) Calcula Preço Médio ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] + row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                row[Custo_idx] = (row[Custo_idx][0], round(row[Custo_idx][1] + row[11][1] * row[7][1], 8)) # Custo
                # 4.2.3)
                if (row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]) > 0:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], round(row[Custo_idx][1] / (row[Estoque_idx][1] + row[Hold_idx][1] + row[Stake_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], 0) # Preço Médio

            elif row[Tipo_idx][1] == "Saque":
                # 4.2.1) Diminui Estoque de ParEsquerdo
                # 4.2.2) Calcula Custo de ParEsquerdo
                # 4.2.3) Calcula Preço Médio ParEsquerdo
                # 4.2.4) Calcula o Resultado, se for o caso

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                EstoqueAnterior = row[Estoque_idx][1]
                PrecoMedioAnterior = row[PrecoMedio_idx][1]
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                if EstoqueAnterior != 0:
                    row[Custo_idx] = (row[Custo_idx][0], round(row[Custo_idx][1] - (EstoqueAnterior - row[Estoque_idx][1]) / EstoqueAnterior * row[Custo_idx][1], 8)) # Custo
                # Sem estoque anterior não há custo pra retirar: o custo fica como está.
                # 4.2.3)
                if (row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]) > 0:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], round(row[Custo_idx][1]/(row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], 0) # Preço Médio

                # 4.3.4)
                if row[ParEsquerdo_idx][1] == MoedaCorrente:
                    row[Resultado_idx] = (row[Resultado_idx][0], 0) # A definir no futuro
                    # row[Resultado_idx] = (row[Resultado_idx][0], row[Quantidade_idx][1] * (1 - PrecoMedioAnterior)) # Resultado
                    # if row[MoedaDaTaxa_idx] == MoedaCorrente:
                    #     row[Resultado_idx] = (row[Resultado_idx][0], row[Resultado_idx][1] - row[Taxa_idx][1])
                    # row[Resultado_idx] = (row[Resultado_idx][0], round(row[Resultado_idx][1], 2))

            elif row[Tipo_idx][1] == "Drop":
                # 4.2.1) Aumenta Estoque de ParEsquerdo
                # 4.2.2) Calcula Preço Médio ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] + row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                if (row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]) > 0:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], round(row[Custo_idx][1]/(row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], 0) # Preço Médio

            elif row[Tipo_idx][1] == "Burn":
                # 4.2.1) Diminui Estoque de ParEsquerdo. Considerar o Hold e o Stake tbm
                # 4.2.2) Calcula Custo de ParEsquerdo
                # 4.2.3) Calcula Preço Médio ParEsquerdo
                # 4.2.4) Calcula o Resultado (o prejuízo)

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                EstoqueAnterior = row[Estoque_idx][1]
                CustoAnterior = row[Custo_idx][1]
                PrecoMedioAnterior = row[PrecoMedio_idx][1]
                # 4.2.1)
                if not row[Estoque_idx][1] - row[Quantidade_idx][1] < 0:
                    row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Estoque
                elif not row[Estoque_idx][1] + row[Hold_idx][1] - row[Quantidade_idx][1] < 0:
                    row[Hold_idx] = (row[Hold_idx][0], round(row[Hold_idx][1] + row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Hold
                    row[Estoque_idx] = (row[Estoque_idx][0], round(0, 8)) # Estoque
                else:
                    row[Stake_idx] = (row[Stake_idx][0], round(row[Stake_idx][1] + row[Hold_idx][1] + row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Hold
                    row[Hold_idx] = (row[Hold_idx][0], round(0, 8)) # Hold
                    row[Estoque_idx] = (row[Estoque_idx][0], round(0, 8)) # Estoque
                # 4.2.2)
                row[Custo_idx] = (row[Custo_idx][0], round(row[Custo_idx][1] - row[Quantidade_idx][1] * PrecoMedioAnterior, 8)) # Custo
                # 4.2.3)
                if (row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]) > 0:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], round(row[Custo_idx][1] / (row[Estoque_idx][1] + row[Hold_idx][1] + row[Stake_idx][1]), 8)) # Preço Médio
                else:
                    row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], 0) # Preço Médio
                # 4.2.4)
                row[Resultado_idx] = (row[Resultado_idx][0], round( - (CustoAnterior - row[Custo_idx][1]), 8)) # Resultado

            elif row[Tipo_idx][1] == "Stake":
                # 4.2.1) Aumenta StakeDe_ ParEsquerdo
                # 4.2.2) Diminui StakeDe_ ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                row[Stake_idx] = (row[Stake_idx][0], round(row[Stake_idx][1] + row[Quantidade_idx][1], 8)) # Stake

            elif row[Tipo_idx][1] == "Unstake":
                # 4.2.1) Diminui StakeDe_ ParEsquerdo
                # 4.2.2) Aumenta StakeDe_ ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] + row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                row[Stake_idx] = (row[Stake_idx][0], round(row[Stake_idx][1] - row[Quantidade_idx][1], 8)) # Stake

            elif row[Tipo_idx][1] == "Hold":
                # 4.2.1) Aumenta HoldDe_ ParEsquerdo
                # 4.2.2) Diminui HoldDe_ ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] - row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                row[Hold_idx] = (row[Hold_idx][0], round(row[Hold_idx][1] + row[Quantidade_idx][1], 8)) # Stake

            elif row[Tipo_idx][1] == "Unhold":
                # 4.2.1) Diminui HoldDe_ ParEsquerdo
                # 4.2.2) Aumenta HoldDe_ ParEsquerdo

                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[ParEsquerdo_idx][1]][0]
                Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
                # 4.2.1)
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] + row[Quantidade_idx][1], 8)) # Estoque
                # 4.2.2)
                row[Hold_idx] = (row[Hold_idx][0], round(row[Hold_idx][1] - row[Quantidade_idx][1], 8)) # Stake

            # Consideração da Taxa para qualquer tipo de operação
            try:
                Estoque_idx = [x for x, y in enumerate(row) if y[0] == 'EstoqueDe¨'+row[MoedaDaTaxa_idx][1]][0]
            except IndexError:
                logger.warning("Taxa em moeda sem estoque: %s em %s", row[MoedaDaTaxa_idx][1], TableNameBruto)
                raise ValueError("Há uma operação cobrando taxa em uma moeda que não há em estoque.\nVerifique em ",TableNameBruto," a operação no dia ",row[Data_idx][1])
            Hold_idx = Estoque_idx + 1; Stake_idx = Hold_idx + 1; Custo_idx = Stake_idx + 1; PrecoMedio_idx = Custo_idx + 1
            if row[Estoque_idx][1] >= row[Taxa_idx][1]:
                row[Estoque_idx] = (row[Estoque_idx][0], round(row[Estoque_idx][1] - row[Taxa_idx][1], 8))
            else: # Se não tem o suficiente no estoque padrão pra taxa, tira do Hold pra pagar a taxa
                # Só a parte positiva do estoque paga a taxa: estoque já negativo continua
                # negativo (visível pro aviso de estoque negativo), não é escondido no Hold.
                row[Hold_idx] = (row[Hold_idx][0], round(row[Hold_idx][1] - (row[Taxa_idx][1] - max(row[Estoque_idx][1], 0)), 8))
                row[Estoque_idx] = (row[Estoque_idx][0], round(min(row[Estoque_idx][1], 0), 8))
            # Recalcula o Preço Médio da moeda que foi usada na Taxa
            if (row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]) > 0:
                row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], round(row[Custo_idx][1]/(row[Estoque_idx][1]+row[Hold_idx][1]+row[Stake_idx][1]), 8)) # Preço Médio
            else:
                row[PrecoMedio_idx] = (row[PrecoMedio_idx][0], 0) # Preço Médio

            self.AddRowInCurrentDB(TableNameRefinado, row)
            logger.debug(row) # Debug

    def CalcularTributacao(self):
        if self.QuoteRequest is not None:
            self.QuoteRequest.loading_show.emit()
        if self.QuoteRequest is not None:
            self.QuoteRequest.calcular_tributacao.emit()

    def UpdatePatrimonioRendimento(self):
        # call in HMI_Presentation
        logger.error("UpdatePatrimonioRendimento not implemented. To be removed? Because moved to HMI_Presentation")

    def AtualizarCotacoes_run(self, currency, yahoo_finance, BolsaOuCripto):
        # Quote-fetch orchestration moved out of HMI_Presentation: no self.HMI dependency (yahoo_finance is injected).
        corretoras = self.GetCorretoras("Bolsa")
        ativos_bolsa = list(dict.fromkeys([ativo for corretora in corretoras for ativo in self.GetAtivos(corretora, "Bolsa")]))
        thread_list = []
        for ativo in ativos_bolsa:
            if self.GetModoCotacao(ativo) == "Auto":
                thread_list.append(Thread(target=self._FetchQuote_Bolsa, args=(yahoo_finance, ativo, currency, BolsaOuCripto)))

        corretoras = self.GetCorretoras("Cripto")
        ativos_cripto = list(dict.fromkeys([ativo for corretora in corretoras for ativo in self.GetAtivos(corretora, "Cripto")]))
        for ativo in ativos_cripto:
            if self.GetModoCotacao(ativo) == "Auto":
                thread_list.append(Thread(target=self._FetchQuote_Cripto, args=(yahoo_finance, ativo, currency, BolsaOuCripto)))

        for thread in thread_list: thread.start()
        for thread in thread_list: thread.join()

    def _FetchQuote_Bolsa(self, yahoo_finance, ativo, currency, BolsaOCripto):
        try:
            Cotacao = float(yahoo_finance.GetCotacao(ativo, currency))
            if Cotacao > 0: self.UpdateCotacao(ativo, Cotacao, BolsaOCripto)
        except Exception as e:
            logger.error("Error in Thread_GetCotacao\n", traceback.format_exception(None, e, e.__traceback__))

    def _FetchQuote_Cripto(self, yahoo_finance, ativo, currency, BolsaOCripto):
        try:
            Cotacao, CotacaoDolar = yahoo_finance.GetCotacaoCripto(ativo, currency)
            if Cotacao > 0 and not ativo in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"]:
                self.UpdateCotacao(ativo, Cotacao, BolsaOCripto)
            if CotacaoDolar > 0: self.UpdateCotacao("USD", CotacaoDolar, BolsaOCripto)
        except Exception as e:
            logger.error("Error in Thread_GetCotacaoCripto\n", traceback.format_exception(None, e, e.__traceback__))

    #%% Verificações de coerência

    def TabelaExiste(self, TableName):
        retorno, _ = self.GetDataDB(
            "SELECT name FROM sqlite_master WHERE type='table' AND name = (?)",
            [(TableName)])
        return len(retorno) > 0

    def VerificarPrimeiraOperacao(self, BolsaOuCripto: str, corretora: str, ativo: str | None):
        Status = False
        corretora = corretora.replace(" ","_")

        try:
            if BolsaOuCripto == "Bolsa":
                if ativo == None: return Status
                ativo = ativo.replace(" ","_")
                TableName = "OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto"
                if not self.TabelaExiste(TableName): return Status
                retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
                # Sem operação registrada ainda não há primeira
                # operação errada: estado normal, sem ERROR no log.
                if not retorno: return Status
                retorno = retorno[0][1]
                if retorno == "Venda": Status = True

            elif BolsaOuCripto == "Cripto":
                TableName = "OPs¨"+corretora+"¨Cripto¨Bruto"
                if not self.TabelaExiste(TableName): return Status
                retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
                if not retorno: return Status
                retorno = retorno[0][2]
                if not retorno in ["Depósito", "Drop"]: Status = True
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: return Status

    def VerificarSeTemEstoqueNegativo(self, BolsaOuCripto: str, corretora: str, ativo: str | None):
        Status = False
        corretora = corretora.replace(" ","_")

        try:
            if BolsaOuCripto == "Bolsa":
                if ativo == None: return Status
                ativo = ativo.replace(" ","_")
                TableName = "OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto"
                if not self.TabelaExiste(TableName): return Status
                retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
                retorno = list(filter(lambda x: x[8]<0, retorno))
                if len(retorno) > 0: Status = True

            elif BolsaOuCripto == "Cripto":
                TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                if not self.TabelaExiste(TableName): return Status
                Tabela, description = self.GetDataDB("SELECT * FROM "+TableName)
                # Tabela ausente/vazia: nada a verificar, sem ERROR.
                if description is None: return Status
                headers = list(map(lambda x: x[0], description))[13:]
                for idx, head in enumerate(headers):
                    if "EstoqueDe¨" in head:
                        retorno = list(filter(lambda x: x[idx+13]<0 or x[idx+14]<0 or x[idx+15]<0, Tabela))
                        if len(retorno) > 0: Status = True
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: return Status

    def VerificarSeTemCustoNegativo(self, BolsaOuCripto: str, corretora: str, ativo: str | None):
        Status = False
        corretora = corretora.replace(" ","_")

        try:
            if BolsaOuCripto == "Bolsa":
                if ativo == None: return Status
                ativo = ativo.replace(" ","_")
                TableName = "OPs¨"+ativo+"¨"+corretora+"¨"+BolsaOuCripto+"¨Bruto"
                if not self.TabelaExiste(TableName): return Status
                retorno, _ = self.GetDataDB("SELECT * FROM "+TableName)
                retorno = list(filter(lambda x: x[9]<0, retorno))
                if len(retorno) > 0: Status = True

            elif BolsaOuCripto == "Cripto":
                TableName = "OPs¨"+corretora+"¨Cripto¨Refinado"
                if not self.TabelaExiste(TableName): return Status
                Tabela, description = self.GetDataDB("SELECT * FROM "+TableName)
                # Tabela ausente/vazia: nada a verificar, sem ERROR.
                if description is None: return Status
                headers = list(map(lambda x: x[0], description))[13:]
                for idx, head in enumerate(headers):
                    if "EstoqueDe¨" in head:
                        retorno = list(filter(lambda x: x[idx+16]<0, Tabela))
                        if len(retorno) > 0: Status = True
        except Exception as e:
            logger.error(f"{e}, {traceback.format_exception(None, e, e.__traceback__)}")
        finally: return Status

    #%% Interface DB

    def GetDataDB(self, command, params=''):
        data, description = [], None
        with self.ThreadLock:
            return self._get_data_db_locked(command, params, data, description)

    def _get_data_db_locked(self, command, params, data, description):
        if self.conn is None:
            # WARNING: sem conexão é estado esperado antes do login
            # (retorna vazio de forma graciosa); não é ERROR do app.
            # O retorno vazio continua visível no log, sem ser
            # silencioso (ver TODO do README sobre GetDataDB).
            logger.warning("GetDataDB sem conexão ativa: %s", command)
            return data, description
        try:
            cursor = self.conn.cursor()
            if params=='': data = list(cursor.execute(command))
            else: data = list(cursor.execute(command, params))
            description = cursor.description
        except Exception as e:
            # WARNING, não ERROR: vários chamadores sondam tabela/coluna
            # que pode não existir ainda (ex.: EstoqueDe) e tratam o
            # retorno vazio como estado normal. Mas a falha não é mais
            # silenciosa: fica registrada com comando e causa.
            logger.warning("Erro GetDataDB: %s\nO comando solicitado foi:\n%s\nparâmetros:%s", e, command, params)
            data, description = [], None
        return data, description

    def ModifyDB(self, command, params=''):
        with self.ThreadLock:
            return self._modify_db_locked(command, params)

    def _modify_db_locked(self, command, params):
        if self.conn is None:
            # WARNING, idem GetDataDB: escrita sem conexão retorna
            # False de forma graciosa e fica registrada no log, sem
            # ser ERROR do app nem passar silenciosa.
            logger.warning("ModifyDB sem conexão ativa: %s", command)
            return False
        try:
            cursor = self.conn.cursor()
            logger.debug("%s %s", command, params)
            if params=='': cursor.execute(command)
            else: cursor.execute(command, params)
            self.conn.commit()
            return True
        except Exception as e:
            logger.error("Erro ModifyDB: %s\nO comando solicitado foi:\n%s\nparâmetros:%s", str(e), command, params)
            logger.error("%s\n%s", e, traceback.format_exception(None, e, e.__traceback__))
            return False