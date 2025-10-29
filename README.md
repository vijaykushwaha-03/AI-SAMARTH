# Samarth (Local + SQLite)

End-to-end local prototype: Q&A over India agri-climate data from curated data.gov.in datasets.

## Prerequisites
- Python 3.11+
- Windows PowerShell or Terminal

## Setup
```bash
# in project root
python -m venv .venv
. .venv\Scripts\activate
pip install -r requirements.txt
# Set environment
# PowerShell: setx GEMINI_API_KEY "<your_key>"
```

## Runbook
1) Initialize DB
```bash
python -m app.db.init_db
```
2) Ingest CKAN allowlisted datasets (CSV → data/raw)
```bash
python -m app.ingest.catalog_sync
```
3) Normalize and load to SQLite
```bash
python -m app.etl.normalize
```
4) Start UI
```bash
streamlit run app/ui/streamlit_app.py
```

## Notes
- SQLite path: `data/db/samarth.db`
- Raw downloads: `data/raw/`
- Configure keys via environment vars: `GEMINI_API_KEY` (required), `DATA_GOV_API_KEY` (optional).
- This MVP uses simple heuristics; refine schemas and mappings as datasets stabilize.
"# AI-SAMARTH" 
