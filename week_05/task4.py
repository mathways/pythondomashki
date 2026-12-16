"""Задача 4. Ковариантное чтение."""

from collections.abc import Iterable, Sequence
from typing import Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)


class Model:
    def describe(self) -> str:
        return "model"


class User(Model):
    def __init__(self, name: str) -> None:
        self.name = name

    def describe(self) -> str:
        return f"user: {self.name}"


def describe(items: Sequence[Model]) -> list[str]:
    return [item.describe() for item in items]


class ReadOnly(Generic[T_co]):
    """Неизменяемый доступ к элементам последовательности."""

    def __init__(self, items: Iterable[T_co]) -> None:
        # в __init__ ковариантный тип на входе можно — mypy это разрешает
        self._items: tuple[T_co, ...] = tuple(items)

    def __getitem__(self, index: int) -> T_co:
        return self._items[index]

    def __len__(self) -> int:
        return len(self._items)


if __name__ == "__main__":
    users: ReadOnly[User] = ReadOnly([User("Аня")])
    models: ReadOnly[Model] = users   # ковариантность: User <: Model
    print(describe([users[0]]))       # ['user: Аня']
    print(len(models))                # 1

    # А вот так нельзя — ковариантность работает только в одну сторону:
    # back: ReadOnly[User] = models
