"""Задача 2. Несколько аргументов в пуле.
divide менять не нужно. Перепишите divide_all так, чтобы вычисления
выполнял пул процессов через starmap, а исключения появлялись в главном процессе.
"""

import multiprocessing as mp


def divide(a, b):
    return a / b


def divide_all(pairs, workers=2):
    if not pairs:
        return []
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=workers) as bassein:
        # starmap распаковывает кортеж в (a, b); обычный map отдал бы кортеж целиком
        otvety = bassein.starmap(divide, pairs)
    return otvety


if __name__ == "__main__":
    print(divide_all([(8, 2), (9, 3)]))
    try:
        divide_all([(1, 0)])
    except ZeroDivisionError:
        print("получено ZeroDivisionError")
