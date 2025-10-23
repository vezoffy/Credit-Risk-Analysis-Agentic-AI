# tools.py

from typing import Dict, Any, List, Optional
from datetime import datetime
from dummydata import DUMMY_CREDIT_DATA, DUMMY_FINANCIAL_TIPS, DUMMY_STRESS_SCENARIOS
import random

# --- 4. Tooling for Agent ---

def fetch_credit_data(user_id: str) -> Dict[str, Any]:
    """
    Simulates fetching comprehensive credit data (CIBIL score, history, financial behavior)
    for a given user ID from a dummy database.
    In a real scenario, this would involve secure API calls to credit bureaus.
    """
    # Debug: show that this function was called and what keys are present
    try:
        all_keys = list(DUMMY_CREDIT_DATA.keys())
    except Exception:
        all_keys = []
    print(f"DEBUG: fetch_credit_data called for user_id='{user_id}'. Known keys: {all_keys}")

    data = DUMMY_CREDIT_DATA.get(user_id)
    if data:
        return {
            "cibil_score": data["cibil_score"],
            "credit_history": data["credit_history"],
            "financial_behavior": data["financial_behavior"]
        }
    return {"cibil_score": None, "credit_history": [], "financial_behavior": {}}

def check_for_anomalies(user_id: str, credit_history: List[Dict[str, Any]], financial_behavior: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simulates checking for anomalies in a user's profile.
    For the prototype, this uses simple rules and specific user IDs.
    """
    anomaly_detected = False
    anomaly_details = []

    # Example: User_1004 is designed to trigger an anomaly
    if user_id == "user_1004":
        anomaly_detected = True
        anomaly_details.append("Multiple recent credit inquiries and aggressive spending patterns detected, potentially indicative of credit stacking or high-risk behavior.")

    # Rule-based anomaly: very high credit utilization on multiple cards
    high_utilization_cards = [
        acc for acc in credit_history if acc.get("type") == "Credit Card" and acc.get("utilization", 0) > 0.9
    ]
    if len(high_utilization_cards) >= 2: # If two or more cards are almost maxed out
        anomaly_detected = True
        anomaly_details.append(f"High credit utilization ({len(high_utilization_cards)} cards near limits) suggests potential over-leveraging.")

    # Rule-based anomaly: recent default
    if any(acc.get("status") == "Defaulted" for acc in credit_history):
        anomaly_detected = True
        anomaly_details.append("Recent default detected in credit history.")

    return {
        "anomaly_detected": anomaly_detected,
        "anomaly_details": " ".join(anomaly_details) if anomaly_details else "No significant anomalies detected."
    }

def simulate_stress_scenario(user_id: str, cibil_score: int, scenario_key: str = "economic_recession") -> Dict[str, Any]:
    """
    Simulates the impact of a predefined stress scenario on a user's credit profile.
    This is a simplified calculation for the prototype.
    """
    scenario = DUMMY_STRESS_SCENARIOS.get(scenario_key)
    if not scenario:
        return {"error": f"Stress scenario '{scenario_key}' not found."}

    # Apply simplified impact
    projected_cibil_score = int(cibil_score * scenario["impact_multiplier"].get("cibil_score", 1.0))
    projected_default_prob_increase = scenario["impact_multiplier"].get("loan_default_prob", 1.0)
    projected_utilization_increase = scenario["impact_multiplier"].get("utilization_increase", 0.0)

    # For demonstration, let's assume if score drops below 600, risk becomes high
    stress_risk_assessment = "moderate"
    if projected_cibil_score < 600:
        stress_risk_assessment = "high"
    elif projected_cibil_score > 700:
        stress_risk_assessment = "low"

    return {
        "scenario_description": scenario["description"],
        "projected_cibil_score": projected_cibil_score,
        "projected_default_probability_increase_factor": projected_default_prob_increase,
        "projected_overall_risk": stress_risk_assessment,
        "note": "This is a simplified simulation for prototyping purposes."
    }

def generate_compliance_summary(credit_worthiness: str, user_id: str) -> str:
    """
    Generates a dummy compliance summary for the credit decision.
    In a real system, this would involve checking against specific regulations.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    summary = f"Credit decision for user '{user_id}' at {timestamp}: '{credit_worthiness}'.\n"
    summary += "This decision was based on available credit history and CIBIL score, processed through an AI model.\n"
    summary += "Review conducted for adherence to Fair Lending Practices and Data Privacy (GDPR/RBI guidelines simulation). "
    summary += "No apparent breaches detected in the processing workflow for this prototype."
    return summary

def get_random_financial_tips(count: int = 3) -> List[str]:
    """
    Returns a list of random financial tips.
    """
    return random.sample(DUMMY_FINANCIAL_TIPS, min(count, len(DUMMY_FINANCIAL_TIPS)))