# -*- coding: utf-8 -*-
import os


def test_create_account(window, assure_account_exists, user_info):
    """
    Objetivo: a conta tester existe em disco e registrada no Users.db.
    Main test steps:
    1 - Conta garantida pela fixture assure_account_exists.
    2 - Conferir o arquivo <user>.db e o registro via CheckIfUserExists.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <Action> Conferir arquivo e registro da conta tester </Action>
    # <Result> Arquivo existe e usuário consta no Users.db </Result>
    assert os.path.exists(os.path.join(userpath, f"{user}.db"))
    assert window.DBManager.CheckIfUserExists(user) is True
    assert window.DBManager.CheckIfEmailExists(email) is True


def test_delete_account(window, assure_account_exists, user_info):
    """
    Objetivo: DeleteUserDB remove arquivo e registro da conta.
    Main test steps:
    1 - Deletar a conta tester explicitamente no teste.
    2 - Conferir arquivo e registro removidos.
    3 - Recriar a conta para o finalizer da fixture não quebrar.
    """
    user, password, email, moedacorrente, userpath = user_info
    manager = window.DBManager
    # <Action> Deletar a conta tester </Action>
    # <Result> Arquivo e registro somem </Result>
    assert manager.DeleteUserDB() is True
    assert not os.path.exists(os.path.join(userpath, f"{user}.db"))
    assert manager.CheckIfUserExists(user) is False
    # <Action> Recriar a conta para o teardown da fixture </Action>
    # <Result> Conta recriada </Result>
    assert manager.CriarNovoPerfil(user, password, email, moedacorrente,
                                   userpath) is True
