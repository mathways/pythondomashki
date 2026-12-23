"""Задача 4. Дескриптор для класса со слотами."""


class Typed:
    """Атрибут с проверкой типа, совместимый с __slots__."""

    def __init__(self, type_: type) -> None:
        self.type = type_

    def __set_name__(self, owner, name):
        self.name = name
        # храним под _x: под самим x нельзя — слот x и дескриптор x
        # подрались бы за одно имя в классе, а без слотов __dict__['x']
        # всё равно перебивался бы нашим data-дескриптором (но зачем путаться)
        self.yashchik = "_" + name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        try:
            return getattr(instance, self.yashchik)
        except AttributeError:
            raise AttributeError(f"{self.name} ещё не установлен") from None

    def __set__(self, instance, value):
        if not isinstance(value, self.type):
            raise TypeError(f"{self.name}: ожидался {self.type.__name__}, а пришёл {type(value).__name__}")
        setattr(instance, self.yashchik, value)


class Point:
    __slots__ = ("_x", "_y")

    x = Typed(float)
    y = Typed(float)

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y


if __name__ == "__main__":
    p = Point(1.0, 2.5)
    print(p.x, p.y, hasattr(p, "__dict__"), type(Point.x).__name__)
    try:
        p.x = "один"
    except TypeError as e:
        print("TypeError:", e)
    pustoi = Point.__new__(Point)
    try:
        pustoi.x
    except AttributeError as e:
        print("AttributeError:", e)

    class Obychnyi:
        ves = Typed(int)

    o = Obychnyi()
    o.ves = 70
    print(o.ves, o.__dict__)
