# -*- coding: utf-8 -*-
import pytest
import os

from tests.libs.logger_setup import logger


def test_create_account(window, assure_account_exists, user_info):
    """
    Objetivo: a conta tester existe em disco e registrada no Users.db.

    Condições iniciais:
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - A conta de teste existe e está registrada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Conta em disco, registrada no `Users.db` de teste.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: exige a conta oficial existente; o corpo do
      teste não escreve nela.
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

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
    - Conta de teste existe, sem login.
    - Internet não é necessária.
    - A conta de teste existe, para ser deletada e recriada.

    Aspectos técnicos:
    - Fixture: conta em banco de teste não oficial (reutilizado ou
      mínimo apagado depois); `login_tester.toml`, cotações
      substituídas.
    - Conta com arquivo e registro no banco de teste.

    Flags:
    - `--visual-check`: janela visível com pausa a cada transição; modal
      e cotação reais podem aparecer/buscar na internet (mocks próprios
      do teste continuam).
    - `--use-official-db`: perigoso: apaga a conta oficial e recria um
      perfil vazio, perdendo os dados; não usar (skip fica pra PR
      seguinte).
    - `--no-teardown`: janela fica aberta até fechar manualmente (só com
      `--visual-check` e um único teste); os demais teardowns rodam,
      limpezas de fixture antes da espera.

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
