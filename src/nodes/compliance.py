"""
Node for generating a compliance summary.
"""
from src.state import CreditAnalysisState
from src.tools import generate_compliance_summary

def compliance_node(state: CreditAnalysisState) -> CreditAnalysisState:
    """
    Generates a compliance summary for the credit decision.
    
    Args:
        state: The current graph state.
    
    Returns:
        The updated state with the compliance summary.
    """
    print("---NODE: Generating Compliance Summary---")

    if state.get("credit_worthiness") is None:
        state["errors"].append("Skipping compliance summary: Creditworthiness not determined.")
        state["compliance_summary"] = "Compliance check skipped due to missing credit decision."
        return state

    try:
        summary = generate_compliance_summary(state["credit_worthiness"], state["user_id"])
        state["compliance_summary"] = summary
    except Exception as e:
        state["errors"].append(f"An unexpected error occurred in compliance_node: {e}")
        state["compliance_summary"] = "An error occurred during compliance summary generation."

    return state
