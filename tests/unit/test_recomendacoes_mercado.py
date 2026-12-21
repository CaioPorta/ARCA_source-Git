# -*- coding: utf-8 -*-
"""Testes de core/RecomendacoesMercado: conexão com as APIs,
recuperação dos dados e comportamento sem internet.

Padrão do repo (review da PR #9): cada teste tem docstring com o
objetivo e os principais passos, e comentários com balizas
# <ACTION> </ACTION> / # </RESULT> </RESULT> no corpo. A rede é
simulada no urlopen, sem depender de serviço externo no CI.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'app'))

import urllib.error

import pytest

import core.RecomendacoesMercado as Rec
from tests.libs.recomendacoes_helpers import (
    _RespostaFake, _urlopen_brapi, _urlopen_falha, _urlopen_ok,
    _urlopen_proibido, _urlopen_sem_internet,
    gravar_cache_brapi, gravar_cache_tradingview,
    registro_recomendacao)

# Token da brapi isolado em tmp em todos os testes deste arquivo
# (fixture em tests/unit/conftest.py; antes era autouse aqui).
pytestmark = pytest.mark.usefixtures("_token_isolado")

def test_classificar_buckets():
    """
    Classificação Compra/Neutro/Venda a partir do score.

    Condições iniciais:
    - Scores positivos, nulos, negativos e ausente para classificar.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Classificar scores positivos, nulos e negativos.
    2 - Conferir o bucket de cada score, inclusive score ausente.
    """
    # <ACTION> Executar a operação testada </ACTION>
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert Rec.classificar(0.9) == Rec.COMPRA
    assert Rec.classificar(0.1) == Rec.NEUTRO
    assert Rec.classificar(0.0) == Rec.NEUTRO
    assert Rec.classificar(-0.1) == Rec.NEUTRO
    assert Rec.classificar(-0.9) == Rec.VENDA
    assert Rec.classificar(None) == Rec.NEUTRO

def test_normalizar_tradingview():
    """
    Normalização do payload do TradingView.

    Condições iniciais:
    - Dados do TradingView com e sem score.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Normalizar um payload com score válido e um sem score.
    2 - Conferir tickers mantidos e recomendações classificadas.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    payload = {'data': [
        {'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]},
        {'s': 'BMFBOVESPA:VALE3', 'd': ['VALE3', 54.6, -0.42]},
        {'s': 'BMFBOVESPA:XXXX3', 'd': ['XXXX3', 1.0, None]},
    ]}
    registros = Rec.normalizar_tradingview(payload)
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4', 'VALE3']
    assert registros[0]['recomendacao'] == Rec.COMPRA
    assert registros[1]['recomendacao'] == Rec.VENDA

def test_score_brapi_tendencia_alta_e_baixa():
    """
    Score calculado da brapi em tendência de alta e de baixa.

    Condições iniciais:
    - Séries de preços subindo, descendo e curta demais.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Calcular o score de séries subindo, descendo e curta demais.
    2 - Conferir sinal do score e ausência de score sem histórico.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    alta = [10.0 + i * 0.1 for i in range(250)]
    baixa = [35.0 - i * 0.1 for i in range(250)]
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert Rec.calcular_score_brapi(alta) > 0.5
    assert Rec.calcular_score_brapi(baixa) < -0.5
    assert Rec.calcular_score_brapi([10.0] * 30) is None

def test_normalizar_brapi():
    """
    Normalização dos resultados da brapi.

    Condições iniciais:
    - Ativos com e sem histórico de preços.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Normalizar ativo com histórico e ativo sem histórico.
    2 - Conferir que só o ativo com histórico entra, como Compra.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    resultados = [{
        'symbol': 'PETR4', 'regularMarketPrice': 38.9,
        'historicalDataPrice': [
            {'close': 10.0 + i * 0.1, 'adjustedClose': 10.0 + i * 0.1}
            for i in range(250)],
    }, {'symbol': 'SEM3', 'regularMarketPrice': 1.0,
        'historicalDataPrice': []}]
    registros = Rec.normalizar_brapi(resultados)
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert len(registros) == 1
    assert registros[0]['ticker'] == 'PETR4'
    assert registros[0]['recomendacao'] == Rec.COMPRA

def test_top_compra_venda():
    """
    Top 10 Compra e Top 10 Venda ordenados pelo score.

    Condições iniciais:
    - 15 compras, 15 vendas e 1 neutro.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Montar 15 compras, 15 vendas e um neutro.
    2 - Conferir tamanho, ordem e pureza dos dois Top 10.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    registros = [registro_recomendacao('A%d' % i, 'F', 0.2 + i * 0.05, preco=None) for i in range(15)]
    registros += [registro_recomendacao('V%d' % i, 'F', -0.2 - i * 0.05, preco=None) for i in range(15)]
    registros.append(registro_recomendacao('NEUTRO3', 'F', 0.0, preco=None))
    compras = Rec.top_compra(registros)
    vendas = Rec.top_venda(registros)
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert len(compras) == 10 and compras[0]['ticker'] == 'A14'
    assert len(vendas) == 10 and vendas[0]['ticker'] == 'V14'
    assert all(r['recomendacao'] == Rec.COMPRA for r in compras)

def test_convergencias():
    """
    Convergência entre fontes (★).

    Condições iniciais:
    - Duas fontes concordando, discordando e neutras.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Montar duas fontes concordando, discordando e neutras.
    2 - Conferir que só o ticker concordante em Compra converge.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    por_fonte = {
        Rec.FONTE_TRADINGVIEW: {'erro': None, 'registros': [
            registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.6, preco=None),
            registro_recomendacao('VALE3', Rec.FONTE_TRADINGVIEW, -0.6, preco=None),
            registro_recomendacao('ITUB4', Rec.FONTE_TRADINGVIEW, 0.0, preco=None)]},
        Rec.FONTE_BRAPI: {'erro': None, 'registros': [
            registro_recomendacao('PETR4', Rec.FONTE_BRAPI, 0.4, preco=None),
            registro_recomendacao('VALE3', Rec.FONTE_BRAPI, 0.4, preco=None),
            registro_recomendacao('ITUB4', Rec.FONTE_BRAPI, 0.0, preco=None)]},
    }
    convergentes = Rec.convergencias(por_fonte)
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert set(convergentes) == {'PETR4'}
    assert convergentes['PETR4']['recomendacao'] == Rec.COMPRA
    assert len(convergentes['PETR4']['fontes']) == 2

