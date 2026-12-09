# finexplorer: daily crypto explainer Shorts

- `content/bank.py` + `content/extra.py`: 30 scripts (one per day), each line paired with an animated visual.
- `data/finexplorer_Google_Sheet.xlsx`: import into Google Sheets; after that the Sheet is the source of truth.
- `engine/fx.py`: renderer (1080x1920, 30 fps, 90-120 s), charts/diagrams library, QC. Voice: Kokoro (offline, free).
- `tools/run_daily.py`: what GitHub Actions runs. `apps_script/`: Sheet backend, YouTube upload, mobile app page.
- Setup: `SETUP.md`. Secrets: GitHub `APPS_SCRIPT_URL`, `APPS_SCRIPT_KEY`; Sheet Settings for YouTube login.

Local preview: `python3 -m engine.fx --id FX-001`
