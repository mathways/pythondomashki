"""Задача 1. WSGI-ответы. Функцию call() менять не нужно. Переписать application."""

import io
import json


def application(environ, start_response):
    if environ.get("REQUEST_METHOD") == "GET" and environ.get("PATH_INFO") == "/health":
        statusik, posylka = "200 OK", {"status": "ok"}
    else:
        statusik, posylka = "404 Not Found", {"error": "Маршрут не найден"}
    body = json.dumps(posylka, ensure_ascii=False).encode("utf-8")
    # длина считается от байтов, а не от символов: кириллица по 2 байта
    start_response(
        statusik,
        [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ],
    )
    return [body]


def call(app, path):
    environ = {
        "REQUEST_METHOD": "GET",
        "SCRIPT_NAME": "",
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "80",
        "SERVER_PROTOCOL": "HTTP/1.1",
        "CONTENT_LENGTH": "0",
        "wsgi.version": (1, 0),
        "wsgi.url_scheme": "http",
        "wsgi.input": io.BytesIO(b""),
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
        body = b"".join(result)
    finally:
        if hasattr(result, "close"):
            result.close()
    return captured["status"], dict(captured["headers"]), body


if __name__ == "__main__":
    for path in ("/health", "/missing"):
        status, headers, body = call(application, path)
        print(status, headers["Content-Length"], body.decode("utf-8"))
