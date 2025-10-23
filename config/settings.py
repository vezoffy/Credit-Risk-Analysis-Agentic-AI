"""
Configuration settings for the Credit Risk Analysis Agent.
"""
import os

# --- Environment and API Keys ---
# Load the Google API key from .env file. Make sure to create a .env file
# in the root directory with your GOOGLE_API_KEY.
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found. Please set it in your .env file.")

# --- LLM Configuration ---
LLM_MODEL_NAME = "gemini-2.0-flash"  # Using a more recent and capable model
LLM_TEMPERATURE = 0.5  # Lower temperature for more predictable, analytical output

# --- Graph Configuration ---
# This allows us to easily change the sequence of operations.
# The keys are the node names and the values are the names of the next node.
# The last node should point to END.
GRAPH_EDGES = {
    "fetch_data": "assess_risk",
    "assess_risk": "detect_anomaly",
    "detect_anomaly": "stress_test",
    "stress_test": "compliance_check",
}
