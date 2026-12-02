# Contributing

Issues and pull requests are welcome.

## Development

```bash
python -m unittest discover -v     # unit tests (no network, no server)
python skill/scripts/dashit.py build examples/superstore   # smoke build
ruff check .                       # lint (pip install ruff)
```

The live-mode API smoke test needs a running server:

```bash
python skill/scripts/dashit.py serve examples/product-status --port 8793 &
python tools/test_actions_api.py 8793
```

PRs against `main`. Keep the engine stdlib-only (Python ≥ 3.10, no pip
dependencies) — that constraint is the product.
