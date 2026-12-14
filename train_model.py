import os
import json
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, precision_score
from sklearn.metrics import recall_score, f1_score, roc_auc_score

df = pd.read_csv("data/customer_journeys.csv")

features = [
    "product_views",
    "search_count",
    "cart_items",
    "cart_removals",
    "payment_failures",
    "delivery_charge",
    "delivery_days",
    "checkout_attempts",
    "session_duration"
]

X = df[features]
y = df["abandoned"]

X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.30, random_state=42, stratify=y
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.50,
    random_state=42, stratify=y_temp
)

models = {
    "Logistic Regression": make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1000)
    ),
    "Decision Tree": DecisionTreeClassifier(
        max_depth=6, random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42
    )
}

results = []
best_model = None
best_name = ""
best_score = -1

for name, model in models.items():

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)
    probabilities = model.predict_proba(X_val)[:, 1]

    result = {
        "model": name,
        "accuracy": float(accuracy_score(y_val, predictions)),
        "precision": float(precision_score(y_val, predictions)),
        "recall": float(recall_score(y_val, predictions)),
        "f1_score": float(f1_score(y_val, predictions)),
        "roc_auc": float(roc_auc_score(y_val, probabilities))
    }

    results.append(result)

    if result["f1_score"] > best_score:
        best_score = result["f1_score"]
        best_model = model
        best_name = name

os.makedirs("models", exist_ok=True)

joblib.dump(best_model, "models/risk_model.pkl")

test_predictions = best_model.predict(X_test)
test_probabilities = best_model.predict_proba(X_test)[:, 1]

test_results = {
    "accuracy": float(accuracy_score(y_test, test_predictions)),
    "precision": float(precision_score(y_test, test_predictions)),
    "recall": float(recall_score(y_test, test_predictions)),
    "f1_score": float(f1_score(y_test, test_predictions)),
    "roc_auc": float(roc_auc_score(y_test, test_probabilities))
}

with open("models/model_metrics.json", "w") as file:
    json.dump({
        "best_model": best_name,
        "features": features,
        "comparison": results,
        "test_metrics": test_results
    }, file, indent=4)

print("\nMODEL COMPARISON")
print(pd.DataFrame(results).to_string(index=False))

print("\nBest Model:", best_name)
print("Test Accuracy:", round(test_results["accuracy"] * 100, 2), "%")
print("Test F1 Score:", round(test_results["f1_score"], 4))
print("\nModel saved successfully!")
