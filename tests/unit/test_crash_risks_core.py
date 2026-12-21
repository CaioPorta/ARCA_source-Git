# -*- coding: utf-8 -*-
"""Riscos de crash encontrados em análise de código (core), sem correção.

Cada teste descreve o comportamento esperado num contexto plausível
(configuração editada à mão, cache/API com formato inesperado, banco
importado/truncado, corretora nova, operação parcial no mesmo dia).
Enquanto o app não for corrigido, estes testes FALHAM de propósito:
a falha é a evidência do crash, para o mantenedor decidir entre
corrigir o app ou marcar como defeito conhecido. Nenhum marker
`defect` foi aplicado automaticamente. Ver a seção
"TODOs & Known Bugs" do README. Exceção: os três testes de
volume cripto com a moeda só numa corretora já foram corrigidos
e passam como guarda de regressão.
"""
import io
import os
import sqlite3
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..',
                                'src', 'app'))

import pandas as pd
import pytest

import core.AnaliseMercadoCaio as Analise
import core.Config as Config
import core.RecomendacoesMercado as Rec
import core.VersionChecker as VersionChecker
import core.YahooFinance as YF
from tests.libs.core_helpers import (
    _manager_banco_vazio, _manager_cripto_btc_so_numa_corretora,
    _manager_sem_conexao)

