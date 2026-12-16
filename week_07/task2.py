"""Задача 2. Потокобезопасный счётчик.
Запуск потоков менять не нужно. Перепишите Counter так, чтобы все
обновления сохранялись при одновременной работе нескольких потоков.
"""

import threading


class Counter:
    def __init__(self):
        self._value = 0
        self._zamochek = threading.Lock()

    def increment(self):
        # += это прочитать, прибавить, записать — три шага, все под замком
        with self._zamochek:
            self._value += 1

    @property
    def value(self):
        with self._zamochek:
            return self._value


if __name__ == "__main__":
    counter = Counter()
    threads = []

    for _ in range(8):
        def worker():
            for _ in range(1000):
                counter.increment()

        thread = threading.Thread(target=worker)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    print(counter.value)  # 8000
