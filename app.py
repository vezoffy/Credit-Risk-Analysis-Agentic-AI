# app.py

import os
from datetime import datetime
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables early so modules that check them at import time
# (like `agent_workflow` which requires GOOGLE_API_KEY) will see them.
load_dotenv()

# Import the LangGraph application and state definition after loading env
from src.state import CreditAnalysisState
from src.graph import credit_analysis_app

app = FastAPI(
    title="CreditWise AI Backend",
    description="Agentic AI for Credit Risk Analysis",
    version="1.0.0"
)

# --- In-memory storage for analysis history (for prototype) ---
# In a real application, this would be a database (PostgreSQL, MongoDB, etc.)
ANALYSIS_HISTORY: List[Dict[str, Any]] = []

# --- Pydantic Models for Request/Response ---
class AnalysisRequest(BaseModel):
    user_id: str

class CreditAnalysisResult(BaseModel):
    user_id: str
    timestamp: str
    cibil_score: int | None
    credit_worthiness: str | None
    explanation: str | None
    improvement_tips: List[str] | None
    anomaly_detected: bool | None
    anomaly_details: str | None
    stress_test_scenario: str | None
    stress_test_results: Dict[str, Any] | None
    compliance_summary: str | None
    errors: List[str] | None

class HistoryResponse(BaseModel):
    history: List[CreditAnalysisResult]


# --- API Endpoints ---

@app.post("/analyze_credit", response_model=CreditAnalysisResult)
async def analyze_credit_risk(request: AnalysisRequest):
    """
    Triggers the Agentic AI to perform a comprehensive credit risk analysis
    for the given user ID.
    """
    user_id = request.user_id
    print(f"Received request to analyze credit for user_id: {user_id}")

    initial_state: CreditAnalysisState = {
        "user_id": user_id,
        "timestamp": datetime.now().isoformat(),
        "cibil_score": None,
        "credit_history": [],
        "financial_behavior": {},
        "credit_worthiness": None,
        "explanation": None,
        "improvement_tips": [],
        "anomaly_detected": None,
        "anomaly_details": None,
        "stress_test_scenario": None,
        "stress_test_results": {},
        "compliance_summary": None,
        "errors": []
    }

    try:
        # Run the LangGraph application. Collect the most recent state yielded
        # by the graph. The astream yields dicts mapping node names to outputs;
        # capture the last node value (this mirrors the sync `stream` usage in
        # `main.py`). Relying on a special "__end__" key can miss the final
        # compiled output for some runtimes.
        final_state: CreditAnalysisState = {}
        async for s in credit_analysis_app.astream(initial_state):
            # Each yielded item is a mapping of node -> state; keep the last one
            for _, value in s.items():
                final_state = value

        # Store the result in history (for prototype)
        # Ensure final_state is a dict we can safely read from
        if not isinstance(final_state, dict):
            final_state = {}

        # Convert CreditAnalysisState (TypedDict) to dict for storage
        result_for_history = final_state.copy()
        ANALYSIS_HISTORY.append(result_for_history)

        # Build a safe response object with defaults for any missing fields so
        # Pydantic doesn't raise required-field validation errors.
        safe_response = {
            "user_id": final_state.get("user_id", user_id),
            "timestamp": final_state.get("timestamp", datetime.now().isoformat()),
            "cibil_score": final_state.get("cibil_score", None),
            "credit_worthiness": final_state.get("credit_worthiness", None),
            "explanation": final_state.get("explanation", None),
            "improvement_tips": final_state.get("improvement_tips", []) or [],
            "anomaly_detected": final_state.get("anomaly_detected", None),
            "anomaly_details": final_state.get("anomaly_details", None),
            "stress_test_scenario": final_state.get("stress_test_scenario", None),
            "stress_test_results": final_state.get("stress_test_results", {}) or {},
            "compliance_summary": final_state.get("compliance_summary", None),
            "errors": final_state.get("errors", []) or []
        }

        # If the workflow didn't produce meaningful output, add an error to the
        # response so callers see what happened.
        if not result_for_history:
            safe_response["errors"].append("Workflow did not produce a final state.")

        # Return the final state as a Pydantic model (now safe)
        return CreditAnalysisResult(**safe_response)

    except Exception as e:
        print(f"Error during credit analysis for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error during analysis: {str(e)}")


@app.get("/history", response_model=HistoryResponse)
async def get_analysis_history():
    """
    Retrieves the history of all performed credit risk analyses.
    """
    return {"history": ANALYSIS_HISTORY}

@app.get("/")
async def root():
    return {"message": "CreditWise AI Backend is running!"}

# You can run this file using `uvicorn app:app --reload`
# Make sure to install uvicorn: `pip install "uvicorn[standard]"`


if __name__ == "__main__":
    # Convenience: allow starting the server with `python app.py`.
    # Recommended: use the uvicorn CLI (shown above) for development with reload.
    try:
        import uvicorn

        # Run the ASGI server. Using host 127.0.0.1 to avoid binding to public interfaces by default.
        uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
    except Exception as e:
        # Provide a helpful error message if uvicorn is not available or fails to start.
        print("Failed to start server via uvicorn. Try installing it with: pip install \"uvicorn[standard]\"")
        print(f"Error details: {e}")