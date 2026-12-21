# -*- coding: utf-8 -*-
"""CRUD Bolsa — sequências específicas (Testes básicos).

Objetivo: registrar as sequências específicas pedidas em revisão
da PR #78 pela HMI verdadeira, conferindo estoque, Taxa B3,
custo da operação, custo total, custo médio e resultado de cada
operação com os números precisos das tabelas. Estes testes rodam
no run "Testes básicos" (TESTES_BASICOS em
scripts/ci_partitions.py).
"""
import pytest

import tests.libs.crud_bolsa_helpers as crud
import tests.libs.ui_nav_helpers as nav
from tests.libs.logger_setup import logger



@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_2(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 2 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    O resultado trunca no centavo: na venda de 2020/9/28,
    4 x (27,95 - 257,09/18) - 2,53 = 52,1388..., registrado
    como R$ 52,13.
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2020/4/27 compra de 18 a R$ 14,14, corretagem de 2,49: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável.
    - 2020/4/28 venda de 4 a R$ 14,70, corretagem de 2,49: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84.
    - 2020/4/28 venda de 4 a R$ 14,71, corretagem de 2,49: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80.
    - 2020/5/5 venda de 6 a R$ 15,66, corretagem de 2,49: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74.
    - 2020/9/28 venda de 4 a R$ 27,95, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13.
    - 2021/2/8 compra de 2 a R$ 43,96, corretagem de 2,49: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável.
    - 2021/3/12 venda de 2 a R$ 40,45, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06.
    - 2021/4/12 compra de 5 a R$ 100,00, corretagem de 2,49: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável.
    - 2021/4/13 venda de 5 a R$ 200,00, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 18 a R$ 14,14 em 2020/4/27: estoque 18, custo total R$ 257,09.
    2. Adicionar venda de 4 a R$ 14,70 em 2020/4/28: estoque 14, custo total R$ 199,96.
    3. Adicionar venda de 4 a R$ 14,71 em 2020/4/28: estoque 10, custo total R$ 142,83.
    4. Adicionar venda de 6 a R$ 15,66 em 2020/5/5: estoque 4, custo total R$ 57,13.
    5. Adicionar venda de 4 a R$ 27,95 em 2020/9/28: estoque 0, custo total R$ 0,00.
    6. Adicionar compra de 2 a R$ 43,96 em 2021/2/8: estoque 2, custo total R$ 90,44.
    7. Adicionar venda de 2 a R$ 40,45 em 2021/3/12: estoque 0, custo total R$ 0,00.
    8. Adicionar compra de 5 a R$ 100,00 em 2021/4/12: estoque 5, custo total R$ 502,64.
    9. Adicionar venda de 5 a R$ 200,00 em 2021/4/13: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 18 a R$ 14,14 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 18, "14.14")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 18
    assert round(operacao["Preco"], 2) == 14.14
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 18
    assert round(operacao["TaxaB3"], 2) == 0.08
    assert round(operacao["CustoDaOperacao"], 2) == 2.57
    assert round(operacao["CustoTotal"], 2) == 257.09
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável.')
    # <ACTION> Adicionar venda de 4 a R$ 14,70 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 10, "Venda", 4, "14.70")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 14.70
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 14
    assert round(operacao["TaxaB3"], 2) == 0.02
    assert round(operacao["CustoDaOperacao"], 2) == 2.51
    assert round(operacao["CustoTotal"], 2) == 199.96
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == -0.84
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84.')
    # <ACTION> Adicionar venda de 4 a R$ 14,71 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 11, "Venda", 4, "14.71")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 14.71
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 10
    assert round(operacao["TaxaB3"], 2) == 0.02
    assert round(operacao["CustoDaOperacao"], 2) == 2.51
    assert round(operacao["CustoTotal"], 2) == 142.83
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == -0.80
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80.')
    # <ACTION> Adicionar venda de 6 a R$ 15,66 em 2020/5/5, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 5, 5, 10, "Venda", 6, "15.66")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 4
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 6
    assert round(operacao["Preco"], 2) == 15.66
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 4
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 57.13
    assert round(operacao["CustoMedio"], 2) == 14.28
    assert round(operacao["Resultado"], 2) == 5.74
    logger.info('[OK] Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74.')
    # <ACTION> Adicionar venda de 4 a R$ 27,95 em 2020/9/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 9, 28, 10, "Venda", 4, "27.95")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 5
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 27.95
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.04
    assert round(operacao["CustoDaOperacao"], 2) == 2.53
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 52.13
    logger.info('[OK] Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13.')
    # <ACTION> Adicionar compra de 2 a R$ 43,96 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 2, "43.96")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 6
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 43.96
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 2
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 90.44
    assert round(operacao["CustoMedio"], 2) == 45.22
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 40,45 em 2021/3/12, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 12, 10, "Venda", 2, "40.45")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 7
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 40.45
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -12.06
    logger.info('[OK] Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,06.')
    # <ACTION> Adicionar compra de 5 a R$ 100,00 em 2021/4/12, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 12, 10, "Compra", 5, "100.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 8
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 100.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 5
    assert round(operacao["TaxaB3"], 2) == 0.15
    assert round(operacao["CustoDaOperacao"], 2) == 2.64
    assert round(operacao["CustoTotal"], 2) == 502.64
    assert round(operacao["CustoMedio"], 2) == 100.53
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável.')
    # <ACTION> Adicionar venda de 5 a R$ 200,00 em 2021/4/13, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 13, 10, "Venda", 5, "200.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 9
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 200.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.30
    assert round(operacao["CustoDaOperacao"], 2) == 2.79
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 494.57
    logger.info('[OK] Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_1(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 1 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2020/4/27 compra de 20 a R$ 16,45, corretagem de 2,49: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável.
    - 2020/4/28 compra de 5 a R$ 16,99, corretagem de 2,49: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável.
    - 2021/1/26 venda de 25 a R$ 27,25, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 20 a R$ 16,45 em 2020/4/27: estoque 20, custo total R$ 331,59.
    2. Adicionar compra de 5 a R$ 16,99 em 2020/4/28: estoque 25, custo total R$ 419,06.
    3. Adicionar venda de 25 a R$ 27,25 em 2021/1/26: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 20 a R$ 16,45 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 20, "16.45")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 20
    assert round(operacao["Preco"], 2) == 16.45
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 20
    assert round(operacao["TaxaB3"], 2) == 0.10
    assert round(operacao["CustoDaOperacao"], 2) == 2.59
    assert round(operacao["CustoTotal"], 2) == 331.59
    assert round(operacao["CustoMedio"], 2) == 16.58
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável.')
    # <ACTION> Adicionar compra de 5 a R$ 16,99 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 10, "Compra", 5, "16.99")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 5
    assert round(operacao["Preco"], 2) == 16.99
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 25
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 419.06
    assert round(operacao["CustoMedio"], 2) == 16.76
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável.')
    # <ACTION> Adicionar venda de 25 a R$ 27,25 em 2021/1/26, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 1, 26, 10, "Venda", 25, "27.25")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 25
    assert round(operacao["Preco"], 2) == 27.25
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.21
    assert round(operacao["CustoDaOperacao"], 2) == 2.70
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == 259.49
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_3(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 3 pedida em
    revisão (corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas
    as operações, Taxa B3 arredondada para cima no centavo) e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2021/2/8 compra de 4 a R$ 51,53, corretagem de 2,49: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.
    - 2021/2/23 venda de 2 a R$ 55,00, corretagem de 2,49: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13.
    - 2021/3/15 venda de 2 a R$ 48,31, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 4 a R$ 51,53 em 2021/2/8: estoque 4, custo total R$ 208,68.
    2. Adicionar venda de 2 a R$ 55,00 em 2021/2/23: estoque 2, custo total R$ 104,34.
    3. Adicionar venda de 2 a R$ 48,31 em 2021/3/15: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 4 a R$ 51,53 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 4, "51.53")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 4
    assert round(operacao["Preco"], 2) == 51.53
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 4
    assert round(operacao["TaxaB3"], 2) == 0.07
    assert round(operacao["CustoDaOperacao"], 2) == 2.56
    assert round(operacao["CustoTotal"], 2) == 208.68
    assert round(operacao["CustoMedio"], 2) == 52.17
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 55,00 em 2021/2/23, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 23, 10, "Venda", 2, "55.00")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 55.00
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 2
    assert round(operacao["TaxaB3"], 2) == 0.04
    assert round(operacao["CustoDaOperacao"], 2) == 2.53
    assert round(operacao["CustoTotal"], 2) == 104.34
    assert round(operacao["CustoMedio"], 2) == 52.17
    assert round(operacao["Resultado"], 2) == 3.13
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,13.')
    # <ACTION> Adicionar venda de 2 a R$ 48,31 em 2021/3/15, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 15, 10, "Venda", 2, "48.31")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 3
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 2
    assert round(operacao["Preco"], 2) == 48.31
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.03
    assert round(operacao["CustoDaOperacao"], 2) == 2.52
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -10.24
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,24.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_4(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 4 pedida em
    revisão, compra e venda no mesmo dia (day trade), com
    corretagem de R$ 2,49 e Taxa B3 de 0,03% em todas as
    operações, Taxa B3 arredondada para cima no centavo, e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2021/2/8 compra de 1 a R$ 28,34, corretagem de 2,49: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável.
    - 2021/2/8 venda de 1 a R$ 28,07, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27.

    Condições iniciais:
    - Usuário logado na Home, com conta de teste (não a oficial).
    - Corretora de Bolsa e ativo PETR4 registrados.
    - Sem internet necessária.

    Aspectos técnicos:
    - Banco tester descartável (sem `--use-official-db`);
      cotações simuladas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausa a cada transição; modal e
        cotação reais podem aparecer/buscar na internet.
    - `--use-official-db`: não compatível.
      - Operações são adicionadas.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais
        teardowns rodam.
    Main test steps:
    1. Adicionar compra de 1 a R$ 28,34 em 2021/2/8: estoque 1, custo total R$ 30,84.
    2. Adicionar venda de 1 a R$ 28,07 em 2021/2/8: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    estado = crud.estado_registros(window)
    assert estado["pagina"] == "RegistrosBolsa"
    assert estado["ativo"] == "PETR4"
    assert float(estado["estoque"]) == 0
    assert estado["linhas"] == [("00-00-0000 00:00:00", "VAZIO", "0", "0", "0", "0", "0", " ")]
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 1 a R$ 28,34 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 1, "28.34")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 1
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Compra"
    assert operacao["Qqt"] == 1
    assert round(operacao["Preco"], 2) == 28.34
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 1
    assert round(operacao["TaxaB3"], 2) == 0.01
    assert round(operacao["CustoDaOperacao"], 2) == 2.50
    assert round(operacao["CustoTotal"], 2) == 30.84
    assert round(operacao["CustoMedio"], 2) == 30.84
    assert operacao["Resultado"] == "NULL"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável.')
    # <ACTION> Adicionar venda de 1 a R$ 28,07 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de 0,03% </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 11, "Venda", 1, "28.07")
    assert popups == []
    assert retorno["estado"]["pagina"] == "RegistrosBolsa"
    assert len(retorno["estado"]["linhas"]) == 2
    operacao = retorno["operacoes"][-1]
    assert operacao["Tipo"] == "Venda"
    assert operacao["Qqt"] == 1
    assert round(operacao["Preco"], 2) == 28.07
    assert round(operacao["Corretagem"], 2) == 2.49
    assert operacao["Estoque"] == 0
    assert round(operacao["TaxaB3"], 2) == 0.01
    assert round(operacao["CustoDaOperacao"], 2) == 2.50
    assert round(operacao["CustoTotal"], 2) == 0.00
    assert round(operacao["CustoMedio"], 2) == 0.00
    assert round(operacao["Resultado"], 2) == -5.27
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27.')
