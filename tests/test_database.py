import pytest
from mysql import connector

from core.database import (
    _MySQLConnection,
    connect_database,
    database_backend,
    parameter_placeholder,
)


class _FakeCursor:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


class _FakeConnection:
    def __init__(self):
        self.cursor_instance = _FakeCursor()
        self.commits = 0
        self.rollbacks = 0
        self.closed = False

    def cursor(self):
        return self.cursor_instance

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1

    def close(self):
        self.closed = True


def test_sqlite_remains_the_default_backend(monkeypatch):
    monkeypatch.delenv("XAIDA_DATABASE_BACKEND", raising=False)

    assert database_backend() == "sqlite"
    assert parameter_placeholder() == "?"


def test_mysql_uses_format_placeholders(monkeypatch):
    monkeypatch.setenv("XAIDA_DATABASE_BACKEND", "mysql")

    assert database_backend() == "mysql"
    assert parameter_placeholder() == "%s"


def test_mysql_connects_through_cloud_sql_unix_socket(monkeypatch):
    monkeypatch.setenv("XAIDA_DATABASE_BACKEND", "mysql")
    monkeypatch.setenv(
        "CLOUD_SQL_CONNECTION_NAME",
        "project:region:instance",
    )
    monkeypatch.setenv("XAIDA_DATABASE_NAME", "xaida")
    monkeypatch.setenv("XAIDA_DATABASE_USER", "xaida-user")
    monkeypatch.setenv("XAIDA_DATABASE_PASSWORD", "test-password")
    monkeypatch.delenv("XAIDA_DATABASE_HOST", raising=False)
    raw_connection = _FakeConnection()
    received_settings = {}

    def fake_connect(**settings):
        received_settings.update(settings)
        return raw_connection

    monkeypatch.setattr(connector, "connect", fake_connect)

    connection = connect_database()
    assert received_settings["unix_socket"] == (
        "/cloudsql/project:region:instance"
    )
    assert received_settings["database"] == "xaida"
    with connection:
        pass


def test_mysql_connection_commits_and_closes_cursors_on_success():
    raw_connection = _FakeConnection()

    with _MySQLConnection(raw_connection) as connection:
        cursor = connection.cursor()

    assert cursor.closed
    assert raw_connection.commits == 1
    assert raw_connection.rollbacks == 0
    assert raw_connection.closed


def test_mysql_connection_rolls_back_on_error():
    raw_connection = _FakeConnection()

    with pytest.raises(ValueError):
        with _MySQLConnection(raw_connection):
            raise ValueError("transaction failed")

    assert raw_connection.commits == 0
    assert raw_connection.rollbacks == 1
    assert raw_connection.closed
