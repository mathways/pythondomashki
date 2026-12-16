"""Задача 4. Параллельный опрос источников.
Формат результата менять не нужно. Перепишите query_all так, чтобы
источники опрашивались в потоках, а ошибка одного не отменяла остальные.
"""

import threading
import time


def query_all(sources):
    results = [None] * len(sources)

    def doprosit(index, istochnik):
        try:
            results[index] = (istochnik(), None)
        except Exception as error:  # только Exception: KeyboardInterrupt и ко пусть летят
            results[index] = (None, error)

    shpiony = [threading.Thread(target=doprosit, args=pair) for pair in enumerate(sources)]
    for shpion in shpiony:
        shpion.start()
    for shpion in shpiony:
        shpion.join()

    return results


if __name__ == "__main__":
    def first():
        time.sleep(0.05)
        return "данные первого источника"

    def second():
        raise ConnectionError("источник недоступен")

    def third():
        time.sleep(0.05)
        return 42

    for value, error in query_all([first, second, third]):
        print(value, error)
