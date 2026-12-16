"""Задача 2. Результаты в порядке завершения. attempt менять не нужно. in_completion_order переписать."""

import asyncio


async def attempt(name, delay):
    await asyncio.sleep(delay)
    return f"{name}: data"


async def in_completion_order(operations):
    kto_pervyi = []
    for budushchee in asyncio.as_completed(operations):
        rezik = await budushchee
        kto_pervyi.append(rezik)  # сразу в список, не дожидаясь остальных
    return kto_pervyi


if __name__ == "__main__":
    print(asyncio.run(in_completion_order([
        attempt("A", 0.04),
        attempt("B", 0.01),
        attempt("C", 0.02),
    ])))
