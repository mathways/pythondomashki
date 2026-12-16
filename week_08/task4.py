"""Задача 4. Общий счётчик Value.
run_counter менять не нужно. Перепишите increment_many так, чтобы
чтение, увеличение и запись общего значения были защищены его Lock.
"""

import multiprocessing as mp


def increment_many(counter, increments):
    for _ in range(increments):
        # общий замок самого Value: += это чтение и запись, держим его на оба шага
        with counter.get_lock():
            counter.value += 1


def run_counter(workers=8, increments=250):
    ctx = mp.get_context("spawn")
    counter = ctx.Value("i", 0)
    processes = [
        ctx.Process(target=increment_many, args=(counter, increments))
        for _ in range(workers)
    ]
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    return counter.value


if __name__ == "__main__":
    print(run_counter())
