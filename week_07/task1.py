"""Задача 1. Запуск функций в потоках.
Последовательный запуск уже написан. Перепишите call_in_threads так,
чтобы все функции работали в отдельных потоках, а порядок результатов
совпадал с порядком исходного списка.
"""


import threading


def call_in_threads(functions):
    results = [None] * len(functions)

    def rabotyaga(nomer, funkciya):
        # пишем по индексу: append сложил бы в порядке финиша, а не старта
        results[nomer] = funkciya()

    nitochki = [
        threading.Thread(target=rabotyaga, args=(i, f))
        for i, f in enumerate(functions)
    ]
    for nitka in nitochki:
        nitka.start()  # сначала стартуют все
    for nitka in nitochki:
        nitka.join()   # и только потом ждём

    return results


if __name__ == "__main__":
    values = call_in_threads([
        lambda: "первый",
        lambda: "второй",
        lambda: "третий",
    ])
    print(values)
