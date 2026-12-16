"""Задача 2. Делегирование через yield from. Подзадачи менять не нужно. session переписать."""


def connect(service):
    yield f"{service}: подключение"
    return f"соединение {service}"


def read_data(service):
    yield f"{service}: чтение"
    return f"данные {service}"


def session(service):
    # yield from прокидывает события наружу и забирает return подгенератора
    soedinenie = yield from connect(service)
    dannye = yield from read_data(service)
    return soedinenie, dannye


if __name__ == "__main__":
    gen = session("архив")
    try:
        while True:
            print(next(gen))
    except StopIteration as stop:
        print("результат:", stop.value)
