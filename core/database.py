import os
import sqlite3
from pathlib import Path


def database_backend():
    backend = os.getenv("XAIDA_DATABASE_BACKEND", "sqlite").strip().casefold()
    if backend not in {"sqlite", "mysql"}:
        raise RuntimeError(
            "XAIDA_DATABASE_BACKEND must be 'sqlite' or 'mysql'."
        )
    return backend


def parameter_placeholder():
    return "%s" if database_backend() == "mysql" else "?"


class _MySQLConnection:
    def __init__(self, connection):
        self._connection = connection
        self._cursors = []

    def execute(self, query, parameters=()):
        cursor = self.cursor()
        cursor.execute(query, parameters)
        return cursor

    def cursor(self):
        cursor = self._connection.cursor()
        self._cursors.append(cursor)
        return cursor

    def __enter__(self):
        return self

    def __exit__(self, exception_type, exception, traceback):
        try:
            if exception_type is None:
                self._connection.commit()
            else:
                self._connection.rollback()
        finally:
            try:
                for cursor in self._cursors:
                    cursor.close()
            finally:
                self._connection.close()
        return False


def connect_database():
    backend = database_backend()
    session_backend = os.getenv(
        "XAIDA_SESSION_STORAGE_BACKEND",
        "local",
    ).strip().casefold()
    if session_backend == "gcs" and backend != "mysql":
        raise RuntimeError(
            "Cloud Storage audit sessions require XAIDA_DATABASE_BACKEND="
            "'mysql' so session ownership and evaluation records are "
            "durable."
        )
    if backend == "sqlite":
        default_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "xaida_evaluations.sqlite3"
        )
        database_path = Path(
            os.getenv("XAIDA_EVALUATION_DB_PATH", str(default_path))
        )
        database_path.parent.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(database_path, timeout=30)

    required_settings = {
        "XAIDA_DATABASE_NAME": os.getenv(
            "XAIDA_DATABASE_NAME", ""
        ).strip(),
        "XAIDA_DATABASE_USER": os.getenv(
            "XAIDA_DATABASE_USER", ""
        ).strip(),
        "XAIDA_DATABASE_PASSWORD": os.getenv(
            "XAIDA_DATABASE_PASSWORD", ""
        ),
    }
    missing_settings = [
        setting
        for setting, value in required_settings.items()
        if not value
    ]
    if missing_settings:
        raise RuntimeError(
            "XAIDA MySQL is not configured. Set the required "
            f"environment variables: {', '.join(missing_settings)}."
        )

    host = os.getenv("XAIDA_DATABASE_HOST", "").strip()
    if not host:
        connection_name = os.getenv(
            "CLOUD_SQL_CONNECTION_NAME",
            "",
        ).strip()
        if not connection_name:
            raise RuntimeError(
                "XAIDA MySQL is not configured. Set "
                "CLOUD_SQL_CONNECTION_NAME or XAIDA_DATABASE_HOST."
            )
        host = f"/cloudsql/{connection_name}"

    try:
        import mysql.connector
    except ImportError as error:
        raise RuntimeError(
            "MySQL support is missing. Install the project requirements."
        ) from error

    settings = {
        "database": required_settings["XAIDA_DATABASE_NAME"],
        "user": required_settings["XAIDA_DATABASE_USER"],
        "password": required_settings["XAIDA_DATABASE_PASSWORD"],
        "connection_timeout": 10,
        "charset": "utf8mb4",
        "autocommit": False,
    }
    if host.startswith("/"):
        settings["unix_socket"] = host
    else:
        settings["host"] = host
        settings["port"] = int(os.getenv("XAIDA_DATABASE_PORT", "3306"))
    return _MySQLConnection(mysql.connector.connect(**settings))