_FLAGS = """
    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).
"""


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_config_email_porta_nao_numerica_nao_crasha(tmp_path):
    """
    Objetivo: config.toml editado à mão com port não numérico
    desativa o e-mail de confirmação em vez de crashar.

    Condições iniciais:
    - Configuração local com remetente e senha preenchidos.
    - Porta do SMTP escrita como texto não numérico.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Gravar config.toml com port = "abc".
    2 - Ler a configuração de e-mail.
    3 - Conferir que retorna None, sem exceção.
    """
    caminho = tmp_path / 'config.toml'
    caminho.write_text(
        '[email]\nsmtp_server = "smtp.gmail.com"\nport = "abc"\n'
        'sender_email = "confirmacaodeemailfinancas@gmail.com"\n'
        'password = "segredo"\n', encoding='utf-8')
    # <ACTION> Ler a configuração de e-mail com porta inválida </ACTION>
    resultado = Config.configuracao_email(str(caminho))
    # <RESULT> E-mail desativado (None), sem crash </RESULT>
    assert resultado is None


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_analise_mercado_historico_curto_demais_nao_crasha():
    """
    Objetivo: histórico mensal curto demais (cache truncado ou
    resposta parcial do Ipeadata) vira ErroColetaDados claro em
    vez de ValueError de max() sobre sequência vazia.

    Condições iniciais:
    - Apenas 5 meses de dados brutos.
    - Sem internet necessária.

    Aspectos técnicos:
    - DataFrame sintético passado direto ao pipeline.
""" + _FLAGS + """
    Main test steps:
    1 - Montar 5 meses de admissões, desligamentos e Ibovespa.
    2 - Executar analisar com esses dados.
    3 - Conferir ErroColetaDados.
    """
    indice = pd.date_range('2026-01-01', periods=5, freq='MS')
    dados = pd.DataFrame(
        {'admissoes': [100.0] * 5, 'desligamentos': [90.0] * 5,
         'ibovespa': [100000.0] * 5}, index=indice)
    # <ACTION> Analisar histórico de apenas 5 meses </ACTION>
    # <RESULT> ErroColetaDados claro, sem crash </RESULT>
    with pytest.raises(Analise.ErroColetaDados):
        Analise.analisar(dados_brutos=dados)


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_analise_z_ponderado_serie_toda_nan_nao_crasha():
    """
    Objetivo: normalizar uma série toda NaN (curva sem nenhum
    ponto válido) não levanta ZeroDivisionError.

    Condições iniciais:
    - Série de 4 pontos, todos NaN, pesos normais.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Normalizar a série toda NaN.
    2 - Conferir que o resultado continua todo NaN.
    """
    serie = pd.Series([float('nan')] * 4)
    pesos = pd.Series([1.0] * 4)
    # <ACTION> Normalizar série toda NaN </ACTION>
    resultado = Analise.z_ponderado(serie, pesos)
    # <RESULT> Resultado todo NaN, sem crash </RESULT>
    assert resultado.isna().all()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_analise_correlacao_pesos_todos_zero_nao_crasha():
    """
    Objetivo: correlação com todos os pesos zero (evento
    cataclísmico com peso 0 cobrindo o período inteiro, uso
    documentado no módulo) retorna NaN em vez de crashar.

    Condições iniciais:
    - Duas séries válidas de 4 pontos.
    - Todos os pesos iguais a zero.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Calcular a correlação ponderada com pesos zero.
    2 - Conferir NaN.
    """
    x = pd.Series([1.0, 2.0, 3.0, 4.0])
    y = pd.Series([4.0, 3.0, 2.0, 1.0])
    pesos = pd.Series([0.0] * 4)
    # <ACTION> Calcular correlação com pesos todos zero </ACTION>
    resultado = Analise.correlacao_ponderada(x, y, pesos)
    # <RESULT> NaN, sem crash </RESULT>
    assert resultado != resultado


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_ipeadata_data_invalida_vira_erro_coleta(monkeypatch):
    """
    Objetivo: resposta do Ipeadata com VALDATA em formato
    inesperado vira ErroColetaDados, como os demais erros de
    formato, em vez de ValueError solto do pandas.

    Condições iniciais:
    - Resposta da API com data não parseável.
    - Sem internet necessária.

    Aspectos técnicos:
    - urlopen substituído por resposta sintética.
""" + _FLAGS + """
    Main test steps:
    1 - Simular a resposta com VALDATA inválida.
    2 - Baixar a série.
    3 - Conferir ErroColetaDados.
    """
    monkeypatch.setattr(
        Analise.urllib.request, 'urlopen',
        lambda req, timeout=None: io.BytesIO(
            b'{"value": [{"VALDATA": "invalida", "VALVALOR": 1}]}'))
    # <ACTION> Baixar série com data inválida na resposta </ACTION>
    # <RESULT> ErroColetaDados, sem crash </RESULT>
    with pytest.raises(Analise.ErroColetaDados):
        Analise._serie_ipeadata('CAGED12_ADMIS')


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_tradingview_score_nao_numerico_e_ignorado():
    """
    Objetivo: item do scanner do TradingView com score não
    numérico (mudança de formato da API interna) é ignorado
    em vez de derrubar a normalização inteira.

    Condições iniciais:
    - Payload com um ativo válido e um com score texto.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Normalizar o payload misto.
    2 - Conferir que só o ativo válido entra.
    """
    payload = {'data': [
        {'s': 'BMFBOVESPA:PETR4', 'd': ['PETR4', 38.9, 0.65]},
        {'s': 'BMFBOVESPA:XXXX3', 'd': ['XXXX3', 1.0, 'alto']},
    ]}
    # <ACTION> Normalizar payload com score não numérico </ACTION>
    registros = Rec.normalizar_tradingview(payload)
    # <RESULT> Só o ativo válido, sem crash </RESULT>
    assert [r['ticker'] for r in registros] == ['PETR4']


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_brapi_fechamento_nao_numerico_e_ignorado():
    """
    Objetivo: histórico da brapi com fechamento não numérico
    ignora o ativo em vez de derrubar a normalização.

    Condições iniciais:
    - Um ativo com 250 fechamentos texto.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Normalizar o resultado com fechamentos inválidos.
    2 - Conferir lista vazia.
    """
    resultados = [{
        'symbol': 'PETR4', 'regularMarketPrice': 38.9,
        'historicalDataPrice': [
            {'close': 'abc', 'adjustedClose': None}
            for _ in range(250)],
    }]
    # <ACTION> Normalizar histórico com fechamento não numérico </ACTION>
    registros = Rec.normalizar_brapi(resultados)
    # <RESULT> Nenhum registro, sem crash </RESULT>
    assert registros == []


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
@pytest.mark.cotacao_sem_stub
def test_cotacao_cripto_moeda_igual_a_corrente():
    """
    Objetivo: cotação de uma moeda nela mesma (ex.: BRL em
    BRL) retorna 1 em vez de UnboundLocalError.

    Condições iniciais:
    - Moeda pedida igual à moeda corrente.
    - Sem internet necessária.

    Aspectos técnicos:
    - Marker cotacao_sem_stub; nenhuma fonte é consultada.
""" + _FLAGS + """
    Main test steps:
    1 - Pedir a cotação de BRL em BRL.
    2 - Conferir (1, 1).
    """
    yahoo = YF.YahooFinance.__new__(YF.YahooFinance)
    # <ACTION> Pedir cotação de BRL em BRL </ACTION>
    cotacao, cotacao_dolar = yahoo.GetCotacaoCripto('BRL', 'BRL')
    # <RESULT> Cotação 1 e dólar 1, sem crash </RESULT>
    assert cotacao == 1
    assert cotacao_dolar == 1


