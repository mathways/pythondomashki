"""Задача 5. Наследование моделей.

Column и table_sql менять не нужно. Переписать нужно Model.__init_subclass__.
"""

SQL_TYPES = {int: "INTEGER", str: "TEXT", float: "REAL", bytes: "BLOB"}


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


class Model:
    registry = {}

    def __init_subclass__(cls, table=None, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._table = table or cls.__name__.lower() + "s"
        # идём по MRO с конца (от object к самому классу): дальние предки первыми.
        # Переопределение просто перезаписывает значение — ключ остаётся на старом месте
        kolonochki = {}
        for predok in reversed(cls.__mro__):
            for name, value in vars(predok).items():
                if isinstance(value, Column):
                    kolonochki[name] = value
        cls._columns = kolonochki
        Model.registry[cls._table] = cls

    def __init__(self, **values):
        for name, value in values.items():
            setattr(self, name, value)


def table_sql(model) -> str:
    columns = ", ".join(
        f"{name} {SQL_TYPES[column.type]}"
        for name, column in model._columns.items()
    )
    return f"CREATE TABLE {model._table} ({columns})"


if __name__ == "__main__":
    class Timestamped:              # миксин, не наследник Model
        created = Column(int)

    class Entity(Model):
        id = Column(int)

    class User(Timestamped, Entity):
        name = Column(str)

    print([k.__name__ for k in User.__mro__])
    print(list(User._columns))
    print(table_sql(User))

    class Admin(User):
        created = Column(str)       # переопределили, место осталось прежним

    print(table_sql(Admin))
