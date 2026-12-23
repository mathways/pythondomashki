"""Задача 3. Протокол последовательности.

В классе Roster разрешено определить РОВНО ДВА специальных метода.
__iter__, __contains__ и __reversed__ писать нельзя — тесты это проверяют.
"""

import random


class Roster:
    """Список участников."""

    def __init__(self, names: list[str]) -> None:
        self._names = list(names)

    # __len__ + __getitem__ — и Python сам достраивает for, in, reversed:
    # старый протокол перебора по индексам 0, 1, 2... до IndexError
    def __len__(self) -> int:
        return len(self._names)

    def __getitem__(self, nomer):
        return self._names[nomer]


if __name__ == "__main__":
    komanda = Roster(["Вася", "Аня", "Петя"])
    print(len(komanda), komanda[-1], [x for x in komanda], "Аня" in komanda)
    print(list(reversed(komanda)), sorted(komanda), random.choice(komanda))
