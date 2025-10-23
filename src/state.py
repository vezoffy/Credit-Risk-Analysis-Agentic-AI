"""
Defines the state object for the LangGraph workflow.
"""
from typing import List, Literal, TypedDict, Optional, Dict, Any

class CreditAnalysisState(TypedDict):
    """ 
    Represents the shared state that flows through the credit analysis graph.
    Each field is populated by a different node in the workflow.
    """
    user_id: str
    timestamp: str # When the analysis was requested
    errors: List[str] # To capture any issues during the workflow

    # Data fetched by the fetch_data_node
    cibil_score: Optional[int]
    credit_history: Optional[List[Dict[str, Any]]]
    financial_behavior: Optional[Dict[str, Any]]

    # Core analysis result from the risk_assessment_node
    credit_worthiness: Optional[Literal["good", "average", "poor"]]
    explanation: Optional[str]
    improvement_tips: Optional[List[str]]

    # Anomaly detection results
    anomaly_detected: Optional[bool]
    anomaly_details: Optional[str]

    # Stress test results
    stress_test_scenario: Optional[str]
    stress_test_results: Optional[Dict[str, Any]]

    # Compliance check results
    compliance_summary: Optional[str]
