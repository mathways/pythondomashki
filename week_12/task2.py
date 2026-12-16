"""Задача 2. JSON в WSGI. Остальной код менять не нужно. Переписать read_json."""

import io
import json

TASKS = {}


def read_json(environ):
    syraya_dlina = environ.get("CONTENT_LENGTH") or "0"
    try:
        dlina = int(syraya_dlina)
    except ValueError as error:
        raise ValueError("Некорректный Content-Length") from error
    if dlina <= 0:
        raise ValueError("Ожидалось непустое тело JSON")
    baity = environ["wsgi.input"].read(dlina)
    if len(baity) < dlina:
        raise ValueError("Тело запроса обрывается раньше Content-Length")
    try:
        obyekt = json.loads(baity.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Некорректный JSON") from error
    if not isinstance(obyekt, dict):
        raise ValueError("JSON должен содержать объект")
    return obyekt


def json_response(start_response, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(
        status,
        [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ],
    )
    return [body]


def create_task(payload):
    title = payload.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Поле title должно быть непустой строкой")
    task_id = max(TASKS, default=0) + 1
    TASKS[task_id] = {"id": task_id, "title": title.strip()}
    return TASKS[task_id]


def application(environ, start_response):
    try:
        if environ["PATH_INFO"] != "/tasks" or environ["REQUEST_METHOD"] != "POST":
            return json_response(start_response, "404 Not Found", {"error": "Не найдено"})
        task = create_task(read_json(environ))
        return json_response(start_response, "201 Created", task)
    except ValueError as error:
        return json_response(start_response, "400 Bad Request", {"error": str(error)})


def call(app, body):
    environ = {
        "REQUEST_METHOD": "POST",
        "SCRIPT_NAME": "",
        "PATH_INFO": "/tasks",
        "QUERY_STRING": "",
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "80",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "CONTENT_TYPE": "application/json",
        "CONTENT_LENGTH": str(len(body)),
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
        captured["status"] = status
        captured["headers"] = headers
        return lambda data: None

    result = app(environ, start_response)
    try:
        response_body = b"".join(result)
    finally:
        if hasattr(result, "close"):
            result.close()
    return captured["status"], response_body


if __name__ == "__main__":
    for body in (
        '{"title": "  Первая задача  "}'.encode("utf-8"),
        b"{bad",
        b"[]",
        b'{"title": ""}',
    ):
        status, response_body = call(application, body)
        print(status, response_body.decode("utf-8"))
