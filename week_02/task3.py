"""Задача 3. Неизменяемая запись."""


class Record:
    """Запись с полями, которые после создания не меняются.

    r = Record(name="Казань", population=1_300_000)
    r.name              ->  'Казань'
    r.name = "Москва"   ->  AttributeError
    """

    def __init__(self, **fields) -> None:
        # обходим свой же запрет через object.__setattr__
        object.__setattr__(self, "_polya", dict(fields))

    def __getattr__(self, imya):
        polya = self.__dict__.get("_polya", {})
        if imya in polya:
            return polya[imya]
        raise AttributeError(imya)

    def __setattr__(self, imya, znachenie):
        raise AttributeError(f"Record неизменяемый, {imya} не поменять")

    def __delattr__(self, imya):
        raise AttributeError(f"Record неизменяемый, {imya} не удалить")

    def __repr__(self):
        vnutri = ", ".join(f"{k}={v!r}" for k, v in self._polya.items())
        return f"Record({vnutri})"

    def __eq__(self, drugoi):
        if not isinstance(drugoi, Record):
            return NotImplemented
        return self._polya == drugoi._polya  # dict сравнивается без учёта порядка

    def __hash__(self):
        # frozenset — тоже без порядка, иначе равные записи дадут разный хеш
        return hash(frozenset(self._polya.items()))


if __name__ == "__main__":
    r = Record(name="Казань", population=1_300_000)
    print(r.name, r)
    for popytka in (lambda: setattr(r, "name", "Москва"), lambda: delattr(r, "name"),
                    lambda: setattr(r, "area", 425)):
        try:
            popytka()
        except AttributeError as e:
            print("AttributeError:", e)
    r2 = Record(population=1_300_000, name="Казань")
    print(r == r2, len({r, r2}), r == "Казань")
