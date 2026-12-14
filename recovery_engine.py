from friction_detector import detect_friction

RECOVERY_ACTIONS = {
    "Payment Failure": {
        "action": "Suggest alternative payment methods",
        "message": "We noticed difficulties with your payment. Please try an alternative payment method or contact our support team."
    },
    "High Delivery Charges": {
        "action": "Check eligibility for delivery discounts",
        "message": "Looking to save on delivery? Check whether any shipping discounts are available for your order."
    },
    "Long Delivery Time": {
        "action": "Recommend faster-delivery alternatives",
        "message": "Need your product sooner? Explore alternative products with faster delivery options."
    },
    "Checkout Difficulty": {
        "action": "Provide checkout assistance",
        "message": "Having trouble completing your order? Our support team can help you with the checkout process."
    },
    "Product Information Uncertainty": {
        "action": "Provide detailed product information",
        "message": "Still deciding? Explore detailed product specifications, reviews and comparisons."
    },
    "Cart Removal": {
        "action": "Recommend suitable alternative products",
        "message": "Haven't found the right product yet? Explore similar products that may suit your needs."
    },
    "Product Search Difficulty": {
        "action": "Provide personalized product suggestions",
        "message": "Need help finding the right product? Let us help you discover suitable options."
    }
}


def generate_recommendations(friction_results):
    recommendations = []

    for item in friction_results:

        friction_type = item["type"]

        if friction_type in RECOVERY_ACTIONS:

            recovery = RECOVERY_ACTIONS[friction_type]

            recommendations.append({
                "friction": friction_type,
                "priority": item["severity"],
                "reason": item["reason"],
                "action": recovery["action"],
                "message": recovery["message"],
                "status": "Pending"
            })

    priority_order = {
        "High": 0,
        "Medium": 1,
        "Low": 2
    }

    recommendations.sort(
        key=lambda item: priority_order.get(item["priority"], 3)
    )

    return recommendations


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

    friction_results = detect_friction(sample)

    recommendations = generate_recommendations(
        friction_results
    )

    print("\nRECOVERY RECOMMENDATIONS")
    print("=" * 50)

    if not recommendations:
        print("No recovery actions required.")

    for item in recommendations:
        print("Friction:", item["friction"])
        print("Priority:", item["priority"])
        print("Action:", item["action"])
        print("Message:", item["message"])
        print("Status:", item["status"])
        print("-" * 50)