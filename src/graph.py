"""
Defines and compiles the LangGraph workflow.
"""
from langgraph.graph import StateGraph, END
from config import settings
from src.state import CreditAnalysisState

# Import all the node functions
from src.nodes.fetch_data import fetch_data_node
from src.nodes.risk_assessment import risk_assessment_node
from src.nodes.anomaly_detection import anomaly_detection_node
from src.nodes.stress_test import stress_test_node
from src.nodes.compliance import compliance_node

def get_graph():
    """
    Constructs and compiles the credit analysis StateGraph.
    
    Returns:
        A compiled LangGraph application.
    """
    workflow = StateGraph(CreditAnalysisState)

    # Add nodes to the graph
    workflow.add_node("fetch_data", fetch_data_node)
    workflow.add_node("assess_risk", risk_assessment_node)
    workflow.add_node("detect_anomaly", anomaly_detection_node)
    workflow.add_node("stress_test", stress_test_node)
    workflow.add_node("compliance_check", compliance_node)

    # Set the entry point
    workflow.set_entry_point("fetch_data")

    # Add edges based on the configuration file
    # This makes the graph flow configurable
    for start_node, end_node in settings.GRAPH_EDGES.items():
        workflow.add_edge(start_node, end_node)

    # The last node in the configured flow needs to point to the end
    last_node = list(settings.GRAPH_EDGES.keys())[-1]
    workflow.add_edge(last_node, END)
    
    # Compile the graph
    return workflow.compile()

# Create the compiled graph app instance
credit_analysis_app = get_graph()
