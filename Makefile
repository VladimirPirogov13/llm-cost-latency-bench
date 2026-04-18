.PHONY: install demo test lint fmt verify clean

PY ?= python3

install:
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -e ".[dev]"

demo:
	$(PY) -m examples.demo

test:
	$(PY) -m pytest

lint:
	ruff check src tests

fmt:
	ruff check --fix src tests
	ruff format src tests

verify: lint test
	@echo "✅ verify passed"

clean:
	rm -rf .pytest_cache .ruff_cache .coverage coverage.xml htmlcov build dist *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
