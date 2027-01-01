import pytest
import os
import sqlite3
from datetime import datetime
import src.app.core.DBManager as DBManager
from tests.libs import db_helpers
from tests.libs.db_helpers import _SEP, _dep_saq_table
from tests.libs.logger_setup import logger


# %% User lifecycle

@pytest.mark.official_db_risks_to_be_modified
def test_create_user(request, login_tester):
    """
    Test the user creation process.

    Condições iniciais:
    - Conta de teste ainda não existe.
    - Internet não é necessária.

    Aspectos técnicos:
    - Sem interface; credenciais descartáveis de `login_tester.toml`,
      banco de teste não oficial, cotações substituídas.
    - Gerenciador novo com `QuoteRequest=None`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação.
    - `--use-official-db`: não compatível.
      - Cria e apaga a conta tester no banco oficial.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Create a user with the given email and username.
    2 - Check if the user was created successfully by verifying its existence in the database.
    The created user is erased on teardown (no HMI involved).
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <ACTION> Create a tester account through CriarNovoPerfil with
    # the credentials from tests/assets/login_tester.toml </ACTION>
    # <RESULT> The account is created and returns True </RESULT>
    retorno_assert = manager.CriarNovoPerfil(
        login_tester["USER"], login_tester["PASSWORD"], login_tester["EMAIL"],
        login_tester["CURRENCY"])
    assert retorno_assert is True, f"Criação da conta (CriarNovoPerfil): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] The account is created and returns True.")
    # <ACTION> Check whether the user exists in Users.db </ACTION>
    # <RESULT> The user is found right after creation </RESULT>
    retorno_assert = manager.CheckIfUserExists(login_tester["USER"])
    assert retorno_assert is True, f"Existência do usuário (CheckIfUserExists): esperado True, observado {retorno_assert!r}"
    request.addfinalizer(lambda: (manager.Disconnect(), manager.DeleteUserDB()))
    logger.info("[OK] The user is found right after creation.")


@pytest.mark.official_db_risks_to_be_modified
def test_remove_user(request, login_tester):
    """
    Test the user removal process.
    Mirrors the delete_account pattern in conftest, but without HMI.

    Condições iniciais:
    - Conta de teste ainda não existe (é criada antes da remoção).
    - Internet não é necessária.

    Aspectos técnicos:
    - Sem interface; credenciais descartáveis de `login_tester.toml`,
      banco de teste não oficial, cotações substituídas.
    - Gerenciador novo com `QuoteRequest=None`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação.
    - `--use-official-db`: não compatível.
      - Cria e apaga a conta tester no banco oficial.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <ACTION> Create a tester account with the credentials from
    # tests/assets/login_tester.toml and then remove it </ACTION>
    # <RESULT> The account is removed from Users.db </RESULT>
    retorno_assert = manager.CriarNovoPerfil(
        login_tester["USER"], login_tester["PASSWORD"], login_tester["EMAIL"],
        login_tester["CURRENCY"])
    assert retorno_assert is True, f"Criação da conta (CriarNovoPerfil): esperado True, observado {retorno_assert!r}"
    retorno_assert = manager.DeleteUserDB()
    assert retorno_assert is True, f"Remoção da conta (DeleteUserDB): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] The account is removed from Users.db.")
    # <ACTION> Check whether the user still exists </ACTION>
    # <RESULT> The user no longer exists </RESULT>
    retorno_assert = manager.CheckIfUserExists(login_tester["USER"])
    assert retorno_assert is False, f"Existência do usuário (CheckIfUserExists): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] The user no longer exists.")


@pytest.mark.official_db_risks_to_be_modified
def test_get_passwd_by_user_usa_path_registrado(
        request, tmp_path, login_tester):
    """
    Objetivo: GetPasswdByUser lê a senha do banco no Path
    registrado no Users.db, mesmo com o Path diferente do cwd,
    sem criar um "<usuario>.db" vazio no cwd.

    Condições iniciais:
    - Usuário de teste novo ainda não existe.
    - Internet não é necessária.

    Aspectos técnicos:
    - Sem interface; credenciais descartáveis de `login_tester.toml`,
      banco de teste não oficial, cotações substituídas.
    - Banco criado em pasta temporária vazia (`tmp_path`), fora da pasta
      atual.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação.
    - `--use-official-db`: não compatível.
      - Registra e apaga uma linha temporária no banco oficial.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Criar uma conta com as credenciais de
        tests/assets/login_tester.toml (usuário único derivado
        do USER) e o banco numa pasta temporária.
    2 - Ler a senha pelo nome de usuário.
    3 - Conferir que nenhum banco foi criado no cwd.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # Usuário único derivado do login_tester: usar o USER exato
    # colidiria com a conta tester registrada no Users.db (Path do
    # cwd) e o teardown apagaria o registro dela.
    user = login_tester["USER"] + "_" + tmp_path.name.replace("-", "_")
    # <ACTION> Criar uma conta com as credenciais de
    # tests/assets/login_tester.toml e o banco numa pasta temporária
    # </ACTION>
    # <RESULT> A conta é criada e retorna True </RESULT>
    retorno_assert = manager.CriarNovoPerfil(
        user, login_tester["PASSWORD"], login_tester["EMAIL"],
        login_tester["CURRENCY"],
        str(tmp_path))
    assert retorno_assert is True, f"Criação da conta (CriarNovoPerfil): esperado True, observado {retorno_assert!r}"
    request.addfinalizer(
        lambda: (manager.Disconnect(), manager.DeleteUserDB()))
    logger.info("[OK] A conta é criada e retorna True.")
    # <ACTION> Ler a senha pelo nome de usuário </ACTION>
    # <RESULT> A senha gravada no Path registrado é retornada
    # </RESULT>
    retorno_assert = manager.GetPasswdByUser(user)
    assert retorno_assert == login_tester["PASSWORD"], "Senha gravada no Path registrado: esperado igual à senha do login_tester, observado diferente (valor omitido)"
    logger.info("[OK] A senha gravada no Path registrado é retornada.")
    # <ACTION> Conferir o cwd depois da leitura </ACTION>
    # <RESULT> Nenhum "<usuario>.db" foi criado no cwd </RESULT>
    assert not os.path.exists(
        os.path.join(os.getcwd(), user + ".db")), f"Arquivo do banco do usuário no cwd: esperado ausente, observado presente: {os.path.join(os.getcwd(), user + '.db')!r}"
    logger.info("[OK] Nenhum \"<usuario>.db\" foi criado no cwd.")


def test_check_if_email_exists(window, assure_account_exists, user_info):
    """
    Objetivo: CheckIfEmailExists encontra o e-mail da conta tester
    (sem diferenciar caixa) e não encontra e-mail desconhecido.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - O e-mail da conta existe.
    - O e-mail desconhecido buscado não tem conta.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conta tester garantida pela fixture.
    2 - Buscar o e-mail dela em caixa alta.
    3 - Buscar um e-mail que não existe.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <ACTION> Buscar o e-mail da conta tester em caixa alta </ACTION>
    # <RESULT> O e-mail é encontrado (True) </RESULT>
    retorno_assert = window.DBManager.CheckIfEmailExists(email.upper())
    assert retorno_assert is True, f"Existência do e-mail (CheckIfEmailExists): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] O e-mail é encontrado (True).")
    # <ACTION> Buscar um e-mail desconhecido </ACTION>
    # <RESULT> Nada é encontrado (False) </RESULT>
    retorno_assert = window.DBManager.CheckIfEmailExists("ninguem@exemplo.invalid")
    assert retorno_assert is False, f"Existência do e-mail (CheckIfEmailExists): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] Nada é encontrado (False).")


