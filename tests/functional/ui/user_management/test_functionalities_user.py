# -*- coding: utf-8 -*-
import pytest
import os

from tests.libs.logger_setup import logger


def test_create_account(window, assure_account_exists, user_info):
    """
    Objetivo: a conta tester existe em disco e registrada no Users.db.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - A conta tester existe em disco e registrada no `Users.db` de
      teste.

    Main test steps:
    1 - Conta garantida pela fixture assure_account_exists.
    2 - Conferir o arquivo <user>.db e o registro via CheckIfUserExists.
    """
    user, password, email, moedacorrente, userpath = user_info
    # <ACTION> Conferir arquivo e registro da conta tester </ACTION>
    # <RESULT> Arquivo existe e usuário consta no Users.db </RESULT>
    assert os.path.exists(os.path.join(userpath, f"{user}.db"))
    assert window.DBManager.CheckIfUserExists(user) is True
    assert window.DBManager.CheckIfEmailExists(email) is True
    logger.info("[OK] Arquivo existe e usuário consta no Users.db.")


@pytest.mark.official_db_risks_to_be_modified
def test_delete_account(window, assure_account_exists, user_info):
    """
    Objetivo: DeleteUserDB remove arquivo e registro da conta.

    Condições iniciais:
    - Conta tester não-oficial garantida por `assure_account_exists`,
      sem login feito pela fixture: na execução padrão (sem
      `--use-official-db`) as credenciais vêm de
      `tests/assets/login_tester.toml` e o banco fica em
      `tests/test_output/`. Banco tester preexistente é reutilizado como
      está; se não existir, a fixture cria a conta mínima e apaga no
      teardown.
    - Sem internet necessária: a fixture autouse `_sem_cotacao_ao_vivo`
      substitui as cotações ao vivo (retorno 0) na execução padrão sem
      `--visual-check`.
    - A conta tester existe, com arquivo e registro, para ser deletada e
      recriada pelo teste.

    Main test steps:
    1 - Deletar a conta tester explicitamente no teste.
    2 - Conferir arquivo e registro removidos.
    3 - Recriar a conta para o finalizer da fixture não quebrar.
    """
    user, password, email, moedacorrente, userpath = user_info
    manager = window.DBManager
    # <ACTION> Deletar a conta tester </ACTION>
    # <RESULT> Arquivo e registro somem </RESULT>
    assert manager.DeleteUserDB() is True
    assert not os.path.exists(os.path.join(userpath, f"{user}.db"))
    assert manager.CheckIfUserExists(user) is False
    logger.info("[OK] Arquivo e registro somem.")
    # <ACTION> Recriar a conta para o teardown da fixture </ACTION>
    # <RESULT> Conta recriada </RESULT>
    assert manager.CriarNovoPerfil(user, password, email, moedacorrente,
                                   userpath) is True
    logger.info("[OK] Conta recriada.")
