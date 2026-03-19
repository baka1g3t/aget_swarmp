# aget_swarmp

Lightweight agent orchestration toolkit with optional Google API integration.

## Project structure

- `VA/`: main Python service
- `VA/src/`: core modules (`config.py`, `crew.py`, `llm.py`, `tools.py`)
- `VA/app.py`: app entrypoint

## Quick start

1. Copy and edit `VA/.env`:
   - `GOOGLE_API_KEY=...`
2. Create venv and install dependencies:
   - `cd VA`
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -r requirements.txt`
3. Run app:
   - `python app.py`

## Notes

- Add any sensitive keys to `.env`, excluded from git with `.gitignore`.
- This repository currently uses a minimal README; feel free to extend with detailed usage, architecture, and contribution docs.
