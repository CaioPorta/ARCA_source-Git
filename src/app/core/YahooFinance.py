# -*- coding: utf-8 -*-
"""
Created on Fri Sep 17 00:16:18 2021

@author: Caio Moreira Porta
"""
from core.BackgroundProcesses import BackgroundProcess as BP
from core.logger_setup import logger
from core.Config import caminho_chromedriver

import yfinance as yf # To evitando de usar essa
from yahoo_fin.stock_info import * # Dar preferencia pra usar essa. Da menos BUG
# Atenção: get_data/tickers_* são do yahoo_fin (não do yfinance). A API do
# yahoo_fin usa start_date=/end_date=/interval=; start=/end= é do
# pandas_datareader (web.get_data_yahoo). Não trocar os kwargs.

import pandas as pd
from io import StringIO
import pandas_datareader.data as web
import traceback

# Cliente Binance preguiçoso: o Client faz ping já na criação, então ele
# só nasce no primeiro uso real (cotação histórica em data específica).
# Importar este módulo não toca a rede nem imprime traceback quando a
# Binance está indisponível/restrita na localização. O import do
# python-binance também é preguiçoso: importá-lo emite
# DeprecationWarning do websockets (legacy/WebSocketClientProtocol) e
# do asyncio.get_event_loop, que apareciam em toda run da CI mesmo sem
# nenhum uso da Binance. Client fica None até o primeiro uso (os testes
# substituem este nome por uma classe falsa via monkeypatch).
Client = None
_binance_client = None


def get_binance_client():
    """Retorna o cliente Binance, criando-o uma única vez no 1º uso.

    Falha de criação (rede/restrição) vira warning e None; quem chama
    trata None como indisponível e uma chamada futura pode tentar de novo.
    """
    global _binance_client
    if _binance_client is None:
        try:
            classe_client = Client
            if classe_client is None:
                from binance.client import Client as classe_client
            # 5s é o mesmo timeout dos requests.get abaixo.
            _binance_client = classe_client(
                "", "", requests_params={"timeout": 5})
        except Exception as e:
            logger.warning(f"Binance indisponível: {e}")
    return _binance_client

from datetime import datetime
from datetime import timedelta

import time
import os
from pathlib import Path
import glob
import shutil

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

import requests
import json
from bs4 import BeautifulSoup

from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

'''
Descrição:
    A classe YahooFinance tem a finalidade de fornecer informações para o programa principal.

    Segue alguns exemplos de uso da biblioteca yfinance, usada nessa clase:
        Amazon = yf.Ticker("AMZN") # Recupera online as inormações do ticker e salva as informações no dict info
        Amazon.info # dict info que contém todas as informações buscadas online
        print(Amazon.info.keys()) # print isso para ver o que foi recuperado
        Amazon.info['sector'] # retorna o setor do ticker, por exemplo
        Amazon.history(period="max") # retorna o histórico dos preços: date, open, high, low, close, volume, dividends, stocksplits
        Amazon.history(start=datetime.datetime(2012,5,31) , end=datetime.datetime(2013,1,30)) # retorna o histórico dos preços, com intervalo de datas definido
        df = yf.download("AMZN MSFT", start="2019-01-01", end="2020-01-01", group_by="ticker") # retorna um pandas dataframe com ambos os tickers requisitados
        df.AMZN # recupera apenas as informações da Amazon que acabou de ser baixada
        AMZN_historical = AMZN.history(period="max", interval="1wk") # interval= “1m”, “2m”, “5m”, “15m”, “30m”, “60m”, “90m”, “1h”, “1d”, “5d”, “1wk”, “1mo”, “3mo”

        old  =  pfizer.history(start="2010-01-01",  end=”2020-07-21”)
        old.head()
        old = old.reset_index()
        for i in ['Open', 'High', 'Close', 'Low']:
              old[i]  =  old[i].astype('float64')
        import plotly.graph_objects as go
        fig = go.Figure(data=[go.Candlestick(x=old['Date'],
                                             open=old['Open'],
                                             high=old['High'],
                                             low=old['Low'],
                                             close=old['Close'])])
       fig.show()
       fig = px.line(old, x="Date", y="Open", title='PFizer Stock Prices')
       fig.show()
'''

