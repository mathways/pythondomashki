"""Задача 5. Учебные Future, Task и цикл. Пример менять не нужно. Реализовать классы."""

from collections import deque


class MiniFuture:
    def __init__(self):
        self._done = False
        self._result = None
        self._exception = None
        self._callbacks = []

    def done(self):
        return self._done

    def result(self):
        if not self._done:
            raise RuntimeError("ещё не готово, подождите, пельмени варятся")
        if self._exception is not None:
            raise self._exception
        return self._result

    def exception(self):
        return self._exception

    def _finish(self):
        self._done = True
        zvonki, self._callbacks = self._callbacks, []
        for zvonok in zvonki:
            zvonok(self)

    def set_result(self, value):
        if self._done:
            raise RuntimeError("future уже завершён")
        self._result = value
        self._finish()

    def set_exception(self, exception):
        if self._done:
            raise RuntimeError("future уже завершён")
        self._exception = exception
        self._finish()

    def add_done_callback(self, callback):
        if self._done:
            callback(self)  # опоздавшим звоним сразу
        else:
            self._callbacks.append(callback)

    def __await__(self):
        if not self._done:
            yield self  # отдаём себя наверх — задача повесит на нас колбэк
        return self.result()


class MiniLoop:
    def __init__(self):
        self._ready = deque()

    def call_soon(self, callback, *args):
        self._ready.append(lambda: callback(*args))

    def run_until_complete(self, task):
        while not task.done.done():
            if not self._ready:
                raise RuntimeError("делать нечего, а задача не готова — дедлок")
            callback = self._ready.popleft()
            callback()
        return task.done.result()


class MiniTask:
    def __init__(self, coroutine, loop):
        self._shagatel = coroutine.__await__()
        self._loop = loop
        self.done = MiniFuture()
        loop.call_soon(self._step, None, None)

    def _step(self, value, exc):
        try:
            if exc is not None:
                ozhidaemoe = self._shagatel.throw(exc)
            else:
                ozhidaemoe = self._shagatel.send(value)
        except StopIteration as stop:
            self.done.set_result(stop.value)
        except Exception as oshibka:
            self.done.set_exception(oshibka)
        else:
            # корутина отдала future — проснёмся, когда он будет готов
            ozhidaemoe.add_done_callback(self._wakeup)

    def _wakeup(self, future):
        if future.exception() is not None:
            self._loop.call_soon(self._step, None, future.exception())
        else:
            self._loop.call_soon(self._step, future.result(), None)

    def __await__(self):
        return self.done.__await__()


async def child(loop):
    future = MiniFuture()
    loop.call_soon(future.set_result, 20)
    value = await future
    return value + 1


async def main(loop):
    task = MiniTask(child(loop), loop)
    return await task


if __name__ == "__main__":
    future = MiniFuture()
    future.set_result(21)
    print(future.result())

    loop = MiniLoop()
    print(loop.run_until_complete(MiniTask(main(loop), loop)))  # 21

    async def lomaka(loop):
        f = MiniFuture()
        loop.call_soon(f.set_exception, ValueError("бах"))
        return await f

    try:
        loop.run_until_complete(MiniTask(lomaka(loop), loop))
    except ValueError as e:
        print("ошибка доехала:", e)
