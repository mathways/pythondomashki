"""Задача 5. Реестр обработчиков."""

from typing import Any, Callable, TypeVar

TModel = TypeVar("TModel", bound="Model")


class Model:
    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.name!r})"


class User(Model):
    pass


class Registry:
    """Реестр обработчиков по классам моделей."""

    def __init__(self) -> None:
        # TModel живёт только внутри register, так что в словаре жертвуем
        # точностью: ключ — любой класс, обработчик принимает Any
        self._handlers: dict[type, list[Callable[[Any], None]]] = {}

    def register(self, model_cls: type[TModel], handler: Callable[[TModel], None]) -> None:
        """Вешает обработчик на класс; повторная регистрация не затирает."""
        self._handlers.setdefault(model_cls, []).append(handler)

    def dispatch(self, obj: Model) -> None:
        for klassik in type(obj).__mro__:  # от производного к базовому
            for obrabotchik in self._handlers.get(klassik, []):
                obrabotchik(obj)


if __name__ == "__main__":
    registry = Registry()

    def on_model(model: Model) -> None:
        print("model:", model.name)

    def on_user(user: User) -> None:
        print("user:", user.name)

    registry.register(Model, on_model)
    registry.register(User, on_user)
    registry.register(User, on_model)  # контравариантность: Model-обработчик подходит и для User
    registry.dispatch(User("Аня"))      # user: Аня, model: Аня, затем model: Аня
