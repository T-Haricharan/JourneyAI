import os
import json

from dotenv import load_dotenv
from google import genai
from ai_assistant import analyze_customer

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


def generate_ai_insights(data, result):

    if not API_KEY:
        return "Gemini API key is missing. Check your .env file."

    try:

        client = genai.Client(api_key=API_KEY)

        prompt = f"""
You are JourneyAI, an e-commerce customer experience analyst.

Analyze the following customer shopping session.

Customer behaviour:
{json.dumps(data, indent=2)}

Machine learning prediction:
{json.dumps(result["risk"], indent=2)}

Detected friction:
{json.dumps(result["friction"], indent=2)}

Recommended recovery actions:
{json.dumps(result["recommendations"], indent=2)}

Generate a professional response with these sections:

1. Customer Behaviour Summary
2. Possible Reasons for Abandonment
3. Recommended Recovery Strategy
4. Personalized Customer Recovery Message
5. Business Improvement Suggestions

Keep the response concise and practical.
Use only the supplied evidence.
Do not invent customer details.
Do not guarantee discounts or refunds.
Treat the risk score as an estimate, not a certainty.
"""

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )

        return response.text or "No AI response received."

    except Exception as error:

        return (
            f"Gemini request failed ({type(error).__name__}). "
            "Check API access, model availability and quota. "
            "The existing ML analysis remains available."
        )


if __name__ == "__main__":

    sample = {
        "product_views": 15,
        "search_count": 5,
        "cart_items": 1,
        "cart_removals": 2,
        "payment_failures": 3,
        "delivery_charge": 250,
        "delivery_days": 10,
        "checkout_attempts": 4,
        "session_duration": 600
    }

    result = analyze_customer(sample)

    print("\nJOURNEY AI - GENERATIVE AI ANALYSIS")
    print("=" * 50)

    print("Abandonment Risk:", result["risk"]["probability"], "%")
    print("Risk Level:", result["risk"]["risk_level"])

    print("\nGenerating Gemini AI insights...\n")

    insights = generate_ai_insights(sample, result)

    print(insights)