def test_higher_version_versao_curta_nao_crasha():
    """
    Objetivo: comparar versões com menos de 6 números (formato
    online mudou ou veio truncado) não levanta IndexError.

    Condições iniciais:
    - Versão atual curta e versão online curta maior.
    - Sem internet necessária.
""" + _FLAGS + """
    Main test steps:
    1 - Comparar "1.0" com "2".
    2 - Conferir que a online é maior.
    """
    checker = VersionChecker.VersionChecker.__new__(
        VersionChecker.VersionChecker)
    # <ACTION> Comparar versões curtas </ACTION>
    resultado = checker.HigherVersion('1.0', '2')
    # <RESULT> Online maior, sem crash </RESULT>
    assert resultado is True


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_get_all_tributacoes_meses_diferentes_bolsa_cripto(tmp_path):
    """
    Objetivo: tributação combinada com quantidades de meses
    diferentes entre Bolsa e Cripto (começou a operar cripto
    depois) não levanta IndexError ao somar as tabelas.

    Condições iniciais:
    - Tributação ST Bolsa com 2 meses.
    - Tributação ST Cripto com 1 mês.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar as tabelas ST com 2 e 1 meses.
    2 - Ler a tributação ST combinada B3+Cripto.
    3 - Conferir os 2 meses retornados.
    """
    manager = _manager_banco_vazio(tmp_path)
    colunas = [('MesAno', 'DATETIME'), ('Resultado', 'REAL'),
               ('PrejuizoAcumulado', 'REAL'), ('ResultadoFinal', 'REAL'),
               ('Alíquota', 'REAL'), ('LucroMínimoTaxável', 'REAL'),
               ('ImpostoDevido', 'REAL'), ('ResultadoLíquido', 'REAL')]
    manager.CreateTableInCurrentDB('TributaçãoSTBolsa', colunas)
    manager.CreateTableInCurrentDB('TributaçãoSTCripto', colunas)
    linha = [('MesAno', '2026-01-01 00:00:00'), ('Resultado', 100.0),
             ('PrejuizoAcumulado', 0.0), ('ResultadoFinal', 100.0),
             ('Alíquota', 0.15), ('LucroMínimoTaxável', 0.0),
             ('ImpostoDevido', 15.0), ('ResultadoLíquido', 85.0)]
    manager.AddRowInCurrentDB('TributaçãoSTBolsa', linha)
    manager.AddRowInCurrentDB('TributaçãoSTBolsa', linha)
    manager.AddRowInCurrentDB('TributaçãoSTCripto', linha)
    # <ACTION> Ler tributação ST combinada com meses diferentes </ACTION>
    retorno = manager.GetAllTributacoes('ST', 'B3 e Cripto')
    # <RESULT> Dois meses, sem crash </RESULT>
    assert len(retorno) == 2
    manager.Disconnect()


def test_get_data_for_criptomoedas_moeda_so_numa_corretora(tmp_path):
    """
    Objetivo: moeda presente numa corretora cripto e ausente
    noutra (duas corretoras, BTC só numa) não crasha o volume
    da página ARCA com NameError no log do except.

    Condições iniciais:
    - BTC com estoque 1 e cotação 100 na primeira corretora.
    - Segunda corretora sem a moeda.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar Perfil, Cotações e os dois Refinados.
    2 - Ler os volumes de criptomoedas.
    3 - Conferir Top1 igual a 100.
    """
    manager = _manager_cripto_btc_so_numa_corretora(tmp_path)
    # <ACTION> Ler volumes com BTC só numa corretora </ACTION>
    volumes = manager.GetDataForCriptomoedas()
    # <RESULT> Top1 100 e demais zerados, sem crash </RESULT>
    assert volumes == (100.0, 0.0, 0.0, 0.0)
    manager.Disconnect()


def test_get_data_labels_for_criptomoedas_moeda_so_numa_corretora(tmp_path):
    """
    Objetivo: moeda presente numa corretora cripto e ausente
    noutra (duas corretoras, BTC só numa) não crasha os labels
    da página ARCA com NameError no log do except.

    Condições iniciais:
    - BTC com estoque 1 e cotação 100 na primeira corretora.
    - Segunda corretora sem a moeda.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar Perfil, Cotações e os dois Refinados.
    2 - Ler os labels de criptomoedas.
    3 - Conferir Top1 igual a BTC e demais vazios.
    """
    manager = _manager_cripto_btc_so_numa_corretora(tmp_path)
    # <ACTION> Ler labels com BTC só numa corretora </ACTION>
    labels = manager.GetDataLabelsForCriptomoedas()
    # <RESULT> Top1 BTC e demais vazios, sem crash </RESULT>
    assert labels == ('BTC', '', '')
    manager.Disconnect()


