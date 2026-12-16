"""Задача 5. Своя абстракция.

ForeignWithToJson и LegacyPoint — чужой код, менять нельзя.
"""

from abc import ABC, abstractmethod


class Jsonable(ABC):
    """Абстракция 'умеет сериализоваться в JSON'."""

    @abstractmethod
    def to_json(self):
        """Вернуть строку с JSON."""

    def to_json_file(self, path):
        with open(path, "w", encoding="utf-8") as faylik:
            faylik.write(self.to_json())

    @classmethod
    def __subclasshook__(cls, podozrevaemyi):
        if cls is Jsonable:
            for predok in podozrevaemyi.__mro__:
                if "to_json" in predok.__dict__:
                    return True
        # NotImplemented, а не False: пусть дальше решает обычный механизм,
        # иначе register() перестанет работать — False перебивает регистрацию
        return NotImplemented


class ForeignWithToJson:
    """Чужой класс, у которого нужный метод есть. Менять нельзя."""

    def to_json(self):
        return "{}"


class LegacyPoint:
    """Чужой класс без to_json. Менять нельзя."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def dump(self):
        return f"({self.x}, {self.y})"


if __name__ == "__main__":
    print(isinstance(ForeignWithToJson(), Jsonable))
    print(issubclass(ForeignWithToJson, Jsonable))
    print(hasattr(ForeignWithToJson(), "to_json_file"))
    print(isinstance(LegacyPoint(1, 2), Jsonable))
    _ = Jsonable.register(LegacyPoint)
    print(isinstance(LegacyPoint(1, 2), Jsonable))

    class Lentyai(Jsonable):
        pass

    try:
        Lentyai()
    except TypeError as e:
        print("TypeError:", e)
