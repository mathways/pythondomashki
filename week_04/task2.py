"""Задача 2. Отображение с несколькими значениями на ключ."""

from collections.abc import MutableMapping


class MultiDict(MutableMapping):
    """Хранит несколько значений на ключ, как параметры запроса в HTTP.

    md = MultiDict()
    md["tag"] = "python"
    md["tag"] = "web"
    md["tag"]          ->  "web"              (последнее записанное)
    md.getlist("tag")  ->  ["python", "web"]  (все, по порядку записи)
    md.getlist("x")    ->  []
    """

    def __init__(self, *args, **kwargs) -> None:
        self._data = {}
        self.update(*args, **kwargs)

    def __getitem__(self, key):
        return self._data[key][-1]  # KeyError, если ключа нет — всё честно

    def __setitem__(self, key, value):
        self._data.setdefault(key, []).append(value)

    def __delitem__(self, key):
        del self._data[key]  # удаляем ключ целиком, со всей кучкой значений

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def getlist(self, key):
        return list(self._data.get(key, []))  # копия, чтобы снаружи не портили


if __name__ == "__main__":
    md = MultiDict()
    md["tag"] = "python"
    md["tag"] = "web"
    print(md["tag"], md.getlist("tag"), md.getlist("x"), len(md), list(md))
    # pop из миксина: берёт self[key] (последнее значение) и делает del self[key],
    # а del сносит ВСЕ значения ключа — "python" тоже пропал
    print(md.pop("tag"), md.getlist("tag"), len(md))