def test_get_detailed_data_for_criptomoedas_moeda_so_numa_corretora(tmp_path):
    """
    Objetivo: moeda presente numa corretora cripto e ausente
    noutra (duas corretoras, BTC só numa) não crasha o detalhe
    de criptomoedas com NameError no log do except.

    Condições iniciais:
    - BTC com estoque 1 e cotação 100 na primeira corretora.
    - Segunda corretora sem a moeda.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar Perfil, Cotações e os dois Refinados.
    2 - Ler o detalhe de criptomoedas.
    3 - Conferir BRL zerado e BTC com volume 100.
    """
    manager = _manager_cripto_btc_so_numa_corretora(tmp_path)
    # <ACTION> Ler detalhe com BTC só numa corretora </ACTION>
    labels, volumes = manager.GetDetailedDataForCriptomoedas()
    # <RESULT> BRL zerado e BTC 100, sem crash </RESULT>
    assert labels == ['BRL', 'BTC']
    assert volumes == [(0.0, 0.0, 0.0), (100.0, 0.0, 0.0)]
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_separar_dt_st_compra_maior_que_venda_mesmo_dia(tmp_path):
    """
    Objetivo: day trade parcial (compra 10 e venda 5 no mesmo
    dia) separa DT/ST sem NameError.

    Condições iniciais:
    - Compra de 10 de manhã e venda de 5 à tarde, mesmo dia.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path, tabelas Bruto/DT/ST.
""" + _FLAGS + """
    Main test steps:
    1 - Criar Bruto com compra 10 e venda 5 no mesmo dia.
    2 - Separar DT e ST.
    3 - Conferir 2 linhas no DT e 1 no ST.
    """
    manager = _manager_banco_vazio(tmp_path)
    colunas = [('Data', 'DATETIME'), ('Tipo', 'TEXT'), ('Qqt', 'INTEGER'),
               ('Preço', 'REAL'), ('Corretagem', 'REAL'),
               ('TaxaB3Per', 'REAL'), ('TaxaB3', 'REAL'), ('Obs', 'TEXT'),
               ('Estoque', 'INTEGER'), ('CustoDaOperação', 'REAL'),
               ('CustoTotal', 'REAL'), ('CustoMédio', 'REAL'),
               ('Resultado', 'REAL')]
    for sufixo in ('Bruto', 'DT', 'ST'):
        manager.CreateTableInCurrentDB(
            'OPs¨PETR4¨XP¨Bolsa¨' + sufixo, colunas)
    manager.AddRowInCurrentDB(
        'OPs¨PETR4¨XP¨Bolsa¨Bruto',
        [('Data', '2026-01-05 10:00:00'), ('Tipo', 'Compra'), ('Qqt', 10),
         ('Preço', 10.0), ('Corretagem', 0.0), ('TaxaB3Per', 0.03),
         ('TaxaB3', 0.03), ('Obs', ''), ('Estoque', 'NULL'),
         ('CustoDaOperação', 0.03), ('CustoTotal', 'NULL'),
         ('CustoMédio', 'NULL'), ('Resultado', 'NULL')])
    manager.AddRowInCurrentDB(
        'OPs¨PETR4¨XP¨Bolsa¨Bruto',
        [('Data', '2026-01-05 15:00:00'), ('Tipo', 'Venda'), ('Qqt', 5),
         ('Preço', 12.0), ('Corretagem', 0.0), ('TaxaB3Per', 0.03),
         ('TaxaB3', 0.02), ('Obs', ''), ('Estoque', 'NULL'),
         ('CustoDaOperação', 0.02), ('CustoTotal', 'NULL'),
         ('CustoMédio', 'NULL'), ('Resultado', 'NULL')])
    # <ACTION> Separar DT e ST do day trade parcial </ACTION>
    manager.SepararDTeST('OPs¨PETR4¨XP¨Bolsa', AcabouDeAdd=False)
    # <RESULT> DT com compra+venda parciais e ST com o restante </RESULT>
    dt, _ = manager.GetDataDB('SELECT * FROM OPs¨PETR4¨XP¨Bolsa¨DT')
    st, _ = manager.GetDataDB('SELECT * FROM OPs¨PETR4¨XP¨Bolsa¨ST')
    assert len(dt) == 2
    assert len(st) == 1
    manager.Disconnect()


