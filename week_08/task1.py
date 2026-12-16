"""Задача 1. Результаты через Process и Pipe.
pipe_worker менять не нужно. Перепишите call_in_processes так, чтобы
каждый аргумент обрабатывался в отдельном процессе, а результаты
возвращались через каналы в исходном порядке.
"""

import multiprocessing as mp


def cpu_work(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def pipe_worker(function, value, connection):
    connection.send(function(value))
    connection.close()


def call_in_processes(function, values):
    if not values:
        return []
    ctx = mp.get_context("spawn")
    trubochki = []   # (читающий конец, процесс)
    for value in values:
        chitalka, pisalka = ctx.Pipe(duplex=False)
        processik = ctx.Process(target=pipe_worker, args=(function, value, pisalka))
        processik.start()
        pisalka.close()  # пишущий конец живёт в ребёнке, у родителя он лишний
        trubochki.append((chitalka, processik))

    rezultaty = []
    # читаем в порядке аргументов: recv ждёт именно свой канал,
    # кто бы там первым ни финишировал
    for chitalka, processik in trubochki:
        rezultaty.append(chitalka.recv())
        chitalka.close()
    for _, processik in trubochki:
        processik.join()
    return rezultaty


if __name__ == "__main__":
    print(call_in_processes(cpu_work, [100, 200, 300]))
