import os
import sqlite3
import pytest
from datetime import datetime
import src.app.core.DBManager as DBManager
import db_helpers
from tests.libs.logger_setup import logger

# Separator used by DBManager when building broker table names (e.g. "XP" + Bolsa -> ¨XP¨Bolsa¨DepSaq).
_SEP = "\u00a8"


def _dep_saq_table(broker="XP", bolsa_or_crypto="Bolsa"):
    return f"{_SEP}{broker}{_SEP}{bolsa_or_crypto}{_SEP}DepSaq"


@pytest.fixture
def no_live_quotes(window):
    """Detach window.DBManager from the live quote-fetching machinery so DB methods stay pure.

    Emitting QuoteRequest signals runs GUI/quote-fetch code that crashes outside the app event loop,
    so crypto operations are exercised as isolated DB writes (the same condition a fresh manager with
    QuoteRequest=None provides)."""
    saved = window.DBManager.QuoteRequest
    window.DBManager.QuoteRequest = None
    yield
    window.DBManager.QuoteRequest = saved


# %% User lifecycle

def test_create_user(request):
    """
    Test the user creation process.
    Main test steps:
    1 - Create a user with the given email and username.
    2 - Check if the user was created successfully by verifying its existence in the database.
    The created user is erased on teardown (no HMI involved).
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <Action> Create a tester account through CriarNovoPerfil </Action>
    # <Result> The account is created and returns True </Result>
    assert manager.CriarNovoPerfil("tester", "password", "test@example.com", "BRL") is True
    # <Action> Check whether the user exists in Users.db </Action>
    # <Result> The user is found right after creation </Result>
    assert manager.CheckIfUserExists("tester") is True
    request.addfinalizer(lambda: (manager.Disconnect(), manager.DeleteUserDB()))


def test_remove_user(request):
    """
    Test the user removal process.
    Mirrors the delete_account pattern in conftest, but without HMI.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <Action> Create a tester account and then remove it </Action>
    # <Result> The account is removed from Users.db </Result>
    assert manager.CriarNovoPerfil("tester", "password", "test@example.com", "BRL") is True
    assert manager.DeleteUserDB() is True
    # <Action> Check whether the user still exists </Action>
    # <Result> The user no longer exists </Result>
    assert manager.CheckIfUserExists("tester") is False


def test_check_if_email_exists(window, assure_account_exists, user_info):
    """
    Objetivo: CheckIfEmailExists encontra o e-mail da conta tester
    (sem diferenciar caixa) e não encontra e-mail desconhecido.
    Main test steps:
    1 - Conta tester garantida pela fixture.
    2 - Buscar o e-mail dela em caixa alta.
    3 - Buscar um e-mail que não existe.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <Action> Buscar o e-mail da conta tester em caixa alta </Action>
    # <Result> O e-mail é encontrado (True) </Result>
    assert window.DBManager.CheckIfEmailExists(email.upper()) is True
    # <Action> Buscar um e-mail desconhecido </Action>
    # <Result> Nada é encontrado (False) </Result>
    assert window.DBManager.CheckIfEmailExists("ninguem@exemplo.invalid") is False


def test_check_if_user_exists(window, assure_account_exists, user_info):
    """
    Objetivo: CheckIfUserExists encontra a conta tester e não
    encontra usuário desconhecido.
    Main test steps:
    1 - Conta tester garantida pela fixture.
    2 - Buscar o usuário dela.
    3 - Buscar um usuário que não existe.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <Action> Buscar o usuário da conta tester </Action>
    # <Result> O usuário é encontrado (True) </Result>
    assert window.DBManager.CheckIfUserExists(user) is True
    # <Action> Buscar um usuário desconhecido </Action>
    # <Result> Nada é encontrado (False) </Result>
    assert window.DBManager.CheckIfUserExists("usuario_inexistente_xyz") is False

