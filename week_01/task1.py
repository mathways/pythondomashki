"""Задача 1. Представление объектов."""


class Color:
    """Цвет в формате RGB.

    repr(Color(255, 128, 0))  ->  'Color(255, 128, 0)'
    str(Color(255, 128, 0))   ->  '#FF8000'
    """

    def __init__(self, r: int, g: int, b: int) -> None:
        self.r = r
        self.g = g
        self.b = b

    def __repr__(self) -> str:
        return f"Color({self.r}, {self.g}, {self.b})"

    def __str__(self) -> str:
        # :02X — две заглавные шестнадцатеричные цифры, с нулём впереди
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}"


class Label:
    """Текстовая метка.

    repr(Label('важно'))  ->  "Label('важно')"
    str(Label('важно'))   ->  "Label('важно')"

    Определить разрешается только один метод представления.
    """

    def __init__(self, text: str) -> None:
        self.text = text

    # только __repr__: если __str__ нет, object.__str__ сам зовёт __repr__
    # (а вот наоборот не работает — поэтому не __str__)
    def __repr__(self) -> str:
        return f"Label({self.text!r})"


if __name__ == "__main__":
    oranzhevyi = Color(255, 128, 0)
    print(repr(oranzhevyi), str(oranzhevyi), [oranzhevyi])
    print(repr(Label("важно")), str(Label("важно")))
