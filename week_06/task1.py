"""Задача 1. Протокол потребителя."""

from collections.abc import Iterable
from typing import Protocol


class CsvExporter:
    def __init__(self, rows: list[tuple[str, int]]) -> None:
        self.rows = rows

    def export(self) -> str:
        return ";".join(f"{name},{value}" for name, value in self.rows)


class JsonExporter:
    def __init__(self, rows: list[tuple[str, int]]) -> None:
        self.rows = rows

    def export(self) -> str:
        pairs = ", ".join(f'"{name}": {value}' for name, value in self.rows)
        return "{" + pairs + "}"


class Exportable(Protocol):
    """Всё, что умеет крякать export() и отдавать строку."""

    def export(self) -> str: ...


def collect(exporters: Iterable[Exportable]) -> list[str]:
    return [vygruzhatel.export() for vygruzhatel in exporters]


if __name__ == "__main__":
    rows = [("Аня", 17), ("Борис", 34)]
    print(collect([CsvExporter(rows), JsonExporter(rows)]))
    print(collect(eksp for eksp in (CsvExporter(rows),)))  # генератор тоже годится
    # collect([42])  # mypy: у int нет export, утка не крякает