def test_coletar_todas_isola_falha(monkeypatch):
    """
    Falha de uma fonte não derruba a outra.

    Condições iniciais:
    - Uma fonte funcionando e outra falhando.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; coletores substituídos por registros sintéticos.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular uma fonte OK e outra levantando ErroFonte.
    2 - Conferir registros da fonte OK e erro isolado na outra.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_TRADINGVIEW,
                        lambda: [registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.5, preco=None)])
    monkeypatch.setitem(Rec.COLETORES, Rec.FONTE_BRAPI,
                        lambda: (_ for _ in ()).throw(Rec.ErroFonte('caiu')))
    resultado = Rec.coletar_todas()
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert resultado[Rec.FONTE_TRADINGVIEW]['erro'] is None
    assert resultado[Rec.FONTE_BRAPI]['erro'] == 'caiu'
    assert set(resultado) == set(Rec.FONTES)

def test_api_tradingview_conexao_e_recuperacao(monkeypatch):
    """
    Conexão com a API do TradingView e recuperação dos dados.

    Condições iniciais:
    - Resposta do TradingView disponível.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; `urlopen` substituído por resposta sintética.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular a resposta do scanner e coletar.
    2 - Conferir tickers, URL, sinal mensal e timeout finito.
    """
    capturado = {}
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    payload = {'data': [
        {'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]},
        {'s': 'BMFBOVESPA:VALE3', 'd': ['VALE3', 54.6, -0.42]}]}
    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_ok(payload, capturado))
    registros = Rec.coletar_tradingview()
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4', 'VALE3']
    assert 'scanner.tradingview.com' in capturado['url']
    # Sinal mensal (horizonte > 6 meses) e timeout finito: sem rede a
    # coleta falha em tempo limitado, não trava o app.
    assert 'Recommend.All|1M' in capturado['corpo']['columns']
    assert capturado['timeout'] and capturado['timeout'] <= 60

def test_api_brapi_conexao_e_recuperacao(monkeypatch):
    """
    Conexão com a API da brapi e recuperação dos dados.

    Condições iniciais:
    - Token salvo e respostas da brapi disponíveis.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; token de teste no arquivo isolado e `urlopen` substituído por respostas sintéticas.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular lista de ativos e histórico, com token.
    2 - Conferir ticker recuperado, header de autorização e chamadas.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    Rec.salvar_token_brapi('token-de-teste')
    chamadas = []

    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_brapi(chamadas))
    registros = Rec.coletar_brapi()
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']
    assert len(chamadas) == 2  # lista de ativos + histórico