def test_read_db(window, assure_account_exists, user_info):
    """
    Read db, print in python dict.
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
    # <Result> A linha do Perfil é a da conta tester </Result>
    assert data[0][0] == user
    assert data[0][2] == email
    assert data[0][4] == moedacorrente


# %% AddBanco

def test_add_banco_inserts_bank_and_returns_true(window, assure_account_exists):
    """AddBanco returns True on a new bank and stores it in the Bancos table."""
    # <Action> Add a new bank through window.DBManager.AddBanco </Action>
    # <Result> AddBanco returns True and the bank is stored </Result>
    assert window.DBManager.AddBanco("Bradesco", "BRL", None, None) is True
    data, _ = window.DBManager.GetDataDB("SELECT * FROM Bancos")
    # <Action> Read the Bancos table and check the bank was stored </Action>
    # <Result> The Bradesco row is present in Bancos </Result>
    assert any("Bradesco" in str(row[0]) for row in data)


def test_add_banco_returns_false_on_duplicate(window, assure_account_exists):
    """A bank that already exists is rejected (returns False)."""
    # <Action> Add the same bank twice through window.DBManager.AddBanco </Action>
    # <Result> The second call is rejected with False </Result>
    assert window.DBManager.AddBanco("Bradesco", "BRL", None, None) is True
    assert window.DBManager.AddBanco("Bradesco", "BRL", None, None) is False


def test_add_banco_records_cotacao_when_mode_provided(window, assure_account_exists):
    """When Modo is not None, AddBanco also records a row in the quotes table."""
    # <Action> Add a bank with a quote mode through window.DBManager.AddBanco </Action>
    # <Result> AddBanco returns True and creates a Cotações-style table </Result>
    assert window.DBManager.AddBanco("Itaú", "BRL", "Auto", "4.8") is True
    # <Action> Discover the quotes table name via sqlite_master </Action>
    # <Result> A Cotações-style table exists </Result>
    tables = [row[0] for row in window.DBManager.GetDataDB(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%Cota%'")[0]]
    assert tables, "Expected a Cotações-style table to exist"
    data, _ = window.DBManager.GetDataDB("SELECT * FROM " + tables[0])
    # <Action> Read the discovered quotes table and check the stored currency </Action>
    # <Result> The BRL row is present in the quotes table </Result>
    # AddBanco stores the currency in the 'Ativo' column (3rd position).
    assert any(str(row[2]) == "BRL" for row in data)


# %% AddDepositoOuSaque

def test_add_deposito_ou_saque_inserts_and_returns_true(window, assure_account_exists):
    """AddDepositoOuSaque returns True and appends a movement on a new date."""
    # <Action> Register the broker and deposit through window.DBManager </Action>
    # <Result> Both calls return True and one row is written </Result>
    assert window.DBManager.AddCorretora("Bolsa", "XP", "BRL") is True
    data = datetime(2024, 3, 15, 10, 30, 0)
    assert window.DBManager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP") is True
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    # <Action> Read the DepSaq table and count its rows </Action>
    # <Result> Exactly one movement was recorded </Result>
    assert len(rows) == 1


def test_add_deposito_ou_saque_rejects_same_date(window, assure_account_exists):
    """A second movement on an already-used date is rejected (returns False)."""
    # <Action> Register a deposit and repeat it on the same date </Action>
    # <Result> The first succeeds and the duplicate is rejected </Result>
    assert window.DBManager.AddCorretora("Bolsa", "XP", "BRL") is True
    data = datetime(2024, 3, 15, 10, 30, 0)
    assert window.DBManager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP") is True
    assert window.DBManager.AddDepositoOuSaque(data, 250.0, "Bolsa", "XP") is False


def test_add_deposito_ou_saque_orders_rows_by_date(window, assure_account_exists):
    """Rows in the DepSaq table are kept sorted by date ascending."""
    # <Action> Register two deposits out of order through window.DBManager </Action>
    # <Result> Both movements succeed </Result>
    assert window.DBManager.AddCorretora("Bolsa", "XP", "BRL") is True
    d_recent = datetime(2024, 3, 20, 9, 0, 0)
    d_early = datetime(2024, 3, 10, 9, 0, 0)
    assert window.DBManager.AddDepositoOuSaque(d_recent, 100.0, "Bolsa", "XP") is True
    assert window.DBManager.AddDepositoOuSaque(d_early, 200.0, "Bolsa", "XP") is True
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    # <Action> Read the recorded dates and check their order </Action>
    # <Result> The dates are sorted ascending </Result>
    assert len(rows) == 2
    datas = [row[0] for row in rows]
    # Data is stored as "%Y-%m-%d %H:%M:%S", which sorts chronologically as a string.
    assert datas == sorted(datas)
    # O depósito mais antigo (200) vem primeiro, pareado com seu valor.
    assert rows[0][1] == 200.0 and rows[1][1] == 100.0


# %% AddCorretora

def test_add_corretora(window, assure_account_exists):
    """AddCorretora inserts a broker row (with its BolsaOCripto suffix) and rejects duplicates."""
    # <Action> Register the same broker twice through window.DBManager.AddCorretora </Action>
    # <Result> The first is stored and the duplicate is rejected </Result>
    assert window.DBManager.AddCorretora("Bolsa", "XP", "BRL") is True
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Corretoras")
    names = [row[0] for row in rows]
    # <Action> Read the Corretoras table and check the broker name was stored </Action>
    # <Result> The XP/Bolsa broker is present with its suffix </Result>
    assert f"XP{_SEP}Bolsa" in names
    # A second call with the same broker must be rejected.
    assert window.DBManager.AddCorretora("Bolsa", "XP", "BRL") is False


def test_add_corretora_crypto(window, assure_account_exists):
    """AddCorretora for a crypto broker returns True and stores it with the Cripto suffix."""
    # <Action> Register a crypto broker through window.DBManager.AddCorretora </Action>
    # <Result> The Binance/Cripto broker is stored </Result>
    assert window.DBManager.AddCorretora("Cripto", "Binance", "USD") is True
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Corretoras")
    names = [row[0] for row in rows]
    # <Action> Read the Corretoras table and check the crypto broker name </Action>
    # <Result> The Binance/Cripto broker is present with its suffix </Result>
    assert f"Binance{_SEP}Cripto" in names


# %% AddAtivo

def test_add_ativo(window, assure_account_exists):
    """AddAtivo registers the asset in the Bolsa table."""
    # <Action> Register an asset through window.DBManager.AddAtivo </Action>
    # <Result> The asset is stored in the Bolsa table </Result>
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    rows, _ = window.DBManager.GetDataDB("SELECT * FROM Bolsa")
    ativos = [row[0] for row in rows]
    # <Action> Read the Bolsa table and check the asset was stored </Action>
    # <Result> The PETR4 asset is present </Result>
    assert "PETR4" in ativos


# %% AddOperacao_Bolsa

def test_add_operacao_bolsa(window, assure_account_exists):
    """AddOperacao_Bolsa records a stock operation, returns success and writes to the asset's Bruto table."""
    # <Action> Register the broker and asset before trading through window.DBManager </Action>
    # <Result> The broker and asset are stored </Result>
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    # <Action> Record a stock purchase through window.DBManager.AddOperacao_Bolsa </Action>
    # <Result> The operation succeeds </Result>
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
    assert result[0] is True
    bruto = f"OPs{_SEP}PETR4{_SEP}XP{_SEP}Bolsa{_SEP}Bruto"
    rows, _ = window.DBManager.GetDataDB("SELECT rowid, * FROM " + bruto)
    # <Action> Read the asset's Bruto table and check the operation was recorded </Action>
    # <Result> At least one operation row is present </Result>
    assert len(rows) > 0


