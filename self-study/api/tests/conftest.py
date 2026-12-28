import pytest
from fastapi.testclient import TestClient

from main import app
from serve import migrate


@pytest.fixture
def database(tmp_path, monkeypatch):
    path = tmp_path / "data" / "test.sqlite3"
    monkeypatch.setenv("STUDY_DB_PATH", str(path))
    monkeypatch.delenv("STUDY_COOKIE_SECURE", raising=False)
    migrate()
    return path


@pytest.fixture
def client(database):
    with TestClient(app) as browser:
        yield browser
