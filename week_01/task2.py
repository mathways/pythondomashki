"""Задача 2. Равенство и хеш."""


class Book:
    """Книга. Тождество определяется по isbn, название не учитывается."""

    def __init__(self, isbn: str, title: str) -> None:
        self.isbn = isbn
        self.title = title

    def __repr__(self) -> str:
        return f"Book({self.isbn!r}, {self.title!r})"

    def __eq__(self, drugaya: object) -> bool:
        if not isinstance(drugaya, Book):
            # NotImplemented — «не умею», Python попробует с другой стороны
            # и в итоге сам скажет False
            return NotImplemented
        return self.isbn == drugaya.isbn

    def __hash__(self) -> int:
        # равные объекты обязаны иметь равный хеш, поэтому только isbn
        return hash(self.isbn)


if __name__ == "__main__":
    voina = Book("978-5-17", "Война и мир")
    voina_2 = Book("978-5-17", "ВОЙНА И МИР (подарочное)")
    print(voina == voina_2, len({voina, voina_2}))
    polka = {voina: "третья полка"}
    print(polka[voina_2], voina == "978-5-17")
