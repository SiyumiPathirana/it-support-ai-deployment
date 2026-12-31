import os
from google import genai

if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit("GEMINI_API_KEY is missing.")

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

try:
    response = client.interactions.create(
        model="models/gemini-4-hydrogen",
        input=(
            "A user cannot sign in to Microsoft 365. "
            "Write two short, safe troubleshooting steps. "
            "Never ask for passwords or personal information."
        ),
        generation_config={
            "max_output_tokens": 300,
            "thinking_level": "low",
        },
    )

    print("API request completed.")
    print(response.steps[-1])

except Exception as exc:
    print(f"API request failed: {type(exc).__name__}")
    print(str(exc))