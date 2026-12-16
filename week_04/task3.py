"""Задача 3. Классификатор по абстракциям."""

from collections.abc import Iterable, Iterator, Mapping, Sequence, Set


def classify(obj) -> str:
    """Категория объекта по иерархии collections.abc.

    classify([1, 2])         ->  "последовательность"
    classify("текст")        ->  "последовательность"
    classify(range(3))       ->  "последовательность"
    classify({})             ->  "отображение"
    classify(set())          ->  "множество"
    classify({}.keys())      ->  "множество"
    classify({}.values())    ->  "итерируемое"
    classify(iter([1, 2]))   ->  "итератор"
    classify(42)             ->  "прочее"
    """
    # от узкого к широкому: любой Iterator — это ещё и Iterable,
    # так что если проверить Iterable раньше, итераторов мы не увидим никогда
    if isinstance(obj, Mapping):
        return "отображение"
    if isinstance(obj, Set):
        return "множество"
    if isinstance(obj, Sequence):
        return "последовательность"
    if isinstance(obj, Iterator):
        return "итератор"
    if isinstance(obj, Iterable):
        return "итерируемое"
    # объект с одним __getitem__ итерировать можно, но Iterable смотрит
    # только на __iter__, поэтому он попадает сюда
    return "прочее"


if __name__ == "__main__":
    for shtuka in ([1, 2], "текст", range(3), {}, set(), {}.keys(), {}.values(), iter([1, 2]), 42):
        print(repr(shtuka)[:25].ljust(27), classify(shtuka))
