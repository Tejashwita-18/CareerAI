"""
Check that your Gemini API key works, and which models it can use.

Run from the project root:  python scripts/check_gemini.py

It lists the Flash models your key can see, then sends one tiny request
through the same code the app uses (with retries and backup models).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google import genai
from pydantic import BaseModel

from src.ai.gemini_client import GeminiClient, GeminiError
from src.config import get_gemini_models, read_secret


class Hello(BaseModel):
    message: str


def main():
    api_key = read_secret("GEMINI_API_KEY")
    if not api_key:
        print("No GEMINI_API_KEY found. Add it to a .env file in the project folder.")
        return

    print("Models your key can use (Flash family):")
    try:
        client = genai.Client(api_key=api_key)
        for model in client.models.list():
            name = model.name.replace("models/", "")
            if "flash" in name:
                print("  -", name)
    except Exception as error:
        print("  Couldn't list models:", error)

    models = get_gemini_models()
    print("\nThe app will try these, in order:", ", ".join(models))

    print()
    client = GeminiClient(api_key, models, log=lambda message: print("  " + message))
    try:
        reply, model = client.generate_json("Reply in JSON.", "Say hello in five words.", Hello)
        print(f"\nWorked with {model}: {reply['message']}")
    except GeminiError as error:
        print("\nGemini didn't answer:", error.message)

    print("\nWhat happened on each try:")
    for model, outcome, detail in client.attempts:
        line = f"  - {model}: {outcome}"
        if detail:
            line += f" ({detail})"
        print(line)


if __name__ == "__main__":
    main()
