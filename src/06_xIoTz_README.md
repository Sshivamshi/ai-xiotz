# xIoTz AI Security Analyst — Modular Notes

Shared backend modules used by the FastAPI + HTML/CSS/JS app.

## Project Structure

```
AI_Security_Analyst_Modular/
├── backend/                 # FastAPI app + services
├── web/                     # HTML/CSS/JS UI
├── src/
│   ├── 01_xIoTz_AI_Config.py
│   ├── 03_xIoTz_AI_Summarizer.py
│   ├── 04_xIoTz_Brand_Manager.py
│   ├── 05_xIoTz_RAG.py
│   ├── 08_xIoTz_customer_mapping.json
│   └── entity_viewer.py     # Legacy standalone Entity Lens (optional)
├── config/
│   ├── secrets.toml         # Local secrets (not committed)
│   └── secrets.toml.example
├── branding/
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
cp config/secrets.toml.example config/secrets.toml
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

## Security

Never commit `config/secrets.toml`.
