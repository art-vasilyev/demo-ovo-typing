run:
	uv run python main.py

stubgen:
	uv run python stubgen.py

lint:
	uv run ruff check .
	uv run mypy .

