"""Задача 2. Проверка в рантайме."""

from collections.abc import Iterable
from typing import Any, Protocol, runtime_checkable


class Socket:
    def __init__(self, port: int) -> None:
        self.port = port
        self.closed = False

    def close(self) -> None:
        self.closed = True


class Timer:
    def __init__(self) -> None:
        self.stopped = False

    def stop(self) -> None:
        self.stopped = True


@runtime_checkable
class SupportsClose(Protocol):
    def close(self) -> None: ...


def close_all(resources: Iterable[object]) -> int:
    zakryto_shtuk = 0
    for resursik in resources:
        # после isinstance mypy знает, что close есть, — hasattr так не умел
        if isinstance(resursik, SupportsClose):
            resursik.close()
            zakryto_shtuk += 1
    return zakryto_shtuk


if __name__ == "__main__":
    resources: list[Any] = [Socket(8080), Timer(), Socket(5432), "строка"]
    print(close_all(resources))
    print(resources[0].closed, resources[1].stopped)
