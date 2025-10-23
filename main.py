"""
Main entry point for running the Credit Risk Analysis Agent.
"""
from dotenv import load_dotenv
# Load environment variables from .env file at the very beginning
load_dotenv()

from datetime import datetime
from src.state import CreditAnalysisState
from src.graph import credit_analysis_app

def run_analysis(user_id: str):
    """
    Initializes and runs the credit analysis workflow for a given user.
    
    Args:
        user_id: The ID of the user to analyze.
    """
    print(f"--- Running Analysis for User: {user_id} ---")
    
    initial_state = CreditAnalysisState(
        user_id=user_id, 
        timestamp=datetime.now().isoformat(), 
        errors=[],
        # Initialize all other fields to None
        cibil_score=None,
        credit_history=None,
        financial_behavior=None,
        credit_worthiness=None,
        explanation=None,
        improvement_tips=None,
        anomaly_detected=None,
        anomaly_details=None,
        stress_test_scenario=None,
        stress_test_results=None,
        compliance_summary=None
    )
    
    final_state = None
    # The `stream` method executes the graph and yields the state at each step
    for s in credit_analysis_app.stream(initial_state):
        # The output of a stream is a dictionary where keys are node names
        for key, value in s.items():
            print(f"Finished node: {key}")
            final_state = value # Capture the most recent state
    
    return final_state

def print_results(final_state: CreditAnalysisState):
    """
    Prints a formatted summary of the final analysis results.
    """
    if not final_state:
        print("Analysis could not be completed.")
        return

    user_id = final_state.get('user_id', 'N/A')
    print("\n" + "="*80)
    print(f"FINAL ANALYSIS RESULT (User {user_id})")
    print("="*80)
    print(f"Creditworthiness: {final_state.get('credit_worthiness', 'N/A').upper()}")
    print(f"CIBIL Score: {final_state.get('cibil_score', 'N/A')}")
    print(f"\nExplanation:\n{final_state.get('explanation', 'N/A')}")
    print(f"\nImprovement Tips:")
    tips = final_state.get('improvement_tips', ['None'])
    for tip in tips:
        print(f"  • {tip}")
    print(f"\nAnomaly Detected: {final_state.get('anomaly_detected', 'N/A')}")
    print(f"Anomaly Details: {final_state.get('anomaly_details', 'N/A')}")
    print(f"\nStress Test Scenario: {final_state.get('stress_test_scenario', 'N/A')}")
    print(f"Stress Test Results: {final_state.get('stress_test_results', 'N/A')}")
    print(f"\nCompliance Summary:\n{final_state.get('compliance_summary', 'N/A')}")
    
    if final_state.get('errors'):
        print("\n--- ERRORS ---")
        for error in final_state.get('errors', []):
            print(f"- {error}")
    print("="*80 + "\n")

if __name__ == "__main__":
    # Example users from the dummy data
    test_users = ["user_1001", "user_1002", "user_1004", "user_9999"] # Good, Poor, Anomaly, Non-existent
    
    for user in test_users:
        results = run_analysis(user)
        print_results(results)
