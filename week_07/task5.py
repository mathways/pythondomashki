"""Задача 5. Создание значения в общем реестре.
Запуск потоков менять не нужно. Перепишите Registry так, чтобы для
одного ключа фабрика вызывалась только один раз, а все потоки получали
один и тот же объект.
"""

import threading
import time


class Registry:
    def __init__(self):
        self._values = {}
        self._bolshoy_zamok = threading.Lock()

    def get_or_create(self, key, factory):
        # проверка, фабрика и запись под одним замком: если фабрику выпустить
        # из-под блокировки, два потока успеют обе проверить "ключа нет"
        with self._bolshoy_zamok:
            if key not in self._values:
                # если factory упадёт, до записи не дойдём — реестр чистый
                svezhak = factory()
                self._values[key] = svezhak
            return self._values[key]


if __name__ == "__main__":
    registry = Registry()
    created = []
    threads = []

    def factory():
        created.append("default")
        time.sleep(0.02)
        return {"status": "ready"}

    def worker():
        print(registry.get_or_create("default", factory))

    for _ in range(8):
        thread = threading.Thread(target=worker)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    print(f"вызовов фабрики: {len(created)}")  # 1
