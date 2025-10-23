"""
Node for performing the core credit risk assessment using the LLM.
"""
from typing import List, Literal
from pydantic import BaseModel, Field

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from src.state import CreditAnalysisState
from src.llm import llm
from src.tools import get_random_financial_tips

# --- Pydantic Model for Structured LLM Output ---
class CreditAssessment(BaseModel):
    """Defines the structured output for the credit risk assessment LLM call."""
    decision: Literal["good", "average", "poor"] = Field(description="The final creditworthiness decision.")
    explanation: str = Field(description="A concise explanation for the decision, highlighting key positive and negative factors.")
    improvement_tips: List[str] = Field(description="Actionable tips for the user to improve or maintain their credit score.")

# --- Prompt and Parser Setup ---

# Create an output parser based on the Pydantic model
output_parser = PydanticOutputParser(pydantic_object=CreditAssessment)

prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", """You are an expert credit risk analyst. Your task is to assess a user's creditworthiness based on their CIBIL score and financial data.
        Provide a decision, a concise explanation, and 2-3 actionable improvement tips.
        
        {format_instructions}
        """),
        ("human", """Here is the user's data:
        - CIBIL Score: {cibil_score}
        - Credit History Summary: {credit_history}
        - Financial Behavior Summary: {financial_behavior}
        """),
    ]
)

# --- Node Definition ---

def risk_assessment_node(state: CreditAnalysisState) -> CreditAnalysisState:
    """
    Analyzes the user's credit data using an LLM to determine creditworthiness.
    Uses a PydanticOutputParser to ensure structured, reliable output from the LLM.
    
    Args:
        state: The current graph state.
    
    Returns:
        The updated state with the risk assessment.
    """
    print("---NODE: Analyzing Credit Risk (LLM)---")

    if state.get("cibil_score") is None:
        state["errors"].append("CIBIL score not available for LLM risk assessment.")
        state["credit_worthiness"] = "poor"
        state["explanation"] = "Credit data not found or could not be retrieved."
        state["improvement_tips"] = get_random_financial_tips(2)
        return state

    try:
        chain = prompt_template | llm | output_parser
        
        response = chain.invoke({
            "cibil_score": state["cibil_score"],
            "credit_history": state["credit_history"],
            "financial_behavior": state["financial_behavior"],
            "format_instructions": output_parser.get_format_instructions(),
        })

        state["credit_worthiness"] = response.decision
        state["explanation"] = response.explanation
        state["improvement_tips"] = response.improvement_tips

    except Exception as e:
        print(f"ERROR in risk_assessment_node: {e}")
        state["errors"].append(f"Failed to get a valid structured response from LLM: {e}")
        # Fallback in case of parsing or LLM error
        state["credit_worthiness"] = "average" # Default to a safe assessment
        state["explanation"] = "AI model could not complete a full analysis due to a technical error. A default assessment has been made."
        state["improvement_tips"] = get_random_financial_tips(2)

    return state
