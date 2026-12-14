def detect_friction(data):
    friction = []

    if data["payment_failures"] >= 1:
        friction.append({
            "type": "Payment Failure",
            "severity": "High" if data["payment_failures"] >= 2 else "Medium",
            "reason": f"Customer experienced {data['payment_failures']} payment failure(s)."
        })

    if data["delivery_charge"] >= 150:
        friction.append({
            "type": "High Delivery Charges",
            "severity": "High" if data["delivery_charge"] >= 250 else "Medium",
            "reason": f"Delivery charge is Rs. {data['delivery_charge']}."
        })

    if data["delivery_days"] >= 7:
        friction.append({
            "type": "Long Delivery Time",
            "severity": "Medium",
            "reason": f"Estimated delivery takes {data['delivery_days']} days."
        })

    if data["checkout_attempts"] >= 3:
        friction.append({
            "type": "Checkout Difficulty",
            "severity": "High",
            "reason": "Customer attempted checkout multiple times."
        })

    if data["product_views"] >= 10 and data["cart_items"] <= 1:
        friction.append({
            "type": "Product Information Uncertainty",
            "severity": "Medium",
            "reason": "Multiple product views with limited cart additions."
        })

    if data["cart_removals"] >= 2:
        friction.append({
            "type": "Cart Removal",
            "severity": "Medium",
            "reason": "Customer removed multiple products from the cart."
        })

    if data["search_count"] >= 8 and data["cart_items"] <= 1:
        friction.append({
            "type": "Product Search Difficulty",
            "severity": "Medium",
            "reason": "Multiple searches with limited cart additions."
        })

    return friction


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

    results = detect_friction(sample)

    print("\nFRICTION DETECTION RESULTS")
    print("-" * 40)

    if not results:
        print("No friction detected.")

    for item in results:
        print("Friction:", item["type"])
        print("Severity:", item["severity"])
        print("Reason:", item["reason"])
        print("-" * 40)