def test_api_brapi_sem_token_nao_chama_rede(monkeypatch):
    """
    Sem token salvo, a brapi nem chama a rede.

    Condições iniciais:
    - Nenhum token salvo.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; variável de ambiente não conta e `urlopen` proibido (qualquer chamada de rede falha o teste).

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Sem token (variável de ambiente não conta) e rede proibida.
    2 - Conferir ErroFonte pedindo inserção pela GUI.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    monkeypatch.setenv('BRAPI_TOKEN', 'nao-deve-ser-usado')

    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_proibido)
    # <RESULT> Conferir o resultado esperado </RESULT>
    with pytest.raises(Rec.ErroFonte, match='Token brapi'):
        Rec.coletar_brapi()

@pytest.mark.parametrize('falha', [
    urllib.error.URLError('sem internet'),
    urllib.error.HTTPError('https://x', 401, 'Unauthorized', None, None),
    TimeoutError('tempo esgotado'),
])
def test_api_offline_vira_erro_fonte(monkeypatch, falha):
    """
    Sem internet, a coleta vira ErroFonte (não trava).

    Condições iniciais:
    - Coleta do TradingView sem internet, com HTTP 401 ou com timeout (3
      casos).

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; `urlopen` substituído pela falha do caso.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular URLError, HTTP 401 e timeout no urlopen.
    2 - Conferir ErroFonte em cada falha.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>

    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_falha(falha))
    # <RESULT> Conferir o resultado esperado </RESULT>
    with pytest.raises(Rec.ErroFonte):
        Rec.coletar_tradingview()

