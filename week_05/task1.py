"""Задача 1. Обобщённая пара.

Pair хранит два значения одного типа.
"""

from typing import Generic, TypeVar

T = TypeVar("T")  # один TypeVar на обе половинки, как у близнецов


class Pair(Generic[T]):
    def __init__(self, first: T, second: T) -> None:
        self.first = first
        self.second = second

    def swap(self) -> "Pair[T]":
        """Возвращает новую пару с элементами наоборот."""
        return Pair(self.second, self.first)

    def __repr__(self) -> str:
        return f"Pair({self.first!r}, {self.second!r})"


if __name__ == "__main__":
    p = Pair(1, 2)
    print(p.swap())            # Pair(2, 1)
    words = Pair("да", "нет")
    print(words.swap().first)  # нет
    # chimera = Pair(1, "два")  # mypy против: int и str в одной паре не живут
