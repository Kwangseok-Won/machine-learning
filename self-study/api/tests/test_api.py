from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from database import BASE_DIR, open_database
from main import COOKIE, app
from serve import migrate


def test_migrations(database):
    config = Config(BASE_DIR / "alembic.ini")
    command.check(config)
    command.downgrade(config, "base")
    engine = open_database()
    try:
        assert not inspect(engine).has_table("study_entries")
        migrate()
        assert inspect(engine).has_table("study_entries")
    finally:
        engine.dispose()


def test_health_and_cookie(client):
    health = client.get("/api/health")
    assert health.json() == {"status": "ok"}
    assert "set-cookie" not in health.headers
    response = client.get("/api/study")
    assert response.json() == {"entries": []}
    assert "no-store" in response.headers["cache-control"]
    cookie = response.headers["set-cookie"].lower()
    for setting in ("httponly", "samesite=strict", "path=/api/study"):
        assert setting in cookie
    assert "set-cookie" not in client.get("/api/study").headers


def test_secure_cookie_and_invalid_token(client, monkeypatch):
    monkeypatch.setenv("STUDY_COOKIE_SECURE", "1")
    response = client.get("/api/study", headers={"Cookie": f"{COOKIE}=bad"})
    cookie = response.headers["set-cookie"]
    assert "Secure" in cookie
    assert response.cookies[COOKIE] != "bad"
    assert "access-control-allow-origin" not in response.headers


def test_defaults_partial_updates_order_and_reset(client):
    path = "/api/study/deck-basics_1"
    created = client.patch(path, json={"bookmarked": True}).json()
    assert created["updated_at"].endswith("Z")
    timestamp = datetime.fromisoformat(created.pop("updated_at"))
    assert timestamp.utcoffset() == timedelta(0)
    assert created == {
        "key": "deck-basics_1",
        "progress": 0,
        "completed": False,
        "bookmarked": True,
        "note": "",
        "anchor": "",
    }
    client.patch("/api/study/ch1", json={"completed": True})
    assert client.get("/api/study").json()["entries"][0]["key"] == "ch1"
    changes = {"progress": 100, "anchor": "p42", "note": "Jacobian\nθ"}
    response = client.patch(path, json=changes)
    assert "no-store" in response.headers["cache-control"]
    updated = response.json()
    assert client.get("/api/study").json()["entries"][0] == updated
    assert datetime.fromisoformat(updated.pop("updated_at")) > timestamp
    assert updated == created | changes
    cleared = client.patch(path, json={"note": "", "bookmarked": False}).json()
    assert cleared["note"] == "" and not cleared["bookmarked"]
    assert cleared["progress"] == 100
    for _ in range(2):
        response = client.delete(path)
        assert response.status_code == 204 and not response.content
    [remaining] = client.get("/api/study").json()["entries"]
    assert remaining["key"] == "ch1" and remaining["completed"]


def test_cookie_separates_browsers(client, database):
    path = "/api/study/ch2"
    client.patch(path, json={"note": "private"})
    other = TestClient(app)
    try:
        assert other.get("/api/study").json() == {"entries": []}
        assert client.cookies[COOKIE] != other.cookies[COOKIE]
        other.patch(path, json={"note": "other note"})
        other.delete(path)
        assert client.get("/api/study").json()["entries"][0]["note"] == "private"
        assert other.get("/api/study").json() == {"entries": []}
        assert client.cookies[COOKIE].encode() not in database.read_bytes()
    finally:
        other.close()


def test_restart_preserves_data(database):
    with TestClient(app) as first:
        first.patch("/api/study/ch3", json={"note": "remember me"})
        token = first.cookies[COOKIE]
    migrate()
    with TestClient(app) as second:
        second.cookies.set(COOKIE, token)
        assert second.get("/api/study").json()["entries"][0]["note"] == "remember me"


def test_concurrent_partial_updates(client):
    client.get("/api/study")
    changes = {
        "progress": 55,
        "anchor": "section-5",
        "bookmarked": True,
        "completed": True,
        "note": "motion planning",
    }
    with ThreadPoolExecutor(max_workers=len(changes)) as pool:
        writes = [
            pool.submit(client.patch, "/api/study/day2", json={key: value})
            for key, value in changes.items()
        ]
        assert all(future.result().status_code == 200 for future in writes)
    [entry] = client.get("/api/study").json()["entries"]
    assert {key: entry[key] for key in changes} == changes


@pytest.mark.parametrize(
    "patch",
    [
        {},
        {"profile": "someone else"},
        {"updated_at": "tomorrow"},
        {"progress": -1},
        {"progress": 101},
        {"progress": 1.5},
        {"progress": True},
        {"progress": "10"},
        {"completed": 1},
        {"bookmarked": None},
        {"note": None},
        {"note": "n" * 5001},
        {"anchor": "a" * 513},
    ],
)
def test_validation(client, patch):
    response = client.patch("/api/study/ch1", json=patch)
    assert_problem(response, 422)
    assert client.get("/api/study").json()["entries"] == []


def test_json_integer(client):
    response = client.patch("/api/study/ch1", json={"progress": 42.0})
    assert response.status_code == 200
    assert response.json()["progress"] == 42
    assert isinstance(response.json()["progress"], int)


@pytest.mark.parametrize("key", ["a" * 129, "page.html", "chapter 2", "%23anchor"])
def test_invalid_key(client, key):
    response = client.patch(f"/api/study/{key}", json={"progress": 0})
    assert_problem(response, 422)


def assert_problem(response, status):
    assert response.status_code == status
    assert response.headers["content-type"] == "application/problem+json"
    assert "no-store" in response.headers["cache-control"]
    problem = response.json()
    assert set(problem) == {"type", "title", "status", "detail"}
    assert problem["type"] == "about:blank"
    assert problem["title"] and problem["detail"] and problem["status"] == status


def test_errors_do_not_echo_input(client):
    private = "never-return-this"
    path = f"/api/study/{private}"
    responses = [
        client.patch(path, json={"note": private * 500}),
        client.patch(path, json={private: "test"}),
        client.patch(
            path,
            content='{"note": "never-return-this"',
            headers={"Content-Type": "application/json"},
        ),
        client.delete(path + ".html"),
    ]
    for response in responses:
        assert_problem(response, 422)
        assert private not in response.text
    missing = client.get(f"/api/{private}")
    assert_problem(missing, 404)
    assert private not in missing.text
    wrong_method = client.post("/api/study")
    assert_problem(wrong_method, 405)
    assert "GET" in wrong_method.headers["allow"]


def test_server_error_is_generic(database, monkeypatch):
    def fail():
        raise RuntimeError("never-return-this")

    with TestClient(app, raise_server_exceptions=False) as client:
        monkeypatch.setattr(app.state.db, "connect", fail)
        response = client.get("/api/health")
        assert_problem(response, 500)
        assert "never-return-this" not in response.text
