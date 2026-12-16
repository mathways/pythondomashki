"""Задача 3. Первая задача и отмена остальных. tracked_operation менять не нужно. first_result переписать."""

import asyncio


events = []


async def tracked_operation(name, delay):
    events.append(f"start:{name}")
    try:
        await asyncio.sleep(delay)
        return f"{name}: data"
    finally:
        events.append(f"cleanup:{name}")


async def first_result(operations):
    if not operations:
        raise ValueError("first_result: нечего ждать, список операций пуст")
    tasks = [asyncio.create_task(operation) for operation in operations]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for lishniy in pending:
        lishniy.cancel()
    # cancel() только просит; дожидаемся, пока finally у всех реально отработает
    await asyncio.gather(*pending, return_exceptions=True)
    pobeditel = next(iter(done))
    return pobeditel.result()


if __name__ == "__main__":
    print(asyncio.run(first_result([
        tracked_operation("A", 0.05),
        tracked_operation("B", 0.01),
        tracked_operation("C", 0.03),
    ])))
    print(events)
