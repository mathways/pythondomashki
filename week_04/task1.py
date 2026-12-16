"""Задача 1. Цифры числа."""

from collections.abc import Sequence


class Digits(Sequence):
    """Цифры неотрицательного целого как последовательность.

    d = Digits(2024)
    len(d)     ->  4
    d[0]       ->  2
    d[-1]      ->  4
    d[1:3]     ->  (0, 2)
    repr(d)    ->  'Digits(2024)'
    """

    def __init__(self, number: int) -> None:
        # bool тоже int, но Digits(True) — это уже какой-то сюрреализм
        if not isinstance(number, int) or isinstance(number, bool) or number < 0:
            raise ValueError(f"нужно неотрицательное целое, а пришло {number!r}")
        self.chislishko = number
        self._tsiferki = tuple(int(c) for c in str(number))

    def __len__(self):
        return len(self._tsiferki)

    def __getitem__(self, index):
        if isinstance(index, slice):
            return self._tsiferki[index]  # срез кортежа — кортеж, удобно
        # IndexError при выходе за границы кидает сам кортеж
        return self._tsiferki[index]

    def __repr__(self):
        return f"Digits({self.chislishko})"


if __name__ == "__main__":
    d = Digits(2024)
    print(len(d), (d[0], d[3], d[-1]), (0 in d, 5 in d), list(reversed(d)))
    print(d.count(2), d.index(4), d[1:3], d[::2], repr(d))
    for plohoe in (-5, "2024"):
        try:
            Digits(plohoe)
        except ValueError as e:
            print("ValueError:", e)
