# SignalMine X

Research-grade, evidence-grounded customer intelligence for founders.

## Quickstart

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python -m compileall -q src
pytest -q tests/test_schemas.py
```

## Offline synthetic demo

```powershell
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open http://127.0.0.1:8501, select **Load 24-record synthetic demo**, confirm the
processing consent checkbox, and run deterministic analysis. No Gemini API key,
network access, paid model, or public search is required for the demo.

Supported uploads: `.csv`, `.jsonl`, `.json`, `.txt`, and `.md`. CSV and JSONL
imports require `record_id` and `feedback_text`; malformed rows are reported
without silent discard. The demo pack is fictional and must not be presented as
real market demand.

The synthetic/offline workflow does not require a Gemini API key. Live Gemini
mode will be optional and limited to configured Google AI Studio Free Tier
models. Model availability and project-level Free Tier eligibility must be
verified in the user's own Google AI Studio project.
