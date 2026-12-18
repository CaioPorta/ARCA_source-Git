import pytest

import src.app.core.DBManager as DBManager


@pytest.fixture
def db():
    db = DBManager.ConnectToDB()
    return db
