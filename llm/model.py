import os

from dotenv import load_dotenv

load_dotenv()

try:
    from langchain_groq import ChatGroq
except Exception:  # pragma: no cover - optional dependency guard
    ChatGroq = None


def get_model():
    """Initializes and returns the Groq LLM instance when a key is available."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or ChatGroq is None:
        return None

    try:
        return ChatGroq(api_key=api_key, model="llama-3.3-70b-versatile", temperature=0.1)
    except Exception:
        return None
