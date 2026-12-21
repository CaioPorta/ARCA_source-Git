# -*- coding: utf-8 -*-
"""Helpers dos testes de tests/core/ (sem HMI).

Fakes, factories de manager e carregamento dos scripts da CI que
antes moravam dentro dos arquivos test_*.py. Arquivo de teste só
define testes: helper/fixture/constante compartilhada ou de apoio
fica aqui, em tests/libs/, ou no conftest mais próximo.
"""
import importlib.util
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..",
                                "src", "app"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import src.app.core.DBManager as DBManager
from src.app.core.DBManager import DBManager as _DBManagerClasse


class _DBManagerQuebrado:
    def GetCorretoras(self, bolsa_ou_cripto):
        raise RuntimeError('banco indisponivel')


class _HMIQuebrada:
    DBManager = _DBManagerQuebrado()


class _LoggerFalso:
    def __init__(self):
        self.mensagens = []

    def exception(self, mensagem):
        self.mensagens.append(mensagem)


def _manager_com_hold(hold):
    manager = _DBManagerClasse.__new__(_DBManagerClasse)
    cabecalhos = [('col%d' % i,) for i in range(13)]
    cabecalhos += [('EstoqueDe¨BTC',), ('HoldDe¨BTC',), ('StakeDe¨BTC',),
                   ('CustoDe¨BTC',)]
    linha = [0] * 13 + [0, hold, 0, 0]
    manager.GetDataDB = lambda command, params='': ([linha], cabecalhos)
    return manager


def _manager_sem_conexao():
    return DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)


def _manager_banco_vazio(tmp_path):
    manager = _manager_sem_conexao()
    manager.ConnectToDB(os.path.join(str(tmp_path), "vazio.db"))
    return manager


def _manager_cripto_btc_so_numa_corretora(tmp_path):
    """Manager com BTC (estoque 1, cotação manual 100) numa
    corretora cripto e uma segunda corretora sem a moeda."""
    manager = _manager_banco_vazio(tmp_path)
    manager.CreateTableInCurrentDB(
        'Perfil', [('Usuário', 'TEXT'), ('MoedaCorrente', 'TEXT')])
    manager.AddRowInCurrentDB(
        'Perfil', [('Usuário', 'tester'), ('MoedaCorrente', 'BRL')])
    manager.CreateTableInCurrentDB(
        'Cotações', [('Modo', 'TEXT'), ('DataDeAtualização', 'DATETIME'),
                     ('Ativo', 'TEXT'), ('Cotação', 'REAL')])
    manager.AddRowInCurrentDB(
        'Cotações', [('Modo', 'Manual'),
                     ('DataDeAtualização', '2026-01-01 00:00:00'),
                     ('Ativo', 'BTC'), ('Cotação', 100.0)])
    manager.CreateTableInCurrentDB(
        'OPs¨Binance¨Cripto¨Refinado',
        [('ParEsquerdo', 'TEXT'), ('ParDireito', 'TEXT'),
         ('EstoqueDe¨BTC', 'REAL'), ('HoldDe¨BTC', 'REAL'),
         ('StakeDe¨BTC', 'REAL')])
    manager.AddRowInCurrentDB(
        'OPs¨Binance¨Cripto¨Refinado',
        [('ParEsquerdo', 'BTC'), ('ParDireito', 'BRL'),
         ('EstoqueDe¨BTC', 1.0), ('HoldDe¨BTC', 0.0),
         ('StakeDe¨BTC', 0.0)])
    manager.CreateTableInCurrentDB(
        'OPs¨Outra¨Cripto¨Refinado',
        [('ParEsquerdo', 'TEXT'), ('ParDireito', 'TEXT')])
    return manager


def _record(mensagem, nivel=logging.ERROR):
    return logging.LogRecord(
        "APP", nivel, __file__, 1, mensagem, (), None)


REPO_ROOT = Path(__file__).resolve().parents[2]


def _carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, REPO_ROOT / caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


ci_partitions = _carregar("ci_partitions", "scripts/ci_partitions.py")


report_charts = _carregar("report_charts", "scripts/report_charts.py")


def criar_get_data_falso(capturado):
    """get_data falso do yahoo_fin: captura ticker/kwargs recebidos."""
    def get_data_falso(ticker, **kwargs):
        capturado['ticker'] = ticker
        capturado['kwargs'] = kwargs
        return {'close': [10.0, 12.345]}
    return get_data_falso


def criar_thread_falsa(partidas):
    """Classe de thread falsa: start() registra o nome em partidas."""
    class ThreadFalsa:
        def __init__(self, ThreadName, HMI):
            self.ThreadName = ThreadName

        def start(self):
            partidas.append(self.ThreadName)
    return ThreadFalsa