def test_check_if_user_exists(window, assure_account_exists, user_info):
    """
    Objetivo: CheckIfUserExists encontra a conta tester e não
    encontra usuário desconhecido.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - O usuário da conta existe.
    - O usuário desconhecido buscado não tem conta.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conta tester garantida pela fixture.
    2 - Buscar o usuário dela.
    3 - Buscar um usuário que não existe.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <ACTION> Buscar o usuário da conta tester </ACTION>
    # <RESULT> O usuário é encontrado (True) </RESULT>
    retorno_assert = window.DBManager.CheckIfUserExists(user)
    assert retorno_assert is True, f"Existência do usuário (CheckIfUserExists): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] O usuário é encontrado (True).")
    # <ACTION> Buscar um usuário desconhecido </ACTION>
    # <RESULT> Nada é encontrado (False) </RESULT>
    retorno_assert = window.DBManager.CheckIfUserExists("usuario_inexistente_xyz")
    assert retorno_assert is False, f"Existência do usuário (CheckIfUserExists): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] Nada é encontrado (False).")

def test_read_db(window, assure_account_exists, user_info):
    """
    Read db, print in python dict.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Os dados da conta existem, com o perfil do usuário de teste.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `Perfil` com a linha do usuário tester.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    user, password, email, moedacorrente, userpath = user_info

    # userpath é o diretório do banco (os.getcwd() redirecionado para
    # tests/test_output), não o arquivo: conectar direto nele dá
    # sqlite3.OperationalError: unable to open database file.
    # assure_account_exists garante que <user>.db existe com a tabela Perfil,
    # independente da ordem de execução dos testes.
    conn = sqlite3.connect(os.path.join(userpath, f"{user}.db"), check_same_thread=False)
    try:
        data, cursor = db_helpers.GetAllDataDB(conn, command="SELECT * FROM Perfil")
        cursor.close()
    finally:
        conn.close()
    logger.info(f"DB data: {data}")
    # <RESULT> A linha do Perfil é a da conta tester </RESULT>
    assert data[0][0] == user, f"Usuário da linha do Perfil: esperado {user!r}, observado {data[0][0]!r}"
    assert data[0][2] == email, f"E-mail da linha do Perfil: esperado {email!r}, observado {data[0][2]!r}"
    assert data[0][4] == moedacorrente, f"Moeda corrente da linha do Perfil: esperado {moedacorrente!r}, observado {data[0][4]!r}"
    logger.info("[OK] A linha do Perfil é a da conta tester.")


# %% AddBanco

