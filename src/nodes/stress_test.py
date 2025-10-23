"""
Node for performing a stress test on the user's credit profile.
"""
from src.state import CreditAnalysisState
from src.tools import simulate_stress_scenario
from src.dummydata import DUMMY_STRESS_SCENARIOS

def stress_test_node(state: CreditAnalysisState) -> CreditAnalysisState:
    """
    Performs a stress test on the user's credit profile against a predefined scenario.
    
    Args:
        state: The current graph state.
    
    Returns:
        The updated state with stress test results.
    """
    print("---NODE: Performing Stress Test---")

    if state.get("cibil_score") is None:
        state["errors"].append("Skipping stress test: CIBIL score not available.")
        state["stress_test_scenario"] = "N/A"
        state["stress_test_results"] = {"message": "Stress test skipped due to missing data."}
        return state

    try:
        # For prototype, we'll pick a static scenario. In a real app, this could be dynamic.
        scenario_key = "economic_recession"
        
        results = simulate_stress_scenario(state["user_id"], state["cibil_score"], scenario_key)
        
        state["stress_test_scenario"] = DUMMY_STRESS_SCENARIOS.get(scenario_key, {}).get("description", scenario_key)
        state["stress_test_results"] = results

    except Exception as e:
        state["errors"].append(f"An unexpected error occurred in stress_test_node: {e}")
        state["stress_test_scenario"] = "Error"
        state["stress_test_results"] = {"message": "An error occurred during the stress test."}

    return state
