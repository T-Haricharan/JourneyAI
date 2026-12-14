from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re

analyzer = SentimentIntensityAnalyzer()

CATEGORIES = {
    "Payment": [
        "payment", "transaction", "card", "upi",
        "refund", "bank", "charged"
    ],
    "Delivery": [
        "delivery", "shipping", "late", "delay",
        "courier", "arrived"
    ],
    "Pricing": [
        "price", "expensive", "cost", "discount",
        "charges", "overpriced", "cheap"
    ],
    "Product": [
        "product", "quality", "damaged", "broken",
        "description", "size", "color"
    ],
    "Checkout": [
        "checkout", "cart", "website", "loading",
        "error", "crash", "slow"
    ],
    "Customer Support": [
        "support", "service", "response",
        "help", "staff"
    ]
}


def analyze_feedback(text):

    if not text.strip():
        return {
            "feedback": text,
            "sentiment": "Neutral",
            "sentiment_score": 0.0,
            "category": "General",
            "categories": ["General"]
        }

    scores = analyzer.polarity_scores(text)

    compound = scores["compound"]

    if compound >= 0.05:
        sentiment = "Positive"
    elif compound <= -0.05:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"

    words = set(re.findall(r"\b\w+\b", text.lower()))

    category_scores = {}

    for category, keywords in CATEGORIES.items():

        count = sum(
            1 for keyword in keywords
            if keyword in words
        )

        if count > 0:
            category_scores[category] = count

    if category_scores:
        categories = sorted(
            category_scores,
            key=category_scores.get,
            reverse=True
        )
    else:
        categories = ["General"]

    return {
        "feedback": text,
        "sentiment": sentiment,
        "sentiment_score": round(compound, 4),
        "category": categories[0],
        "categories": categories
    }


if __name__ == "__main__":

    reviews = [
        "The payment failed three times. Very frustrating!",
        "Excellent product quality. I love it!",
        "The delivery charges are too expensive.",
        "When will my product arrive?",
        "The checkout page is very slow and frustrating.",
        "Customer support was helpful and friendly."
    ]

    print("\nCUSTOMER FEEDBACK ANALYSIS")
    print("=" * 50)

    for review in reviews:

        result = analyze_feedback(review)

        print("Feedback:", result["feedback"])
        print("Sentiment:", result["sentiment"])
        print("Score:", result["sentiment_score"])
        print("Category:", result["category"])
        print("All Categories:", result["categories"])
        print("-" * 50)