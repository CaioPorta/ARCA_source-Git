# -*- coding: utf-8 -*-
"""GetAllTickers: parsing, cache local e falha das fontes frágeis."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import pytest

import core.YahooFinance as YF

from tests.libs.core_helpers import (
    criar_cliente_binance_falso,
    criar_cliente_binance_que_falha,
    criar_fonte_tickers_que_falha,
    criar_hmi_falsa,
)


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_preserva_primeiro_ticker(monkeypatch, tmp_path):
    """
    O primeiro ticker válido não é descartado no parsing.

    Condições iniciais:
    - Fontes de ativos trazem tickers repetidos e inválidos.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes e destino simulados; marker `cotacao_sem_stub` ativo.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular as fontes com tickers, duplicado, vazio e não-texto.
    2 - Executar GetAllTickers capturando a lista entregue ao DBManager.
    3 - Conferir lista ordenada, sem duplicado e com o primeiro ticker.
    """
    fontes = {
        'tickers_dow': ['ZZZ', 'AAA'],
        'tickers_ftse100': ['AAA', ''],
        'tickers_ftse250': [None],
        'tickers_ibovespa': ['PETR4'],
        'tickers_nasdaq': [],
        'tickers_nifty50': [],
        'tickers_niftybank': [],
        'tickers_other': ['  VALE3  '],
        'tickers_sp500': [],
    }
    for nome, tickers in fontes.items():
        monkeypatch.setattr(YF, nome, lambda tickers=tickers: tickers, raising=False)
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS',
                        tmp_path / 'all_tickers_cache.json')
    capturado = {}

    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers com as fontes simuladas </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> AAA, o primeiro ticker válido, continua na lista </RESULT>
    assert capturado['tickers'] == ['AAA', 'PETR4', 'VALE3', 'ZZZ']


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_cache_fresco_dispensa_fontes(monkeypatch, tmp_path):
    """
    Cache fresco é usado sem consultar as fontes externas.

    Condições iniciais:
    - Cache local de tickers gravado agora.
    - Fontes externas indisponíveis.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes, cache e destino simulados; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache fresco e simular todas as fontes falhando.
    2 - Executar GetAllTickers.
    3 - Conferir que a lista entregue é a do cache.
    """
    caminho = tmp_path / 'all_tickers_cache.json'
    caminho.write_text(json.dumps(
        {'timestamp': time.time(), 'tickers': ['PETR4', 'VALE3']}),
        encoding='utf-8')
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS', caminho)
    for nome in YF.FONTES_TICKERS:
        monkeypatch.setattr(YF, nome, criar_fonte_tickers_que_falha(),
                            raising=False)
    capturado = {}
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers com cache fresco </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> A lista do cache é entregue, sem depender das fontes </RESULT>
    assert capturado['tickers'] == ['PETR4', 'VALE3']


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_falha_parcial_une_cache_vencido(monkeypatch, tmp_path):
    """
    Uma fonte com 403 não derruba as outras nem perde o cache anterior.

    Condições iniciais:
    - Cache local de tickers vencido com um ticker antigo.
    - Uma fonte externa falha; as demais respondem.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes, cache e destino simulados; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache vencido e simular uma fonte falhando.
    2 - Executar GetAllTickers.
    3 - Conferir a união e a validade antiga preservada no cache.
    """
    caminho = tmp_path / 'all_tickers_cache.json'
    timestamp_vencido = time.time() - YF.VALIDADE_CACHE_TICKERS_SEGUNDOS - 60
    caminho.write_text(json.dumps(
        {'timestamp': timestamp_vencido, 'tickers': ['ANTIGO3']}),
        encoding='utf-8')
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS', caminho)
    for nome in YF.FONTES_TICKERS:
        monkeypatch.setattr(YF, nome, lambda: ['PETR4'], raising=False)
    monkeypatch.setattr(YF, 'tickers_ibovespa',
                        criar_fonte_tickers_que_falha(), raising=False)
    capturado = {}
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers com uma fonte falhando </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> Lista une o obtido ao cache e a validade não é renovada </RESULT>
    assert capturado['tickers'] == ['ANTIGO3', 'PETR4']
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    assert dados['timestamp'] == timestamp_vencido
    assert dados['tickers'] == ['ANTIGO3', 'PETR4']


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_falha_total_usa_cache_vencido(monkeypatch, tmp_path):
    """
    Com todas as fontes fora, o cache vencido ainda serve a lista.

    Condições iniciais:
    - Cache local de tickers vencido.
    - Todas as fontes externas indisponíveis.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes, cache e destino simulados; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache vencido e simular todas as fontes falhando.
    2 - Executar GetAllTickers.
    3 - Conferir que a lista entregue é a do cache vencido.
    """
    caminho = tmp_path / 'all_tickers_cache.json'
    caminho.write_text(json.dumps({
        'timestamp': time.time() - YF.VALIDADE_CACHE_TICKERS_SEGUNDOS - 60,
        'tickers': ['PETR4']}), encoding='utf-8')
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS', caminho)
    for nome in YF.FONTES_TICKERS:
        monkeypatch.setattr(YF, nome, criar_fonte_tickers_que_falha(),
                            raising=False)
    capturado = {}
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers sem nenhuma fonte </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> A lista do cache vencido é entregue </RESULT>
    assert capturado['tickers'] == ['PETR4']


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_falha_total_sem_cache_preserva_banco(
        monkeypatch, tmp_path):
    """
    Sem fonte e sem cache, nada é gravado por cima da lista do banco.

    Condições iniciais:
    - Nenhum cache local de tickers.
    - Todas as fontes externas indisponíveis.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes, cache e destino simulados; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular todas as fontes falhando, sem cache.
    2 - Executar GetAllTickers.
    3 - Conferir que nenhuma lista foi entregue para gravação.
    """
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS',
                        tmp_path / 'all_tickers_cache.json')
    for nome in YF.FONTES_TICKERS:
        monkeypatch.setattr(YF, nome, criar_fonte_tickers_que_falha(),
                            raising=False)
    capturado = {}
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers sem fonte e sem cache </ACTION>
    resultado = yahoo.GetAllTickers()
    # <RESULT> Retorno vazio e nenhuma gravação no banco </RESULT>
    assert resultado == []
    assert capturado == {}


@pytest.mark.cotacao_sem_stub
def test_get_all_tickers_sucesso_total_grava_cache(monkeypatch, tmp_path):
    """
    Sucesso em todas as fontes grava o cache com validade renovada.

    Condições iniciais:
    - Nenhum cache local de tickers.
    - Todas as fontes externas respondem.
    - Sem internet necessária.

    Aspectos técnicos:
    - Fontes, cache e destino simulados; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular todas as fontes respondendo, sem cache.
    2 - Executar GetAllTickers.
    3 - Conferir a lista entregue e o cache gravado.
    """
    caminho = tmp_path / 'all_tickers_cache.json'
    monkeypatch.setattr(YF, 'CAMINHO_CACHE_TICKERS', caminho)
    for nome in YF.FONTES_TICKERS:
        monkeypatch.setattr(YF, nome, lambda: ['PETR4'], raising=False)
    capturado = {}
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    yahoo.HMI = criar_hmi_falsa(capturado)
    # <ACTION> Executar GetAllTickers com todas as fontes </ACTION>
    yahoo.GetAllTickers()
    # <RESULT> Lista entregue e cache gravado com a mesma lista </RESULT>
    assert capturado['tickers'] == ['PETR4']
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    assert dados['tickers'] == ['PETR4']
    assert dados['timestamp'] > time.time() - 60


@pytest.mark.cotacao_sem_stub
def test_cliente_binance_so_nasce_no_primeiro_uso(monkeypatch):
    """
    O cliente Binance é criado uma única vez, só quando pedido.

    Condições iniciais:
    - Cliente Binance ainda não criado.
    - Sem internet necessária.

    Aspectos técnicos:
    - Classe Client simulada; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Pedir o cliente Binance duas vezes.
    2 - Conferir uma única criação, com timeout, e o mesmo objeto.
    """
    capturado = {}
    monkeypatch.setattr(YF, 'Client', criar_cliente_binance_falso(capturado))
    monkeypatch.setattr(YF, '_binance_client', None)
    monkeypatch.setattr(YF, '_binance_client_tentado', False)
    # <ACTION> Pedir o cliente Binance duas vezes </ACTION>
    primeiro = YF.get_binance_client()
    segundo = YF.get_binance_client()
    # <RESULT> Uma criação com timeout de 5s e o mesmo cliente </RESULT>
    assert primeiro is segundo
    assert capturado['criacoes'] == 1
    assert capturado['requests_params'] == {'timeout': 5}


@pytest.mark.cotacao_sem_stub
def test_cliente_binance_indisponivel_retorna_none(monkeypatch):
    """
    Falha ao criar o cliente Binance vira None, sem tentar de novo.

    Condições iniciais:
    - Cliente Binance ainda não criado.
    - Binance indisponível na criação.
    - Sem internet necessária.

    Aspectos técnicos:
    - Classe Client simulada; marker `cotacao_sem_stub`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Pedir o cliente Binance duas vezes com a criação falhando.
    2 - Conferir None nas duas e uma única tentativa.
    """
    capturado = {}
    monkeypatch.setattr(YF, 'Client',
                        criar_cliente_binance_que_falha(capturado))
    monkeypatch.setattr(YF, '_binance_client', None)
    monkeypatch.setattr(YF, '_binance_client_tentado', False)
    # <ACTION> Pedir o cliente Binance duas vezes </ACTION>
    primeiro = YF.get_binance_client()
    segundo = YF.get_binance_client()
    # <RESULT> None nas duas, com uma única tentativa de criação </RESULT>
    assert primeiro is None
    assert segundo is None
    assert capturado['criacoes'] == 1