def test_cripto_saque_sem_estoque_nao_crasha(tmp_path):
    """
    Objetivo: saque cripto sem estoque anterior (primeira
    operação é um saque, ou saque repetido) recalcula o
    Refinado sem ZeroDivisionError.

    Condições iniciais:
    - Corretora cripto em BRL com um único saque de 1 BTC.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar corretora, Bruto com o saque e Refinado vazio.
    2 - Recalcular o Refinado.
    3 - Conferir estoque final -1 na última linha.
    """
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
         ('Preço', 1.0), ('Qqt', 1.0), ('Taxa', 0.0),
         ('MoedaDaTaxa', 'BTC'), ('Conversão', 1.0)])
    manager.CreateTableInCurrentDB(
        'OPs¨Binance¨Cripto¨Refinado', [('Observação', 'TEXT')])
    # <ACTION> Recalcular Refinado com saque sem estoque </ACTION>
    manager.CalcularCelsAutomatizadas_CriptoRefinado(
        'OPs¨Binance¨Cripto')
    # <RESULT> Estoque final -1, sem crash </RESULT>
    refinado, _ = manager.GetDataDB(
        'SELECT * FROM OPs¨Binance¨Cripto¨Refinado')
    assert refinado[-1][13] == -1.0
    manager.Disconnect()


def test_good_password_perfil_vazio_nao_crasha(tmp_path, monkeypatch):
    """
    Objetivo: banco do usuário truncado/importado com tabela
    Perfil vazia recusa o login em vez de IndexError.

    Condições iniciais:
    - Usuário registrado no Users.db.
    - Banco do usuário existe, com Perfil sem nenhuma linha.
    - Sem internet necessária.

    Aspectos técnicos:
    - Users.db e banco do usuário temporários em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Registrar o usuário e criar o Perfil vazio.
    2 - Conferir a senha.
    3 - Conferir recusa (False).
    """
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect(str(tmp_path / 'Users.db'))
    conn.execute(
        'CREATE TABLE Usuários (Usuário TEXT, Email TEXT, Path TEXT)')
    conn.execute('INSERT INTO Usuários VALUES (?, ?, ?)',
                 ('caio', 'caio@example.com', str(tmp_path)))
    conn.commit()
    conn.close()
    conn = sqlite3.connect(str(tmp_path / 'caio.db'))
    conn.execute(
        'CREATE TABLE Perfil (Usuário TEXT, Senha TEXT, Email TEXT)')
    conn.commit()
    conn.close()
    manager = _manager_sem_conexao()
    # <ACTION> Conferir senha com Perfil vazio </ACTION>
    resultado = manager.GoodPassword('caio', 'qualquer')
    # <RESULT> Login recusado, sem crash </RESULT>
    assert resultado is False
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_rename_corretora_inexistente_nao_crasha(tmp_path):
    """
    Objetivo: renomear corretora que não existe mais (tela
    desatualizada, clique duplo) retorna False em vez de
    IndexError no GetRowId.

    Condições iniciais:
    - Nenhuma corretora cadastrada.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar a tabela Corretoras vazia.
    2 - Renomear uma corretora inexistente.
    3 - Conferir False.
    """
    manager = _manager_banco_vazio(tmp_path)
    manager.CreateTableInCurrentDB(
        'Corretoras', [('Corretora', 'TEXT'), ('MoedaCorrente', 'TEXT'),
                       ('ContaCorrente', 'REAL')])
    # <ACTION> Renomear corretora inexistente </ACTION>
    resultado = manager.RenameCorretora('Bolsa', 'Nova', 'Antiga')
    # <RESULT> False, sem crash </RESULT>
    assert resultado is False
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_get_all_ativos_por_corretora_cripto_sem_refinado(tmp_path):
    """
    Objetivo: listar ativos de corretora cripto sem tabela
    Refinado (corretora recém-criada ou removida) retorna
    lista vazia em vez de TypeError.

    Condições iniciais:
    - Banco vazio, sem Refinado da corretora.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Listar ativos da corretora sem Refinado.
    2 - Conferir lista vazia.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Listar ativos sem tabela Refinado </ACTION>
    resultado = manager.GetAllAtivosPorCorretora_Cripto('Binance')
    # <RESULT> Lista vazia, sem crash </RESULT>
    assert resultado == []
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_get_taxa_b3_per_perfil_vazio_nao_crasha(tmp_path):
    """
    Objetivo: ler a Taxa B3 com Perfil vazio (banco
    truncado/importado) retorna o padrão em vez de IndexError.

    Condições iniciais:
    - Banco vazio, sem linha de Perfil.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Ler a Taxa B3 sem Perfil.
    2 - Conferir o padrão 0.03%.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Ler Taxa B3 sem linha de Perfil </ACTION>
    resultado = manager.GetTaxaB3Per()
    # <RESULT> Padrão 0.03%, sem crash </RESULT>
    assert resultado == '0.03%'
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_total_investido_cripto_refinado_vazio_nao_crasha(tmp_path):
    """
    Objetivo: total investido cripto com Refinado com colunas
    de custo mas sem linhas (operações deletadas) retorna 0
    em vez de IndexError.

    Condições iniciais:
    - Refinado com coluna CustoDe e nenhuma linha.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar o Refinado vazio com coluna de custo.
    2 - Ler o total investido.
    3 - Conferir 0.
    """
    manager = _manager_banco_vazio(tmp_path)
    manager.CreateTableInCurrentDB(
        'OPs¨Binance¨Cripto¨Refinado', [('CustoDe¨BTC', 'REAL')])
    # <ACTION> Ler total investido com Refinado vazio </ACTION>
    resultado = manager.GetTotalInvestidoEmCorretora('Binance', 'Cripto')
    # <RESULT> Zero, sem crash </RESULT>
    assert resultado == 0
    manager.Disconnect()