@pytest.mark.official_db_risks_to_be_modified
def test_add_banco_inserts_bank_and_returns_true(window, assure_account_exists):
    """
    AddBanco returns True on a new bank and stores it in the Bancos
    table.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - O banco Bradesco ainda não está registrado.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Add a new bank through window.DBManager.AddBanco </ACTION>
    # <RESULT> AddBanco returns True and the bank is stored </RESULT>
    retorno_assert = window.DBManager.AddBanco("Bradesco", "BRL", None, None)
    assert retorno_assert is True, f"Registro do banco (AddBanco): esperado True, observado {retorno_assert!r}"
    data, _ = window.DBManager.GetDataDB("SELECT * FROM Bancos")
    logger.info("[OK] AddBanco returns True and the bank is stored.")
    # <ACTION> Read the Bancos table and check the bank was stored </ACTION>
    # <RESULT> The Bradesco row is present in Bancos </RESULT>
    assert any("Bradesco" in str(row[0]) for row in data), f"Banco Bradesco na tabela Bancos: esperado presente, observado linhas {data!r}"
    logger.info("[OK] The Bradesco row is present in Bancos.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_banco_returns_false_on_duplicate(window, assure_account_exists):
    """
    A bank that already exists is rejected (returns False).

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - O banco Bradesco ainda não está registrado.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Add the same bank twice through window.DBManager.AddBanco </ACTION>
    # <RESULT> The second call is rejected with False </RESULT>
    retorno_assert = window.DBManager.AddBanco("Bradesco", "BRL", None, None)
    assert retorno_assert is True, f"Registro do banco (AddBanco): esperado True, observado {retorno_assert!r}"
    retorno_assert = window.DBManager.AddBanco("Bradesco", "BRL", None, None)
    assert retorno_assert is False, f"Registro do banco (AddBanco): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] The second call is rejected with False.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_banco_records_cotacao_when_mode_provided(window, assure_account_exists):
    """
    When Modo is not None, AddBanco also records a row in the quotes
    table.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - O banco Itaú ainda não está registrado.
    - O modo de cotação será informado.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Add a bank with a quote mode through window.DBManager.AddBanco </ACTION>
    # <RESULT> AddBanco returns True and creates a Cotações-style table </RESULT>
    retorno_assert = window.DBManager.AddBanco("Itaú", "BRL", "Auto", "4.8")
    assert retorno_assert is True, f"Registro do banco (AddBanco): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] AddBanco returns True and creates a Cotações-style table.")
    # <ACTION> Discover the quotes table name via sqlite_master </ACTION>
    # <RESULT> A Cotações-style table exists </RESULT>
    tables = [row[0] for row in window.DBManager.GetDataDB(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%Cota%'")[0]]
    assert tables, "Expected a Cotações-style table to exist"
    data, _ = window.DBManager.GetDataDB("SELECT * FROM " + tables[0])
    logger.info("[OK] A Cotações-style table exists.")
    # <ACTION> Read the discovered quotes table and check the stored currency </ACTION>
    # <RESULT> The BRL row is present in the quotes table </RESULT>
    # AddBanco stores the currency in the 'Ativo' column (3rd position).
    assert any(str(row[2]) == "BRL" for row in data), f"Moeda BRL na tabela de cotações: esperado presente, observado linhas {data!r}"
    logger.info("[OK] The BRL row is present in the quotes table.")


# %% AddDepositoOuSaque

@pytest.mark.official_db_risks_to_be_modified
def test_add_deposito_ou_saque_inserts_and_returns_true(window, assure_account_exists):
    """
    AddDepositoOuSaque returns True and appends a movement on a new
    date.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa não registrada, sem depósito nem saque (um
      ao final).

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `DepSaq` da corretora vazia.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the broker and deposit through window.DBManager </ACTION>
    # <RESULT> Both calls return True and one row is written </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    data = datetime(2024, 3, 15, 10, 30, 0)
    retorno_assert = window.DBManager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP")
    assert retorno_assert is True, f"Registro do depósito ou saque (AddDepositoOuSaque): esperado True, observado {retorno_assert!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    logger.info("[OK] Both calls return True and one row is written.")
    # <ACTION> Read the DepSaq table and count its rows </ACTION>
    # <RESULT> Exactly one movement was recorded </RESULT>
    assert len(rows) == 1, f"Quantidade de movimentos registrados: esperado 1, observado {len(rows)!r}"
    logger.info("[OK] Exactly one movement was recorded.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_deposito_ou_saque_rejects_same_date(window, assure_account_exists):
    """
    A second movement on an already-used date is rejected (returns
    False).

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa não registrada, sem movimento na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register a deposit and repeat it on the same date </ACTION>
    # <RESULT> The first succeeds and the duplicate is rejected </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    data = datetime(2024, 3, 15, 10, 30, 0)
    retorno_assert = window.DBManager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP")
    assert retorno_assert is True, f"Registro do depósito ou saque (AddDepositoOuSaque): esperado True, observado {retorno_assert!r}"
    retorno_assert = window.DBManager.AddDepositoOuSaque(data, 250.0, "Bolsa", "XP")
    assert retorno_assert is False, f"Registro do depósito ou saque (AddDepositoOuSaque): esperado False, observado {retorno_assert!r}"
    assert window.DBManager.insercao_recusada_por_data_duplicada is True, f"Sinal de recusa por data duplicada: esperado True, observado {window.DBManager.insercao_recusada_por_data_duplicada!r}"
    logger.info("[OK] The first succeeds and the duplicate is rejected.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_deposito_ou_saque_orders_rows_by_date(window, assure_account_exists):
    """
    Rows in the DepSaq table are kept sorted by date ascending.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa não registrada, sem depósito nem saque (dois
      ao final).

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `DepSaq` da corretora vazia.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register two deposits out of order through window.DBManager </ACTION>
    # <RESULT> Both movements succeed </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    d_recent = datetime(2024, 3, 20, 9, 0, 0)
    d_early = datetime(2024, 3, 10, 9, 0, 0)
    retorno_assert = window.DBManager.AddDepositoOuSaque(d_recent, 100.0, "Bolsa", "XP")
    assert retorno_assert is True, f"Registro do depósito ou saque (AddDepositoOuSaque): esperado True, observado {retorno_assert!r}"
    retorno_assert = window.DBManager.AddDepositoOuSaque(d_early, 200.0, "Bolsa", "XP")
    assert retorno_assert is True, f"Registro do depósito ou saque (AddDepositoOuSaque): esperado True, observado {retorno_assert!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    logger.info("[OK] Both movements succeed.")
    # <ACTION> Read the recorded dates and check their order </ACTION>
    # <RESULT> The dates are sorted ascending </RESULT>
    assert len(rows) == 2, f"Quantidade de movimentos registrados: esperado 2, observado {len(rows)!r}"
    datas = [row[0] for row in rows]
    # Data is stored as "%Y-%m-%d %H:%M:%S", which sorts chronologically as a string.
    assert datas == sorted(datas), f"Datas dos movimentos em ordem crescente: esperado {sorted(datas)!r}, observado {datas!r}"
    # O depósito mais antigo (200) vem primeiro, pareado com seu valor.
    assert rows[0][1] == 200.0 and rows[1][1] == 100.0, f"Valores dos movimentos em ordem de data: esperado (200.0, 100.0), observado {(rows[0][1], rows[1][1])!r}"
    logger.info("[OK] The dates are sorted ascending.")


# %% AddCorretora

@pytest.mark.official_db_risks_to_be_modified
def test_add_corretora(window, assure_account_exists):
    """
    AddCorretora inserts a broker row (with its BolsaOCripto suffix) and
    rejects duplicates.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - A corretora XP de Bolsa ainda não está registrada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the same broker twice through window.DBManager.AddCorretora </ACTION>
    # <RESULT> The first is stored and the duplicate is rejected </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Corretoras")
    names = [row[0] for row in rows]
    logger.info("[OK] The first is stored and the duplicate is rejected.")
    # <ACTION> Read the Corretoras table and check the broker name was stored </ACTION>
    # <RESULT> The XP/Bolsa broker is present with its suffix </RESULT>
    assert f"XP{_SEP}Bolsa" in names, f"Corretora XP de Bolsa registrada: esperado {'XP' + _SEP + 'Bolsa'!r} presente, observado {names!r}"
    # A second call with the same broker must be rejected.
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is False, f"Registro da corretora (AddCorretora): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] The XP/Bolsa broker is present with its suffix.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_corretora_crypto(window, assure_account_exists):
    """
    AddCorretora for a crypto broker returns True and stores it with the
    Cripto suffix.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - A corretora Binance de Cripto ainda não está registrada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register a crypto broker through window.DBManager.AddCorretora </ACTION>
    # <RESULT> The Binance/Cripto broker is stored </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Corretoras")
    names = [row[0] for row in rows]
    logger.info("[OK] The Binance/Cripto broker is stored.")
    # <ACTION> Read the Corretoras table and check the crypto broker name </ACTION>
    # <RESULT> The Binance/Cripto broker is present with its suffix </RESULT>
    assert f"Binance{_SEP}Cripto" in names, f"Corretora Binance de Cripto registrada: esperado {'Binance' + _SEP + 'Cripto'!r} presente, observado {names!r}"
    logger.info("[OK] The Binance/Cripto broker is present with its suffix.")


# %% AddAtivo

@pytest.mark.official_db_risks_to_be_modified
def test_add_ativo(window, assure_account_exists):
    """
    AddAtivo registers the asset in the Bolsa table.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Nenhum cadastro prévio: o ativo PETR4 será registrado com cotação
      manual 0.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register an asset through window.DBManager.AddAtivo </ACTION>
    # <RESULT> The asset is stored in the Bolsa table </RESULT>
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Bolsa")
    ativos = [row[0] for row in rows]
    logger.info("[OK] The asset is stored in the Bolsa table.")
    # <ACTION> Read the Bolsa table and check the asset was stored </ACTION>
    # <RESULT> The PETR4 asset is present </RESULT>
    assert "PETR4" in ativos, f"Ativo PETR4 registrado: esperado 'PETR4' presente, observado {ativos!r}"
    logger.info("[OK] The PETR4 asset is present.")


# %% AddOperacao_Bolsa

@pytest.mark.official_db_risks_to_be_modified
def test_add_operacao_bolsa(window, assure_account_exists):
    """
    AddOperacao_Bolsa records a stock operation, returns success and
    writes to the asset's Bruto table.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa e ativo PETR4 registrados.
    - Nenhuma compra de PETR4 na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the broker and asset before trading through window.DBManager </ACTION>
    # <RESULT> The broker and asset are stored </RESULT>
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    logger.info("[OK] The broker and asset are stored.")
    # <ACTION> Record a stock purchase through window.DBManager.AddOperacao_Bolsa </ACTION>
    # <RESULT> The operation succeeds </RESULT>
    result = window.DBManager.AddOperacao_Bolsa(
        Corretora="XP",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="25.50",
        Qqt_text="100",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )
    assert result[0] is True, f"Resultado do registro da operação: esperado True, observado {result[0]!r}"
    bruto = f"OPs{_SEP}PETR4{_SEP}XP{_SEP}Bolsa{_SEP}Bruto"
    rows, _ = window.DBManager.GetDataDB("SELECT rowid, * FROM " + bruto)
    logger.info("[OK] The operation succeeds.")
    # <ACTION> Read the asset's Bruto table and check the operation was recorded </ACTION>
    # <RESULT> At least one operation row is present </RESULT>
    assert len(rows) > 0, f"Quantidade de operações registradas: esperado > 0, observado {len(rows)!r}"
    logger.info("[OK] At least one operation row is present.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_operacao_bolsa_rejects_same_date(window, assure_account_exists):
    """
    A second stock operation on an already-used date is rejected
    (returns False).

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa e ativo PETR4 registrados.
    - Nenhuma compra de PETR4 na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the broker and asset before trading through window.DBManager </ACTION>
    # <RESULT> The broker and asset are stored </RESULT>
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    data = datetime(2024, 3, 15, 10, 30, 0)
    logger.info("[OK] The broker and asset are stored.")
    # <ACTION> Record two operations on the same date through window.DBManager </ACTION>
    # <RESULT> The first succeeds and the duplicate is rejected </RESULT>
    result, _ = window.DBManager.AddOperacao_Bolsa(
        Corretora="XP",
        data=data,
        Preco_text="25.50",
        Qqt_text="100",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )
    assert result is True, f"Resultado do registro da operação: esperado True, observado {result!r}"
    # A second operation on the same date must be rejected.
    result, _ = window.DBManager.AddOperacao_Bolsa(
        Corretora="XP",
        data=data,
        Preco_text="26.00",
        Qqt_text="50",
        ativo="PETR4",
        TipoDeOperacao="Compra",
        TaxaB3_text="0.0048",
        Corretagem_text="2.50",
        Obs_text="",
    )
    assert result is False, f"Resultado do registro da operação duplicada: esperado False, observado {result!r}"
    assert window.DBManager.insercao_recusada_por_data_duplicada is True, f"Sinal de recusa por data duplicada: esperado True, observado {window.DBManager.insercao_recusada_por_data_duplicada!r}"
    logger.info("[OK] The first succeeds and the duplicate is rejected.")


# %% AddOperacao_Cripto

@pytest.mark.official_db_risks_to_be_modified
def test_add_operacao_cripto(window, assure_account_exists, no_live_quotes):
    """
    AddOperacao_Cripto records a crypto operation, returns success and
    writes to the broker's Bruto table.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora Binance de Cripto registrada.
    - Nenhuma compra de BTC na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - `QuoteRequest=None` (`no_live_quotes`), sem sinal de cotação ao
      vivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the crypto broker before trading through window.DBManager </ACTION>
    # <RESULT> The broker is stored </RESULT>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    logger.info("[OK] The broker is stored.")
    # <ACTION> Record a crypto purchase through window.DBManager.AddOperacao_Cripto </ACTION>
    # <RESULT> The operation succeeds </RESULT>
    result = window.DBManager.AddOperacao_Cripto(
        Corretora="Binance",
        data=datetime(2024, 3, 15, 10, 30, 0),
        Preco_text="50000.00",
        Qqt_text="0.01",
        ativo="BTC",
        TipoDeOperacao="Compra",
        Taxa_text="1.50",
        MoedaDaTaxa_text="USD",
        Conversao_text="1.0",
        Par_Esquerda_text="BTC",
        Par_Direita_text="USD",
        Obs_text="",
    )
    assert result[0] is True, f"Resultado do registro da operação: esperado True, observado {result[0]!r}"
    bruto = f"OPs{_SEP}Binance{_SEP}Cripto{_SEP}Bruto"
    rows, _ = window.DBManager.GetDataDB("SELECT rowid, * FROM " + bruto)
    logger.info("[OK] The operation succeeds.")
    # <ACTION> Read the broker's Bruto table and check the operation was recorded </ACTION>
    # <RESULT> At least one operation row is present </RESULT>
    assert len(rows) > 0, f"Quantidade de operações registradas: esperado > 0, observado {len(rows)!r}"
    logger.info("[OK] At least one operation row is present.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_operacao_cripto_rejects_same_date(window, assure_account_exists, no_live_quotes):
    """
    A second crypto operation on an already-used date is rejected
    (returns False).

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora Binance de Cripto registrada.
    - Nenhuma compra de BTC na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - `QuoteRequest=None` (`no_live_quotes`), sem sinal de cotação ao
      vivo.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the crypto broker before trading through window.DBManager </ACTION>
    # <RESULT> The broker is stored </RESULT>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    data = datetime(2024, 3, 15, 10, 30, 0)
    logger.info("[OK] The broker is stored.")
    # <ACTION> Record two crypto operations on the same date through window.DBManager </ACTION>
    # <RESULT> The first succeeds and the duplicate is rejected </RESULT>
    result, _ = window.DBManager.AddOperacao_Cripto(
        Corretora="Binance",
        data=data,
        Preco_text="50000.00",
        Qqt_text="0.01",
        ativo="BTC",
        TipoDeOperacao="Compra",
        Taxa_text="1.50",
        MoedaDaTaxa_text="USD",
        Conversao_text="1.0",
        Par_Esquerda_text="BTC",
        Par_Direita_text="USD",
        Obs_text="",
    )
    assert result is True, f"Resultado do registro da primeira operação Cripto: esperado True, observado {result!r}"
    # A second operation on the same date must be rejected.
    result, _ = window.DBManager.AddOperacao_Cripto(
        Corretora="Binance",
        data=data,
        Preco_text="51000.00",
        Qqt_text="0.02",
        ativo="BTC",
        TipoDeOperacao="Compra",
        Taxa_text="1.50",
        MoedaDaTaxa_text="USD",
        Conversao_text="1.0",
        Par_Esquerda_text="BTC",
        Par_Direita_text="USD",
        Obs_text="",
    )
    assert result is False, f"Resultado do registro da segunda operação Cripto na mesma data: esperado False, observado {result!r}"
    assert window.DBManager.insercao_recusada_por_data_duplicada is True, f"Sinal de recusa por data duplicada: esperado True, observado {window.DBManager.insercao_recusada_por_data_duplicada!r}"
    logger.info("[OK] The first succeeds and the duplicate is rejected.")


@pytest.mark.official_db_risks_to_be_modified
def test_add_row_in_current_db_bolsa_rejects_same_date(window, assure_account_exists):
    """
    Direct insertion (AddRowInCurrentDB, the Excel import path) of a
    second Bolsa record in the same second is refused by the DB:
    returns False, signals the duplicate date and adds nothing.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora XP de Bolsa não registrada, sem movimento na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `DepSaq` da corretora vazia.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the broker and insert a movement directly </ACTION>
    # <RESULT> Both calls succeed and one row is written </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    data = datetime(2024, 3, 15, 10, 30, 0)
    retorno_assert = window.DBManager.AddRowInCurrentDB(_dep_saq_table(), [('Data', data), ('Valor', 500.0)])
    assert retorno_assert is True, f"Inserção direta do primeiro movimento (AddRowInCurrentDB): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] Both calls succeed and one row is written.")
    # <ACTION> Insert a second movement in the same second directly </ACTION>
    # <RESULT> False is returned, the duplicate date is signalled and no second row is written </RESULT>
    retorno_assert = window.DBManager.AddRowInCurrentDB(_dep_saq_table(), [('Data', data), ('Valor', 250.0)])
    assert retorno_assert is False, f"Inserção direta do segundo movimento (AddRowInCurrentDB): esperado False, observado {retorno_assert!r}"
    assert window.DBManager.insercao_recusada_por_data_duplicada is True, f"Sinal de recusa por data duplicada: esperado True, observado {window.DBManager.insercao_recusada_por_data_duplicada!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    assert len(rows) == 1, f"Quantidade de movimentos registrados: esperado 1, observado {len(rows)!r}"
    logger.info("[OK] False is returned, the duplicate date is signalled and no second row is written.")



@pytest.mark.official_db_risks_to_be_modified
def test_add_row_in_current_db_cripto_rejects_same_date(window, assure_account_exists):
    """
    Direct insertion (AddRowInCurrentDB, the Excel import path) of a
    second Cripto record in the same second is refused by the DB:
    returns False, signals the duplicate date and adds nothing.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Corretora Binance de Cripto não registrada, sem operação na data usada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `OPs¨Binance¨Cripto¨Bruto` da corretora vazia (Cripto não
      tem tabela `DepSaq`; a importação Excel insere no `Bruto`).

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.
    """
    # <ACTION> Register the broker and insert an operation directly </ACTION>
    # <RESULT> Both calls succeed and one row is written </RESULT>
    retorno_assert = window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    assert retorno_assert is True, f"Registro da corretora (AddCorretora): esperado True, observado {retorno_assert!r}"
    tabela_bruto = f"OPs{_SEP}Binance{_SEP}Cripto{_SEP}Bruto"
    data = datetime(2024, 3, 15, 10, 30, 0)
    retorno_assert = window.DBManager.AddRowInCurrentDB(tabela_bruto, [('Observação', ' '), ('Data', data), ('Tipo', 'Compra'), ('ParEsquerdo', 'BTC'), ('ParDireito', 'USD'), ('Preço', 50000.0), ('Qqt', 0.01), ('Taxa', 1.50), ('MoedaDaTaxa', 'USD'), ('Conversão', 1.0)])
    assert retorno_assert is True, f"Inserção direta da primeira operação (AddRowInCurrentDB): esperado True, observado {retorno_assert!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + tabela_bruto)
    assert len(rows) == 1, f"Quantidade de operações registradas após a primeira inserção: esperado 1, observado {len(rows)!r}"
    logger.info("[OK] Both calls succeed and one row is written.")
    # <ACTION> Insert a second operation in the same second directly </ACTION>
    # <RESULT> False is returned, the duplicate date is signalled and no second row is written </RESULT>
    retorno_assert = window.DBManager.AddRowInCurrentDB(tabela_bruto, [('Observação', ' '), ('Data', data), ('Tipo', 'Compra'), ('ParEsquerdo', 'BTC'), ('ParDireito', 'USD'), ('Preço', 51000.0), ('Qqt', 0.02), ('Taxa', 1.50), ('MoedaDaTaxa', 'USD'), ('Conversão', 1.0)])
    assert retorno_assert is False, f"Inserção direta da segunda operação (AddRowInCurrentDB): esperado False, observado {retorno_assert!r}"
    assert window.DBManager.insercao_recusada_por_data_duplicada is True, f"Sinal de recusa por data duplicada: esperado True, observado {window.DBManager.insercao_recusada_por_data_duplicada!r}"
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + tabela_bruto)
    assert len(rows) == 1, f"Quantidade de operações registradas: esperado 1, observado {len(rows)!r}"
    logger.info("[OK] False is returned, the duplicate date is signalled and no second row is written.")


# %% Review: caminhos novos da independência DB/HMI sem cobertura

def test_get_data_db_sem_conexao_nao_quebra():
    """
    Objetivo: GetDataDB/ModifyDB sem conexão ativa retornam vazio/False
    em vez de NameError (cursor indefinido) — caminho novo do review.

    Condições iniciais:
    - App na página de Login, sem login.
    - Internet não é necessária.
    - Nenhum banco conectado e nenhuma conta usada.

    Aspectos técnicos:
    - Banco de teste não oficial; cotações substituídas.
    - Gerenciador novo sem interface, sem conexão ativa e
      `QuoteRequest=None`.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação.
    - `--use-official-db`: compatível.
      - Sem efeito: nenhum banco oficial é usado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Manager novo, sem conectar.
    2 - Ler e tentar modificar.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # Sem conexão é estado esperado antes do login: GetDataDB e
    # ModifyDB retornam vazio/False e logam WARNING (não ERROR),
    # então a fixture de ERROR inesperado não falha este teste.
    # <ACTION> Ler sem conexão ativa </ACTION>
    # <RESULT> Retorna ([], None), sem exceção </RESULT>
    retorno_assert = manager.GetDataDB("SELECT * FROM Perfil")
    assert retorno_assert == ([], None), f"Leitura do banco (GetDataDB): esperado ([], None), observado {retorno_assert!r}"
    logger.info("[OK] Retorna ([], None), sem exceção.")
    # <ACTION> Modificar sem conexão ativa </ACTION>
    # <RESULT> Retorna False, sem exceção </RESULT>
    retorno_assert = manager.ModifyDB("DELETE FROM Perfil")
    assert retorno_assert is False, f"Modificação no banco (ModifyDB): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] Retorna False, sem exceção.")


def test_get_user_coin_currency_sem_perfil_retorna_vazio(tmp_path):
    """
    Objetivo: GetUserCoinCurrency num banco sem linha de Perfil
    retorna moeda vazia em vez de IndexError.

    Condições iniciais:
    - App na página de Login, sem login.
    - Internet não é necessária.
    - Nenhum perfil nem dado cadastrado.

    Aspectos técnicos:
    - Banco de teste não oficial; cotações substituídas.
    - Banco temporário vazio, sem tabelas; nenhum banco de usuário ou
      oficial é tocado.

    Flags:
    - `--visual-check`: não compatível.
      - Nenhuma janela nem pausa; só desliga as proteções de
        modal/cotação.
    - `--use-official-db`: compatível.
      - Sem efeito: nenhum banco oficial é usado.
    - `--no-teardown`: não compatível.
      - Sem efeito neste teste (sem janela).

    Main test steps:
    1 - Conectar num banco vazio (sem tabela Perfil).
    2 - Ler a moeda corrente.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <ACTION> Conectar num banco vazio, sem tabela Perfil </ACTION>
    # <RESULT> A conexão abre no banco temporário </RESULT>
    manager.ConnectToDB(os.path.join(str(tmp_path), "vazio.db"))
    logger.info("[OK] A conexão abre no banco temporário.")
    # <ACTION> Ler a moeda corrente </ACTION>
    # <RESULT> Retorna moeda vazia, sem exceção </RESULT>
    retorno_assert = manager.GetUserCoinCurrency()
    assert retorno_assert == "", f"Moeda corrente do usuário (GetUserCoinCurrency): esperado '', observado {retorno_assert!r}"
    manager.Disconnect()
    logger.info("[OK] Retorna moeda vazia, sem exceção.")


@pytest.mark.official_db_risks_to_be_modified
def test_delete_user_db_com_users_db_ativo(window, assure_account_exists, user_info):
    """
    Objetivo: DeleteUserDB apaga o arquivo mesmo com o Users.db como
    slot ativo (banco do usuário aberto em paralelo no outro slot) —
    regressão do WinError 32. Recria a conta ao final para não
    quebrar o finalizer da fixture.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - A conta de teste existe, com seus dados registrados.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Arquivo `<user>.db` e linha no `Users.db` de teste.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Apaga a conta oficial e recria um perfil vazio, perdendo os
        dados.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conectar no Users.db (slot ativo = Users, usuário em paralelo).
    2 - Deletar a conta e conferir arquivo e linha removidos.
    3 - Recriar a conta tester.
    """
    user, password, email, moedacorrente, userpath = user_info
    manager = window.DBManager
    # <ACTION> Ativar o slot do Users.db e deletar a conta </ACTION>
    # <RESULT> DeleteUserDB retorna True e o arquivo some </RESULT>
    manager.ConnectToDB(os.path.join(os.getcwd(), "Users.db"))
    retorno_assert = manager.DeleteUserDB()
    assert retorno_assert is True, f"Remoção da conta (DeleteUserDB): esperado True, observado {retorno_assert!r}"
    assert not os.path.exists(os.path.join(userpath, f"{user}.db")), f"Arquivo do banco do usuário: esperado ausente, observado presente: {os.path.join(userpath, f'{user}.db')!r}"
    retorno_assert = manager.CheckIfUserExists(user)
    assert retorno_assert is False, f"Existência do usuário (CheckIfUserExists): esperado False, observado {retorno_assert!r}"
    logger.info("[OK] DeleteUserDB retorna True e o arquivo some.")
    # <ACTION> Recriar a conta tester para o teardown da fixture </ACTION>
    # <RESULT> Conta recriada e conectada </RESULT>
    retorno_assert = manager.CriarNovoPerfil(user, password, email, moedacorrente, userpath)
    assert retorno_assert is True, f"Criação da conta (CriarNovoPerfil): esperado True, observado {retorno_assert!r}"
    logger.info("[OK] Conta recriada e conectada.")


@pytest.mark.official_db_risks_to_be_modified
def test_set_quote_from_fetch_so_atualiza_loading(window, assure_account_exists):
    """
    Objetivo: SetQuoteFromFetch (commit do fetch assíncrono via sinal)
    só atualiza linhas em Modo='Loading', nunca sobrescreve Manual.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - Cotações registradas: TESTE3 aguardando atualização e MANU3
      manual.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Linhas TESTE3 (Modo Loading) e MANU3 (Modo Manual) em Cotações.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível no Login com pausa inicial; modal e cotação reais
        podem interferir.
    - `--use-official-db`: não compatível.
      - Escreve nela (seed sem limpeza).
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Inserir cotação Loading e cotação Manual.
    2 - SetQuoteFromFetch nas duas.
    3 - Conferir Loading virou Auto com valor e Manual intacta.
    """
    manager = window.DBManager
    # <ACTION> Inserir uma cotação Loading e uma Manual </ACTION>
    # <RESULT> As duas linhas existem em Cotações </RESULT>
    manager.AddRowInCurrentDB('Cotações', [('Modo', 'Loading'),
                                           ('DataDeAtualização', datetime.now()),
                                           ('Ativo', 'TESTE3'), ('Cotação', 0.)])
    manager.AddRowInCurrentDB('Cotações', [('Modo', 'Manual'),
                                           ('DataDeAtualização', datetime.now()),
                                           ('Ativo', 'MANU3'), ('Cotação', 7.)])
    logger.info("[OK] As duas linhas existem em Cotações.")
    # <ACTION> Commitar o fetch nas duas </ACTION>
    # <RESULT> Loading vira Auto=42 e Manual continua 7 </RESULT>
    manager.SetQuoteFromFetch('TESTE3', 42.0)
    manager.SetQuoteFromFetch('MANU3', 99.0)
    rows, _ = manager.GetDataDB(
        "SELECT Modo, Cotação FROM Cotações WHERE Ativo IN ('TESTE3', 'MANU3')")
    por_modo = {row[0]: row[1] for row in rows}
    assert por_modo['Auto'] == 42.0, f"Cotação do ativo em modo Auto: esperado 42.0, observado {por_modo['Auto']!r}"
    assert por_modo['Manual'] == 7.0, f"Cotação do ativo em modo Manual: esperado 7.0, observado {por_modo['Manual']!r}"
    logger.info("[OK] Loading vira Auto=42 e Manual continua 7.")


def test_modify_db_sql_invalido_funcional_loga_error_esperado(
        window, assure_account_exists, login, erro_esperado):
    """
    Objetivo: com a conta real logada, ModifyDB numa tabela
    inexistente retorna False e loga o ERROR "Erro ModifyDB" —
    a escrita que falhou não é reportada como sucesso.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - A tabela buscada não existe nos dados da conta.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `TabelaInexistente` ausente no banco tester.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausas no Login/Home; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conta tester logada na HMI.
    2 - Modificar uma tabela que não existe pelo DBManager da HMI.
    """
    # <ACTION> Modificar uma tabela que não existe </ACTION>
    # <RESULT> Retorna False e o ERROR esperado é logado </RESULT>
    retorno_assert = window.DBManager.ModifyDB(
        "INSERT INTO TabelaInexistente VALUES (1)")
    assert retorno_assert is False, f"Modificação no banco (ModifyDB): esperado False, observado {retorno_assert!r}"
    # ModifyDB loga dois ERROR: o resumo "Erro ModifyDB" e o
    # traceback; os dois nomeiam a tabela e são consumidos juntos.
    consumidas = erro_esperado("TabelaInexistente")
    assert any("Erro ModifyDB" in mensagem
               for mensagem in consumidas), f"Log de erro do ModifyDB: esperado conter 'Erro ModifyDB', observado {consumidas!r}"
    logger.info("[OK] Retorna False e o ERROR esperado é logado.")


def test_verificar_primeira_operacao_cripto_sem_operacoes_funcional(
        window, assure_account_exists, login, captura_log_app):
    """
    Objetivo: com a conta real logada e sem operações cripto,
    VerificarPrimeiraOperacao retorna False sem logar WARNING nem
    ERROR (corretora nova é estado normal).

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - A corretora cripto CorretoraSemOperacoes não tem nenhuma operação
      registrada.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausas no Login/Home; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conta tester logada na HMI.
    2 - Verificar a primeira operação de uma corretora cripto sem
        operações.
    """
    # <ACTION> Verificar a primeira operação cripto sem operações
    # </ACTION>
    # <RESULT> Retorna False e nenhum WARNING/ERROR é logado
    # </RESULT>
    retorno_assert = window.DBManager.VerificarPrimeiraOperacao(
        "Cripto", "CorretoraSemOperacoes", None)
    assert retorno_assert is False, f"Verificação da primeira operação (VerificarPrimeiraOperacao): esperado False, observado {retorno_assert!r}"
    retorno_assert = captura_log_app.mensagens()
    assert retorno_assert == [], f"Mensagens de log capturadas: esperado [], observado {retorno_assert!r}"
    logger.info("[OK] Retorna False e nenhum WARNING/ERROR é logado.")


def test_get_data_db_tabela_ausente_funcional_loga_warning(
        window, assure_account_exists, login, captura_log_app):
    """
    Objetivo: com a conta real logada, GetDataDB numa tabela
    inexistente retorna ([], None) e loga WARNING nomeando a
    causa e o comando — a falha de leitura não é silenciosa.

    Condições iniciais:
    - Usuário de teste logado, na Home.
    - Internet não é necessária.
    - A tabela buscada não existe nos dados da conta.

    Aspectos técnicos:
    - Fixtures: conta e login em banco de teste não oficial (reutilizado
      ou mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Tabela `TabelaInexistente` ausente no banco tester.

    Flags:
    - `--visual-check`: compatível.
      - Janela visível com pausas no Login/Home; modal e cotação reais
        podem interferir.
    - `--use-official-db`: compatível.
      - O corpo do teste não escreve nela.
    - `--no-teardown`: compatível.
      - Janela fica aberta até fechar manualmente; os demais teardowns
        rodam, limpezas de fixture antes da espera.

    Main test steps:
    1 - Conta tester logada na HMI.
    2 - Ler uma tabela que não existe.
    """
    # <ACTION> Ler uma tabela que não existe </ACTION>
    # <RESULT> Retorna ([], None) e o WARNING nomeia a tabela
    # </RESULT>
    retorno_assert = window.DBManager.GetDataDB(
        "SELECT * FROM TabelaInexistente")
    assert retorno_assert == ([], None), f"Leitura do banco (GetDataDB): esperado ([], None), observado {retorno_assert!r}"
    mensagens = captura_log_app.mensagens()
    assert len(mensagens) == 1, f"Quantidade de mensagens de log: esperado 1, observado {len(mensagens)!r}"
    assert "Erro GetDataDB" in mensagens[0], f"Mensagem de log do GetDataDB: esperado conter 'Erro GetDataDB', observado {mensagens[0]!r}"
    assert "TabelaInexistente" in mensagens[0], f"Mensagem de log do GetDataDB: esperado conter 'TabelaInexistente', observado {mensagens[0]!r}"
    logger.info("[OK] Retorna ([], None) e o WARNING nomeia a tabela.")
