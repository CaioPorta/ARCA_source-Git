import os
import sqlite3
import toml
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
def db_manager():
    """A standalone DBManager (no IHMmain) backed by a throwaway per-user database.

    The root conftest redirects os.getcwd() to tests/test_output, so Users.db and the per-user
    db are created there instead of in the repo or src/assets. Only DBManager is exercised
    directly; no GUI window is instantiated.
    """
    manager = DBManager.DBManager(SetoresBasicos=[], QuoteRequest=None)
    assert manager.CriarNovoPerfil("tester", "password", "test@example.com", "BRL") is True
    yield manager
    manager.Disconnect()


def test_create_user():
    """
    Test the user creation process.
    Main test steps:
    1 - Create a user with the given email and username.
    2 - Check if the user was created successfully by verifying its existence in the database.
    """
    pass

def test_remove_user():
    """
    Test the user removal process.
    """
    pass

def test_check_if_email_exists():
    """
    Test the email existence check process.
    Main test steps:
    1 - Assure no user exists with the email to be tested.
    2 - Create a user with the email to be tested.
    3 - Check if the email existence check returns True.
    4 - Check if the email existence check returns False for a non-existing email.
    """
    pass

def test_check_if_user_exists():
    """
    Test the user existence check process.
    Main test steps:
    1 - Assure no user exists with the username to be tested.
    2 - Create a user with the username to be tested.
    3 - Check if the user existence check returns True.
    4 - Check if the user existence check returns False for a non-existing username.
    """
    pass

def test_read_db(window, user_info):
    """
    Read db, print in python dict.
    """
    user, password, email, moedacorrente, userpath = user_info
    
    conn = sqlite3.connect(userpath, check_same_thread=False)
    conn.cursor()
    data = db_helpers.GetAllDataDB(conn, command="SELECT * FROM Perfil")
    logger.info(f"DB data: {data}")
    assert data


# %% AddBanco

def test_add_banco_inserts_bank_and_returns_true(db_manager):
    """AddBanco returns True on a new bank and stores it in the Bancos table."""
    assert db_manager.AddBanco("Bradesco", "BRL", None, None) is True
    data, _ = db_manager.GetDataDB("SELECT * FROM Bancos")
    assert any("Bradesco" in str(row[0]) for row in data)


def test_add_banco_returns_false_on_duplicate(db_manager):
    """A bank that already exists is rejected (returns False)."""
    assert db_manager.AddBanco("Bradesco", "BRL", None, None) is True
    assert db_manager.AddBanco("Bradesco", "BRL", None, None) is False


def test_add_banco_records_cotacao_when_mode_provided(db_manager):
    """When Modo is not None, AddBanco also records a row in the quotes table."""
    assert db_manager.AddBanco("Itaú", "BRL", "Auto", "4.8") is True
    # The quotes table name contains 'Cota'; discover it to avoid hardcoding accents.
    tables = [row[0] for row in db_manager.GetDataDB(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%Cota%'")]
    assert tables, "Expected a Cotações-style table to exist"
    data, _ = db_manager.GetDataDB("SELECT * FROM " + tables[0])
    # AddBanco stores the currency in the 'Ativo' column (3rd position).
    assert any(str(row[2]) == "BRL" for row in data)


# %% AddDepositoOuSaque

def test_add_deposito_ou_saque_inserts_and_returns_true(db_manager):
    """AddDepositoOuSaque returns True and appends a movement on a new date."""
    assert db_manager.AddCorretora("Bolsa", "XP", "BRL") is True
    data = datetime(2024, 3, 15, 10, 30, 0)
    assert db_manager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP") is True
    rows, _ = db_manager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    assert len(rows) == 1


def test_add_deposito_ou_saque_rejects_same_date(db_manager):
    """A second movement on an already-used date is rejected (returns False)."""
    assert db_manager.AddCorretora("Bolsa", "XP", "BRL") is True
    data = datetime(2024, 3, 15, 10, 30, 0)
    assert db_manager.AddDepositoOuSaque(data, 500.0, "Bolsa", "XP") is True
    assert db_manager.AddDepositoOuSaque(data, 250.0, "Bolsa", "XP") is False


def test_add_deposito_ou_saque_orders_rows_by_date(db_manager):
    """Rows in the DepSaq table are kept sorted by date ascending."""
    assert db_manager.AddCorretora("Bolsa", "XP", "BRL") is True
    d_recent = datetime(2024, 3, 20, 9, 0, 0)
    d_early = datetime(2024, 3, 10, 9, 0, 0)
    db_manager.AddDepositoOuSaque(d_recent, 100.0, "Bolsa", "XP")
    db_manager.AddDepositoOuSaque(d_early, 200.0, "Bolsa", "XP")
    rows, _ = db_manager.GetDataDB("SELECT * FROM " + _dep_saq_table())
    datas = [row[0] for row in rows]
    # Data is stored as "%Y-%m-%d %H:%M:%S", which sorts chronologically as a string.
    assert datas == sorted(datas)
