import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing.")

client = Groq(api_key=api_key)

print(f"Testing model: {model}")

response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": """
            A Nigerian student has a WAEC Mathematics grade of A1.

            A university requires at least 3.5 years of
            Mathematics coursework, including Trigonometry
            or higher.

            Can we determine whether the student meets
            this requirement?

            Do not assume academic equivalencies.

            Return your response in this format:

            Evaluation Status: SATISFIED, NOT_SATISFIED, or UNKNOWN
            Explanation: Your explanation
            """,
        }
    ],
    temperature=0,
)

print("\nGROQ RESPONSE")
print("=" * 50)
print(response.choices[0].message.content)

print("\nTOKEN USAGE")
print("=" * 50)
print(response.usage)