def test_add_operacao_bolsa_rejects_same_date(window, assure_account_exists):
    """A second stock operation on an already-used date is rejected (returns False)."""
    # <Action> Register the broker and asset before trading through window.DBManager </Action>
    # <Result> The broker and asset are stored </Result>
    window.DBManager.AddCorretora("Bolsa", "XP", "BRL")
    window.DBManager.AddAtivo("PETR4", "Manual", "Ações e Negócios", "Ações Nacionais", "Financiamento", 0.0, "XP", "Bolsa")
    data = datetime(2024, 3, 15, 10, 30, 0)
    # <Action> Record two operations on the same date through window.DBManager </Action>
    # <Result> The first succeeds and the duplicate is rejected </Result>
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
    assert result is True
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
    assert result is False


# %% AddOperacao_Cripto

def test_add_operacao_cripto(window, assure_account_exists, no_live_quotes):
    """AddOperacao_Cripto records a crypto operation, returns success and writes to the broker's Bruto table."""
    # <Action> Register the crypto broker before trading through window.DBManager </Action>
    # <Result> The broker is stored </Result>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    # <Action> Record a crypto purchase through window.DBManager.AddOperacao_Cripto </Action>
    # <Result> The operation succeeds </Result>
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
    assert result[0] is True
    bruto = f"OPs{_SEP}Binance{_SEP}Cripto{_SEP}Bruto"
    rows, _ = window.DBManager.GetDataDB("SELECT rowid, * FROM " + bruto)
    # <Action> Read the broker's Bruto table and check the operation was recorded </Action>
    # <Result> At least one operation row is present </Result>
    assert len(rows) > 0


