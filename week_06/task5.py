"""Задача 5. Считающее соединение."""

import sqlite3
from collections.abc import Sequence
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class SupportsExecute(Protocol):
    # Sequence[Any], а не tuple: у sqlite3.Connection параметры шире,
    # а протокол в аргументах должен быть не уже реализации
    def execute(self, sql: str, params: Sequence[Any] = ..., /) -> sqlite3.Cursor: ...


class Table:
    connection: SupportsExecute | None = None
    name = ""

    @classmethod
    def bind(cls, connection: SupportsExecute) -> None:
        if not isinstance(connection, SupportsExecute):
            raise TypeError(f"{connection!r} не умеет execute, привязать не выйдет")
        cls.connection = connection

    @classmethod
    def execute(cls, sql: str, params: Sequence[Any] = ()) -> sqlite3.Cursor:
        if cls.connection is None:
            raise RuntimeError("сначала bind(), потом execute()")
        return cls.connection.execute(sql, params)


class CountingConnection:
    """Прокси: считает запросы и передаёт их дальше."""

    def __init__(self, delegate: SupportsExecute) -> None:
        self.delegate = delegate
        self.count = 0

    def execute(self, sql: str, params: Sequence[Any] = (), /) -> sqlite3.Cursor:
        self.count += 1
        return self.delegate.execute(sql, params)


if __name__ == "__main__":
    Table.name = "events"
    connection = CountingConnection(sqlite3.connect(":memory:"))
    Table.bind(connection)
    Table.execute("CREATE TABLE events (title TEXT)")
    Table.execute("INSERT INTO events (title) VALUES (?)", ("лекция",))
    row = Table.execute("SELECT title FROM events").fetchone()
    print(row[0])
    print(f"запросов: {connection.count}")
    Table.bind(sqlite3.connect(":memory:"))  # голое соединение тоже проходит
    try:
        neudachnik: Any = object()
        Table.bind(neudachnik)
    except TypeError as oshibka:
        print("TypeError:", oshibka)
    # Table.bind(object())  # mypy: у object нет execute
