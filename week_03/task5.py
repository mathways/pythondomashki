"""Задача 5. Декоратор и контекстный менеджер в одном классе."""

import functools
import time


class timed:
    """with timed("метка"): ...  или  @timed("метка") над функцией.

    Печатает 'метка: N.NNNN c' при выходе из блока или завершении вызова.
    """

    def __init__(self, label):
        self.label = label
        # стек секундомеров: вложенные with не затирают друг друга
        self._stopka_sekundomerov = []

    def __enter__(self):
        self._stopka_sekundomerov.append(time.perf_counter())
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        nachalo = self._stopka_sekundomerov.pop()
        print(f"{self.label}: {time.perf_counter() - nachalo:.4f} c")
        return False

    def __call__(self, func):
        @functools.wraps(func)
        def obertka_s_chasami(*args, **kwargs):
            # старт храним в локальной переменной — рекурсия не мешает
            tik = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                tak = time.perf_counter()
                print(f"{self.label}: {tak - tik:.4f} c")
        return obertka_s_chasami


if __name__ == "__main__":
    with timed("загрузка"):
        sum(range(100_000))

    @timed("fib")
    def fib(n):
        """Медленный фибоначчи."""
        return n if n < 2 else fib(n - 1) + fib(n - 2)

    print(fib(5), fib.__name__, fib.__doc__)
