"""Задача 4. Группа с общим дедлайном и ExceptionGroup. batch_operation менять не нужно. run_batch переписать."""

import asyncio


batch_events = []


async def batch_operation(name, delay, fail):
    try:
        await asyncio.sleep(delay)
        if fail:
            raise ValueError(f"{name}: source error")
        return f"{name}: data"
    finally:
        await asyncio.sleep(0)
        batch_events.append(f"cleanup:{name}")


async def run_batch(specs, total_timeout):
    zadachi_po_imenam = {}
    oshibochki = None
    try:
        async with asyncio.timeout(total_timeout):  # дедлайн на всю группу целиком
            try:
                async with asyncio.TaskGroup() as tg:
                    for name, delay, fail in specs:
                        zadachi_po_imenam[name] = tg.create_task(
                            batch_operation(name, delay, fail)
                        )
            except* ValueError as kuchka:
                # return здесь нельзя — синтаксис запрещает, запоминаем и выходим
                oshibochki = [str(e) for e in kuchka.exceptions]
    except TimeoutError:
        oshibochki = ["timeout"]

    if oshibochki is not None:
        return {}, oshibochki
    return {name: t.result() for name, t in zadachi_po_imenam.items()}, []


if __name__ == "__main__":
    print(asyncio.run(run_batch([
        ("A", 0.02, False),
        ("B", 0.01, False),
    ], total_timeout=0.1)))
    print(asyncio.run(run_batch([
        ("A", 0.05, False),
        ("B", 0.01, True),
        ("C", 0.04, False),
    ], total_timeout=0.1)))
    print(asyncio.run(run_batch([
        ("A", 0.05, False),
        ("B", 0.04, False),
    ], total_timeout=0.01)))
    print(batch_events)