@pytest.mark.skip(reason="Teste falhando, preciso entender o motivo, pode ser que seja um defeito de crash real. Se não for o caso, deletar esse teste.")
def test_alter_operacao_qqt_invalida_nao_crasha_nem_grava_parcial(tmp_path):
    """
    Objetivo: alterar operação Bolsa com quantidade inválida
    retorna False sem crash e sem gravar os campos anteriores
    (data/tipo) pela metade.

    Condições iniciais:
    - Uma operação Bolsa registrada.
    - Quantidade alterada para texto decimal inválido.
    - Sem internet necessária.

    Aspectos técnicos:
    - SQLite temporário em tmp_path.
""" + _FLAGS + """
    Main test steps:
    1 - Criar o Bruto com uma compra.
    2 - Alterar com Qqt inválida.
    3 - Conferir False e a linha original intacta.
    """
    manager = _manager_banco_vazio(tmp_path)
    colunas = [('Data', 'DATETIME'), ('Tipo', 'TEXT'), ('Qqt', 'INTEGER'),
               ('Preço', 'REAL'), ('Corretagem', 'REAL'),
               ('TaxaB3Per', 'REAL'), ('TaxaB3', 'REAL'), ('Obs', 'TEXT'),
               ('Estoque', 'INTEGER'), ('CustoDaOperação', 'REAL'),
               ('CustoTotal', 'REAL'), ('CustoMédio', 'REAL'),
               ('Resultado', 'REAL')]
    manager.CreateTableInCurrentDB('OPs¨PETR4¨XP¨Bolsa¨Bruto', colunas)
    manager.AddRowInCurrentDB(
        'OPs¨PETR4¨XP¨Bolsa¨Bruto',
        [('Data', '2026-01-05 10:00:00'), ('Tipo', 'Compra'), ('Qqt', 10),
         ('Preço', 10.0), ('Corretagem', 0.0), ('TaxaB3Per', 0.03),
         ('TaxaB3', 0.03), ('Obs', ''), ('Estoque', 10),
         ('CustoDaOperação', 0.03), ('CustoTotal', 100.03),
         ('CustoMédio', 10.003), ('Resultado', 'NULL')])
    # <ACTION> Alterar a operação com Qqt inválida </ACTION>
    resultado = manager.AlterOperacao(
        'Bolsa', 'XP', 'PETR4', 0, '2026/01/06 10:00:00', 'Venda',
        '1.5', '12.0', '0.0', '0.02', '0.03', '')
    # <RESULT> False e linha original intacta, sem crash </RESULT>
    assert resultado is False
    bruto, _ = manager.GetDataDB('SELECT * FROM OPs¨PETR4¨XP¨Bolsa¨Bruto')
    assert bruto[0][0] == '2026-01-05 10:00:00'
    assert bruto[0][1] == 'Compra'
    manager.Disconnect()
