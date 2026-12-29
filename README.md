# Ticket Triage Workflow
![Tests](https://github.com/hajirashafaq-hanabi/ticket-triage-workflow/actions/workflows/pytest.yml/badge.svg)
[![Tests](https://github.com/hajirashafaq-hanabi/ticket-triage-workflow/actions/workflows/pytest.yml/badge.svg)](https://github.com/hajirashafaq-hanabi/ticket-triage-workflow/actions/workflows/pytest.yml)

FastAPI + SQLite + Gemini ticket triage service with a Tailwind dashboard (static/index.html).

## Run locally

```powershell
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY="your_api_key"
python -m uvicorn main:app --reload
```
