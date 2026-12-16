"""Задача 1. Накопитель на генераторе. next и send менять не нужно. Генератор accumulator переписать."""


def accumulator():
    kopilka = 0
    while True:
        monetka = yield kopilka
        if monetka is None:
            # None — сигнал «хватит»; итог уезжает в StopIteration.value
            return kopilka
        kopilka += monetka


if __name__ == "__main__":
    gen = accumulator()
    print(next(gen))
    print(gen.send(5))
    print(gen.send(7))
    try:
        gen.send(None)
    except StopIteration as stop:
        print("итого:", stop.value)
