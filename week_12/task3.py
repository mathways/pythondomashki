"""Задача 3. Части тела ASGI. Остальной код менять не нужно. Переписать read_body."""

import asyncio
import json


async def read_body(receive):
    kusochki = []
    while True:
        soobshchenie = await receive()
        tip = soobshchenie["type"]
        if tip == "http.disconnect":
            raise ConnectionError("Клиент разорвал соединение")
        if tip != "http.request":
            raise RuntimeError(f"Неожиданное сообщение: {tip}")
        kusochki.append(soobshchenie.get("body", b""))
        # конец — только по more_body; пустой кусок ещё ничего не значит
        if not soobshchenie.get("more_body", False):
            break
    return b"".join(kusochki)


async def application(scope, receive, send):
    try:
        body = await read_body(receive)
        payload = {"size": len(body), "text": body.decode("utf-8")}
        status = 200
    except (ConnectionError, RuntimeError, UnicodeDecodeError) as error:
        payload = {"error": str(error)}
        status = 400
    encoded = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json; charset=utf-8"),
                (b"content-length", str(len(encoded)).encode("ascii")),
            ],
        }
    )
    await send({"type": "http.response.body", "body": encoded})


async def call(messages):
    messages = list(messages)
    outgoing = []

    async def receive():
        return messages.pop(0)

    async def send(message):
        outgoing.append(message)

    await application({"type": "http"}, receive, send)
    body = b"".join(
        message.get("body", b"")
        for message in outgoing
        if message["type"] == "http.response.body"
    )
    return outgoing[0]["status"], json.loads(body)


if __name__ == "__main__":
    examples = [
        [
            {"type": "http.request", "body": "при".encode(), "more_body": True},
            {"type": "http.request", "body": "вет".encode()},
        ],
        [{"type": "http.request"}],
        [{"type": "http.disconnect"}],
        [{"type": "websocket.receive", "text": "wrong"}],
    ]
    for messages in examples:
        print(asyncio.run(call(messages)))
