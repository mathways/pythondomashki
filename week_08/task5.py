"""Задача 5. Параллельная запись в SharedMemory.
square_range менять не нужно. Перепишите square_shared так, чтобы
диапазоны общего сегмента обрабатывались отдельными процессами.
"""

import ctypes
import multiprocessing as mp
from multiprocessing import shared_memory


def square_range(name, start, stop):
    memory = shared_memory.SharedMemory(name=name)
    view = memory.buf.cast("i")
    for index in range(start, stop):
        view[index] = view[index] ** 2
    view.release()
    memory.close()


def square_shared(values, workers=2):
    if not values:
        return []
    ctx = mp.get_context("spawn")
    razmer = len(values) * ctypes.sizeof(ctypes.c_int)
    pamyat = shared_memory.SharedMemory(create=True, size=razmer)
    vid = None
    processy = []
    try:
        vid = pamyat.buf.cast("i")
        for i, chislo in enumerate(values):
            vid[i] = chislo

        # режем индексы на куски, куски не пересекаются — блокировка не нужна
        kusok = -(-len(values) // workers)  # деление с округлением вверх
        for start in range(0, len(values), kusok):
            stop = min(start + kusok, len(values))
            pr = ctx.Process(target=square_range, args=(pamyat.name, start, stop))
            pr.start()
            processy.append(pr)
        for pr in processy:
            pr.join()

        return list(vid)
    finally:
        for pr in processy:
            if pr.is_alive():
                pr.join()
        if vid is not None:
            vid.release()
        pamyat.close()
        pamyat.unlink()


if __name__ == "__main__":
    print(square_shared([1, 2, 3, 4]))
