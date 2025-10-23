"""
Tests for the credit analysis workflow.

For a real-world application, this would use a testing framework like pytest
to assert conditions and automate testing.
"""
import sys
import os

# Add the root directory to the Python path to allow imports from src and config
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import run_analysis, print_results

def test_full_workflow():
    """
    Runs the full analysis workflow for a set of test users and prints the results.
    This serves as an integration test.
    """
    print("--- Starting Workflow Integration Test ---")
    
    # Example users from the dummy data
    test_users = [
        "user_1001", # Good credit
        "user_1002", # Poor credit
        "user_1003", # Average credit
        "user_1004", # Anomaly user
        "user_9999"  # Non-existent user to test error handling
    ]
    
    for user in test_users:
        final_state = run_analysis(user)
        print_results(final_state)

if __name__ == "__main__":
    test_full_workflow()
