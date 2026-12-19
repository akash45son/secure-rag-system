import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


def main():

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    if not model_name:
        raise ValueError("GROQ_MODEL is missing from .env")

    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {
                "role": "user",
                "content": "Explain RAG in two simple sentences."
            }
        ],
        temperature=0.2
    )

    print("\n========== GROQ TEST ==========")
    print("Model:", model_name)
    print("Response:")
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()