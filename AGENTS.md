# AGENTS.md
## Project state
- Sources exist: `logic.py` (pure domain logic: 36-city catalog, overlap math, clock formatting), `test_logic.py` (acceptance tests T1–T10), `app.py` (Streamlit UI per SPEC §2), `test_app.py` (AppTest: zero-overlap warning), `SPEC.md`, `ui-design.jpg`.
- **`SPEC.md` is the approved requirements doc** for the Borderless Meeting Planner (features, data structures, semantics, acceptance tests T1–   T12). Implement against it; `ui-design.jpg` is the layout mockup (its numbers are placeholders, SPEC wins on semantics).
- Intended stack (from installed packages): Python 3.13 + Streamlit (`streamlit`, `altair`, `pydeck`, `pandas`, `numpy`, `pyarrow`) with `uvicorn`/`starlette` available for an ASGI service. Tests use `pytest`.

## Environment (Windows)
- Venv: `.venv/`, Python 3.13.7. Activate with `.venv\Scripts\Activate.ps1`, or invoke tools directly, e.g. `.venv\Scripts\python.exe`, `.venv\Scripts\pytest.exe`, `.venv\Scripts\streamlit.exe`.
- Packages are installed but there is no `requirements.txt`/lockfile. If you add a dependency, also create `requirements.txt` so the env is reproducible.

## Commands
- Run the app: `.venv\Scripts\streamlit run app.py`
- Tests: `.venv\Scripts\pytest` (all logic tests live at repo root in `test_logic.py`; run the whole suite — pytest skips `.venv/` by default).
- No lint, format, or typecheck tooling is configured (no ruff/black/mypy/pre-commit). Do not guess such commands — add and configure tooling first if the task needs it.

## Conventions
- Prefer editing/creating files at the repo root; ignore everything under `.venv/` (generated, never edit or commit if git is initialized).
- When creating the first real entrypoint, document the exact run command here.
