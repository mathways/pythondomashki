"""Задача 1. Скользящее окно."""

from collections import deque
from itertools import count, islice  # count пригодится для проверки внизу


def window(iterable, n):
    """Лениво отдаёт перекрывающиеся окна по n элементов.

    list(window(range(5), 3))  ->  [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
    """
    if n < 1:
        raise ValueError("окно должно быть хотя бы из одного элемента, ну")

    def _babushka_generator():
        kolbasa = iter(iterable)
        okoshko = deque(islice(kolbasa, n), maxlen=n)
        if len(okoshko) < n:
            return  # окно даже не набралось, грустно
        yield tuple(okoshko)
        for kusochek in kolbasa:
            okoshko.append(kusochek)  # старый элемент сам вываливается слева
            yield tuple(okoshko)

    # внутренний генератор нужен, чтобы ValueError вылетал сразу, а не при next()
    return _babushka_generator()


if __name__ == "__main__":
    print(list(window(range(7), 3)))
    print(list(window([], 2)))
    print(list(window(range(2), 5)))
    print(list(islice(window(count(1), 2), 3)))
