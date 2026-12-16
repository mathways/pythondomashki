"""Задача 3. Устаревшая функция."""

import functools


def deprecated(reason):
    """Декоратор с аргументом: помечает функцию устаревшей.

    @deprecated("используйте fetch_all")
    def fetch(query): ...

    fetch("SELECT 1")  ->  печатает 'fetch устарела: используйте fetch_all'
                           и возвращает результат вызова
    """
    def dedushka(func):
        @functools.wraps(func)
        def vorchun(*args, **kwargs):
            # печатаем ДО вызова, чтобы предупреждение было даже при исключении
            print(f"{func.__name__} устарела: {reason}")
            return func(*args, **kwargs)
        return vorchun
    return dedushka


if __name__ == "__main__":
    @deprecated("используйте fetch_all")
    def fetch(query, limit=10):
        """Старая выборка."""
        return [query] * min(limit, 2)

    print(fetch("SELECT 1"))
    print(fetch.__name__, fetch.__doc__)
