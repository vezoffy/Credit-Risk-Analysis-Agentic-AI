from dotenv import load_dotenv
load_dotenv()
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END
from dummydata import DUMMY_STRESS_SCENARIOS  
from tools import fetch_credit_data, check_for_anomalies, simulate_stress_scenario, generate_compliance_summary, get_random_financial_tips

from typing import List, Literal, TypedDict, Optional, Dict, Any
from datetime import datetime

# --- 2. LangGraph State Definition ---
class CreditAnalysisState(TypedDict):
    user_id: str
    timestamp: str # When the analysis was requested
    cibil_score: Optional[int]
    credit_history: Optional[List[Dict[str, Any]]]
    financial_behavior: Optional[Dict[str, Any]]

    # Core Analysis Result
    credit_worthiness: Optional[Literal["good", "average", "poor"]]
    explanation: Optional[str]
    improvement_tips: Optional[List[str]]

    # Other Agentic Features
    anomaly_detected: Optional[bool]
    anomaly_details: Optional[str]
    stress_test_scenario: Optional[str]
    stress_test_results: Optional[Dict[str, Any]]
    compliance_summary: Optional[str]

    errors: List[str] # To capture any issues during the workflow

# Load environment variables
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

# --- 3. LLM Integration (Gemini Pro) ---
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0.7,
    google_api_key=GOOGLE_API_KEY
)

# Define a simple parsing chain for risk assessment
risk_assessment_parser = StrOutputParser()

def fetch_data_node(state: CreditAnalysisState) -> CreditAnalysisState:
    print("---NODE: Fetching Credit Data---")
    user_id = state["user_id"]
    data = fetch_credit_data(user_id)

    if data["cibil_score"] is None:
        state["errors"].append(f"Could not retrieve CIBIL data for user: {user_id}. User might not exist in dummy data.")
        return state

    state["cibil_score"] = data["cibil_score"]
    state["credit_history"] = data["credit_history"]
    state["financial_behavior"] = data["financial_behavior"]
    return state

def risk_assessment_node(state: CreditAnalysisState) -> CreditAnalysisState:
    print("---NODE: Analyzing Credit Risk (LLM)---")
    if state["cibil_score"] is None:
        state["errors"].append("CIBIL score not available for LLM risk assessment.")
        state["credit_worthiness"] = "poor"
        state["explanation"] = "Credit data not found."
        state["improvement_tips"] = get_random_financial_tips(2)
        return state

    prompt_template = ChatPromptTemplate.from_messages(
        [
            ("system", """You are an expert credit risk analyst for a financial institution. Your task is to assess a user's creditworthiness as "good", "average", or "poor" based on their CIBIL score and credit history.
            Provide a concise explanation for your decision, highlighting key positive and negative factors.
            Then, provide 2-3 personalized, actionable improvement tips if the creditworthiness is "average" or "poor". If "good", offer tips to maintain it.

            IMPORTANT: Format your response STRICTLY as shown below. Do not skip any section:
            
            DECISION: [good/average/poor]
            EXPLANATION: [Your detailed explanation covering score, history, and behavior. This must be on the same line after "EXPLANATION:"]
            TIPS:
            - [Tip 1]
            - [Tip 2]
            - [Tip 3 (optional)]
            """),
            ("human", """User CIBIL Score: {cibil_score}
            User Credit History: {credit_history}
            User Financial Behavior Summary: {financial_behavior}
            """),
        ]
    )

    chain = prompt_template | llm | risk_assessment_parser

    response_text = chain.invoke({
        "cibil_score": state["cibil_score"],
        "credit_history": state["credit_history"],
        "financial_behavior": state["financial_behavior"]
    })

    # Print raw response for debugging
    print(f"DEBUG - LLM Raw Response:\n{response_text}\n")

    # Parse the LLM's response with better error handling
    lines = response_text.split('\n')
    
    # Extract decision
    decision_line = next((line for line in lines if line.strip().startswith("DECISION:")), None)
    if decision_line:
        decision = decision_line.replace("DECISION:", "").strip().lower()
        if decision in ["good", "average", "poor"]:
            state["credit_worthiness"] = decision
        else:
            state["errors"].append(f"LLM returned unrecognized credit decision: {decision}. Defaulting to 'average'.")
            state["credit_worthiness"] = "average"
    else:
        state["errors"].append("Could not parse credit decision from LLM response. Defaulting to 'average'.")
        state["credit_worthiness"] = "average"

    # Extract explanation - try to get multiple lines if needed
    explanation_line = next((line for line in lines if line.strip().startswith("EXPLANATION:")), None)
    if explanation_line:
        explanation = explanation_line.replace("EXPLANATION:", "").strip()
        # If explanation is empty, try to get the next non-empty line
        if not explanation:
            explanation_idx = lines.index(explanation_line)
            for i in range(explanation_idx + 1, len(lines)):
                if lines[i].strip() and not lines[i].strip().startswith("TIPS:") and not lines[i].strip().startswith("-"):
                    explanation = lines[i].strip()
                    break
        state["explanation"] = explanation if explanation else "No detailed explanation could be generated."
    else:
        # Fallback: Try to extract any text between DECISION and TIPS
        decision_idx = next((i for i, line in enumerate(lines) if "DECISION:" in line), -1)
        tips_idx = next((i for i, line in enumerate(lines) if "TIPS:" in line), len(lines))
        if decision_idx >= 0 and tips_idx > decision_idx + 1:
            explanation_text = " ".join(lines[decision_idx + 1:tips_idx]).strip()
            state["explanation"] = explanation_text if explanation_text else "No detailed explanation could be generated."
        else:
            state["explanation"] = "No detailed explanation could be generated."

    # Extract tips
    tips_section = [line.replace("- ", "").strip() for line in lines if line.strip().startswith("- ")]
    state["improvement_tips"] = tips_section if tips_section else get_random_financial_tips(2)

    return state

