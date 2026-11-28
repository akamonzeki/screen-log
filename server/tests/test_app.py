from zoneinfo import ZoneInfo

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from screenlog.app import create_app, token_checker
from screenlog.config import Settings


@pytest.fixture
def settings(tmp_path):
    return Settings(api_token="test-token", db_path=str(tmp_path / "t.db"), timezone=ZoneInfo("Asia/Tokyo"))


def test_health_needs_no_auth(settings):
    r = TestClient(create_app(settings)).get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


@pytest.mark.parametrize("header,status", [
    ({"Authorization": "Bearer test-token"}, 200),
    ({"Authorization": "Bearer wrong"}, 401),
    ({}, 401),
])
def test_token_checker(settings, header, status):
    app = FastAPI()
    app.get("/p", dependencies=[Depends(token_checker(settings))])(lambda: {"ok": True})
    assert TestClient(app).get("/p", headers=header).status_code == status


def test_settings_require_token(monkeypatch):
    monkeypatch.delenv("API_TOKEN", raising=False)
    with pytest.raises(RuntimeError):
        Settings.from_env()