# --- Lista de tickers: fontes frágeis com cache local -------------------
# Os helpers tickers_* do yahoo_fin raspam páginas externas e podem
# responder 403 (anti-bot) ou quebrar quando a página muda. Em vez de
# depender deles a cada abertura, a lista completa fica em cache local
# (~/.arca/, mesmo lugar do cache do Modelo Cabrero e do token brapi):
# cache fresco dispensa a rede; fonte que falha não derruba as outras;
# falha total usa o cache vencido; sem cache e sem fonte, a lista já
# gravada no banco é preservada (nunca sobrescrita com lista vazia).
FONTES_TICKERS = (
    "tickers_dow", "tickers_ftse100", "tickers_ftse250",
    "tickers_ibovespa", "tickers_nasdaq", "tickers_nifty50",
    "tickers_niftybank", "tickers_other", "tickers_sp500",
)


def tickers_nifty50():
    """Tickers do NIFTY 50, sem o FutureWarning do yahoo_fin.

    A versão da biblioteca (stock_info.py:235) passa o HTML literal
    para pd.read_html, uso depreciado no pandas e removido numa
    versão futura. Esta cópia local faz a mesma leitura da mesma
    página, envolvendo o HTML em StringIO; ela sombreia a função
    importada de yahoo_fin.stock_info (o nome em FONTES_TICKERS
    resolve para esta). Falha de rede/página sobe como exceção e
    GetAllTickers a trata como fonte indisponível, como antes.
    """
    site = "https://finance.yahoo.com/quote/%5ENSEI/components?p=%5ENSEI"
    resposta = requests.get(site, headers={"User-agent": "Mozilla/5.0"},
                            timeout=5)
    tabela = pd.read_html(StringIO(resposta.text))[0]
    return sorted(tabela["Symbol"].tolist())


CAMINHO_CACHE_TICKERS = Path.home() / ".arca" / "all_tickers_cache.json"
VALIDADE_CACHE_TICKERS_SEGUNDOS = 7 * 24 * 60 * 60


def _normalizar_tickers(tickers):
    """Tickers válidos: texto não vazio, sem espaços nas bordas, únicos."""
    return {
        ticker.strip() for ticker in tickers
        if isinstance(ticker, str) and ticker.strip()
    }


def _ler_cache_tickers():
    """(tickers, timestamp) do cache; ([], None) se ausente/corrompido."""
    try:
        dados = json.loads(CAMINHO_CACHE_TICKERS.read_text(encoding="utf-8"))
        return sorted(_normalizar_tickers(dados["tickers"])), float(dados["timestamp"])
    except (OSError, ValueError, KeyError, TypeError):
        return [], None


def _salvar_cache_tickers(tickers, timestamp):
    """Grava o cache (escrita atômica); falha de disco só vira warning."""
    try:
        CAMINHO_CACHE_TICKERS.parent.mkdir(parents=True, exist_ok=True)
        temporario = CAMINHO_CACHE_TICKERS.with_suffix(".tmp")
        temporario.write_text(
            json.dumps({"timestamp": timestamp, "tickers": tickers}),
            encoding="utf-8")
        temporario.replace(CAMINHO_CACHE_TICKERS)
    except OSError as e:
        logger.warning(f"Não foi possível gravar o cache de tickers: {e}")


def _cache_tickers_fresco(timestamp):
    return (timestamp is not None
            and time.time() - timestamp < VALIDADE_CACHE_TICKERS_SEGUNDOS)


