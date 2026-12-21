# Repository guidelines

- Use uv and the project-local `.venv`. Run `uv sync --locked` from the repository root. Manage dependencies with `uv add` or `uv add --dev` and keep `uv.lock` in sync.
- Always format Python with `uv run black .`. Verify with `uv run black --check .`.
- Write pytest tests in `tests/` and run `uv run pytest`. Use temporary directories for generated test files.
- Keep dashboard markup in `templates/dashboard.html`. Pass data from `build_dashboard.py`, use Jinja2 autoescaping and `tojson` for script data, and reserve `safe` for trusted Plotly output.
- Run `uv run python build_dashboard.py` to regenerate the standalone dashboard and JSON reports. Keep the dashboard usable offline.
