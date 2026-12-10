# AI Encounter Insights

Backend API that adds AI capabilities to structured encounter data: summarisation,
key-finding extraction, and missing-field checks. Built for the Python Software
Engineer JD: Python, FastAPI, SQL, APIs, AI technologies, GCP-ready.

## What it does
- `POST /encounters` — store a structured encounter (same schema as the PDF API)
- `GET /encounters/{id}` — get one encounter as JSON
- `POST /encounters/{id}/summarize` — AI summary: plain-language summary, key findings, follow-ups, missing fields
- `POST /encounters/{id}/extract` — structured extraction: diagnosis, medications, vitals as JSON
- `GET /health` — health check, including which AI mode is active (`gemini` or `offline`)

## AI modes
- **Gemini (live):** set `GOOGLE_API_KEY` (or `GEMINI_API_KEY`). Uses Gemini 2.0 Flash
  via `google-generativeai` to summarise the encounter. No key is stored in the repo.
- **Offline (default, no key needed):** a deterministic, rule-based summariser runs
  locally so the API and tests work with no credentials. The response is labelled
  `mode: "offline"` so a caller can tell it is not an LLM call.

## Stack
Python 3.11, FastAPI, SQLAlchemy, SQLite (default) / PostgreSQL via `DATABASE_URL`,
Pydantic, google-generativeai (optional), pytest + httpx. GCP-ready: Dockerfile + Cloud Build + Cloud Run.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional: add GOOGLE_API_KEY for live Gemini mode
uvicorn app.main:app --reload --port 8001
# open http://127.0.0.1:8001/docs
```

## Try it (offline mode, no key)
```bash
curl -X POST http://127.0.0.1:8001/encounters -H "Content-Type: application/json" -d '{
  "patient_name": "Alex Morgan", "patient_id": "P-1001",
  "date_of_birth": "1985-04-12", "encounter_date": "2026-12-10",
  "provider": "Dr. Priya Rao", "diagnosis": "Type 2 diabetes - follow-up",
  "medications": ["Metformin 500mg"], "vitals": {"bp": "128/82", "hr": 72},
  "notes": "Stable. Continue current medication. Recheck HbA1c in 3 months."
}'
curl -X POST http://127.0.0.1:8001/encounters/1/summarize
```

## Tests
```bash
pytest -q
```

## Deploy to GCP Cloud Run
```bash
bash deploy-gcp.sh my-gcp-project us-central1
# Set GOOGLE_API_KEY as a Secret Manager secret in Cloud Run for live Gemini mode.
# Without it the service still runs in offline mode.
```

## Demo data
All data is synthetic. Do not send real PHI to this demo, and do not send real
patient data to an LLM without your organisation's approval.
