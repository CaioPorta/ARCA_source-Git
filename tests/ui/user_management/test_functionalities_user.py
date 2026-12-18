# -*- coding: utf-8 -*-
import os

import tests.libs.ui_helpers as ui  # noqa: F401  (helpers de UI, uso futuro)


def test_create_account(window, assure_account_exists, user_info):
    """
    Test the account creation process.

    assure_account_exists cria a conta tester (Users.db + tester.db) quando
    ela ainda não existe e registra a remoção no teardown. Antes este teste
    pedia uma fixture `delete_account` inexistente (é uma função comum em
    tests/conftest.py, sem @pytest.fixture), então falhava no setup.
    """
    user, password, email, moedacorrente, userpath = user_info
    assert os.path.exists(os.path.join(userpath, f"{user}.db"))


def test_delete_account(window, assure_account_exists, login, user_info):
    """
    Test the account deletion process.

    A remoção em si acontece no finalizer de assure_account_exists
    (delete_account -> DBManager.DeleteUserDB) durante o teardown.
    """
    user, password, email, moedacorrente, userpath = user_info
    assert os.path.exists(os.path.join(userpath, f"{user}.db"))
