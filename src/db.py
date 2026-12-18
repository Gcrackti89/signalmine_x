import sqlite3
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any


def initialize_database(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path), timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def execute(
    connection: sqlite3.Connection,
    sql: str,
    parameters: Sequence[Any] | Iterable[Any] = (),
) -> sqlite3.Cursor:
    return connection.execute(sql, tuple(parameters))


def executemany(
    connection: sqlite3.Connection,
    sql: str,
    rows: Iterable[Sequence[Any]],
) -> sqlite3.Cursor:
    return connection.executemany(sql, rows)


class SignalMineDB:
    """Small application database wrapper used by graph nodes."""

    def __init__(self, db_path: str | Path = "data/signalmine.sqlite") -> None:
        self.connection = initialize_database(db_path)

    def close(self) -> None:
        self.connection.close()
