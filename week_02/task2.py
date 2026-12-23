"""Задача 2. Прокси на __getattr__."""

import copy
import pickle


class Settings:
    """Отдаёт ключи словаря как атрибуты.

    s = Settings({"debug": True})
    s.debug      ->  True
    s.missing    ->  AttributeError
    """

    def __init__(self, data: dict) -> None:
        self._data = dict(data)

    def __getattr__(self, imya):
        # copy/pickle создают объект без __init__ и спрашивают __setstate__ и т.п.;
        # _data ещё нет -> self._data снова зовёт __getattr__ -> бесконечная рекурсия.
        # Поэтому служебные и _data не ищем в словаре.
        if imya.startswith("__") or imya == "_data":
            raise AttributeError(imya)
        try:
            return self._data[imya]
        except KeyError:
            raise AttributeError(f"нет настройки {imya!r}") from None


if __name__ == "__main__":
    s = Settings({"debug": True, "port": 8000, "hosts": ["a"]})
    print(s.debug, s.port, hasattr(s, "missing"), getattr(s, "missing", "по умолчанию"))
    gluboko = copy.deepcopy(s)
    gluboko.hosts.append("b")
    print(copy.copy(s).port, s.hosts, gluboko.hosts)
    print(pickle.loads(pickle.dumps(s)).port)
