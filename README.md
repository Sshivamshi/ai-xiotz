# AI Security Analyst Modular

Cybersecurity analysis platform (FastAPI + React / TanStack SPA) for:
- AI summary generation
- Statistical infographics
- Risk prediction
- Forensic evidence chat over Elasticsearch data
- Entity Lens (cross-source entity profiles)
- ML Analytics (DBSCAN clustering + Isolation Forest)

## Run (development)

Backend API:

```bash
cd AI_Security_Analyst_Modular
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -U pip
pip install -r requirements.txt
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

Frontend (Vite + React, proxies `/api` and `/branding` to the API):

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

## Run (production)

Build the SPA, then serve it from FastAPI:

```bash
cd frontend
npm install
npm run build
cd ..
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000

Ubuntu 24.04 helper:

```bash
./scripts/ubuntu24_setup_and_run.sh
```

Optional session secret:

```bash
export XIOTZ_SESSION_SECRET='replace-with-a-long-random-string'
```

## Project Structure

- `frontend/` — Vite + React SPA (TanStack Router, Query, Table, Form)
- `backend/app.py` — FastAPI entry (auth, jobs, report, chat, entities, ML, PDF); serves `frontend/dist` in production
- `backend/services/` — ES fetch, AI, generate pipeline, forensic, ML, PDF
- `web/` — Legacy vanilla HTML/CSS/JS UI (fallback if SPA not built)
- `src/01_xIoTz_AI_Config.py` — Shared customers / QUERY_MAP / AI engines
- `src/03_xIoTz_AI_Summarizer.py` — Entity resolution service
- `src/04_xIoTz_Brand_Manager.py` — Brand assets
- `config/secrets.toml` — API keys and credentials (not committed)
- `branding/` — Brand assets and colors
- `output/` — Generated report artifacts

## Configuration

Copy the example and fill in values:

```bash
cp config/secrets.toml.example config/secrets.toml
```

Edit `config/secrets.toml`:

- `GEMINI_API_AI_Summary` — primary key for summary
- `GEMINI_API_Risk_Prediction` — primary key for risk prediction
- `GEMINI_API_Forensic_Chat` — primary key for forensic chat
- `GEMINI_API_POOL` — fallback key list
- `OLLAMA_API_KEY` — Ollama cloud
- Elasticsearch credentials under `[credentials]`

Temporary fallback: if `config/secrets.toml` is missing, the app still reads
legacy `.streamlit/secrets.toml` when present.

## Notes

- Generate jobs run in background threads; the SPA polls `/api/jobs/{id}` via TanStack Query.
- Inventory indexes skip time filters; vulnerabilities use a long detection window.
- Do not commit `config/secrets.toml` to version control.
- Parity checklist: [PARITY.md](PARITY.md)