class YahooFinance(object):
    def __init__(self, HMI, QuoteRequest=None):
        super().__init__()
        self.HMI = HMI
        self.QuoteRequest = QuoteRequest
        if self.QuoteRequest is not None:
            self.QuoteRequest.stock_requested.connect(self.OnGetCotacao)
            self.QuoteRequest.cripto_requested.connect(self.OnGetCotacaoCripto)
        self.SetoresOffline = ['Indefinido',
                               'Bens Indls / Máqs e Equips',
                               'Bens Indls / Mat Transporte',
                               'Bens Indls/Transporte',
                               'Cons N  Básico / Alimentos Processados',
                               'Cons N Cíclico / Bebidas',
                               'Cons N Cíclico / Comércio Distr.',
                               'Cons N Cíclico / Pr Pessoal Limp',
                               'Consumo Cíclico / Comércio',
                               'Consumo Cíclico / Tecid Vest Calç',
                               'Consumo Cíclico/Constr Civil',
                               'Consumo Cíclico/Viagens e Lazer',
                               'Diversos',
                               'Financ e Outros / Explor Imóveis',
                               'Financ e Outros / Interms Financs',
                               'Financ e Outros / Previd  Seguros',
                               'Financeiro e Outros/Serviços Financeiros Diversos',
                               'Mats Básicos / Madeira e Papel',
                               'Mats Básicos / Mineração',
                               'Mats Básicos / Químicos',
                               'Mats Básicos / Sid Metalurgia',
                               'Petróleo/ Gás e Biocombustíveis',
                               'Saúde/Comércio Distr.',
                               'Saúde/SM Hosp An.Diag',
                               'Tec.Informação/Programas Servs',
                               'Telecomunicação',
                               'Utilidade Públ / Água Saneamento',
                               'Utilidade Públ / Energ Elétrica',
                               'Imobiliário']

    def Thread_GetAllTickers(self):
        try:
            self._thread_get_all_tickers = BP(ThreadName="GetAllTickers", HMI=self.HMI)
            self._thread_get_all_tickers.start()
        except Exception:
            logger.exception("Erro ao iniciar a thread GetAllTickers")

    def GetAllTickers(self): # Thread
        """Atualiza a lista de tickers conhecidos, com cache local.

        Cache fresco: usa o cache, sem rede. Cache vencido/ausente:
        consulta cada fonte isolada (403/erro numa não derruba as
        outras); sucesso total substitui a lista e renova o cache;
        sucesso parcial une o obtido ao cache anterior sem renovar a
        validade (a próxima abertura tenta de novo); falha total usa
        o cache vencido; sem cache, preserva a lista do banco.
        """
        cache, timestamp = _ler_cache_tickers()
        if cache and _cache_tickers_fresco(timestamp):
            List_AllTickers = cache
        else:
            obtidos = set()
            fontes_com_falha = []
            for nome in FONTES_TICKERS:
                try:
                    obtidos |= _normalizar_tickers(globals()[nome]())
                except Exception as e:
                    fontes_com_falha.append(nome)
                    logger.warning(
                        f"Fonte de tickers indisponível ({nome}): {e}")
            if obtidos and not fontes_com_falha:
                List_AllTickers = sorted(obtidos)
                _salvar_cache_tickers(List_AllTickers, time.time())
            elif obtidos:
                # Parcial: não perde os tickers das fontes que falharam.
                List_AllTickers = sorted(obtidos | set(cache))
                if timestamp is not None:
                    _salvar_cache_tickers(List_AllTickers, timestamp)
            elif cache:
                logger.warning(
                    "Fontes de tickers indisponíveis; usando cache vencido.")
                List_AllTickers = cache
            else:
                logger.warning(
                    "Fontes de tickers indisponíveis e sem cache; "
                    "mantendo a lista já gravada no banco.")
                return []

        try:
            self.HMI.DBManager.SetAllTickers(List_AllTickers)
        except Exception:
            logger.exception("Erro ao gravar a lista de tickers no banco")
        return List_AllTickers

    def GetSetoresBasicos(self):
        return self.SetoresOffline

    def SetoresExistentes(self):
        # Se não houver conexão com a internet, retornar lista vazia
        Setores = []
        df = self.busca_carteira_teorica("IBOV")
        if len(df)>0:
            Setores = df["Setor"]
            Setores = list(dict.fromkeys(Setores))
            Setores.insert(0, "Indefinido")
            Setores.append("Imobiliário")

        # Adicionar ao SetoresOnline: Indefinido e Imobiliário
        else: Setores = self.SetoresOffline
        return Setores

    def GetCotacao(self, ativo, currency):
        # print("Get cotação ",ativo) # Debug
        url = "https://finance.yahoo.com"; timeout = 5
        try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
        except (requests.ConnectionError, requests.Timeout) as exception: # Sem conexão com a internet
            # Buscar cotação na tabela de cotações manual (ainda não implementado)
            return 0

        UltimaCotacao = 0.
        start_date = datetime.strptime((datetime.now()-timedelta(days=2)).strftime("%Y/%m/%d"), "%Y/%m/%d")
        try:
            # print("\nBuscando cotação de ",ativo) # Debug
            try: # Try method 1
                # print("Get Cotacao ativo com primeiro metodo... ") # Debug
                data = get_data(ativo+".SA", start_date=start_date)
                UltimaCotacao = round(float(data["close"][-1]),2)
                # UltimaCotacao = 20. # Debug pra quando desliga a busca online, fica mais rápido pra testes
            except Exception as e:
                logger.warning(f"GetCotacao: método 1 (yahoo_fin, .SA) falhou para {ativo}: {e}")
                try: # Try method 2
                    # print("Get Cotacao ativo com segundo metodo... ") # Debug
                    data = web.get_data_yahoo(ativo+".SA", start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                    UltimaCotacao = round(float(data["Close"][-1]),2)
                except Exception as e:
                    logger.warning(f"GetCotacao: método 2 (pandas_datareader, .SA) falhou para {ativo}: {e}")
                    try: # Try method 3
                        # print("Get Cotacao ativo com terceiro metodo... ") # Debug
                        data = get_data(ativo, start_date=start_date)
                        UltimaCotacao = round(float(data["close"][-1]),2)
                    except Exception as e:
                        logger.warning(f"GetCotacao: método 3 (yahoo_fin, sem .SA) falhou para {ativo}: {e}")
                        try: # Try method 4
                            # print("Get Cotacao ativo com quarto metodo... ") # Debug
                            data = web.get_data_yahoo(ativo, start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                            UltimaCotacao = round(float(data["Close"][-1]),2)
                        except Exception as e:
                            logger.warning(f"GetCotacao: método 4 (pandas_datareader, sem .SA) falhou para {ativo}: {e}")
                            # Buscar cotação na tabela de cotações manual (ainda não implementado)
                            UltimaCotacao = 0
        except Exception as error:
            logger.warning(f"GetCotacao: erro inesperado para {ativo}: {error}")
        finally:
            # print('UltimaCotacao '+ativo+': ', UltimaCotacao) # Debug
            # if UltimaCotacao > 0:
            #     self.HMI.DBManager.UpdateCotacao(ativo, UltimaCotacao, self.HMI.BolsaOuCripto)
            return UltimaCotacao

    def GetCotacaoCripto(self, coin, currency, date=''):
        def GetDolarCotacao(currency): # Usei requests pq funciona melhor pra cotação do dólar, dá menos problema
            url = "https://finance.yahoo.com"; timeout = 5
            try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
            except (requests.ConnectionError, requests.Timeout) as exception: return 0.
            Cotacao = 0.
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/66.0.3359.181 Safari/537.36'}
                page = requests.get('https://www.google.com/search',
                                    params={'q': 'USD-' + currency},
                                    headers=headers, timeout=5)
                soup = BeautifulSoup(page.content, 'html.parser')
                valor_dolar = soup.find_all("span",class_="DFlfde SwHCTb")[0]
                Cotacao = float(valor_dolar['data-value'])
            except Exception as e: logger.warning(f"GetDolarCotacao: erro na recuperação da cotação do dólar: {e}")
            finally: return round(Cotacao, 3)

        def GetCoinCotacaoEmUSD(coin):
            url = "https://finance.yahoo.com"; timeout = 5
            try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
            except (requests.ConnectionError, requests.Timeout) as exception: return 0.
            cotacao = 0.
            if coin in self.HMI.DBManager.GetMoedasFiat():
                try:
                    start_date = datetime.strptime((datetime.now()-timedelta(hours=2)).strftime("%Y/%m/%d %H:%M:%S"), "%Y/%m/%d %H:%M:%S")
                    data = get_data(coin+"USD=X", start_date=start_date)
                    cotacao = round(data["close"][-1],8)
                except Exception as e:
                    logger.warning(f"GetCoinCotacaoEmUSD: método 1 (yahoo_fin) falhou para {coin}: {e}")
                    try: # Try second method
                        data = web.get_data_yahoo(coin+"USD=X", start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                        cotacao = round(data["Close"][-1],8)
                    except Exception as e:
                        logger.warning(f"GetCoinCotacaoEmUSD: erro na recuperação da cotação do ativo {coin}: {e}")
            else:
                try: # Try first method
                    start_date = datetime.strptime((datetime.now()-timedelta(hours=2)).strftime("%Y/%m/%d %H:%M:%S"), "%Y/%m/%d %H:%M:%S")
                    data = get_data(coin+"-USD", start_date=start_date)
                    cotacao = round(data["close"][-1],8)
                except Exception as e:
                    logger.warning(f"GetCoinCotacaoEmUSD: método 1 (yahoo_fin) falhou para {coin}: {e}")
                    try: # Try second method
                        data = web.get_data_yahoo(coin+"-USD", start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                        cotacao = round(data["Close"][-1],8)
                    except Exception as e:
                        logger.warning(f"GetCoinCotacaoEmUSD: erro na recuperação da cotação do ativo {coin}: {e}")
            return round(cotacao, 8)

        def GetDolarCotacao_EmDataEspecifica(currency, date): # Usei requests pq funciona melhor pra cotação do dólar, dá menos problema
            url = "https://finance.yahoo.com"; timeout = 5
            try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
            except (requests.ConnectionError, requests.Timeout) as exception: return 0.
            Cotacao = 0.
            try:
                end_date = date
                end_date_dt = datetime.strptime(date, "%Y/%m/%d %H:%M:%S")
                start_date = (end_date_dt - timedelta(minutes=4)).strftime("%Y/%m/%d %H:%M:%S")
                binance = get_binance_client()
                if binance is None:
                    raise RuntimeError("Binance indisponível")
                dados = binance.get_historical_klines("USDT"+currency, interval="1m", start_str=start_date,end_str=end_date)
                Cotacao = float(dados[-1][4]) # Fechamento
            except Exception as e: logger.warning(f"GetDolarCotacao_EmDataEspecifica: erro na recuperação da cotação do dólar: {e}")
            finally: return round(Cotacao, 3)

        def GetCoinCotacaoEmUSD_EmDataEspecifica(coin, date):
            url = "https://finance.yahoo.com"; timeout = 5
            try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
            except (requests.ConnectionError, requests.Timeout) as exception: return 0.
            cotacao = 0.
            end_date = datetime.strptime(date, "%Y/%m/%d %H:%M:%S")
            start_date = datetime.strptime((end_date-timedelta(minutes=4)).strftime("%Y/%m/%d %H:%M:%S"), "%Y/%m/%d %H:%M:%S")
            if coin in self.HMI.DBManager.GetMoedasFiat():
                try:
                    data = get_data(coin+"USD=X", start_date=start_date, end_date=end_date, interval = "1m")
                    cotacao = round(data["close"][-1],8)
                except Exception as e:
                    logger.warning(f"GetCoinCotacaoEmUSD_EmDataEspecifica: método 1 (yahoo_fin) falhou para {coin}: {e}")
                    try: # Try second method
                        data = web.get_data_yahoo(coin+"USD=X", start=start_date, end=end_date, interval = "1m") # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                        cotacao = round(data["Close"][-1],8)
                    except Exception as e:
                        logger.warning(f"GetCoinCotacaoEmUSD_EmDataEspecifica: erro na recuperação da cotação do ativo {coin}: {e}")
            else:
                try: # Try first method
                    data = get_data(coin+"-USD", start_date=start_date, end_date=end_date, interval = "1m")
                    cotacao = round(data["close"][-1],8)
                except Exception as e:
                    logger.warning(f"GetCoinCotacaoEmUSD_EmDataEspecifica: método 1 (yahoo_fin) falhou para {coin}: {e}")
                    try: # Try second method
                        data = web.get_data_yahoo(coin+"-USD", start=start_date, end=end_date, interval = "1m") # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                        cotacao = round(data["Close"][-1],8)
                    except Exception as e:
                        logger.warning(f"GetCoinCotacaoEmUSD_EmDataEspecifica: erro na recuperação da cotação do ativo {coin}: {e}")
            return round(cotacao, 8)

        CotacaoCoinEmCurrency = 0.
        # print("\nBuscando cotação de ",coin) # Debug
        if coin == currency: CotacaoCoinEmCurrency = 1.
        else:
            if date == '':
                if currency in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"]: CotacaoUSD = 1. # O próprio dólar em dólar
                else: CotacaoUSD = GetDolarCotacao(currency) # Cotação do dólar na moeda corrente

                if coin in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"]: CotacaoCoinEmUSD = 1. # A cotação já está em dólar
                else: CotacaoCoinEmUSD = GetCoinCotacaoEmUSD(coin)
            else:
                if currency in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"]: CotacaoUSD = 1. # O próprio dólar em dólar
                else: CotacaoUSD = GetDolarCotacao_EmDataEspecifica(currency, date) # Cotação do dólar na moeda corrente

                if coin in ["USD", "BUSD", "USDT", "USDC", "USDP", "TUSD"]: CotacaoCoinEmUSD = 1. # A cotação já está em dólar
                else: CotacaoCoinEmUSD = GetCoinCotacaoEmUSD_EmDataEspecifica(coin, date)

            CotacaoCoinEmCurrency = round(CotacaoCoinEmUSD * CotacaoUSD, 8) # Converte para a moeda corrente

        # print('Cotacao '+coin+' em '+currency+': ', CotacaoCoinEmCurrency) # Debug
        return CotacaoCoinEmCurrency, CotacaoUSD

    def OnGetCotacao(self, ativo, currency):
        # Slot for QuoteRequest.stock_requested. Runs the fetch off the calling thread and commits via DBManager.SetQuoteFromFetch.
        BP(ThreadName='Thread_GetCotacao_Loading', HMI=self.HMI, ativo=ativo, currency=currency).start()

    def OnGetCotacaoCripto(self, ativo, currency):
        # Slot for QuoteRequest.cripto_requested. Runs the fetch off the calling thread and commits via DBManager.SetQuoteFromFetch.
        BP(ThreadName='Thread_GetCotacaoCripto_Loading', HMI=self.HMI, ativo=ativo, currency=currency).start()


    def isShare(self, ShareToBeChecked):
        # return True # Debug pra quando desliga a busca online, fica mais rápido pra testes
        IsShare = False
        cotacaoTeste = 0
        start_date = datetime.strptime((datetime.now()-timedelta(days=2)).strftime("%Y/%m/%d"), "%Y/%m/%d")

        # check if Share is in yahoo

        url = "https://finance.yahoo.com"; timeout = 5
        try: request = requests.get(url, timeout=timeout) # Testa conexão com a internet
        except (requests.ConnectionError, requests.Timeout) as exception: return IsShare, 0

        try:
            data = get_data(ShareToBeChecked+".SA", start_date=start_date)
            cotacaoTeste = float(data["close"][-1])
            IsShare = True
        except Exception as e:
            logger.warning(f"isShare: método 1 (yahoo_fin, .SA) falhou para {ShareToBeChecked}: {e}")
            try:
                data = web.get_data_yahoo(ShareToBeChecked+".SA", start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                cotacaoTeste = float(data["Close"][-1])
                IsShare = True
            except Exception as e:
                logger.warning(f"isShare: método 2 (pandas_datareader, .SA) falhou para {ShareToBeChecked}: {e}")
                try:
                    data = get_data(ShareToBeChecked, start_date=start_date)
                    cotacaoTeste = float(data["close"][-1])
                    IsShare = True
                except Exception as e:
                    logger.warning(f"isShare: método 3 (yahoo_fin, sem .SA) falhou para {ShareToBeChecked}: {e}")
                    try:
                        data = web.get_data_yahoo(ShareToBeChecked, start=start_date) # Não funciona bem, apresenta BUGs em momentos aleatórios, mas pode ser uma solução
                        cotacaoTeste = float(data["Close"][-1])
                        IsShare = True
                    except Exception as e:
                        logger.warning(f"isShare: método 4 (pandas_datareader, sem .SA) falhou para {ShareToBeChecked}: {e}")
                        cotacaoTeste = 0
                        IsShare = False
        finally:
            # time.sleep(1) # Antibug?
            return IsShare, round(cotacaoTeste,2)

    def busca_carteira_teorica(self, indice, espera = 4):
        '''
        Essa função retorna um df com informações sobre o indice solicitado.
        Para chamar essa função use: exemplo: self.busca_carteira_teorica("IBOV")
        '''
        # print("Buscando Índice "+indice+"...") # Debug
        self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nRecuperando informações online.")
        self.HMI.LW.pbar.setValue(1)
        df = []
        url = "https://sistemaswebb3-listados.b3.com.br/indexPage/day/"+indice.upper()+"?language=pt-br"
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/66.0.3359.181 Safari/537.36")
            options.add_argument('--window-size=1280,1024')
            options.add_argument("--incognito")
            browser = webdriver.Chrome(options=options, service=Service(caminho_chromedriver()))
            browser.set_window_size(1280, 1024)
            DownloadsPath = str(Path.home() / "Downloads")
            browser.command_executor._commands["send_command"] = ("POST", '/session/$sessionId/chromium/send_command')
            params = {'cmd': 'Page.setDownloadBehavior', 'params': {'behavior': 'allow', 'downloadPath': DownloadsPath}}
            browser.execute("send_command", params)
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nRecuperando informações online.\nConectando ao servidor")
            # print("Abriu navegador") # Debug
            self.HMI.LW.pbar.setValue(20)
            time.sleep(1) # Depende do PC
            browser.get(url)
            # print("Abriu url") # Debug
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nRecuperando informações online.\nConectando ao servidor")
            self.HMI.LW.pbar.setValue(40)
            time.sleep(espera) # Depende do server e da velocidade da internet
            browser.find_element(By.ID, "segment").send_keys("Setor de Atuação")
            # print("Selecionou Setor de Atuação") # Debug
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nRecuperando informações online.\nConectando ao servidor")
            self.HMI.LW.pbar.setValue(50)
            time.sleep(2) # Depende do server
            browser.find_element(By.LINK_TEXT, "Download").click()
            # print("Baixando csv...") # Debug
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nRecuperando informações online.\nBaixando csv...")
            self.HMI.LW.pbar.setValue(70)
            time.sleep(espera) # Depende do server e da velocidade da internet
            browser.close()
            # print("Fechou navegador\nSubstituindo arquivo no destino") # Debug
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nAtualizando informações.\nFechou navegador\nSubstituindo arquivo no destino")
            self.HMI.LW.pbar.setValue(80)

            list_of_files = glob.glob(DownloadsPath+"/*")
            Last_File = max(list_of_files, key=os.path.getctime)
            try:
                os.remove(os.getcwd()+"\\IBOV.csv")
            except Exception as e:
                print(e, traceback.format_exception(None, e, e.__traceback__))
            shutil.move(Last_File, os.getcwd()+"\\IBOV.csv")
            # print("Lendo arquivo csv") # Debug
            self.HMI.LW.pbar.setValue(90)
            self.HMI.LW.Label_Titulo.setText("Atualizando lista de Setores\nPor favor aguarde...\nAtualizando informações.\nLendo arquivo csv...")
            df = pd.read_csv("IBOV.csv", sep=";", encoding="ISO-8859-1", skipfooter=2, engine="python", thousands=".", decimal=",", header=1, index_col=False)
            # print("Leitura realizada com sucesso.") # Debug
            self.HMI.LW.Label_Titulo.setText("Lista de setores atualizada.")
            self.HMI.LW.Label_Titulo.setStyleSheet('color: green')
            self.HMI.LW.pbar.setValue(100)
            try:
                os.remove(os.getcwd()+"\\IBOV.csv")
            except Exception as e:
                print(e, traceback.format_exception(None, e, e.__traceback__))
            time.sleep(2) # Tempo pra ler que deu certo
            self.HMI.LW.close()
        except Exception as error:
            # print("Ocorreu um erro inesperado.\nTente novamente mais tarde.") # Debug
            self.HMI.LW.Label_Titulo.setStyleSheet('color: red')
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 8\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 7\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 6\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 5\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 4\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 3\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 2\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.Label_Titulo.setText("Ocorreu um erro inesperado:\nEssa janela fechará automaticamente em 1\n"+str(error))
            time.sleep(1) # Tempo pra ler que deu errado
            self.HMI.LW.close()
            df = []
        finally: return df