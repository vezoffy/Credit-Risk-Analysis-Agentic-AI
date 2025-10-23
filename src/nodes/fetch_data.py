"""
Node for fetching initial credit data.
"""
from src.state import CreditAnalysisState
from src.tools import fetch_credit_data

def fetch_data_node(state: CreditAnalysisState) -> CreditAnalysisState:
    """
    Fetches the user's credit data using the user_id from the state.
    
    Args:
        state: The current graph state.
    
    Returns:
        The updated state with credit data or an error.
    """
    print("---NODE: Fetching Credit Data---")
    user_id = state["user_id"]
    
    try:
        data = fetch_credit_data(user_id)
        
        if data.get("cibil_score") is None:
            state["errors"].append(f"Could not retrieve CIBIL data for user: {user_id}. User might not exist in dummy data.")
        else:
            state["cibil_score"] = data["cibil_score"]
            state["credit_history"] = data["credit_history"]
            state["financial_behavior"] = data["financial_behavior"]
            
    except Exception as e:
        state["errors"].append(f"An unexpected error occurred in fetch_data_node: {e}")

    return state
