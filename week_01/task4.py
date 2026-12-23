"""Задача 4. Арифметические операторы."""

import math


class Vector2:
    """Вектор на плоскости."""

    def __init__(self, x: float, y: float) -> None:
        self.x = float(x)
        self.y = float(y)

    def __repr__(self) -> str:
        return f"Vector2({self.x}, {self.y})"

    def __add__(self, drugoi):
        if not isinstance(drugoi, Vector2):
            return NotImplemented  # TypeError Python выкинет сам
        return Vector2(self.x + drugoi.x, self.y + drugoi.y)

    def __radd__(self, drugoi):
        # sum() начинает с 0, так что первым делается 0 + Vector2
        if drugoi == 0:
            return self
        return self.__add__(drugoi)

    def __sub__(self, drugoi):
        if not isinstance(drugoi, Vector2):
            return NotImplemented
        return Vector2(self.x - drugoi.x, self.y - drugoi.y)

    def __mul__(self, chislo):
        if not isinstance(chislo, (int, float)):
            return NotImplemented
        return Vector2(self.x * chislo, self.y * chislo)

    __rmul__ = __mul__  # 3 * v: у int не получилось, пробуем справа

    def __neg__(self):
        return Vector2(-self.x, -self.y)

    def __abs__(self) -> float:
        return math.hypot(self.x, self.y)

    def __bool__(self) -> bool:
        return bool(self.x or self.y)

    def __eq__(self, drugoi):
        if not isinstance(drugoi, Vector2):
            return NotImplemented
        return (self.x, self.y) == (drugoi.x, drugoi.y)

    def __hash__(self) -> int:
        return hash((self.x, self.y))


if __name__ == "__main__":
    print(Vector2(1, 2) + Vector2(3, 4), Vector2(3, 4) - Vector2(1, 1))
    print(Vector2(1, 2) * 3, 3 * Vector2(1, 2), -Vector2(1, 2))
    print(abs(Vector2(3, 4)), bool(Vector2(0, 0)), sum([Vector2(1, 1), Vector2(2, 2)]))
    print(len({Vector2(1, 2), Vector2(1.0, 2.0)}))
    try:
        Vector2(1, 2) + "строка"
    except TypeError as e:
        print("TypeError:", e)
