# -*- coding: utf-8 -*-
"""Testes unitários dos casos de erro do DBManager.

Casos de erro do banco têm cobertura unitária (aqui, sem HMI) e
funcional (tests/db_management/test_functionalities_db.py, com a
conta real). Cada caso afirma o comportamento completo: retorno e
log gerado — WARNING para estado esperado tratado, ERROR declarado
via ``erro_esperado`` para falha real de escrita.
"""

import os

import src.app.core.DBManager as DBManager


def _manager_sem_conexao():
    return DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)


def _manager_banco_vazio(tmp_path):
    manager = _manager_sem_conexao()
    manager.ConnectToDB(os.path.join(str(tmp_path), "vazio.db"))
    return manager


def test_unit_get_data_db_sem_conexao_retorna_vazio_e_loga_warning(
        captura_log_app):
    """
    Objetivo: GetDataDB sem conexão retorna ([], None) e loga
    WARNING nomeando o comando, sem ERROR.

    Main test steps:
    1 - Manager novo, sem conectar.
    2 - Ler sem conexão ativa.
    """
    manager = _manager_sem_conexao()
    # <ACTION> Ler sem conexão ativa </ACTION>
    # <RESULT> Retorna ([], None) e o WARNING nomeia o comando
    # </RESULT>
    assert manager.GetDataDB("SELECT * FROM Perfil") == ([], None)
    assert captura_log_app.mensagens() == [
        "GetDataDB sem conexão ativa: SELECT * FROM Perfil"]


def test_unit_modify_db_sem_conexao_retorna_false_e_loga_warning(
        captura_log_app):
    """
    Objetivo: ModifyDB sem conexão retorna False e loga WARNING
    nomeando o comando, sem ERROR e sem escrever nada.

    Main test steps:
    1 - Manager novo, sem conectar.
    2 - Modificar sem conexão ativa.
    """
    manager = _manager_sem_conexao()
    # <ACTION> Modificar sem conexão ativa </ACTION>
    # <RESULT> Retorna False e o WARNING nomeia o comando </RESULT>
    assert manager.ModifyDB("DELETE FROM Perfil") is False
    assert captura_log_app.mensagens() == [
        "ModifyDB sem conexão ativa: DELETE FROM Perfil"]


def test_unit_modify_db_sql_invalido_retorna_false_e_loga_error(
        tmp_path, erro_esperado):
    """
    Objetivo: ModifyDB com SQL inválido num banco conectado retorna
    False e loga ERROR "Erro ModifyDB" com o comando — falha real
    de escrita não passa silenciosa nem como sucesso.

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Modificar uma tabela que não existe.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Modificar uma tabela que não existe </ACTION>
    # <RESULT> Retorna False e o ERROR esperado é logado </RESULT>
    assert manager.ModifyDB(
        "INSERT INTO TabelaInexistente VALUES (1)") is False
    # ModifyDB loga dois ERROR: o resumo "Erro ModifyDB" e o
    # traceback; os dois nomeiam a tabela e são consumidos juntos.
    consumidas = erro_esperado("TabelaInexistente")
    assert any("Erro ModifyDB" in mensagem
               for mensagem in consumidas)
    manager.Disconnect()


def test_unit_get_data_db_tabela_ausente_retorna_vazio_e_loga_warning(
        tmp_path, captura_log_app):
    """
    Objetivo: GetDataDB numa tabela ausente retorna ([], None) e
    loga WARNING nomeando a causa e o comando, sem ERROR.

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Ler uma tabela que não existe.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Ler uma tabela que não existe </ACTION>
    # <RESULT> Retorna ([], None) e o WARNING nomeia a tabela
    # </RESULT>
    assert manager.GetDataDB(
        "SELECT * FROM TabelaInexistente") == ([], None)
    mensagens = captura_log_app.mensagens()
    assert len(mensagens) == 1
    assert "Erro GetDataDB" in mensagens[0]
    assert "TabelaInexistente" in mensagens[0]
    manager.Disconnect()


def test_unit_verificar_primeira_operacao_cripto_sem_operacoes(
        tmp_path, captura_log_app):
    """
    Objetivo: VerificarPrimeiraOperacao Cripto sem nenhuma operação
    retorna False sem logar ERROR (estado normal de corretora nova).

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Verificar a primeira operação de uma corretora cripto.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Verificar a primeira operação cripto sem operações
    # </ACTION>
    # <RESULT> Retorna False e nenhum WARNING/ERROR é logado
    # </RESULT>
    assert manager.VerificarPrimeiraOperacao(
        "Cripto", "Binance", None) is False
    assert captura_log_app.mensagens() == []
    manager.Disconnect()


def test_unit_verificar_primeira_operacao_bolsa_sem_operacoes(
        tmp_path, captura_log_app):
    """
    Objetivo: VerificarPrimeiraOperacao Bolsa sem nenhuma operação
    retorna False sem logar ERROR (estado normal de ativo novo).

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Verificar a primeira operação de um ativo de bolsa.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Verificar a primeira operação bolsa sem operações
    # </ACTION>
    # <RESULT> Retorna False e nenhum WARNING/ERROR é logado
    # </RESULT>
    assert manager.VerificarPrimeiraOperacao(
        "Bolsa", "XP", "PETR4") is False
    assert captura_log_app.mensagens() == []
    manager.Disconnect()


def test_unit_verificar_estoque_negativo_cripto_tabela_ausente(
        tmp_path, captura_log_app):
    """
    Objetivo: VerificarSeTemEstoqueNegativo Cripto sem a tabela de
    operações retorna False sem logar ERROR.

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Verificar estoque negativo de uma corretora cripto.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Verificar estoque negativo cripto sem tabela
    # </ACTION>
    # <RESULT> Retorna False e nenhum WARNING/ERROR é logado
    # </RESULT>
    assert manager.VerificarSeTemEstoqueNegativo(
        "Cripto", "Binance", None) is False
    assert captura_log_app.mensagens() == []
    manager.Disconnect()


def test_unit_verificar_custo_negativo_cripto_tabela_ausente(
        tmp_path, captura_log_app):
    """
    Objetivo: VerificarSeTemCustoNegativo Cripto sem a tabela de
    operações retorna False sem logar ERROR.

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Verificar custo negativo de uma corretora cripto.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Verificar custo negativo cripto sem tabela </ACTION>
    # <RESULT> Retorna False e nenhum WARNING/ERROR é logado
    # </RESULT>
    assert manager.VerificarSeTemCustoNegativo(
        "Cripto", "Binance", None) is False
    assert captura_log_app.mensagens() == []
    manager.Disconnect()


def test_unit_change_password_sem_tabela_perfil_retorna_false(
        tmp_path, erro_esperado):
    """
    Objetivo: ChangePassword num banco sem tabela Perfil retorna
    False (propaga a falha do ModifyDB) em vez de fingir sucesso.

    Main test steps:
    1 - Conectar num banco temporário vazio.
    2 - Alterar a senha.
    """
    manager = _manager_banco_vazio(tmp_path)
    # <ACTION> Alterar a senha sem tabela Perfil </ACTION>
    # <RESULT> Retorna False e o ERROR esperado é logado </RESULT>
    assert manager.ChangePassword("nova-senha") is False
    consumidas = erro_esperado("Perfil")
    assert any("Erro ModifyDB" in mensagem
               for mensagem in consumidas)
    manager.Disconnect()
