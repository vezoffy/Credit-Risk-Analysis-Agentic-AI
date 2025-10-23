"""
Initializes and configures the Large Language Model (LLM).
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from config import settings

def get_llm():
    """
    Initializes and returns the configured Gemini LLM instance.
    """
    llm = ChatGoogleGenerativeAI(
        model=settings.LLM_MODEL_NAME,
        temperature=settings.LLM_TEMPERATURE,
        google_api_key=settings.GOOGLE_API_KEY
    )
    return llm

# Initialize the LLM instance to be used across the application
llm = get_llm()
