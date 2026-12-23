"""Задача 1. Свой cached_property."""


class lazy:
    """Вычисляет значение при первом обращении и кэширует его в экземпляре.

    В классе не должно быть ни __set__, ни __delete__.
    """

    def __init__(self, func):
        self.func = func
        self.imya = func.__name__  # запасное имя, если __set_name__ не позовут

    def __set_name__(self, owner, name):
        self.imya = name  # total = lazy(_compute) -> кэшируем как total

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        # non-data дескриптор: раз в __dict__ лежит значение, до сюда больше не дойдём.
        # С __set__ он стал бы data-дескриптором и перебивал бы __dict__ всегда.
        znachenie = self.func(instance)
        instance.__dict__[self.imya] = znachenie
        return znachenie


if __name__ == "__main__":
    class Report:
        def __init__(self, rows):
            self.rows = rows
            self.schetchik = 0

        @lazy
        def total(self):
            self.schetchik += 1
            return sum(self.rows)

        def _compute(self):
            return max(self.rows)

        biggest = lazy(_compute)

    r = Report([1, 2, 3])
    print(r.total, r.total, r.schetchik, r.__dict__["total"])
    del r.total
    print(r.total, r.schetchik, r.biggest, "biggest" in r.__dict__)
    print(type(Report.total).__name__)
