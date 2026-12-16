"""Задача 1. Все исходы через gather. attempt менять не нужно. collect_results переписать."""

import asyncio


async def attempt(name, delay, *, fail=False):
    await asyncio.sleep(delay)
    if fail:
        raise ValueError(f"{name}: source error")
    return f"{name}: data"


async def collect_results(operations):
    if not operations:
        return []
    # return_exceptions=True: ошибки ложатся в список как обычные значения,
    # а не взрывают весь gather на первой же
    vse_ishody = await asyncio.gather(*operations, return_exceptions=True)
    return list(vse_ishody)


if __name__ == "__main__":
    print(asyncio.run(collect_results([
        attempt("A", 0.03),
        attempt("B", 0.01, fail=True),
        attempt("C", 0.02),
    ])))
