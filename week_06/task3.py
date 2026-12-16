"""Задача 3. Протокол с данными."""

from typing import Protocol


class Page:
    def __init__(self, title: str, author: str) -> None:
        self.title = title
        self.author = author


class Issue:
    def __init__(self, title: str, author: str) -> None:
        self.title = title
        self.author = author


class Titled(Protocol):
    # property = «нужно только читать», поэтому подходят и read-only свойства
    @property
    def title(self) -> str: ...

    @property
    def author(self) -> str: ...


class Book:
    """Пример: title вычисляемый и только на чтение — с голым атрибутом в протоколе не прошёл бы."""

    def __init__(self, author: str) -> None:
        self.author = author

    @property
    def title(self) -> str:
        return "Война и мир, том " + "I" * 4  # опечатка в нумерации — так задумано автором


def headline(page: Titled) -> str:
    return f"{page.title} ({page.author})"


if __name__ == "__main__":
    print(headline(Page("Новости", "Аня")))
    print(headline(Issue("Отчёт", "Борис")))
    print(headline(Book("Лев")))
    # headline("просто строка")  # mypy: у str нет ни title, ни author
