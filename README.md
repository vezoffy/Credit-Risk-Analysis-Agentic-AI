# CreditRiskAnalysisAgent

Prototype Agentic AI backend for credit risk analysis.

Quickstart

1. Create and activate a virtual environment (PowerShell):

```powershell
python -m venv .venv1; .\.venv1\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Create a `.env` with your `GOOGLE_API_KEY` if you plan to use the LLM features.

4. Run the server:

```powershell
python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

API Endpoints

- POST /analyze_credit — run full analysis (body: `{ "user_id": "user_1001" }`)
- GET /transactions/{user_id} — get generated transactions for a user
- GET /history — get in-memory analysis history

Notes

- This is a prototype. The LLM model integration requires `langchain-google-genai` and a valid `GOOGLE_API_KEY` in `.env`.
- `DUMMY_TRANSACTIONS` are generated in `dummytransactions.py` and served by the API.
