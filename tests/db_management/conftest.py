from pathlib import Path

import pytest
import toml

import src.app.core.DBManager as DBManager


@pytest.fixture
def login_tester():
    """Credenciais descartáveis de tests/assets/login_tester.toml."""
    login_file = (Path(__file__).resolve().parents[1] / "assets"
                  / "login_tester.toml")
    with open(login_file, "r") as f:
        return toml.load(f)


@pytest.fixture
def db():
    db = DBManager.ConnectToDB()
    return db
