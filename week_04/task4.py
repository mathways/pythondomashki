"""Задача 4. Эффективная выборка.

Field, Model и CountingConnection менять не нужно (кроме одного места
в Model — см. требования). Query — выборка недели 3: итератор, запрос
выполняется один раз при создании. Её и нужно переписать.
"""

import sqlite3
from collections.abc import Sequence

SQL_TYPES = {int: "INTEGER", str: "TEXT"}


class Field:
    def __init__(self, type_):
        self.type = type_

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__.get(self.name)

    def __set__(self, instance, value):
        if not isinstance(value, self.type):
            raise TypeError(f"{self.name}: ожидался {self.type.__name__}")
        instance.__dict__[self.name] = value


class Model:
    connection = None

    def __init_subclass__(cls, table=None, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._table = table or cls.__name__.lower() + "s"
        cls._fields = {
            name: value
            for name, value in vars(cls).items()
            if isinstance(value, Field)
        }

    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)

    def __eq__(self, drugoy):
        if type(drugoy) is not type(self):
            return NotImplemented
        return all(
            getattr(self, pole) == getattr(drugoy, pole) for pole in self._fields
        )

    __hash__ = None  # раз есть __eq__ по значениям, хешировать нечестно

    def __repr__(self):
        pole_stroki = ", ".join(f"{k}={getattr(self, k)!r}" for k in self._fields)
        return f"{type(self).__name__}({pole_stroki})"

    @classmethod
    def _from_row(cls, row):
        return cls(**dict(zip(cls._fields, row)))

    @classmethod
    def select(cls, condition=None, *params):
        return Query(cls, condition, params)


class Query(Sequence):
    """Выборка как последовательность: в базу ходим только по требованию."""

    def __init__(self, model, condition=None, params=()):
        self.model = model
        self.condition = condition
        self.params = tuple(params)

    def _gde(self):
        return f" WHERE {self.condition}" if self.condition else ""

    def __len__(self):
        sql = f"SELECT COUNT(*) FROM {self.model._table}{self._gde()}"
        (skolko,) = self.model.connection.execute(sql, self.params).fetchone()
        return skolko

    def __getitem__(self, index):
        if isinstance(index, slice):
            # срезы делаем по-простому, через range — не самый быстрый путь
            return [self[i] for i in range(*index.indices(len(self)))]
        if index < 0:
            index += len(self)  # тут лишний COUNT, но для отрицательных терпимо
            if index < 0:
                raise IndexError("Query index out of range")
        sql = f"SELECT * FROM {self.model._table}{self._gde()} LIMIT 1 OFFSET ?"
        strochka = self.model.connection.execute(sql, self.params + (index,)).fetchone()
        if strochka is None:
            raise IndexError("Query index out of range")
        return self.model._from_row(strochka)

    def __iter__(self):
        # каждый проход — новый запрос, поэтому перебирать можно сколько угодно
        sql = f"SELECT * FROM {self.model._table}{self._gde()}"
        kursor = self.model.connection.execute(sql, self.params)
        for strochka in kursor:
            yield self.model._from_row(strochka)

    def __contains__(self, kandidat):
        if not isinstance(kandidat, self.model):
            return False  # чужаков отшиваем без похода в базу
        imena = list(self.model._fields)
        usloviya = " AND ".join(f"{imya} = ?" for imya in imena)
        if self.condition:
            usloviya = f"({self.condition}) AND {usloviya}"
        sql = f"SELECT 1 FROM {self.model._table} WHERE {usloviya} LIMIT 1"
        znacheniya = self.params + tuple(getattr(kandidat, i) for i in imena)
        return self.model.connection.execute(sql, znacheniya).fetchone() is not None


class CountingConnection:
    """Обёртка над sqlite3.Connection, считающая запросы.

    Self-check: user in q должен стоить ровно один запрос.
    """

    def __init__(self, connection):
        self._connection = connection
        self.queries = 0

    def execute(self, sql, params=()):
        self.queries += 1
        return self._connection.execute(sql, params)

    def __getattr__(self, name):
        return getattr(self._connection, name)


if __name__ == "__main__":
    class User(Model, table="users"):
        name = Field(str)
        age = Field(int)

    connection = CountingConnection(sqlite3.connect(":memory:"))
    User.connection = connection
    connection.execute("CREATE TABLE users (name TEXT, age INTEGER)")
    for name, age in [("Аня", 17), ("Борис", 34), ("Вера", 28)]:
        connection.execute("INSERT INTO users VALUES (?, ?)", (name, age))

    q = User.select("age >= 18")
    connection.queries = 0
    print(len(q))                       # 2, один запрос: COUNT
    print(q[0])                         # User(name='Борис', age=34)
    print([u.name for u in q])          # ['Борис', 'Вера']
    print([u.name for u in q])          # то же самое, второй проход
    before = connection.queries
    print(User(name="Вера", age=28) in q)  # True
    print(connection.queries - before)  # 1
