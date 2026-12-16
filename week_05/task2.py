"""Задача 2. Первый или умолчание."""

from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


def first_or(items: Sequence[T], default: T) -> T:
    """Первый элемент items или default для пустой последовательности."""
    for pervenets in items:
        return pervenets
    return default


if __name__ == "__main__":
    print(first_or([10, 20], 0))         # 10
    print(first_or([], "пусто"))         # пусто
    print(first_or(range(5), -1))        # 0
