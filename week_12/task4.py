"""Задача 4. ASGI-middleware. Приложение и call() не менять. Переписать middleware."""

import asyncio
import json
import uuid


class RequestIdMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return

        nomerok = None
        for imya, znachenie in scope.get("headers", []):
            if imya.lower() == b"x-request-id":
                nomerok = znachenie.decode("latin-1")
                break
        if nomerok is None:
            nomerok = uuid.uuid4().hex

        kopiya_scope = dict(scope)  # оригинал не трогаем
        kopiya_scope["course.request_id"] = nomerok

        async def send_with_id(message):
            if message["type"] == "http.response.start":
                # копируем и сообщение, и список: приложение может дописать в свой start после send
                message = dict(message)
                zagolovki = [
                    (k, v) for k, v in message.get("headers", [])
                    if k.lower() != b"x-request-id"
                ]
                zagolovki.append((b"x-request-id", nomerok.encode("latin-1")))
                message["headers"] = zagolovki
            await send(message)

        await self.app(kopiya_scope, receive, send_with_id)


async def application(scope, receive, send):
    payload = {"request_id": scope.get("course.request_id")}
    body = json.dumps(payload).encode("utf-8")
    start = {
        "type": "http.response.start",
        "status": 200,
        "headers": [(b"content-type", b"application/json")],
    }
    await send(start)
    await send({"type": "http.response.body", "body": body})
    start["headers"].append((b"x-after-send", b"inner"))


async def call(app, request_id=None):
    headers = [(b"host", b"localhost")]
    if request_id is not None:
        headers.append((b"x-request-id", request_id.encode("ascii")))
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": headers,
    }
    original_scope = dict(scope)
    outgoing = []

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        outgoing.append(message)

    await app(scope, receive, send)
    return scope, original_scope, outgoing


if __name__ == "__main__":
    app = RequestIdMiddleware(application)
    scope, original_scope, outgoing = asyncio.run(call(app, "demo"))
    print(outgoing[0])
    print(outgoing[1])
    print("scope не изменился:", scope == original_scope)
    _, _, bez_id = asyncio.run(call(app))
    print(bez_id[1]["body"])  # сгенерированный uuid
