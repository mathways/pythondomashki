"""Задача 1. Ограниченный конвейер с ошибками.

Перепишите process_batch. Функции Activity и tracked_process менять нельзя.

Функция process_batch(items, maxsize, worker_count, tracker) должна обработать
элементы через tracked_process и вернуть список исходов в порядке завершения
обработки. При успешной обработке в список добавляется результат tracked_process. Если элемент
вызывает ValueError, в список добавляется строка "error", а обработка
оставшихся элементов продолжается.

Требования:
1. Создайте asyncio.Queue(maxsize=maxsize).
2. Один производитель должен помещать элементы через await queue.put(item).
3. Создайте worker_count потребителей через asyncio.TaskGroup.
4. Каждый потребитель получает элементы в цикле и вызывает
   tracked_process(item, tracker).
5. Обрабатывайте ValueError внутри потребителя и добавляйте "error".
6. Вызывайте queue.task_done() в finally для каждого полученного элемента,
   включая маркер STOP.
7. После завершения производителя отправьте по одному STOP каждому
   потребителю.
8. Дождитесь queue.join() и выхода из TaskGroup перед возвратом результата.
9. При неположительных maxsize или worker_count возбудите ValueError.
10.Не используйте фиксированные задержки для ожидания завершения конвейера.

Пример запуска приведен в конце файла.
"""

import asyncio

STOP = object()


class Activity:
    def __init__(self):
        self.active = 0
        self.max_active = 0


async def tracked_process(item, tracker):
    tracker.active += 1
    tracker.max_active = max(tracker.max_active, tracker.active)
    try:
        await asyncio.sleep(0.03 if item == "a" else 0.01)
        if item == "bad":
            raise ValueError("bad item")
        return item.upper()
    finally:
        tracker.active -= 1


async def process_batch(items, maxsize, worker_count, tracker):
    if maxsize <= 0 or worker_count <= 0:
        raise ValueError("maxsize и worker_count должны быть положительными")

    ochered = asyncio.Queue(maxsize=maxsize)
    itogi = []

    async def postavshchik():
        for item in items:
            await ochered.put(item)  # упрётся в maxsize — подождёт, это и есть backpressure

    async def trudyaga():
        while True:
            item = await ochered.get()
            try:
                if item is STOP:
                    return  # finally всё равно отметит task_done
                try:
                    itogi.append(await tracked_process(item, tracker))
                except ValueError:
                    itogi.append("error")
            finally:
                ochered.task_done()

    async with asyncio.TaskGroup() as tg:
        for _ in range(worker_count):
            tg.create_task(trudyaga())
        await postavshchik()
        for _ in range(worker_count):
            await ochered.put(STOP)  # по стоп-сигналу на нос
        await ochered.join()
    return itogi


if __name__ == "__main__":
    activity = Activity()
    outcomes = asyncio.run(process_batch(["a", "bad", "c", "d"], 1, 2, activity))
    print(sorted(outcomes))  # ожидается ['A', 'C', 'D', 'error']
    print(activity.max_active, activity.active)  # ожидается 2 0
