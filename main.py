from objects.book import Book


def echo(title: str, author_name: str, rating: str) -> None:
    print(f"{title.upper()} by {author_name.upper()} with rating {rating.strip()}!")


def main() -> None:
    books = [
        Book(id=1, title="The Doomed City", author="Arkady & Boris Strugatsky", rating=10),
        Book(id=2, title="The Settlement", author="Kir Bulychev", rating=10),
    ]

    for b in books:
        echo(b.title, b.author, b.rating)


if __name__ == "__main__":
    main()
