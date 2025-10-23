"""
Node for checking for anomalies in the user's credit profile.
"""
from src.state import CreditAnalysisState
from src.tools import check_for_anomalies

def anomaly_detection_node(state: CreditAnalysisState) -> CreditAnalysisState:
    """
    Checks for anomalies in the user's credit data.
    
    Args:
        state: The current graph state.
    
    Returns:
        The updated state with anomaly detection results.
    """
    print("---NODE: Checking for Anomalies---")
    
    if state.get("cibil_score") is None:
        state["errors"].append("Skipping anomaly detection: CIBIL score not available.")
        state["anomaly_detected"] = False
        state["anomaly_details"] = "Anomaly detection skipped due to missing data."
        return state

    try:
        result = check_for_anomalies(
            state["user_id"], 
            state["credit_history"], 
            state["financial_behavior"]
        )
        state["anomaly_detected"] = result["anomaly_detected"]
        state["anomaly_details"] = result["anomaly_details"]
    except Exception as e:
        state["errors"].append(f"An unexpected error occurred in anomaly_detection_node: {e}")
        state["anomaly_detected"] = False
        state["anomaly_details"] = "An error occurred during anomaly detection."

    return state
