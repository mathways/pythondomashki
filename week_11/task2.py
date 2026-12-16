"""Задача 2. TCP-конвейер с ошибкой элемента.

Реализуйте handle_client(reader, writer, done) и необходимые вспомогательные
функции. Функции process_line и run_service менять нельзя.

Каждый запрос занимает одну строку. Для каждой строки вызывается
process_line. Успешный результат отправляется клиенту как строка с \n в конце.
При ValueError клиент получает ERROR, после чего обработка
следующих запросов продолжается. Порядок ответов должен совпадать с порядком
запросов одного клиента.

Требования:
1. Используйте асинхронный генератор для построчного чтения reader.
2. Создайте внутри обработчика asyncio.Queue(maxsize=1).
3. Задача чтения запросов помещает строки в очередь и после EOF отправляет один STOP.
4. Задача отправки ответов получает строки, вызывает process_line и записывает ответ
   через write() и await writer.drain().
5. Обрабатывайте ValueError как результат "ERROR" и продолжайте работу.
6. Вызывайте queue.task_done() в finally для каждого полученного элемента,
   включая маркер STOP.
7. Свяжите обе задачи через asyncio.TaskGroup и
   дождитесь queue.join().
8. Закройте writer в finally, дождитесь writer.wait_closed() и установите done
   даже при ошибке закрытия.
9. Не используйте фиксированные задержки вместо join() и done.wait().

Клиент в run_service отправляет все сообщения, вызывает write_eof() и читает
ответы. Это позволяет серверу получить EOF и завершить обработку уже принятых
запросов.

Пример запуска приведен в конце файла.
"""

import asyncio

STOP = object()


async def process_line(line):
    await asyncio.sleep(0.02 if line == "slow" else 0.01)
    if line == "bad":
        raise ValueError("bad line")
    return line.upper()


async def strochki(reader):
    """Асинхронный генератор: отдаёт строки без перевода строки."""
    async for syraya in reader:
        yield syraya.decode().rstrip("\r\n")


async def chitatel_zaprosov(reader, ochered):
    async for stroka in strochki(reader):
        await ochered.put(stroka)
    await ochered.put(STOP)  # EOF — больше ничего не будет


async def otpravitel_otvetov(writer, ochered):
    while True:
        zapros = await ochered.get()
        try:
            if zapros is STOP:
                return
            try:
                otvet = await process_line(zapros)
            except ValueError:
                otvet = "ERROR"
            writer.write(f"{otvet}\n".encode())
            await writer.drain()
        finally:
            ochered.task_done()


async def handle_client(reader, writer, done):
    try:
        ochered = asyncio.Queue(maxsize=1)  # своя очередь на каждого клиента
        async with asyncio.TaskGroup() as tg:
            tg.create_task(chitatel_zaprosov(reader, ochered))
            tg.create_task(otpravitel_otvetov(writer, ochered))
            await ochered.join()
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        finally:
            done.set()


async def run_service(messages):
    done = asyncio.Event()
    server = await asyncio.start_server(
        lambda reader, writer: handle_client(reader, writer, done),
        "127.0.0.1",
        0,
    )
    try:
        port = server.sockets[0].getsockname()[1]
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        responses = []
        try:
            for message in messages:
                writer.write(f"{message}\n".encode())
            await writer.drain()
            if writer.can_write_eof():
                writer.write_eof()
            for _ in messages:
                response = await asyncio.wait_for(reader.readline(), timeout=2.0)
                if not response:
                    raise ConnectionError("server closed the connection early")
                responses.append(response.decode().rstrip("\r\n"))
        finally:
            writer.close()
            await writer.wait_closed()
        await asyncio.wait_for(done.wait(), timeout=2.0)
    finally:
        server.close()
        await server.wait_closed()
    return responses


if __name__ == "__main__":
    print(asyncio.run(run_service(["one", "bad", "slow"])))
    # ожидается ['ONE', 'ERROR', 'SLOW']
