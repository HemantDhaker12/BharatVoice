import os
import logging
from dotenv import load_dotenv
from groq import Groq

# Set up logging for this module
logger = logging.getLogger("bharatvoice.groq_client")

# Load environment variables from .env file
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
STT_MODEL = os.getenv("STT_MODEL", "whisper-large-v3-turbo")

def get_groq_client() -> Groq:
    """
    Initializes and returns a Groq client instance.
    Raises ValueError if GROQ_API_KEY is not configured.
    """
    api_key = os.getenv("GROQ_API_KEY") or GROQ_API_KEY
    if not api_key:
        logger.error("GROQ_API_KEY env variable is missing.")
        raise ValueError("GROQ_API_KEY environment variable is not configured.")
    return Groq(api_key=api_key)
