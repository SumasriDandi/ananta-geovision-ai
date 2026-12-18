import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(
    dotenv_path=ENV_PATH,
    override=False
)


MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# ============================================================
# GEMINI CLIENT
# ============================================================

def get_gemini_client():

    api_key = os.getenv(
        "GEMINI_API_KEY",
        ""
    ).strip()

    if not api_key or api_key == "your_api_key_here":

        raise ValueError(
            "Gemini API key is not configured. "
            "Set GEMINI_API_KEY in your environment "
            "or local .env file."
        )

    return genai.Client(
        api_key=api_key
    )


# ============================================================
# CONNECTION TEST
# ============================================================

def main():

    print("=" * 60)
    print("AGV AI — GEMINI CONNECTION TEST")
    print("=" * 60)

    try:

        client = get_gemini_client()

        print("API key configuration: Available")
        print(f"Model: {MODEL_NAME}")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=(
                "Reply only with: "
                "AnantaGeoVision AI connected successfully."
            )
        )

        print(response.text)

    except Exception as error:

        print(
            "Connection test failed:",
            type(error).__name__
        )

        print(
            "Check your API configuration "
            "and network connection."
        )


if __name__ == "__main__":

    main()