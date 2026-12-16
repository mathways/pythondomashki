"""Задача 3. Потокобезопасный журнал.
Запуск потоков менять не нужно. Перепишите Journal так, чтобы записи
и их номера оставались согласованными при одновременном добавлении.
"""

import threading


class Journal:
    def __init__(self):
        self._messages = []
        self._shlagbaum = threading.Lock()

    def add(self, message):
        with self._shlagbaum:
            # номер и добавление — одна операция, иначе два потока возьмут один номер
            nomerok = len(self._messages) + 1
            self._messages.append(f"{nomerok}. {message}")

    def snapshot(self):
        with self._shlagbaum:
            return tuple(self._messages)  # кортеж — отдельная копия, дальше не меняется


if __name__ == "__main__":
    journal = Journal()
    threads = []

    for worker in range(4):
        def add_messages(worker=worker):
            for number in range(5):
                journal.add(f"поток {worker}, сообщение {number}")

        thread = threading.Thread(target=add_messages)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    print(len(journal.snapshot()))  # 20
