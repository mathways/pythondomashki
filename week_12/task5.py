"""Задача 5. Сервис с WSGI и ASGI. Переписать handle и оба приложения."""

import asyncio
import io
import json


class TaskStore:
    def __init__(self):
        self.tasks = {}

    def all(self):
        return list(self.tasks.values())

    def create(self, payload):
        title = payload.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Поле title должно быть непустой строкой")
        task_id = max(self.tasks, default=0) + 1
        self.tasks[task_id] = {"id": task_id, "title": title.strip()}
        return self.tasks[task_id]


def handle(store, method, path, payload):
    if path == "/health":
        if method != "GET":
            return 405, {"error": "Используйте GET"}
        return 200, {"status": "ok"}
    if path == "/tasks":
        if method == "GET":
            return 200, {"tasks": store.all()}
        if method == "POST":
            return 201, store.create(payload)  # ValueError отсюда ловят адаптеры
        return 405, {"error": "Используйте GET или POST"}
    return 404, {"error": "Маршрут не найден"}


def read_wsgi_json(environ):
    try:
        length = int(environ.get("CONTENT_LENGTH", "") or "0")
    except ValueError as error:
        raise ValueError("Некорректный Content-Length") from error
    if length <= 0:
        raise ValueError("Ожидалось непустое тело JSON")
    body = environ["wsgi.input"].read(length)
    if len(body) != length:
        raise ValueError("Неполное тело запроса")
    return decode_json_object(body)


def decode_json_object(body):
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Некорректный JSON") from error
    if not isinstance(payload, dict):
        raise ValueError("JSON должен содержать объект")
    return payload


def wsgi_application(store):
    def application(environ, start_response):
        metod = environ["REQUEST_METHOD"]
        try:
            gruz = read_wsgi_json(environ) if metod == "POST" else None
            status, payload = handle(store, metod, environ["PATH_INFO"], gruz)
        except ValueError as error:
            status, payload = 400, {"error": str(error)}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        start_response(
            f"{status} {STATUS_PHRASES[status]}",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ],
        )
        return [body]

    return application


async def read_asgi_json(receive):
    chunks = []
    while True:
        message = await receive()
        if message["type"] == "http.disconnect":
            raise ConnectionError("Клиент разорвал соединение")
        if message["type"] != "http.request":
            raise RuntimeError("Ожидалось http.request")
        chunks.append(message.get("body", b""))
        if not message.get("more_body", False):
            break
    return decode_json_object(b"".join(chunks))


async def send_asgi_json(send, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [
                (b"content-type", b"application/json; charset=utf-8"),
                (b"content-length", str(len(body)).encode("ascii")),
            ],
        }
    )
    await send({"type": "http.response.body", "body": body})


def asgi_application(store):
    async def application(scope, receive, send):
        metod = scope["method"]
        try:
            gruz = await read_asgi_json(receive) if metod == "POST" else None
            status, payload = handle(store, metod, scope["path"], gruz)
        except ValueError as error:
            status, payload = 400, {"error": str(error)}
        await send_asgi_json(send, status, payload)

    return application


STATUS_PHRASES = {
    200: "OK",
    201: "Created",
    400: "Bad Request",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error",
}


def call_wsgi(app, method, path, payload=None):
    body = b""
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    environ = {
        "REQUEST_METHOD": method,
        "SCRIPT_NAME": "",
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "80",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": "application/json",
        "wsgi.version": (1, 0),
        "wsgi.url_scheme": "http",
        "wsgi.input": io.BytesIO(body),
        "wsgi.errors": io.StringIO(),
        "wsgi.multithread": False,
        "wsgi.multiprocess": False,
        "wsgi.run_once": False,
    }
    captured = {}

    def start_response(status, headers, exc_info=None):
        captured["status"] = int(status.split()[0])
        captured["headers"] = headers
        return lambda data: None

    result = app(environ, start_response)
    try:
        response_body = b"".join(result)
    finally:
        if hasattr(result, "close"):
            result.close()
    return captured["status"], json.loads(response_body)


async def call_asgi(app, method, path, payload=None):
    body = b""
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    midpoint = len(body) // 2
    chunks = [body[:midpoint], body[midpoint:]] if body else [b""]
    incoming = [
        {
            "type": "http.request",
            "body": chunk,
            "more_body": index < len(chunks) - 1,
        }
        for index, chunk in enumerate(chunks)
    ]
    outgoing = []

    async def receive():
        if incoming:
            return incoming.pop(0)
        return {"type": "http.disconnect"}

    async def send(message):
        outgoing.append(message)

    scope = {
        "type": "http",
        "method": method,
        "path": path,
        "headers": [],
    }
    await app(scope, receive, send)
    response_body = b"".join(
        message.get("body", b"")
        for message in outgoing
        if message["type"] == "http.response.body"
    )
    return outgoing[0]["status"], json.loads(response_body)


if __name__ == "__main__":
    wsgi_store = TaskStore()
    wsgi_app = wsgi_application(wsgi_store)
    print(call_wsgi(wsgi_app, "GET", "/health"))
    print(call_wsgi(wsgi_app, "POST", "/tasks", {"title": "WSGI"}))
    print(call_wsgi(wsgi_app, "GET", "/tasks"))

    asgi_store = TaskStore()
    asgi_app = asgi_application(asgi_store)
    print(asyncio.run(call_asgi(asgi_app, "GET", "/health")))
    print(asyncio.run(call_asgi(asgi_app, "POST", "/tasks", {"title": "ASGI"})))
    print(asyncio.run(call_asgi(asgi_app, "GET", "/tasks")))

    # одна и та же последовательность — одинаковые ответы у обоих адаптеров
    stsenariy = [
        ("GET", "/health", None), ("DELETE", "/health", None),
        ("POST", "/tasks", {"title": "  раз  "}), ("POST", "/tasks", {"title": ""}),
        ("PUT", "/tasks", None), ("GET", "/tasks", None), ("GET", "/nope", None),
    ]
    w, a = wsgi_application(TaskStore()), asgi_application(TaskStore())
    sovpalo = all(
        call_wsgi(w, m, p, d) == asyncio.run(call_asgi(a, m, p, d)) for m, p, d in stsenariy
    )
    print("WSGI == ASGI:", sovpalo)
