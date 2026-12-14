import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found in .env file")
    exit()

print("API key loaded successfully")

try:
    client = genai.Client(api_key=api_key)

    print("\nChecking available models...\n")

    for model in client.models.list():
        print(model.name)

    print("\nTesting Gemini response...\n")

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents="Say Hello JourneyAI"
    )

    print(response.text)

except Exception as e:
    print("\nERROR TYPE:", type(e).__name__)
    print("ERROR CODE:", getattr(e, "code", "Unknown"))
    print("ERROR STATUS:", getattr(e, "status", "Unknown"))