def anomaly_detection_node(state: CreditAnalysisState) -> CreditAnalysisState:
    print("---NODE: Checking for Anomalies---")
    if state["cibil_score"] is None:
        state["errors"].append("Skipping anomaly detection: CIBIL score not available.")
        state["anomaly_detected"] = False
        state["anomaly_details"] = "Anomaly detection skipped due to missing data."
        return state

    result = check_for_anomalies(state["user_id"], state["credit_history"], state["financial_behavior"])
    state["anomaly_detected"] = result["anomaly_detected"]
    state["anomaly_details"] = result["anomaly_details"]
    return state

def stress_test_node(state: CreditAnalysisState) -> CreditAnalysisState:
    print("---NODE: Performing Stress Test---")
    if state["cibil_score"] is None:
        state["errors"].append("Skipping stress test: CIBIL score not available.")
        state["stress_test_scenario"] = "N/A"
        state["stress_test_results"] = {"message": "Stress test skipped due to missing data."}
        return state

    # For prototype, we'll pick a static scenario. In real app, user might select or agent decides.
    scenario_key = "economic_recession"
    results = simulate_stress_scenario(state["user_id"], state["cibil_score"], scenario_key)
    state["stress_test_scenario"] = DUMMY_STRESS_SCENARIOS.get(scenario_key, {}).get("description", scenario_key)
    state["stress_test_results"] = results
    return state

def compliance_node(state: CreditAnalysisState) -> CreditAnalysisState:
    print("---NODE: Generating Compliance Summary---")
    if state["credit_worthiness"] is None:
        state["errors"].append("Skipping compliance summary: Creditworthiness not determined.")
        state["compliance_summary"] = "Compliance check skipped due to missing credit decision."
        return state

    summary = generate_compliance_summary(state["credit_worthiness"], state["user_id"])
    state["compliance_summary"] = summary
    return state

# --- 6. Graph Orchestration ---

# Define the graph
workflow = StateGraph(CreditAnalysisState)

# Add nodes
workflow.add_node("fetch_data", fetch_data_node)
workflow.add_node("assess_risk", risk_assessment_node)
workflow.add_node("detect_anomaly", anomaly_detection_node)
workflow.add_node("stress_test", stress_test_node)
workflow.add_node("compliance_check", compliance_node)

# Set entry point
workflow.set_entry_point("fetch_data")

# Define edges (transitions)
workflow.add_edge("fetch_data", "assess_risk")
workflow.add_edge("assess_risk", "detect_anomaly")
workflow.add_edge("detect_anomaly", "stress_test")
workflow.add_edge("stress_test", "compliance_check")
workflow.add_edge("compliance_check", END)

# Compile the graph
credit_analysis_app = workflow.compile()

