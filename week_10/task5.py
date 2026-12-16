"""Задача 5. Загрузчик с лимитом и таймаутом. Activity и tracked_request менять не нужно. download_all переписать."""

import asyncio


class Activity:
    def __init__(self):
        self.active = 0
        self.max_active = 0


async def tracked_request(name, delay, fail, tracker):
    tracker.active += 1
    tracker.max_active = max(tracker.max_active, tracker.active)
    try:
        await asyncio.sleep(delay)
        if fail:
            raise ValueError(f"{name}: source error")
        return f"{name}: data"
    finally:
        tracker.active -= 1


async def download_all(specs, limit, timeout, tracker):
    turniket = asyncio.Semaphore(limit)

    async def odna_zagruzka(name, delay, fail):
        async with turniket:
            # таймаут ВНУТРИ семафора: время в очереди за слотом не считается
            try:
                async with asyncio.timeout(timeout):
                    return await tracked_request(name, delay, fail, tracker)
            except ValueError:
                return "error"
            except TimeoutError:
                return "timeout"
            # всё остальное летит дальше и роняет группу — так и надо

    zadachi = {}
    async with asyncio.TaskGroup() as tg:
        for name, (delay, fail) in specs.items():
            zadachi[name] = tg.create_task(odna_zagruzka(name, delay, fail))
    return {name: zadachi[name].result() for name in specs}


if __name__ == "__main__":
    activity = Activity()
    print(asyncio.run(download_all({
        "a": (0.02, False),
        "b": (0.01, False),
        "c": (0.015, True),
        "d": (0.08, False),
    }, limit=2, timeout=0.04, tracker=activity)))
    print("max_active:", activity.max_active)
    print("active:", activity.active)
