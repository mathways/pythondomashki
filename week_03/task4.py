"""Задача 4. Ленивая выборка.

Column, Condition, Model, create_all и insert менять не нужно.
Написать нужно select_lazy.
"""

import sqlite3

SQL_TYPES = {int: "INTEGER", str: "TEXT"}


class Condition:
    def __init__(self, sql):
        self.sql = sql


class Column:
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
            raise TypeError(
                f"{self.name}: ожидался {self.type.__name__}, "
                f"получен {type(value).__name__}"
            )
        instance.__dict__[self.name] = value

    def __gt__(self, other):
        return Condition(f"{self.name} > {other}")


class Model:
    registry = {}

    def __init_subclass__(cls, table=None, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._table = table or cls.__name__.lower() + "s"
        cls._columns = {
            name: value
            for name, value in vars(cls).items()
            if isinstance(value, Column)
        }
        Model.registry[cls._table] = cls

    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)


connection = sqlite3.connect(":memory:")


def create_all():
    for table, model in Model.registry.items():
        columns = ", ".join(
            f"{name} {SQL_TYPES[column.type]}"
            for name, column in model._columns.items()
        )
        connection.execute(f"CREATE TABLE {table} ({columns})")


def insert(obj):
    names = list(type(obj)._columns)
    placeholders = ", ".join(["?"] * len(names))
    connection.execute(
        f"INSERT INTO {type(obj)._table} ({', '.join(names)}) "
        f"VALUES ({placeholders})",
        [getattr(obj, name) for name in names],
    )
    connection.commit()


def select_lazy(model, condition=None):
    """Генератор объектов модели из таблицы.

    select_lazy(User)  ->  ленивый перебор объектов User
    """
    # это функция-генератор, поэтому до первого next() тут не выполнится ничего
    sql_zaklinanie = f"SELECT {', '.join(model._columns)} FROM {model._table}"
    if condition is not None:
        sql_zaklinanie += f" WHERE {condition.sql}"
    kursorchik = connection.execute(sql_zaklinanie)
    try:
        while True:
            strochka = kursorchik.fetchone()  # по одной, не fetchall!
            if strochka is None:
                break
            obyektik = model.__new__(model)
            for imya, znachenie in zip(model._columns, strochka):
                setattr(obyektik, imya, znachenie)
            yield obyektik
    finally:
        # сюда попадём и при дочитывании, и при close() (GeneratorExit в yield)
        kursorchik.close()


if __name__ == "__main__":
    from itertools import islice

    class User(Model):
        name = Column(str)
        age = Column(int)
        city = Column(str)

    create_all()
    for i in range(1000):
        insert(User(name=f"user{i}", age=15 + i % 10, city="Казань"))

    users = select_lazy(User)
    pervyi = next(users)
    print(pervyi.name, pervyi.age, pervyi.city)
    users.close()
    print([u.name for u in islice(select_lazy(User, User.age > 22), 3)])
