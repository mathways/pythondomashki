"""Задача 3. Типизированное поле."""

from typing import Any, Generic, TypeVar, overload

T = TypeVar("T")


class TypedField(Generic[T]):
    """Дескриптор поля со значением по умолчанию."""

    def __init__(self, default: T) -> None:
        self.default = default
        self.name = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name

    @overload
    def __get__(self, instance: None, owner: type) -> "TypedField[T]": ...

    @overload
    def __get__(self, instance: object, owner: type) -> T: ...

    def __get__(self, instance: object | None, owner: type) -> "TypedField[T] | T":
        if instance is None:
            return self
        zapaska: Any = instance.__dict__.get(self.name, self.default)
        return zapaska

    def __set__(self, instance: object, value: T) -> None:
        instance.__dict__[self.name] = value


class Settings:
    retries = TypedField(3)
    title = TypedField("без названия")


if __name__ == "__main__":
    s = Settings()
    print(s.retries)        # 3
    s.retries = 5
    print(s.retries)        # 5
    print(s.title)          # без названия
    # s.retries = "много"   # mypy: нельзя str в поле int