class _DBManagerFalsoTickers:
    """DBManager falso: SetAllTickers guarda a lista em capturado."""

    def __init__(self, capturado):
        self._capturado = capturado

    def SetAllTickers(self, tickers):
        self._capturado['tickers'] = tickers


class _HMIFalsaTickers:
    """HMI falsa mínima com o DBManager falso de tickers."""

    def __init__(self, capturado):
        self.DBManager = _DBManagerFalsoTickers(capturado)


def criar_hmi_falsa(capturado):
    return _HMIFalsaTickers(capturado)


def _manager_ativo_bolsa(tipo, subtipo, ativo="PETR4", cotacao=0,
                         estoque=None):
    """Manager com um ativo de bolsa e tabela de operações vazia.

    estoque=None simula ativo recém-adicionado, sem operação: a
    tabela OPs existe, mas não tem linha. Com estoque dado, a
    tabela tem uma linha com esse estoque (coluna 8).
    """
    manager = _DBManagerClasse.__new__(_DBManagerClasse)

    def get_data_db(command, params=''):
        if "SELECT Ativo, Setor FROM Bolsa" in command:
            if list(params) == [tipo, subtipo]:
                return ([(ativo, "Setor")], None)
            return ([], None)
        if "SELECT Ativo FROM Bolsa" in command:
            return ([(ativo,)], None)
        if "sqlite_master" in command:
            return ([("OPs¨" + ativo + "¨XP¨Bolsa¨Bruto",)], None)
        if "SELECT * FROM Corretoras" in command:
            return ([("XP¨Bolsa",)], None)
        if "SELECT * FROM OPs¨" in command:
            if estoque is None:
                return ([], None)
            linha = (None,) * 8 + (estoque,)
            return ([linha], None)
        return ([], None)

    manager.GetDataDB = get_data_db
    manager.GetCotacao = lambda ativo_lido: cotacao
    return manager


def criar_fonte_tickers_que_falha():
    """Fonte tickers_* falsa que falha como um 403 da fonte externa."""
    def fonte():
        raise RuntimeError('403 Forbidden')
    return fonte


def criar_cliente_binance_falso(capturado):
    """Classe Client falsa: conta criações em capturado['criacoes']."""
    class ClienteFalso:
        def __init__(self, api_key, api_secret, requests_params=None):
            capturado['criacoes'] = capturado.get('criacoes', 0) + 1
            capturado['requests_params'] = requests_params
    return ClienteFalso


def criar_cliente_binance_que_falha(capturado):
    """Classe Client falsa cuja criação falha (rede/restrição)."""
    class ClienteQueFalha:
        def __init__(self, api_key, api_secret, requests_params=None):
            capturado['criacoes'] = capturado.get('criacoes', 0) + 1
            raise RuntimeError('Binance indisponivel')
    return ClienteQueFalha


def _manager_cripto_saque_sem_estoque(tmp_path, taxa):
    """Manager com corretora cripto em BRL e um único saque de
    1 BTC sem estoque anterior, com a taxa dada em BTC."""
    manager = _manager_banco_vazio(tmp_path)
    manager.CreateTableInCurrentDB(
        'Corretoras', [('Corretora', 'TEXT'), ('MoedaCorrente', 'TEXT'),
                       ('ContaCorrente', 'REAL')])
    manager.AddRowInCurrentDB(
        'Corretoras', [('Corretora', 'Binance¨Cripto'),
                       ('MoedaCorrente', 'BRL'), ('ContaCorrente', 0.0)])
    manager.CreateTableInCurrentDB(
        'OPs¨Binance¨Cripto¨Bruto',
        [('Observação', 'TEXT'), ('Data', 'DATETIME'), ('Tipo', 'TEXT'),
         ('ParEsquerdo', 'TEXT'), ('ParDireito', 'TEXT'),
         ('Preço', 'REAL'), ('Qqt', 'REAL'), ('Taxa', 'REAL'),
         ('MoedaDaTaxa', 'TEXT'), ('Conversão', 'REAL')])
    manager.AddRowInCurrentDB(
        'OPs¨Binance¨Cripto¨Bruto',
        [('Observação', ' '), ('Data', '2026-01-05 10:00:00'),
         ('Tipo', 'Saque'), ('ParEsquerdo', 'BTC'), ('ParDireito', ''),
         ('Preço', 1.0), ('Qqt', 1.0), ('Taxa', taxa),
         ('MoedaDaTaxa', 'BTC'), ('Conversão', 1.0)])
    manager.CreateTableInCurrentDB(
        'OPs¨Binance¨Cripto¨Refinado', [('Observação', 'TEXT')])
    return manager
