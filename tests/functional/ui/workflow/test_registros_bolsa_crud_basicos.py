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
    1. Adicionar Compra, quantidade 20, preço R$ 16,45, corretagem R$ 2,49 e Taxa B3 R$ 0,10: estoque 20, custo total R$ 331,59.
    2. Adicionar Compra, quantidade 5, preço R$ 16,99, corretagem R$ 2,49 e Taxa B3 R$ 0,03: estoque 25, custo total R$ 419,06.
    3. Adicionar Venda, quantidade 25, preço R$ 27,25, corretagem R$ 2,49 e Taxa B3 R$ 0,21: estoque 0, custo total R$ 0,00.
    """
    popups = nav.capture_message_boxes(monkeypatch)
    window, qtbot = harness.window, harness.qtbot

    # <ACTION> Abrir Negociações a partir da Home, depois Bolsa e Registros </ACTION>
    # <RESULT> Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0 </RESULT>
    crud.abrir_registros_bolsa(harness)
    registros = crud.registros_bolsa(window)
    assert registros["pagina"] == "RegistrosBolsa", f"Página inicial: esperado 'RegistrosBolsa', observado {registros['pagina']!r}"
    assert registros["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {registros['ativo']!r}"
    assert float(registros["estoque"]) == 0, f"Estoque inicial: esperado 0, observado {float(registros['estoque'])!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 20 a R$ 16,45 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de R$ 0,10 </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 20, "16.45",
                                       "2.49", "0.10")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 20, f"Quantidade da operação: esperado 20, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 16.45, f"Preço da operação: esperado 16.45, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 20, f"Estoque (campo Em estoque da UI): esperado 20, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.10, f"Taxa B3 da operação: esperado 0.10, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.59, f"Custo da operação (DB): esperado 2.59, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 331.59, f"Custo total (DB): esperado 331.59, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 16.58, f"Custo médio (DB): esperado 16.58, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 20, Taxa B3 R$ 0,10, custo da operação R$ 2,59, custo total R$ 331,59, custo médio R$ 16,58, resultado não aplicável.')
    # <ACTION> Adicionar compra de 5 a R$ 16,99 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de R$ 0,03 </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 11, "Compra", 5, "16.99",
                                       "2.49", "0.03")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 5, f"Quantidade da operação: esperado 5, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 16.99, f"Preço da operação: esperado 16.99, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 25, f"Estoque (campo Em estoque da UI): esperado 25, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.03, f"Taxa B3 da operação: esperado 0.03, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.52, f"Custo da operação (DB): esperado 2.52, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 419.06, f"Custo total (DB): esperado 419.06, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 16.76, f"Custo médio (DB): esperado 16.76, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 25, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 419,06, custo médio R$ 16,76, resultado não aplicável.')
    # <ACTION> Adicionar venda de 25 a R$ 27,25 em 2021/1/26, corretagem R$ 2,49 e Taxa B3 de R$ 0,21 </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 1, 26, 12, "Venda", 25, "27.25",
                                       "2.49", "0.21")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 25, f"Quantidade da operação: esperado 25, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 27.25, f"Preço da operação: esperado 27.25, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.21, f"Taxa B3 da operação: esperado 0.21, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.70, f"Custo da operação (DB): esperado 2.70, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == 259.49, f"Resultado da operação (DB): esperado 259.49, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,21, custo da operação R$ 2,70, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 259,49.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_2(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 2 pedida em
    revisão (corretagem de R$ 2,49; Taxa B3 inserida em
    valor bruto em cada operação, conforme a tabela abaixo) e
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
    - 2021/3/12 venda de 2 a R$ 40,45, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,05.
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
    registros = crud.registros_bolsa(window)
    assert registros["pagina"] == "RegistrosBolsa", f"Página inicial: esperado 'RegistrosBolsa', observado {registros['pagina']!r}"
    assert registros["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {registros['ativo']!r}"
    assert float(registros["estoque"]) == 0, f"Estoque inicial: esperado 0, observado {float(registros['estoque'])!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 18 a R$ 14,14 em 2020/4/27, corretagem R$ 2,49 e Taxa B3 de R$ 0,08 </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 27, 10, "Compra", 18, "14.14",
                                       "2.49", "0.08")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 18, f"Quantidade da operação: esperado 18, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 14.14, f"Preço da operação: esperado 14.14, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 18, f"Estoque (campo Em estoque da UI): esperado 18, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.08, f"Taxa B3 da operação: esperado 0.08, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.57, f"Custo da operação (DB): esperado 2.57, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 257.09, f"Custo total (DB): esperado 257.09, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 14.28, f"Custo médio (DB): esperado 14.28, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 18, Taxa B3 R$ 0,08, custo da operação R$ 2,57, custo total R$ 257,09, custo médio R$ 14,28, resultado não aplicável.')
    # <ACTION> Adicionar venda de 4 a R$ 14,70 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de R$ 0,02 </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 10, "Venda", 4, "14.70",
                                       "2.49", "0.02")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 4, f"Quantidade da operação: esperado 4, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 14.70, f"Preço da operação: esperado 14.70, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 14, f"Estoque (campo Em estoque da UI): esperado 14, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.02, f"Taxa B3 da operação: esperado 0.02, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.51, f"Custo da operação (DB): esperado 2.51, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 199.96, f"Custo total (DB): esperado 199.96, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 14.28, f"Custo médio (DB): esperado 14.28, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == -0.84, f"Resultado da operação (DB): esperado -0.84, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 14, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 199,96, custo médio R$ 14,28, resultado R$ -0,84.')
    # <ACTION> Adicionar venda de 4 a R$ 14,71 em 2020/4/28, corretagem R$ 2,49 e Taxa B3 de R$ 0,02 </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 4, 28, 11, "Venda", 4, "14.71",
                                       "2.49", "0.02")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 4, f"Quantidade da operação: esperado 4, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 14.71, f"Preço da operação: esperado 14.71, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 10, f"Estoque (campo Em estoque da UI): esperado 10, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.02, f"Taxa B3 da operação: esperado 0.02, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.51, f"Custo da operação (DB): esperado 2.51, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 142.83, f"Custo total (DB): esperado 142.83, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 14.28, f"Custo médio (DB): esperado 14.28, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == -0.80, f"Resultado da operação (DB): esperado -0.80, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 10, Taxa B3 R$ 0,02, custo da operação R$ 2,51, custo total R$ 142,83, custo médio R$ 14,28, resultado R$ -0,80.')
    # <ACTION> Adicionar venda de 6 a R$ 15,66 em 2020/5/5, corretagem R$ 2,49 e Taxa B3 de R$ 0,03 </ACTION>
    # <RESULT> Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 5, 5, 10, "Venda", 6, "15.66",
                                       "2.49", "0.03")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 6, f"Quantidade da operação: esperado 6, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 15.66, f"Preço da operação: esperado 15.66, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 4, f"Estoque (campo Em estoque da UI): esperado 4, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.03, f"Taxa B3 da operação: esperado 0.03, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.52, f"Custo da operação (DB): esperado 2.52, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 57.13, f"Custo total (DB): esperado 57.13, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 14.28, f"Custo médio (DB): esperado 14.28, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == 5.74, f"Resultado da operação (DB): esperado 5.74, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 4 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 57,13, custo médio R$ 14,28, resultado R$ 5,74.')
    # <ACTION> Adicionar venda de 4 a R$ 27,95 em 2020/9/28, corretagem R$ 2,49 e Taxa B3 de R$ 0,04 </ACTION>
    # <RESULT> Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2020, 9, 28, 10, "Venda", 4, "27.95",
                                       "2.49", "0.04")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 4, f"Quantidade da operação: esperado 4, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 27.95, f"Preço da operação: esperado 27.95, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.04, f"Taxa B3 da operação: esperado 0.04, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.53, f"Custo da operação (DB): esperado 2.53, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == 52.13, f"Resultado da operação (DB): esperado 52.13, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 5 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 52,13.')
    # <ACTION> Adicionar compra de 2 a R$ 43,96 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de R$ 0,03 </ACTION>
    # <RESULT> Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 2, "43.96",
                                       "2.49", "0.03")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 2, f"Quantidade da operação: esperado 2, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 43.96, f"Preço da operação: esperado 43.96, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 2, f"Estoque (campo Em estoque da UI): esperado 2, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.03, f"Taxa B3 da operação: esperado 0.03, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.52, f"Custo da operação (DB): esperado 2.52, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 90.44, f"Custo total (DB): esperado 90.44, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 45.22, f"Custo médio (DB): esperado 45.22, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 6 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 90,44, custo médio R$ 45,22, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 40,45 em 2021/3/12, corretagem R$ 2,49 e Taxa B3 de R$ 0,03 </ACTION>
    # <RESULT> Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,05 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 12, 10, "Venda", 2, "40.45",
                                       "2.49", "0.03")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 2, f"Quantidade da operação: esperado 2, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 40.45, f"Preço da operação: esperado 40.45, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.03, f"Taxa B3 da operação: esperado 0.03, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.52, f"Custo da operação (DB): esperado 2.52, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == -12.05, f"Resultado da operação (DB): esperado -12.05, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 7 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -12,05.')
    # <ACTION> Adicionar compra de 5 a R$ 100,00 em 2021/4/12, corretagem R$ 2,49 e Taxa B3 de R$ 0,15 </ACTION>
    # <RESULT> Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 12, 10, "Compra", 5, "100.00",
                                       "2.49", "0.15")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 5, f"Quantidade da operação: esperado 5, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 100.00, f"Preço da operação: esperado 100.00, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 5, f"Estoque (campo Em estoque da UI): esperado 5, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.15, f"Taxa B3 da operação: esperado 0.15, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.64, f"Custo da operação (DB): esperado 2.64, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 502.64, f"Custo total (DB): esperado 502.64, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 100.53, f"Custo médio (DB): esperado 100.53, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 8 registrada sem aviso de erro: estoque 5, Taxa B3 R$ 0,15, custo da operação R$ 2,64, custo total R$ 502,64, custo médio R$ 100,53, resultado não aplicável.')
    # <ACTION> Adicionar venda de 5 a R$ 200,00 em 2021/4/13, corretagem R$ 2,49 e Taxa B3 de R$ 0,30 </ACTION>
    # <RESULT> Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 4, 13, 10, "Venda", 5, "200.00",
                                       "2.49", "0.30")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 5, f"Quantidade da operação: esperado 5, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 200.00, f"Preço da operação: esperado 200.00, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.30, f"Taxa B3 da operação: esperado 0.30, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.79, f"Custo da operação (DB): esperado 2.79, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == 494.57, f"Resultado da operação (DB): esperado 494.57, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 9 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,30, custo da operação R$ 2,79, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ 494,57.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_3(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 3 pedida em
    revisão (corretagem de R$ 2,49; Taxa B3 inserida em
    valor bruto em cada operação, conforme a tabela abaixo) e
    conferir estoque, Taxa B3, custo da operação, custo total,
    custo médio e resultado de cada operação:
    - 2021/2/8 compra de 4 a R$ 51,53, corretagem de 2,49: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.
    - 2021/2/23 venda de 2 a R$ 55,00, corretagem de 2,49: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,12.
    - 2021/3/15 venda de 2 a R$ 48,31, corretagem de 2,49: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,23.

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
    registros = crud.registros_bolsa(window)
    assert registros["pagina"] == "RegistrosBolsa", f"Página inicial: esperado 'RegistrosBolsa', observado {registros['pagina']!r}"
    assert registros["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {registros['ativo']!r}"
    assert float(registros["estoque"]) == 0, f"Estoque inicial: esperado 0, observado {float(registros['estoque'])!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 4 a R$ 51,53 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de R$ 0,07 </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 4, "51.53",
                                       "2.49", "0.07")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 4, f"Quantidade da operação: esperado 4, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 51.53, f"Preço da operação: esperado 51.53, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 4, f"Estoque (campo Em estoque da UI): esperado 4, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.07, f"Taxa B3 da operação: esperado 0.07, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.56, f"Custo da operação (DB): esperado 2.56, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 208.68, f"Custo total (DB): esperado 208.68, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 52.17, f"Custo médio (DB): esperado 52.17, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 4, Taxa B3 R$ 0,07, custo da operação R$ 2,56, custo total R$ 208,68, custo médio R$ 52,17, resultado não aplicável.')
    # <ACTION> Adicionar venda de 2 a R$ 55,00 em 2021/2/23, corretagem R$ 2,49 e Taxa B3 de R$ 0,04 </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,12 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 23, 10, "Venda", 2, "55.00",
                                       "2.49", "0.04")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 2, f"Quantidade da operação: esperado 2, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 55.00, f"Preço da operação: esperado 55.00, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 2, f"Estoque (campo Em estoque da UI): esperado 2, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.04, f"Taxa B3 da operação: esperado 0.04, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.53, f"Custo da operação (DB): esperado 2.53, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 104.34, f"Custo total (DB): esperado 104.34, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 52.17, f"Custo médio (DB): esperado 52.17, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == 3.12, f"Resultado da operação (DB): esperado 3.12, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 2, Taxa B3 R$ 0,04, custo da operação R$ 2,53, custo total R$ 104,34, custo médio R$ 52,17, resultado R$ 3,12.')
    # <ACTION> Adicionar venda de 2 a R$ 48,31 em 2021/3/15, corretagem R$ 2,49 e Taxa B3 de R$ 0,03 </ACTION>
    # <RESULT> Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,23 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 3, 15, 10, "Venda", 2, "48.31",
                                       "2.49", "0.03")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 2, f"Quantidade da operação: esperado 2, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 48.31, f"Preço da operação: esperado 48.31, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.03, f"Taxa B3 da operação: esperado 0.03, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.52, f"Custo da operação (DB): esperado 2.52, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == -10.23, f"Resultado da operação (DB): esperado -10.23, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 3 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,03, custo da operação R$ 2,52, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -10,23.')


@pytest.mark.official_db_risks_to_be_modified
def test_crud_bolsa_sequencia_especifica_4(harness, assure_account_exists, login, monkeypatch):
    """
    Objetivo: registrar a sequência específica 4 pedida em
    revisão, compra e venda no mesmo dia (day trade), com
    corretagem de R$ 2,49; Taxa B3 inserida em valor bruto
    em cada operação, conforme a tabela abaixo, e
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
    registros = crud.registros_bolsa(window)
    assert registros["pagina"] == "RegistrosBolsa", f"Página inicial: esperado 'RegistrosBolsa', observado {registros['pagina']!r}"
    assert registros["ativo"] == "PETR4", f"Ativo selecionado: esperado 'PETR4', observado {registros['ativo']!r}"
    assert float(registros["estoque"]) == 0, f"Estoque inicial: esperado 0, observado {float(registros['estoque'])!r}"
    logger.info('[OK] Página RegistrosBolsa abre com PETR4 selecionado, tabela vazia e Em estoque igual a 0.')
    # <ACTION> Adicionar compra de 1 a R$ 28,34 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de R$ 0,01 </ACTION>
    # <RESULT> Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 10, "Compra", 1, "28.34",
                                       "2.49", "0.01")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Compra", f"Tipo da operação: esperado 'Compra', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 1, f"Quantidade da operação: esperado 1, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 28.34, f"Preço da operação: esperado 28.34, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 1, f"Estoque (campo Em estoque da UI): esperado 1, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.01, f"Taxa B3 da operação: esperado 0.01, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.50, f"Custo da operação (DB): esperado 2.50, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 30.84, f"Custo total (DB): esperado 30.84, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 30.84, f"Custo médio (DB): esperado 30.84, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert operacao_db["Resultado"] == "NULL", f"Resultado da operação (DB): esperado 'NULL', observado {operacao_db['Resultado']!r}"
    logger.info('[OK] Operação 1 registrada sem aviso de erro: estoque 1, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 30,84, custo médio R$ 30,84, resultado não aplicável.')
    # <ACTION> Adicionar venda de 1 a R$ 28,07 em 2021/2/8, corretagem R$ 2,49 e Taxa B3 de R$ 0,01 </ACTION>
    # <RESULT> Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27 </RESULT>
    retorno = crud.adicionar_operacao(harness, 2021, 2, 8, 11, "Venda", 1, "28.07",
                                       "2.49", "0.01")
    assert popups == [], f"Popups de erro: esperado [], observado {popups!r}"
    assert retorno["registros"]["pagina"] == "RegistrosBolsa", f"Página após registrar operação: esperado 'RegistrosBolsa', observado {retorno['registros']['pagina']!r}"
    operacao = retorno["operacoes_bruto_ui"][-1]
    operacao_db = retorno["operacoes_bruto_db"][-1]
    assert operacao["Tipo"] == "Venda", f"Tipo da operação: esperado 'Venda', observado {operacao['Tipo']!r}"
    assert operacao["Qqt"] == 1, f"Quantidade da operação: esperado 1, observado {operacao['Qqt']!r}"
    assert operacao["Preco"] == 28.07, f"Preço da operação: esperado 28.07, observado {operacao['Preco']!r}"
    assert operacao["Corretagem"] == 2.49, f"Corretagem da operação: esperado 2.49, observado {operacao['Corretagem']!r}"
    assert float(retorno["registros"]["estoque"]) == 0, f"Estoque (campo Em estoque da UI): esperado 0, observado {float(retorno['registros']['estoque'])!r}"
    assert operacao["TaxaB3"] == 0.01, f"Taxa B3 da operação: esperado 0.01, observado {operacao['TaxaB3']!r}"
    assert round(operacao_db["CustoDaOperacao"], 2) == 2.50, f"Custo da operação (DB): esperado 2.50, observado {round(operacao_db['CustoDaOperacao'], 2)!r}"
    assert round(operacao_db["CustoTotal"], 2) == 0.00, f"Custo total (DB): esperado 0.00, observado {round(operacao_db['CustoTotal'], 2)!r}"
    assert round(operacao_db["CustoMedio"], 2) == 0.00, f"Custo médio (DB): esperado 0.00, observado {round(operacao_db['CustoMedio'], 2)!r}"
    assert round(operacao_db["Resultado"], 2) == -5.27, f"Resultado da operação (DB): esperado -5.27, observado {round(operacao_db['Resultado'], 2)!r}"
    logger.info('[OK] Operação 2 registrada sem aviso de erro: estoque 0, Taxa B3 R$ 0,01, custo da operação R$ 2,50, custo total R$ 0,00, custo médio R$ 0,00, resultado R$ -5,27.')
