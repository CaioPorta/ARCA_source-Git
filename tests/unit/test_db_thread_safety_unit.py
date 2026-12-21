# -*- coding: utf-8 -*-
"""Testes unitários da serialização do acesso ao SQLite.

O DBManager compartilha uma conexão entre a thread da interface e
threads de fundo (cotações, tributação): toda leitura/escrita e toda
troca de slot de conexão passa pelo ThreadLock reentrante. Cada
teste afirma um comportamento dessa serialização.
"""
import os
import sqlite3
import threading

from tests.libs.core_helpers import _manager_banco_vazio


def test_unit_connect_to_db_espera_thread_lock(tmp_path):
    """
    Objetivo: ConnectToDB não troca o slot ativo enquanto outra
    thread segura o ThreadLock; só conecta depois da liberação.

    Condições iniciais:
    - Banco de dados vazio conectado.
    - ThreadLock segurado pela thread do teste.

    Aspectos técnicos:
    - Sem HMI/internet; segunda thread tenta conectar em outro
      arquivo .db no mesmo diretório temporário.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: só bancos temporários são tocados.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Segurar o ThreadLock e disparar ConnectToDB em outra thread.
    2 - Liberar o ThreadLock.
    """
    manager = _manager_banco_vazio(tmp_path)
    outro = os.path.join(str(tmp_path), "outro.db")
    conectou = threading.Event()
    thread = threading.Thread(
        target=lambda: (manager.ConnectToDB(outro), conectou.set()))
    # <ACTION> Segurar o ThreadLock e disparar ConnectToDB em outra
    # thread </ACTION>
    # <RESULT> A outra thread não conecta enquanto o lock está
    # segurado </RESULT>
    manager.ThreadLock.acquire()
    thread.start()
    assert conectou.wait(timeout=0.5) is False
    # <ACTION> Liberar o ThreadLock </ACTION>
    # <RESULT> A outra thread conecta e o slot ativo é o outro banco
    # </RESULT>
    manager.ThreadLock.release()
    thread.join(timeout=5)
    assert conectou.is_set()
    assert manager._connected_db == os.path.normcase(
        os.path.abspath(outro))
    manager.Disconnect()


def test_unit_set_all_tickers_commit_visivel_fora_da_conexao(tmp_path):
    """
    Objetivo: SetAllTickers grava com commit: uma conexão separada
    ao mesmo arquivo enxerga os tickers inseridos.

    Condições iniciais:
    - Banco de dados vazio conectado, sem tabela Tickers.

    Aspectos técnicos:
    - Sem HMI/internet; leitura de conferência por sqlite3 direto
      no arquivo temporário.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: só banco temporário é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Gravar dois tickers com SetAllTickers.
    2 - Ler a tabela Tickers por uma conexão separada.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Gravar dois tickers com SetAllTickers </ACTION>
    # <RESULT> GetAllTickers retorna os dois tickers </RESULT>
    manager.SetAllTickers(["PETR4", "VALE3"])
    assert manager.GetAllTickers() == ["PETR4", "VALE3"]
    # <ACTION> Ler a tabela Tickers por uma conexão separada
    # </ACTION>
    # <RESULT> A conexão separada enxerga os dois tickers (commit
    # feito) </RESULT>
    conn = sqlite3.connect(os.path.join(str(tmp_path), "vazio.db"))
    linhas = list(conn.execute("SELECT Ticker FROM Tickers"))
    conn.close()
    assert linhas == [("PETR4",), ("VALE3",)]
    manager.Disconnect()


def test_unit_update_cotacao_concorrente_por_ativo(tmp_path):
    """
    Objetivo: threads de fundo atualizando cotações de ativos
    diferentes ao mesmo tempo gravam cada valor no seu ativo, sem
    se atropelarem na conexão compartilhada.

    Condições iniciais:
    - Banco de dados conectado com a tabela Cotações e quatro
      ativos em modo Auto com cotação zero.

    Aspectos técnicos:
    - Sem HMI/internet; quatro threads chamam UpdateCotacao, uma
      por ativo, liberadas juntas por uma barreira.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa.
    - `--use-official-db`: compatível.
      - Sem efeito: só banco temporário é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Criar a tabela Cotações com quatro ativos.
    2 - Atualizar os quatro ativos em threads simultâneas.
    3 - Ler as cotações gravadas.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Criar a tabela Cotações com quatro ativos </ACTION>
    # <RESULT> Os quatro ativos existem com cotação zero </RESULT>
    manager.CreateTableInCurrentDB(
        'Cotações', [('Modo', 'TEXT'), ('DataDeAtualização', 'DATETIME'),
                     ('Ativo', 'TEXT'), ('Cotação', 'REAL')])
    ativos = ["PETR4", "VALE3", "ITUB4", "BBAS3"]
    for ativo in ativos:
        manager.AddRowInCurrentDB(
            'Cotações', [('Modo', 'Auto'), ('DataDeAtualização', None),
                         ('Ativo', ativo), ('Cotação', 0.)])
    barreira = threading.Barrier(len(ativos))
    threads = [threading.Thread(
        target=lambda ativo=ativo, valor=valor: (
            barreira.wait(timeout=5),
            manager.UpdateCotacao(ativo, valor, "Bolsa")))
        for ativo, valor in zip(ativos, [10.5, 20.5, 30.5, 40.5])]
    # <ACTION> Atualizar os quatro ativos em threads simultâneas
    # </ACTION>
    # <RESULT> Todas as threads terminam sem travar </RESULT>
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
    assert [thread.is_alive() for thread in threads] == [False] * 4
    # <ACTION> Ler as cotações gravadas </ACTION>
    # <RESULT> Cada ativo tem exatamente o valor da sua thread
    # </RESULT>
    gravadas, _ = manager.GetDataDB(
        "SELECT Ativo, Cotação FROM Cotações ORDER BY Ativo")
    assert gravadas == [("BBAS3", 40.5), ("ITUB4", 30.5),
                        ("PETR4", 10.5), ("VALE3", 20.5)]
    manager.Disconnect()