# --- Example of how to run (for testing purposes) ---
if __name__ == "__main__":
    print("--- Running Test Analysis for User 1001 (Good Credit) ---")
    initial_state_good = CreditAnalysisState(
        user_id="user_1001", 
        timestamp=datetime.now().isoformat(), 
        errors=[],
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
    for s in credit_analysis_app.stream(initial_state_good):
        # Get the last node's output (which contains the complete state)
        for key, value in s.items():
            final_state = value
    
    if final_state:
        print("\n" + "="*80)
        print("FINAL ANALYSIS RESULT (User 1001)")
        print("="*80)
        print(f"Creditworthiness: {final_state.get('credit_worthiness', 'N/A').upper()}")
        print(f"CIBIL Score: {final_state.get('cibil_score', 'N/A')}")
        print(f"\nExplanation:\n{final_state.get('explanation', 'N/A')}")
        print(f"\nImprovement Tips:")
        for tip in final_state.get('improvement_tips', ['None']):
            print(f"  • {tip}")
        print(f"\nAnomaly Detected: {final_state.get('anomaly_detected', 'N/A')}")
        print(f"Anomaly Details: {final_state.get('anomaly_details', 'N/A')}")
        print(f"\nStress Test Scenario: {final_state.get('stress_test_scenario', 'N/A')}")
        print(f"Stress Test Results: {final_state.get('stress_test_results', 'N/A')}")
        print(f"\nCompliance Summary:\n{final_state.get('compliance_summary', 'N/A')}")
        if final_state.get('errors'):
            print(f"\nErrors: {final_state.get('errors')}")
        print("="*80 + "\n")

    print("\n--- Running Test Analysis for User 1002 (Poor Credit) ---")
    initial_state_poor = CreditAnalysisState(
        user_id="user_1002", 
        timestamp=datetime.now().isoformat(), 
        errors=[],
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
    for s in credit_analysis_app.stream(initial_state_poor):
        for key, value in s.items():
            final_state = value
    
    if final_state:
        print("\n" + "="*80)
        print("FINAL ANALYSIS RESULT (User 1002)")
        print("="*80)
        print(f"Creditworthiness: {final_state.get('credit_worthiness', 'N/A').upper()}")
        print(f"CIBIL Score: {final_state.get('cibil_score', 'N/A')}")
        print(f"\nExplanation:\n{final_state.get('explanation', 'N/A')}")
        print(f"\nImprovement Tips:")
        for tip in final_state.get('improvement_tips', ['None']):
            print(f"  • {tip}")
        print(f"\nAnomaly Detected: {final_state.get('anomaly_detected', 'N/A')}")
        print(f"Anomaly Details: {final_state.get('anomaly_details', 'N/A')}")
        print(f"\nStress Test Scenario: {final_state.get('stress_test_scenario', 'N/A')}")
        print(f"Stress Test Results: {final_state.get('stress_test_results', 'N/A')}")
        print(f"\nCompliance Summary:\n{final_state.get('compliance_summary', 'N/A')}")
        if final_state.get('errors'):
            print(f"\nErrors: {final_state.get('errors')}")
        print("="*80 + "\n")

    print("\n--- Running Test Analysis for User 1004 (Anomaly Trigger) ---")
    initial_state_anomaly = CreditAnalysisState(
        user_id="user_1004", 
        timestamp=datetime.now().isoformat(), 
        errors=[],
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
    for s in credit_analysis_app.stream(initial_state_anomaly):
        for key, value in s.items():
            final_state = value
    
    if final_state:
        print("\n" + "="*80)
        print("FINAL ANALYSIS RESULT (User 1004)")
        print("="*80)
        print(f"Creditworthiness: {final_state.get('credit_worthiness', 'N/A').upper()}")
        print(f"CIBIL Score: {final_state.get('cibil_score', 'N/A')}")
        print(f"\nExplanation:\n{final_state.get('explanation', 'N/A')}")
        print(f"\nImprovement Tips:")
        for tip in final_state.get('improvement_tips', ['None']):
            print(f"  • {tip}")
        print(f"\nAnomaly Detected: {final_state.get('anomaly_detected', 'N/A')}")
        print(f"Anomaly Details: {final_state.get('anomaly_details', 'N/A')}")
        print(f"\nStress Test Scenario: {final_state.get('stress_test_scenario', 'N/A')}")
        print(f"Stress Test Results: {final_state.get('stress_test_results', 'N/A')}")
        print(f"\nCompliance Summary:\n{final_state.get('compliance_summary', 'N/A')}")
        if final_state.get('errors'):
            print(f"\nErrors: {final_state.get('errors')}")
        print("="*80 + "\n")