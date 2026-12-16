"""Задача 4. Ковариантный источник."""

from collections.abc import Iterable
from typing import Generic, Protocol, TypeVar

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)


class Model:
    def describe(self) -> str:
        return "model"


class User(Model):
    def __init__(self, name: str) -> None:
        self.name = name

    def describe(self) -> str:
        return f"user: {self.name}"


class ListSource(Generic[T]):
    def __init__(self, items: Iterable[T]) -> None:
        self._items = list(items)

    def get(self) -> T:
        return self._items.pop(0)


class Source(Protocol[T_co]):
    """Только отдаёт — значит, можно быть ковариантным."""

    def get(self) -> T_co: ...


def first_described(source: Source[Model]) -> str:
    return source.get().describe()


if __name__ == "__main__":
    users: Source[User] = ListSource([User("Аня"), User("Борис")])
    models: Source[Model] = users   # ковариантность: User <: Model
    print(first_described(models))
    print(users.get().describe())
    # obratno: Source[User] = models  # mypy: Model не обязательно User
