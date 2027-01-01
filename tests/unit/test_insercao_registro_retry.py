# -*- coding: utf-8 -*-
"""Testes unitários do retry de inserção da UI (+1s por duplicata).

A DB recusa registro com data/hora já usada na mesma tabela
(False + flag ``insercao_recusada_por_data_duplicada``); a UI avança
o segundo pedido até a DB aceitar, e só nessa causa. Aqui a chamada
à DB é simulada (retornos programados); a recusa real da DB é
coberta em tests/functional/db/test_functionalities_db.py.
"""

from datetime import datetime, timedelta
from unittest.mock import Mock

from ui.home_and_parameters.insercao_registro import (
    inserir_avancando_segundo)


def test_unit_insercao_retry_avanca_um_segundo_por_duplicata():
    """
    Objetivo: recusada duas vezes por data duplicada, a inserção
    tenta de novo com +1s a cada recusa e aceita na terceira data.

    Condições iniciais:
    - Data pedida já usada, e o segundo seguinte também.
    - Internet não é necessária.

    Aspectos técnicos:
    - Chamada à DB simulada com retornos programados; sem HMI.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Inserir na data pedida com duas recusas por duplicata.
    2 - Conferir as datas tentadas e a data aceita.
    """
    data = datetime(2024, 3, 15, 10, 30, 0)
    inserir = Mock(side_effect=[(False, False), (False, False),
                                (True, True)])
    recusou = Mock(side_effect=[True, True])
    # <ACTION> Inserir na data pedida com duas recusas por duplicata </ACTION>
    # <RESULT> A terceira tentativa, em +2s, é aceita </RESULT>
    resultado, data_usada = inserir_avancando_segundo(
        inserir, data, recusou)
    assert resultado == (True, True), f"Resultado da inserção: esperado (True, True), observado {resultado!r}"
    assert data_usada == data + timedelta(seconds=2), f"Data aceita: esperado {data + timedelta(seconds=2)!r}, observado {data_usada!r}"
    datas_tentadas = [chamada.args[0] for chamada in inserir.call_args_list]
    assert datas_tentadas == [data, data + timedelta(seconds=1),
                              data + timedelta(seconds=2)], f"Datas tentadas: esperado {[data, data + timedelta(seconds=1), data + timedelta(seconds=2)]!r}, observado {datas_tentadas!r}"


def test_unit_insercao_sem_retry_quando_recusa_nao_e_duplicata():
    """
    Objetivo: False por outra causa (sem a flag de data duplicada)
    volta direto, sem tentar a data seguinte.

    Condições iniciais:
    - Inserção recusada por causa diferente de data duplicada.
    - Internet não é necessária.

    Aspectos técnicos:
    - Chamada à DB simulada com retorno programado; sem HMI.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Inserir na data pedida com recusa sem flag de duplicata.
    2 - Conferir que houve uma única tentativa, na data pedida.
    """
    data = datetime(2024, 3, 15, 10, 30, 0)
    inserir = Mock(return_value=False)
    recusou = Mock(return_value=False)
    # <ACTION> Inserir na data pedida com recusa sem flag de duplicata </ACTION>
    # <RESULT> False volta direto, numa única tentativa </RESULT>
    resultado, data_usada = inserir_avancando_segundo(
        inserir, data, recusou)
    assert resultado is False, f"Resultado da inserção: esperado False, observado {resultado!r}"
    assert data_usada == data, f"Data da tentativa: esperado {data!r}, observado {data_usada!r}"
    assert inserir.call_count == 1, f"Quantidade de tentativas: esperado 1, observado {inserir.call_count!r}"


def test_unit_insercao_aceita_na_data_pedida_sem_retry():
    """
    Objetivo: aceita de primeira, a inserção fica na data pedida,
    sem consultar a flag nem avançar o segundo.

    Condições iniciais:
    - Data pedida livre na tabela.
    - Internet não é necessária.

    Aspectos técnicos:
    - Chamada à DB simulada com retorno programado; sem HMI.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Inserir na data pedida livre.
    2 - Conferir aceitação na própria data, numa única tentativa.
    """
    data = datetime(2024, 3, 15, 10, 30, 0)
    inserir = Mock(return_value=True)
    recusou = Mock(return_value=True)
    # <ACTION> Inserir na data pedida livre </ACTION>
    # <RESULT> True volta na própria data, numa única tentativa </RESULT>
    resultado, data_usada = inserir_avancando_segundo(
        inserir, data, recusou)
    assert resultado is True, f"Resultado da inserção: esperado True, observado {resultado!r}"
    assert data_usada == data, f"Data aceita: esperado {data!r}, observado {data_usada!r}"
    assert inserir.call_count == 1, f"Quantidade de tentativas: esperado 1, observado {inserir.call_count!r}"
    assert recusou.call_count == 0, f"Consultas à flag de duplicata: esperado 0, observado {recusou.call_count!r}"