def test_api_resposta_invalida_vira_erro_fonte(monkeypatch):
    """
    Resposta inválida da API vira ErroFonte.

    Condições iniciais:
    - Resposta da API inválida (HTML em vez de JSON).

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; `urlopen` substituído por resposta sintética.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular HTML no lugar do JSON esperado.
    2 - Conferir ErroFonte.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    monkeypatch.setattr(
        Rec.urllib.request, 'urlopen',
        lambda req, timeout=None: _RespostaFake(b'<html>erro</html>'))
    # <RESULT> Conferir o resultado esperado </RESULT>
    with pytest.raises(Rec.ErroFonte):
        Rec.coletar_tradingview()

def test_api_lista_vazia_vira_erro_fonte(monkeypatch):
    """
    Lista vazia da API vira ErroFonte.

    Condições iniciais:
    - Resposta da API sem nenhum ativo.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; `urlopen` substituído por resposta sintética.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular payload sem ativos.
    2 - Conferir ErroFonte citando lista vazia.
    """
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>
    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_ok({'data': []}))
    # <RESULT> Conferir o resultado esperado </RESULT>
    with pytest.raises(Rec.ErroFonte, match='vazia'):
        Rec.coletar_tradingview()

def test_sem_internet_coletar_todas_coerente(monkeypatch):
    """
    Sem internet, coletar_todas é coerente pra tela.

    Condições iniciais:
    - Sem internet em todas as fontes, com token salvo.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; `urlopen` substituído por falha de rede e token de teste no arquivo isolado.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Simular falha de rede em todas as fontes.
    2 - Conferir erro por fonte, zero registros, sem convergência.
    """
    # App sem internet: nenhuma fonte levanta exceção pra fora; o
    # resultado é coerente pra tela (erro por fonte, zero registros).
    # <ACTION> Preparar o cenário e executar a coleta/classificação </ACTION>

    monkeypatch.setattr(Rec.urllib.request, 'urlopen',
                        _urlopen_sem_internet)
    Rec.salvar_token_brapi('token-de-teste')
    resultado = Rec.coletar_todas()
    # <RESULT> Conferir o resultado esperado </RESULT>
    assert set(resultado) == set(Rec.FONTES)
    for dados in resultado.values():
        assert dados['registros'] == []
        assert dados['erro']
    assert Rec.convergencias(resultado) == {}
    assert Rec.top_compra(resultado[Rec.FONTE_TRADINGVIEW]['registros']) == []

def test_token_brapi_salvar_carregar_remover(_token_isolado):
    """
    Token inserido na GUI persiste local, troca e remove.

    Condições iniciais:
    - Nenhum token salvo no início.

    Aspectos técnicos:
    - Token brapi em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real; arquivo de token temporário ainda vazio.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Salvar, carregar, trocar e remover o token.
    2 - Conferir cada estado e rejeição de token com espaços.
    """
    # <ACTION> Salvar o token como a GUI faz </ACTION>
    Rec.salvar_token_brapi('  abc123  ')
    # <RESULT> Carrega sem espaços e arquivo existe fora do repo </RESULT>
    assert Rec.carregar_token_brapi() == 'abc123'
    assert os.path.isfile(_token_isolado)
    # <ACTION> Trocar o token </ACTION>
    Rec.salvar_token_brapi('xyz789')
    # <RESULT> Novo token vale </RESULT>
    assert Rec.carregar_token_brapi() == 'xyz789'
    # <ACTION> Remover e tentar salvar inválido </ACTION>
    Rec.remover_token_brapi()
    # <RESULT> Sem token; inválido levanta ValueError </RESULT>
    assert Rec.carregar_token_brapi() is None
    with pytest.raises(ValueError):
        Rec.salvar_token_brapi('com espaço')
    with pytest.raises(ValueError):
        Rec.salvar_token_brapi('   ')


def test_cache_tradingview_fresco_dispensa_rede(monkeypatch):
    """
    Cache fresco do TradingView dispensa a rede.

    Condições iniciais:
    - Cache do TradingView gravado agora.

    Aspectos técnicos:
    - Cache do TradingView em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache fresco e proibir a rede.
    2 - Coletar e conferir os registros do cache.
    """
    # <ACTION> Gravar cache fresco, proibir a rede e coletar </ACTION>
    gravar_cache_tradingview(
        [registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.65, preco=38.9)],
        time.time())
    monkeypatch.setattr(Rec.urllib.request, 'urlopen', _urlopen_proibido)
    registros = Rec.coletar_tradingview()
    # <RESULT> Conferir os registros vindos do cache </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']
    assert registros[0]['recomendacao'] == Rec.COMPRA


def test_cache_tradingview_vencido_renova_na_rede(monkeypatch):
    """
    Cache vencido do TradingView é renovado pela rede.

    Condições iniciais:
    - Cache do TradingView vencido e resposta da rede disponível.

    Aspectos técnicos:
    - Cache do TradingView em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache vencido e simular a resposta do scanner.
    2 - Coletar e conferir registros novos e cache renovado.
    """
    # <ACTION> Gravar cache vencido, simular a rede e coletar </ACTION>
    gravar_cache_tradingview(
        [registro_recomendacao('VALE3', Rec.FONTE_TRADINGVIEW, -0.42, preco=54.6)],
        time.time() - Rec.VALIDADE_CACHE_TRADINGVIEW_SEGUNDOS - 1)
    payload = {'data': [{'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]}]}
    monkeypatch.setattr(Rec.urllib.request, 'urlopen', _urlopen_ok(payload))
    registros = Rec.coletar_tradingview()
    # <RESULT> Conferir registros novos e cache renovado </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']
    cache, timestamp = Rec._ler_cache_tradingview()
    assert [r['ticker'] for r in cache] == ['PETR4']
    assert time.time() - timestamp < Rec.VALIDADE_CACHE_TRADINGVIEW_SEGUNDOS


def test_cache_tradingview_vencido_sem_rede_usa_cache(monkeypatch):
    """
    Cache vencido do TradingView é usado quando a rede falha.

    Condições iniciais:
    - Cache do TradingView vencido e rede indisponível.

    Aspectos técnicos:
    - Cache do TradingView em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache vencido e simular a rede indisponível.
    2 - Coletar e conferir os registros do cache vencido.
    """
    # <ACTION> Gravar cache vencido, simular falha de rede e coletar </ACTION>
    gravar_cache_tradingview(
        [registro_recomendacao('PETR4', Rec.FONTE_TRADINGVIEW, 0.65, preco=38.9)],
        time.time() - Rec.VALIDADE_CACHE_TRADINGVIEW_SEGUNDOS - 1)
    monkeypatch.setattr(Rec.urllib.request, 'urlopen', _urlopen_sem_internet)
    registros = Rec.coletar_tradingview()
    # <RESULT> Conferir os registros do cache vencido </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']


def test_cache_brapi_fresco_dispensa_rede(monkeypatch):
    """
    Cache fresco da brapi dispensa a rede.

    Condições iniciais:
    - Cache da brapi gravado agora.

    Aspectos técnicos:
    - Caches em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache fresco e proibir a rede.
    2 - Coletar e conferir os registros e a data de aquisição.
    """
    # <ACTION> Gravar cache fresco, proibir a rede e coletar </ACTION>
    agora = time.time()
    gravar_cache_brapi(
        [registro_recomendacao('PETR4', Rec.FONTE_BRAPI, 0.65, preco=38.9)],
        agora)
    monkeypatch.setattr(Rec.urllib.request, 'urlopen', _urlopen_proibido)
    registros = Rec.coletar_brapi()
    # <RESULT> Conferir registros do cache e data de aquisição </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']
    assert Rec.ultima_aquisicao(Rec.FONTE_BRAPI) == agora


def test_cache_brapi_vencido_sem_rede_usa_cache(monkeypatch):
    """
    Cache vencido da brapi é usado quando a rede falha.

    Condições iniciais:
    - Cache da brapi vencido, token configurado e rede indisponível.

    Aspectos técnicos:
    - Caches em arquivo temporário (`_token_isolado`; `~/.arca` intocado); sem HMI/internet real.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar cache vencido e simular a rede indisponível.
    2 - Coletar e conferir os registros e a data de aquisição.
    """
    # <ACTION> Gravar cache vencido, simular falha e coletar </ACTION>
    vencido = time.time() - Rec.VALIDADE_CACHE_BRAPI_SEGUNDOS - 1
    gravar_cache_brapi(
        [registro_recomendacao('PETR4', Rec.FONTE_BRAPI, 0.65, preco=38.9)],
        vencido)
    Rec.salvar_token_brapi('token-de-teste')
    monkeypatch.setattr(Rec.urllib.request, 'urlopen', _urlopen_sem_internet)
    registros = Rec.coletar_brapi()
    # <RESULT> Conferir registros do cache vencido </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']
    assert Rec.ultima_aquisicao(Rec.FONTE_BRAPI) == vencido
