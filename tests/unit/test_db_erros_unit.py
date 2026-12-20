# -*- coding: utf-8 -*-
"""Testes unitários dos casos de erro do DBManager.

Casos de erro do banco têm cobertura unitária (aqui, sem HMI) e
funcional (tests/functional/db/test_functionalities_db.py, com a
conta real). Cada caso afirma o comportamento completo: retorno e
log gerado — WARNING para estado esperado tratado, ERROR declarado
via ``erro_esperado`` para falha real de escrita.
"""

from tests.libs.core_helpers import (
    _manager_ativo_bolsa, _manager_banco_vazio,
    _manager_sem_conexao)


def test_unit_get_data_db_sem_conexao_retorna_vazio_e_loga_warning(
        captura_log_app):
    """
    Objetivo: GetDataDB sem conexão retorna ([], None) e loga
    WARNING nomeando o comando, sem ERROR.

    Condições iniciais:
    - Banco de dados sem conexão ativa.

    Aspectos técnicos:
    - Manager novo, `QuoteRequest=None`; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Banco de dados sem conexão ativa.

    Aspectos técnicos:
    - Manager novo, `QuoteRequest=None`; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Banco conectado, vazio, sem nenhuma tabela.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Banco conectado, vazio, sem nenhuma tabela.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Corretora cripto nova, sem nenhuma operação, em banco vazio sem
      tabelas.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Ativo de bolsa novo, sem nenhuma operação, em banco vazio sem
      tabelas.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Corretora cripto sem tabela de operações, em banco vazio.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Corretora cripto sem tabela de operações, em banco vazio.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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

    Condições iniciais:
    - Banco sem tabela de perfil, vazio e sem tabelas.

    Aspectos técnicos:
    - SQLite temporário conectado em `tmp_path`; banco de usuário/oficial intocado, sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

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


def test_unit_get_data_for_ativo_sem_operacoes_cotacao_zero():
    """
    Objetivo: GetDataFor com ativo sem operação e cotação manual
    zero retorna volumes zerados e labels "...", sem IndexError
    na tabela de operações vazia.

    Condições iniciais:
    - PETR4 sem operação, cotação 0.

    Aspectos técnicos:
    - Manager falso, tabela de operações vazia; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com PETR4 sem operação e cotação zero.
    2 - Ler os volumes de Ações Nacionais.
    """
    manager = _manager_ativo_bolsa(
        "Ações e Negócios", "Ações Nacionais", cotacao=0)
    # <ACTION> Ler os volumes de Ações Nacionais </ACTION>
    # <RESULT> Volumes zerados e labels "...", sem crash </RESULT>
    assert manager.GetDataFor(
        "Ações e Negócios", "Ações Nacionais") == (
            0., 0., 0., 0., '...', '...', '...')


def test_unit_get_data_for_ativo_sem_operacoes_cotacao_positiva():
    """
    Objetivo: GetDataFor com ativo sem operação e cotação
    positiva trata o estoque como zero e retorna o ativo como
    Top1 com volume zero, sem IndexError.

    Condições iniciais:
    - PETR4 sem operação, cotação positiva.

    Aspectos técnicos:
    - Manager falso, tabela de operações vazia; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com PETR4 sem operação e cotação positiva.
    2 - Ler os volumes de Ações Nacionais.
    """
    manager = _manager_ativo_bolsa(
        "Ações e Negócios", "Ações Nacionais", cotacao=10)
    # <ACTION> Ler os volumes de Ações Nacionais </ACTION>
    # <RESULT> Top1 é PETR4 com volume zero, sem crash </RESULT>
    assert manager.GetDataFor(
        "Ações e Negócios", "Ações Nacionais") == (
            0, 0., 0., 0., 'PETR4', '...', '...')


def test_unit_detalhe_acoes_sem_operacoes_cotacao_zero():
    """
    Objetivo: GetDetailedDataForAcoesENegocios com ativo sem
    operação e cotação zero retorna os seis valores que o
    chamador desempacota, incluindo os setores.

    Condições iniciais:
    - PETR4 sem operação, cotação 0.

    Aspectos técnicos:
    - Manager falso; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com PETR4 sem operação e cotação zero.
    2 - Ler o detalhe de Ações e Negócios.
    """
    manager = _manager_ativo_bolsa(
        "Ações e Negócios", "Ações Nacionais", cotacao=0)
    # <ACTION> Ler o detalhe de Ações e Negócios </ACTION>
    # <RESULT> Seis valores sentinela, com setores </RESULT>
    assert manager.GetDetailedDataForAcoesENegocios() == (
        [''], [''], [0], [0], [''], [''])


def test_unit_detalhe_ativos_internacionais_cotacao_zero():
    """
    Objetivo: GetDetailedDataForAtivosInternacionais com ativo
    sem operação e cotação zero retorna os seis valores que o
    chamador desempacota, incluindo os setores.

    Condições iniciais:
    - Ativo BDR sem operação, cotação 0.

    Aspectos técnicos:
    - Manager falso; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com ativo BDR sem operação e cotação zero.
    2 - Ler o detalhe de Ativos Internacionais.
    """
    manager = _manager_ativo_bolsa(
        "Ativos Internacionais", "BDR", cotacao=0)
    # <ACTION> Ler o detalhe de Ativos Internacionais </ACTION>
    # <RESULT> Seis valores sentinela, com setores </RESULT>
    assert manager.GetDetailedDataForAtivosInternacionais() == (
        [''], [''], [0], [0], [''], [''])


def test_unit_detalhe_real_estate_cotacao_zero():
    """
    Objetivo: GetDetailedDataForRealEstate com ativo sem
    operação e cotação zero retorna os nove valores que o
    chamador desempacota, incluindo os setores.

    Condições iniciais:
    - Terreno sem operação, cotação 0.

    Aspectos técnicos:
    - Manager falso; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com terreno sem operação e cotação zero.
    2 - Ler o detalhe de Real Estate.
    """
    manager = _manager_ativo_bolsa(
        "Real Estate", "Terrenos", cotacao=0)
    # <ACTION> Ler o detalhe de Real Estate </ACTION>
    # <RESULT> Nove valores sentinela, com setores </RESULT>
    assert manager.GetDetailedDataForRealEstate() == (
        [''], [''], [''], [0], [0], [0], [''], [''], [''])


def test_unit_detalhe_caixa_cotacao_zero():
    """
    Objetivo: GetDetailedDataForCaixa com ativo sem operação e
    cotação zero retorna os quinze valores que o chamador
    desempacota, incluindo os setores.

    Condições iniciais:
    - Ativo de Renda Fixa sem operação, cotação 0.

    Aspectos técnicos:
    - Manager falso; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com ativo de Renda Fixa sem operação e cotação
    zero.
    2 - Ler o detalhe de Caixa.
    """
    manager = _manager_ativo_bolsa("Caixa", "Renda Fixa", cotacao=0)
    # <ACTION> Ler o detalhe de Caixa </ACTION>
    # <RESULT> Quinze valores sentinela, com setores </RESULT>
    assert manager.GetDetailedDataForCaixa() == (
        [''], [''], [''], [''], [''],
        [0], [0], [0], [0], [0],
        [''], [''], [''], [''], [''])


def test_unit_detalhe_fundos_internacionais_valor_no_fundo():
    """
    Objetivo: GetDetailedDataForAtivosInternacionais com fundo
    com estoque e cotação positiva retorna o valor do fundo em
    Values_Fundos, sem IndexError ao ordenar os fundos.

    Condições iniciais:
    - Fundo internacional com estoque 10 e cotação 2.

    Aspectos técnicos:
    - Manager falso; sem HMI/internet.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação, sem efeito neste teste.
    - `--use-official-db`: compatível.
      - Sem efeito: o banco oficial não é tocado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager com fundo internacional com estoque 10 e
    cotação 2.
    2 - Ler o detalhe de Ativos Internacionais.
    """
    manager = _manager_ativo_bolsa(
        "Ativos Internacionais",
        "Fundos de Investimento: Ações Internacionais",
        ativo="FUNDO1", cotacao=2, estoque=10)
    # <ACTION> Ler o detalhe de Ativos Internacionais </ACTION>
    # <RESULT> Fundo com valor 20 em Values_Fundos </RESULT>
    assert manager.GetDetailedDataForAtivosInternacionais() == (
        [], ['FUNDO1'], [], [20], [], ['Setor'])
