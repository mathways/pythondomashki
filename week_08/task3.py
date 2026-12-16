"""Задача 3. Конвейер на очередях с ошибками.
divide и queue_worker менять не нужно. Перепишите run_pipeline так,
чтобы задания и ответы передавались через две multiprocessing.Queue.
"""

import multiprocessing as mp


def divide(a, b):
    return a / b


def queue_worker(task_queue, result_queue):
    while True:
        item = task_queue.get()
        if item is None:
            return
        index, pair = item
        try:
            value = divide(*pair)
        except Exception as error:
            response = (index, None, repr(error))
        else:
            response = (index, value, None)
        result_queue.put(response)


def run_pipeline(pairs, workers=2):
    if not pairs:
        return []
    ctx = mp.get_context("spawn")
    zadachki = ctx.Queue()
    otvetiki = ctx.Queue()
    rabochie = [
        ctx.Process(target=queue_worker, args=(zadachki, otvetiki))
        for _ in range(workers)
    ]
    for rab in rabochie:
        rab.start()

    for index, pair in enumerate(pairs):
        zadachki.put((index, pair))
    for _ in rabochie:
        zadachki.put(None)  # каждому по таблетке от работы

    # сначала забираем ответы, потом join — иначе можно зависнуть на полной трубе
    sobrano = [otvetiki.get() for _ in pairs]

    for rab in rabochie:
        rab.join()
    zadachki.close()
    otvetiki.close()

    sobrano.sort(key=lambda troyka: troyka[0])
    return [(value, error) for _, value, error in sobrano]


if __name__ == "__main__":
    print(run_pipeline([(8, 2), (1, 0), (9, 3)]))
