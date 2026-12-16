"""Задача 3. Типы и запуск корутин. compute и generate менять не нужно. describe и run_all переписать."""

import asyncio
import inspect


def generate(value):
    yield value


async def compute(value):
    await asyncio.sleep(0)
    return value * 2


def describe():
    gen_obj = generate(1)
    koro_obj = compute(1)
    try:
        return (
            inspect.isgeneratorfunction(generate),
            inspect.iscoroutinefunction(compute),
            inspect.isgenerator(gen_obj),
            inspect.iscoroutine(koro_obj),
        )
    finally:
        koro_obj.close()  # чтобы не ругалось "coroutine was never awaited"
        gen_obj.close()


async def run_all(values):
    # сначала создаём все задачи — они уже бегут в цикле событий
    zadachi = [asyncio.create_task(compute(value)) for value in values]
    results = []
    for zadacha in zadachi:
        results.append(await zadacha)
    return results


if __name__ == "__main__":
    print(describe())
    print(asyncio.run(run_all([1, 2, 3])))
