"""Задача 4. Планировщик с отложенным пробуждением. Sleep и operation менять не нужно. run переписать."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Sleep:
    turns: int


def operation(name, delays):
    for delay in delays:
        yield Sleep(delay)
    return name


def run(operations):
    # в очереди лежит ещё и сколько раундов операции осталось дрыхнуть
    ready = deque((index, op, 0) for index, op in enumerate(operations))
    results = [None] * len(operations)
    while ready:
        index, current, spit_eshche = ready.popleft()
        if spit_eshche > 0:
            # пропускает свой ход и уходит в конец очереди
            ready.append((index, current, spit_eshche - 1))
            continue
        try:
            event = next(current)
        except StopIteration as stop:
            results[index] = stop.value
        else:
            print(f"операция {index}: Sleep({event.turns})")
            ready.append((index, current, event.turns))
    return results


if __name__ == "__main__":
    print(run([
        operation("A", [2, 1]),
        operation("B", [1]),
        operation("C", [3]),
    ]))
