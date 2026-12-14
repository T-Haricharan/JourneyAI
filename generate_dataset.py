import pandas as pd
import numpy as np
import os

rng = np.random.default_rng(42)

n = 5000

df = pd.DataFrame({
    "session_id": range(1, n + 1),
    "customer_id": rng.integers(1, 1001, n),
    "product_views": rng.integers(1, 25, n),
    "search_count": rng.integers(0, 12, n),
    "cart_items": rng.integers(1, 8, n),
    "cart_removals": rng.integers(0, 4, n),
    "payment_failures": rng.choice(
        [0, 1, 2, 3, 4], n,
        p=[0.65, 0.15, 0.10, 0.07, 0.03]
    ),
    "delivery_charge": rng.choice(
        [0, 40, 80, 150, 250, 350], n
    ),
    "delivery_days": rng.integers(1, 15, n),
    "checkout_attempts": rng.integers(1, 5, n),
    "session_duration": rng.integers(30, 1800, n)
})

score = (
    -3.5
    + df["payment_failures"] * 1.2
    + df["delivery_charge"] * 0.006
    + df["delivery_days"] * 0.12
    + df["cart_removals"] * 0.35
    + df["checkout_attempts"] * 0.2
    + df["product_views"] * 0.025
)

probability = 1 / (1 + np.exp(-score))

df["abandoned"] = rng.binomial(1, probability)

os.makedirs("data", exist_ok=True)

df.to_csv("data/customer_journeys.csv", index=False)

print("Dataset generated successfully!")
print("Total sessions:", len(df))
print("Completed purchases:", (df["abandoned"] == 0).sum())
print("Abandoned sessions:", (df["abandoned"] == 1).sum())
print("\nSample data:")
print(df.head())