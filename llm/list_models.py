
from llm.config import get_gemini_client

client = get_gemini_client()

print("Available Gemini models:\n")

for model in client.models.list():

    if "generateContent" in (model.supported_actions or []):

        print(model.name)
