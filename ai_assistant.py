import pandas as pd
import joblib
import json

from friction_detector import detect_friction
from recovery_engine import generate_recommendations

model = joblib.load("models/risk_model.pkl")

with open("models/model_metrics.json", "r") as file:
    metrics = json.load(file)

FEATURES = metrics["features"]


def predict_risk(data):

    input_data = pd.DataFrame(
        [data], columns=FEATURES
    )

    probability = float(
        model.predict_proba(input_data)[0][1]
    )

    if probability >= 0.70:
        risk_level = "High"
    elif probability >= 0.30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "probability": round(probability * 100, 2),
        "risk_level": risk_level
    }


def generate_explanation(risk, friction):

    explanation = (
        f"The customer has an estimated "
        f"{risk['probability']}% abandonment risk, "
        f"classified as {risk['risk_level']} risk."
    )

    if friction:

        reasons = [
            item["reason"] for item in friction
        ]

        explanation += "\n\nObserved friction indicators:\n"

        for reason in reasons:
            explanation += f"- {reason}\n"

        explanation += (
            "\nThese indicators may contribute to "
            "customer abandonment. Appropriate recovery "
            "actions should be considered."
        )

    else:
        explanation += (
            "\n\nNo predefined friction indicators "
            "were detected."
        )

    return explanation


def analyze_customer(data):

    risk = predict_risk(data)

    friction = detect_friction(data)

    recommendations = generate_recommendations(
        friction
    )

    explanation = generate_explanation(
        risk, friction
    )

    return {
        "risk": risk,
        "friction": friction,
        "explanation": explanation,
        "recommendations": recommendations,
        "model": metrics["best_model"]
    }


if __name__ == "__main__":

    sample = {
        "product_views": 15,
        "search_count": 5,
        "cart_items": 1,
        "cart_removals": 0,
        "payment_failures": 3,
        "delivery_charge": 250,
        "delivery_days": 10,
        "checkout_attempts": 4,
        "session_duration": 600
    }

    result = analyze_customer(sample)

    print("\nJOURNEY AI - CUSTOMER ANALYSIS")
    print("=" * 50)

    print("ML Model:", result["model"])
    print("Abandonment Risk:", result["risk"]["probability"], "%")
    print("Risk Level:", result["risk"]["risk_level"])

    print("\nAI EXPLANATION")
    print(result["explanation"])

    print("\nRECOVERY RECOMMENDATIONS")

    for item in result["recommendations"]:
        print("-", item["action"])