def test_add_operacao_cripto_rejects_same_date(window, assure_account_exists, no_live_quotes):
    """A second crypto operation on an already-used date is rejected (returns False)."""
    # <Action> Register the crypto broker before trading through window.DBManager </Action>
    # <Result> The broker is stored </Result>
    window.DBManager.AddCorretora("Cripto", "Binance", "USD")
    data = datetime(2024, 3, 15, 10, 30, 0)
    # <Action> Record two crypto operations on the same date through window.DBManager </Action>
    # <Result> The first succeeds and the duplicate is rejected </Result>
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
    assert result is True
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
    assert result is False


# %% Review: caminhos novos da independência DB/HMI sem cobertura

def test_get_data_db_sem_conexao_nao_quebra():
    """
    Objetivo: GetDataDB/ModifyDB sem conexão ativa retornam vazio/False
    em vez de NameError (cursor indefinido) — caminho novo do review.
    Main test steps:
    1 - Manager novo, sem conectar.
    2 - Ler e tentar modificar.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    # <Action> Ler sem conexão ativa </Action>
    # <Result> Retorna ([], None), sem exceção </Result>
    assert manager.GetDataDB("SELECT * FROM Perfil") == ([], None)
    # <Action> Modificar sem conexão ativa </Action>
    # <Result> Retorna False, sem exceção </Result>
    assert manager.ModifyDB("DELETE FROM Perfil") is False


def test_delete_user_db_com_users_db_ativo(window, assure_account_exists, user_info):
    """
    Objetivo: DeleteUserDB apaga o arquivo mesmo com o Users.db como
    slot ativo (banco do usuário aberto em paralelo no outro slot) —
    regressão do WinError 32. Recria a conta ao final para não
    quebrar o finalizer da fixture.
    Main test steps:
    1 - Conectar no Users.db (slot ativo = Users, usuário em paralelo).
    2 - Deletar a conta e conferir arquivo e linha removidos.
    3 - Recriar a conta tester.
    """
    user, password, email, moedacorrente, userpath = user_info
    manager = window.DBManager
    # <Action> Ativar o slot do Users.db e deletar a conta </Action>
    # <Result> DeleteUserDB retorna True e o arquivo some </Result>
    manager.ConnectToDB(os.path.join(os.getcwd(), "Users.db"))
    assert manager.DeleteUserDB() is True
    assert not os.path.exists(os.path.join(userpath, f"{user}.db"))
    assert manager.CheckIfUserExists(user) is False
    # <Action> Recriar a conta tester para o teardown da fixture </Action>
    # <Result> Conta recriada e conectada </Result>
    assert manager.CriarNovoPerfil(user, password, email, moedacorrente, userpath) is True


def test_set_quote_from_fetch_so_atualiza_loading(window, assure_account_exists):
    """
    Objetivo: SetQuoteFromFetch (commit do fetch assíncrono via sinal)
    só atualiza linhas em Modo='Loading', nunca sobrescreve Manual.
    Main test steps:
    1 - Inserir cotação Loading e cotação Manual.
    2 - SetQuoteFromFetch nas duas.
    3 - Conferir Loading virou Auto com valor e Manual intacta.
    """
    manager = window.DBManager
    # <Action> Inserir uma cotação Loading e uma Manual </Action>
    # <Result> As duas linhas existem em Cotações </Result>
    manager.AddRowInCurrentDB('Cotações', [('Modo', 'Loading'),
                                           ('DataDeAtualização', datetime.now()),
                                           ('Ativo', 'TESTE3'), ('Cotação', 0.)])
    manager.AddRowInCurrentDB('Cotações', [('Modo', 'Manual'),
                                           ('DataDeAtualização', datetime.now()),
                                           ('Ativo', 'MANU3'), ('Cotação', 7.)])
    # <Action> Commitar o fetch nas duas </Action>
    # <Result> Loading vira Auto=42 e Manual continua 7 </Result>
    manager.SetQuoteFromFetch('TESTE3', 42.0)
    manager.SetQuoteFromFetch('MANU3', 99.0)
    rows, _ = manager.GetDataDB(
        "SELECT Modo, Cotação FROM Cotações WHERE Ativo IN ('TESTE3', 'MANU3')")
    por_modo = {row[0]: row[1] for row in rows}
    assert por_modo['Auto'] == 42.0
    assert por_modo['Manual'] == 7.0
