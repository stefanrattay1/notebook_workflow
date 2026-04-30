"""Unit tests for get_mongo_or_none."""
from __future__ import annotations

import pytest

from rdm_notebook_workflow import get_mongo_or_none


class _FakeSocket:
    """Stand-in for socket.socket whose connect_ex result we control per-test."""

    connect_ex_result = 0

    def __init__(self, *_args, **_kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def settimeout(self, _t):
        pass

    def connect_ex(self, _addr):
        return type(self).connect_ex_result


@pytest.fixture
def fake_socket(monkeypatch):
    import socket as socket_mod

    monkeypatch.setattr(socket_mod, "socket", _FakeSocket)
    _FakeSocket.connect_ex_result = 0
    return _FakeSocket


def test_returns_none_when_port_is_closed(fake_socket, capsys):
    fake_socket.connect_ex_result = 111  # ECONNREFUSED-ish — anything nonzero

    result = get_mongo_or_none("127.0.0.1", 27017, "u", "p", "db")

    assert result is None
    assert "not reachable" in capsys.readouterr().out


def test_returns_database_when_ping_succeeds(fake_socket, monkeypatch):
    pymongo = pytest.importorskip("pymongo")

    captured = {}

    class FakeDB:
        pass

    class FakeAdmin:
        def command(self, name):
            captured["pinged"] = name

    class FakeClient:
        def __init__(self, **kwargs):
            captured["kwargs"] = kwargs
            self.admin = FakeAdmin()

        def __getitem__(self, name):
            captured["db_name"] = name
            return FakeDB()

    monkeypatch.setattr(pymongo, "MongoClient", FakeClient)

    result = get_mongo_or_none("host", 12345, "user", "pw", "my_db", timeout_ms=1500)

    assert isinstance(result, FakeDB)
    assert captured["pinged"] == "ping"
    assert captured["db_name"] == "my_db"
    assert captured["kwargs"]["host"] == "host"
    assert captured["kwargs"]["port"] == 12345
    assert captured["kwargs"]["username"] == "user"
    assert captured["kwargs"]["password"] == "pw"
    assert captured["kwargs"]["serverSelectionTimeoutMS"] == 1500


def test_returns_none_when_ping_raises(fake_socket, monkeypatch, capsys):
    pymongo = pytest.importorskip("pymongo")
    from pymongo.errors import ServerSelectionTimeoutError

    class ExplodingClient:
        def __init__(self, **_kwargs):
            self.admin = self

        def command(self, _name):
            raise ServerSelectionTimeoutError("no replica set")

    monkeypatch.setattr(pymongo, "MongoClient", ExplodingClient)

    result = get_mongo_or_none("host", 12345, "u", "p", "db")

    assert result is None
    assert "ServerSelectionTimeoutError" in capsys.readouterr().out


def test_returns_none_on_auth_failure(fake_socket, monkeypatch, capsys):
    pymongo = pytest.importorskip("pymongo")
    from pymongo.errors import OperationFailure

    class AuthFailClient:
        def __init__(self, **_kwargs):
            self.admin = self

        def command(self, _name):
            raise OperationFailure("auth failed")

    monkeypatch.setattr(pymongo, "MongoClient", AuthFailClient)

    result = get_mongo_or_none("host", 12345, "u", "wrong", "db")

    assert result is None
    assert "OperationFailure" in capsys.readouterr().out
