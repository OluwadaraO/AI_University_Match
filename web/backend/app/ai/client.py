import os

from dotenv import load_dotenv
from google import genai
from groq import Groq


load_dotenv()

PROVIDER = os.getenv("AI_PROVIDER", "gemini").strip().lower()


if PROVIDER == "groq":

    MODEL = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b",
    )

    DISCOVERY_MODEL = os.getenv(
        "GROQ_DISCOVERY_MODEL",
        MODEL,
    )

    INFORMATION_MODEL = os.getenv(
        "GROQ_INFORMATION_MODEL",
        MODEL,
    )

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set in the environment."
        )

    client = Groq(
        api_key=api_key,
        max_retries=0,
        timeout=30.0,
    )

elif PROVIDER == "gemini":

    MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.8-flash",
    )

    DISCOVERY_MODEL = MODEL
    INFORMATION_MODEL = MODEL

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set in the environment."
        )

    client = genai.Client(api_key=api_key)

else:
    raise ValueError(
        f"Unsupported AI provider: {PROVIDER}"
    )