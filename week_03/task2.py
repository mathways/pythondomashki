"""Задача 2. Точка сохранения."""

import itertools
import sqlite3

_nomerok = itertools.count(1)


class Savepoint:
    """Контекстный менеджер для SAVEPOINT в sqlite.

    with Savepoint(conn) as c:
        c.execute("INSERT INTO items VALUES (1)")
    # чистый выход: изменения остаются, при исключении — откат изменений
    """

    def __init__(self, connection):
        self.connection = connection
        # имя уникальное, иначе вложенный откат улетит не в ту точку
        self.imya_tochki = f"sp_chekpoint_{next(_nomerok)}"

    def __enter__(self):
        self.connection.execute(f"SAVEPOINT {self.imya_tochki}")
        return self.connection

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            # откатились, но точка всё ещё висит в стеке — поэтому ещё RELEASE
            self.connection.execute(f"ROLLBACK TO {self.imya_tochki}")
        self.connection.execute(f"RELEASE {self.imya_tochki}")
        return False  # исключение не глотаем


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:", isolation_level=None)
    conn.execute("CREATE TABLE items (x INTEGER)")
    with Savepoint(conn) as c:
        c.execute("INSERT INTO items VALUES (1)")
    try:
        with Savepoint(conn) as c:
            c.execute("INSERT INTO items VALUES (2)")
            raise ValueError("boom")
    except ValueError as oshibochka:
        print("поймали:", oshibochka)
    with Savepoint(conn) as vneshniy:
        vneshniy.execute("INSERT INTO items VALUES (3)")
        try:
            with Savepoint(conn) as vnutrenniy:
                vnutrenniy.execute("INSERT INTO items VALUES (4)")
                raise RuntimeError
        except RuntimeError:
            pass
    print(conn.execute("SELECT * FROM items").fetchall())  # [(1,), (3,)]
