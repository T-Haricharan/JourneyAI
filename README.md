# JourneyAI — AI-Powered Checkout Friction Detection

**Detect Checkout Friction. Predict Abandonment. Recommend Recovery.**

## Problem Statement

E-commerce businesses lose potential customers due to payment failures, unexpected delivery charges, long delivery times, checkout difficulties and product uncertainty.

Traditional analytics primarily identify customer abandonment after it occurs, limiting opportunities for timely intervention.

## Proposed Solution

JourneyAI is an AI-powered customer intelligence platform that analyzes shopping behaviour, predicts abandonment risk, detects friction points and generates personalized customer recovery strategies.

## Key Features

- Business analytics dashboard
- Customer journey visualization
- Interactive shopping simulator
- Machine learning-based abandonment prediction
- Automated friction detection
- Personalized recovery recommendations
- Customer recovery management
- NLP-based sentiment analysis
- Gemini-powered generative AI insights
- Persistent SQLite database
- Model performance visualization

## System Architecture

```text
Customer Shopping Behaviour
            |
            v
     Data Processing
            |
            v
  Machine Learning Model
            |
            v
   Abandonment Prediction
            |
            v
     Friction Detection
            |
            v
      Recovery Engine
            |
            v
      Gemini AI Insights
            |
            v
   Interactive Dashboard
            |
            v
      SQLite Database
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive dashboard |
| Scikit-learn | Machine learning |
| Pandas | Data processing |
| NumPy | Numerical operations |
| Plotly | Interactive visualization |
| SQLite | Persistent data storage |
| VADER | Sentiment analysis |
| Gemini API | Generative AI |
| Joblib | Model persistence |
| Python-dotenv | Environment configuration |

## Machine Learning Models

Three classification algorithms were evaluated:

- Logistic Regression
- Decision Tree
- Random Forest

Logistic Regression was selected based on validation F1 performance.

| Performance Metric | Result |
|---|---|
| Selected Model | Logistic Regression |
| Test Accuracy | 71.73% |
| Test F1 Score | 74.33% |
| Dataset Size | 5,000 sessions |

## Friction Detection

JourneyAI identifies the following potential friction points:

1. Payment failures
2. High delivery charges
3. Long delivery times
4. Checkout difficulty
5. Frequent cart removals
6. Product information uncertainty
7. Product search difficulty

## Risk Classification

| Risk Level | Probability |
|---|---|
| Low | Below 30% |
| Medium | 30% to below 70% |
| High | 70% and above |

## Generative AI Integration

JourneyAI integrates Gemini to generate:

- Customer behaviour summaries
- Possible abandonment reasons
- Personalized recovery strategies
- Customer recovery messages
- Business improvement suggestions

The generative AI module uses the machine learning prediction and detected friction points as supporting evidence.

## Demonstration Dataset

| Metric | Value |
|---|---:|
| Total Shopping Sessions | 5,000 |
| Unique Customers | 988 |
| Completed Purchases | 2,230 |
| Abandoned Sessions | 2,770 |
| Abandonment Rate | 55.40% |
| Conversion Rate | 44.60% |
| High-Risk Sessions | 1,720 |
| Payment Failure Sessions | 1,780 |

## Project Structure

```text
JourneyAI/
├── app.py
├── ai_assistant.py
├── generative_ai.py
├── friction_detector.py
├── recovery_engine.py
├── feedback_analyzer.py
├── shopping_simulator.py
├── database.py
├── generate_dataset.py
├── train_model.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
│   └── customer_journeys.csv
└── models/
    ├── risk_model.pkl
    └── model_metrics.json
```

## Installation and Execution

Create a virtual environment:

```cmd
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```cmd
pip install -r requirements.txt
```

Create a `.env` file and configure your Gemini API key:

```text
GEMINI_API_KEY=your_api_key
```

Generate the dataset:

```cmd
python generate_dataset.py
```

Train the machine learning model:

```cmd
python train_model.py
```

Launch the application:

```cmd
python -m streamlit run app.py
```

## Business Benefits

- Early identification of potential customer abandonment
- Improved understanding of checkout friction
- Personalized customer recovery recommendations
- Data-driven business decisions
- Improved customer experience
- Potential improvement in conversion rates

## Limitations

- The machine learning model is trained on synthetic data.
- Real-world prediction performance has not been validated.
- Shopping activities are simulated.
- Recovery messages are generated but not automatically delivered.
- Generative AI responses depend on API availability.
- Generated explanations represent possible causes rather than confirmed customer intentions.

## Future Enhancements

- Real-time e-commerce platform integration
- Automated customer recovery notifications
- Real-world customer behaviour datasets
- Customer segmentation
- Revenue impact estimation
- Cloud deployment
- A/B testing of recovery strategies

## Conclusion

JourneyAI combines machine learning, natural language processing, rule-based intelligence and generative AI to transform customer shopping behaviour into actionable business insights.

**JourneyAI — From Customer Friction to Intelligent Recovery.**