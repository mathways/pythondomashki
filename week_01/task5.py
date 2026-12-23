"""Задача 5 (со звёздочкой). Композиция вызываемых объектов."""

from collections.abc import Callable


class Step:
    """Обёртка над функцией одного аргумента.

    double = Step(lambda x: x * 2)
    increment = Step(lambda x: x + 1)

    double(5)                  ->  10
    (double | increment)(5)    ->  11
    """

    def __init__(self, func: Callable[[object], object]) -> None:
        self.func = func

    def __call__(self, x):
        return self.func(x)

    def __or__(self, sleduyushchiy):
        # | перегружается, а and — нет: and работает через bool и
        # возвращает один из операндов, перехватить его нельзя
        if not callable(sleduyushchiy):
            return NotImplemented
        levyi = self
        return Step(lambda x: sleduyushchiy(levyi(x)))  # слева направо, как в shell


if __name__ == "__main__":
    double = Step(lambda x: x * 2)
    increment = Step(lambda x: x + 1)
    print(double(5), (double | increment)(5), (double | increment | double)(5))
