import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
from shopping_simulator import show_simulator
from generative_ai import generate_ai_insights

from ai_assistant import analyze_customer, model, FEATURES
from friction_detector import detect_friction
from feedback_analyzer import analyze_feedback

from database import (
    init_db,
    save_analysis,
    save_feedback,
    get_analyses,
    get_feedback,
    get_recommendations,
    update_recovery_status
)

st.set_page_config(
    page_title="JourneyAI",
    page_icon="🛒",
    layout="wide"
)

init_db()

st.markdown("""
<style>
.stApp {background: #0b1220; color: #f8fafc;}
[data-testid="stSidebar"] {background: #111b2e; border-right: 1px solid #26364d;}
[data-testid="stMetric"] {background: linear-gradient(135deg,#17263b,#111c30); padding: 18px; border-radius: 14px; border: 1px solid #30445f; min-height: 110px;}
[data-testid="stMetricValue"] {color: #67e8f9; font-size: 1.8rem;}
[data-testid="stMetricLabel"] {color: #cbd5e1;}
.stButton > button, [data-testid="stFormSubmitButton"] button {background: #1d4ed8; color: white; border-radius: 10px; border: 1px solid #60a5fa; font-weight: 600;}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {background: #2563eb; color: white;}
h1, h2, h3 {color: #f8fafc; letter-spacing: -0.025em;}
[data-testid="stExpander"] {border: 1px solid #334155; border-radius: 12px;}
.journey-banner {background: linear-gradient(110deg,#172554,#164e63); border: 1px solid #315c82; padding: 18px 24px; border-radius: 14px; margin-bottom: 22px;}
.journey-banner strong {font-size: 1.25rem; color: #f8fafc;}
.journey-banner p {color: #cbd5e1; margin: 5px 0 0; font-size: .9rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    data = pd.read_csv("data/customer_journeys.csv")

    data["risk_probability"] = (
        model.predict_proba(data[FEATURES])[:, 1] * 100
    ).round(2)

    data["risk_level"] = pd.cut(
        data["risk_probability"],
        bins=[-1, 30, 70, 101],
        labels=["Low", "Medium", "High"],
        right=False
    )

    return data


df = load_data()

st.sidebar.title("🛒 JourneyAI")
st.sidebar.caption("Checkout Intelligence • Recovery Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Business Dashboard",
        "Customer Journey",
        "Live Shopping Simulator",
        "AI Risk Analysis",
        "Recovery Centre",
        "Feedback Analysis",
        "Model Performance"
    ]
)

st.sidebar.divider()
st.sidebar.success("ML Model Active")
st.sidebar.caption("Machine Learning • NLP • Gemini AI")
st.sidebar.caption("Synthetic demonstration dataset")


st.markdown("""
<div class="journey-banner"><strong>JourneyAI | Customer Intelligence</strong>
<p>Detect checkout friction. Predict abandonment. Recommend recovery.</p></div>
""", unsafe_allow_html=True)

# BUSINESS DASHBOARD

if page == "Business Dashboard":

    st.title("Business Analytics Dashboard")
    st.caption("Monitor customer behaviour and shopping friction")

    total = len(df)
    abandoned = int(df["abandoned"].sum())
    completed = total - abandoned

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Customers", df["customer_id"].nunique())
    c2.metric("Shopping Sessions", total)
    c3.metric("Completed Orders", completed)
    c4.metric(
        "Abandonment Rate",
        f"{abandoned / total * 100:.2f}%"
    )

    c5, c6, c7, c8 = st.columns(4)

    c5.metric(
        "High Risk Sessions",
        int((df["risk_level"] == "High").sum())
    )

    c6.metric(
        "Payment Failure Sessions",
        int((df["payment_failures"] > 0).sum())
    )

    c7.metric(
        "Conversion Rate",
        f"{completed / total * 100:.2f}%"
    )

    c8.metric(
        "Average Delivery Charge",
        f"₹{df['delivery_charge'].mean():.0f}"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        status = pd.DataFrame({
            "Status": ["Completed", "Abandoned"],
            "Sessions": [completed, abandoned]
        })

        fig = px.pie(
            status,
            names="Status",
            values="Sessions",
            hole=0.55,
            title="Purchase Completion",
            color="Status",
            color_discrete_map={
                "Completed": "#22c55e",
                "Abandoned": "#ef4444"
            },
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        risk_counts = (
            df["risk_level"]
            .value_counts()
            .rename_axis("Risk")
            .reset_index(name="Sessions")
        )

        fig = px.bar(
            risk_counts,
            x="Risk",
            y="Sessions",
            color="Risk",
            title="Abandonment Risk Distribution",
            color_discrete_map={
                "Low": "#22c55e",
                "Medium": "#f59e0b",
                "High": "#ef4444"
            },
            template="plotly_dark"
        )

        st.plotly_chart(fig, use_container_width=True)

    friction_counts = {
        "Payment Failure":
            int((df["payment_failures"] > 0).sum()),

        "High Delivery Charges":
            int((df["delivery_charge"] >= 150).sum()),

        "Long Delivery Time":
            int((df["delivery_days"] >= 7).sum()),

        "Checkout Difficulty":
            int((df["checkout_attempts"] >= 3).sum()),

        "Cart Removal":
            int((df["cart_removals"] >= 2).sum()),

        "Product Information Uncertainty":
            int(((df["product_views"] >= 10) &
                 (df["cart_items"] <= 1)).sum()),

        "Product Search Difficulty":
            int(((df["search_count"] >= 8) &
                 (df["cart_items"] <= 1)).sum())
    }

    friction_df = pd.DataFrame({
        "Friction": list(friction_counts.keys()),
        "Sessions": list(friction_counts.values())
    })

    fig = px.bar(
        friction_df.sort_values("Sessions"),
        x="Sessions",
        y="Friction",
        orientation="h",
        title="Most Common Customer Friction Points",
        color="Sessions",
        color_continuous_scale="Blues",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("High Risk Customer Sessions")

    high_risk = df[df["risk_level"] == "High"]

    st.dataframe(
        high_risk[
            [
                "session_id",
                "customer_id",
                "payment_failures",
                "delivery_charge",
                "risk_probability",
                "risk_level"
            ]
        ].sort_values(
            "risk_probability",
            ascending=False
        ).head(30),
        use_container_width=True,
        hide_index=True
    )


# CUSTOMER JOURNEY

elif page == "Customer Journey":

    st.title("Customer Journey Explorer")
    st.caption("Explore individual sessions and identify shopping friction.")

    session_id = st.selectbox(
        "Select Shopping Session",
        df["session_id"].tolist()
    )

    row = df[df["session_id"] == session_id].iloc[0]

    data = {
        feature: int(row[feature])
        for feature in FEATURES
    }

    c1, c2, c3 = st.columns(3)

    c1.metric("Customer ID", int(row["customer_id"]))
    c2.metric("Product Views", data["product_views"])
    c3.metric(
        "Session Duration",
        f"{data['session_duration']} sec"
    )

    st.subheader("Shopping Activity Summary")

    activity = pd.DataFrame({
        "Activity": [
            "Product Views",
            "Searches",
            "Cart Items",
            "Cart Removals",
            "Checkout Attempts",
            "Payment Failures"
        ],
        "Count": [
            data["product_views"],
            data["search_count"],
            data["cart_items"],
            data["cart_removals"],
            data["checkout_attempts"],
            data["payment_failures"]
        ]
    })

    fig = px.bar(
        activity,
        x="Activity",
        y="Count",
        color="Activity",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Session Outcome")

    if row["abandoned"] == 1:
        st.error("Purchase Abandoned")
    else:
        st.success("Purchase Completed")

    st.subheader("Detected Friction")

    friction = detect_friction(data)

    if not friction:
        st.success("No predefined friction detected.")

    for item in friction:

        with st.expander(
            f"{item['type']} — {item['severity']}"
        ):
            st.write(item["reason"])

    if st.button("Analyze and Save Customer Session"):

        result = analyze_customer(data)

        save_analysis(
            int(row["customer_id"]),
            data,
            result
        )

        st.success("Customer analysis saved to database.")
        st.info(result["explanation"])


# AI RISK ANALYSIS

elif page == "AI Risk Analysis":

    st.title("AI Abandonment Risk Analysis")
    st.caption("Simulate customer behaviour and predict abandonment")

    customer_id = st.number_input(
        "Customer ID",
        min_value=1,
        value=1001
    )

    with st.form("analysis_form"):

        c1, c2, c3 = st.columns(3)

        with c1:
            product_views = st.slider(
                "Product Views", 1, 24, 15
            )
            search_count = st.slider(
                "Search Count", 0, 11, 5
            )
            cart_items = st.slider(
                "Cart Items", 1, 7, 1
            )

        with c2:
            cart_removals = st.slider(
                "Cart Removals", 0, 3, 0
            )
            payment_failures = st.slider(
                "Payment Failures", 0, 4, 3
            )
            delivery_charge = st.slider(
                "Delivery Charge (₹)", 0, 350, 250
            )

        with c3:
            delivery_days = st.slider(
                "Delivery Days", 1, 14, 10
            )
            checkout_attempts = st.slider(
                "Checkout Attempts", 1, 4, 4
            )
            session_duration = st.slider(
                "Session Duration (Seconds)",
                30, 1799, 600
            )

        submitted = st.form_submit_button(
            "Analyze Customer",
            use_container_width=True
        )

    if submitted:

        data = {
            "product_views": product_views,
            "search_count": search_count,
            "cart_items": cart_items,
            "cart_removals": cart_removals,
            "payment_failures": payment_failures,
            "delivery_charge": delivery_charge,
            "delivery_days": delivery_days,
            "checkout_attempts": checkout_attempts,
            "session_duration": session_duration
        }

        result = analyze_customer(data)

        save_analysis(
            int(customer_id),
            data,
            result
        )

        st.session_state["analysis_result"] = result
        st.session_state["analysis_data"] = data
        st.session_state.pop("gemini_insights", None)
        st.success("Analysis saved successfully.")
    if "analysis_result" in st.session_state:

        result = st.session_state["analysis_result"]

        risk = result["risk"]["probability"]
        level = result["risk"]["risk_level"]

        left, right = st.columns(2)

        with left:

            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=risk,
                number={"suffix": "%"},
                title={"text": "Abandonment Risk"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#38bdf8"},
                    "steps": [
                        {
                            "range": [0, 30],
                            "color": "#166534"
                        },
                        {
                            "range": [30, 70],
                            "color": "#a16207"
                        },
                        {
                            "range": [70, 100],
                            "color": "#991b1b"
                        }
                    ]
                }
            ))

            fig.update_layout(template="plotly_dark")

            st.plotly_chart(fig, use_container_width=True)

        with right:

            st.subheader("Risk Assessment")

            if level == "High":
                st.error("🔴 HIGH RISK")
            elif level == "Medium":
                st.warning("🟠 MEDIUM RISK")
            else:
                st.success("🟢 LOW RISK")

            st.metric("Detected Friction", len(result["friction"]))
            st.write("ML Model:", result["model"])

        st.subheader("Evidence-Based Explanation")
        st.info(result["explanation"])

        st.subheader("Detected Friction Points")

        if not result["friction"]:
            st.success("No predefined friction detected.")

        for item in result["friction"]:

            if item["severity"] == "High":
                st.error(
                    f"{item['type']}: {item['reason']}"
                )
            else:
                st.warning(
                    f"{item['type']}: {item['reason']}"
                )

        st.subheader("Recommended Recovery Actions")

        if not result["recommendations"]:
            st.info("No recovery action recommended for this session.")

        for item in result["recommendations"]:

            with st.expander(
                f"{item['priority']} Priority — {item['action']}"
            ):
                st.write("Friction:", item["friction"])
                st.write("Evidence:", item["reason"])
                st.write("Suggested Message:")
                st.info(item["message"])


        st.divider()
        st.subheader("✨ Gemini AI Insights")

        st.caption(
            "Generate personalized customer insights "
            "and intelligent recovery strategies."
        )

        if st.button(
            "Generate AI Insights",
            use_container_width=True
        ):

            with st.spinner("Gemini is analyzing customer behaviour..."):

                insights = generate_ai_insights(
                    st.session_state["analysis_data"],
                    result
                )

                st.session_state["gemini_insights"] = insights

        if "gemini_insights" in st.session_state:

            st.markdown(
                st.session_state["gemini_insights"]
            )

    st.divider()
    st.subheader("Previous Customer Analyses")

    records = get_analyses()

    if records:

        history = pd.DataFrame(records)

        st.dataframe(
            history[
                [
                    "id",
                    "customer_id",
                    "risk_probability",
                    "risk_level",
                    "created_at"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )


# RECOVERY CENTRE

elif page == "Recovery Centre":

    st.title("Customer Recovery Centre")
    st.caption("Review and track simulated recovery actions. Messages are not sent automatically.")

    records = get_recommendations()

    if not records:

        st.info(
            "No recommendations yet. "
            "Analyze a customer using AI Risk Analysis first."
        )

    else:

        recovery_df = pd.DataFrame(records)

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Actions", len(recovery_df))

        c2.metric(
            "Pending",
            int((recovery_df["status"] == "Pending").sum())
        )

        c3.metric(
            "In Progress",
            int((recovery_df["status"] == "In Progress").sum())
        )

        c4.metric(
            "Completed",
            int((recovery_df["status"] == "Completed").sum())
        )

        selected_status = st.selectbox(
            "Filter by Status",
            ["All", "Pending", "In Progress", "Completed"]
        )

        if selected_status != "All":

            recovery_df = recovery_df[
                recovery_df["status"] == selected_status
            ]

        for _, row in recovery_df.iterrows():

            with st.expander(
                f"Customer {row['customer_id']} | "
                f"{row['priority']} | {row['friction']}"
            ):

                st.write("Recommended Action:", row["action"])
                st.info(row["message"])

                statuses = [
                    "Pending",
                    "In Progress",
                    "Completed"
                ]

                status = st.selectbox(
                    "Recovery Status",
                    statuses,
                    index=statuses.index(row["status"]),
                    key=f"status_{row['id']}"
                )

                if st.button(
                    "Update Status",
                    key=f"update_{row['id']}"
                ):

                    update_recovery_status(
                        int(row["id"]),
                        status
                    )

                    st.rerun()


# FEEDBACK ANALYSIS

elif page == "Feedback Analysis":

    st.title("NLP Customer Feedback Analysis")
    st.caption("Understand customer sentiment and recurring friction categories.")

    customer_id = st.number_input(
        "Customer ID",
        min_value=1,
        value=1001
    )

    feedback_text = st.text_area(
        "Enter Customer Feedback",
        placeholder="The payment failed three times. Very frustrating!"
    )

    if st.button("Analyze Feedback"):

        if feedback_text.strip():

            result = analyze_feedback(feedback_text)

            save_feedback(
                int(customer_id),
                result
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("Sentiment", result["sentiment"])
            c2.metric("Score", result["sentiment_score"])
            c3.metric("Category", result["category"])

            if result["sentiment"] == "Negative":
                st.error("Negative customer experience detected.")
            elif result["sentiment"] == "Positive":
                st.success("Positive customer experience detected.")
            else:
                st.info("Neutral customer feedback detected.")

            st.write(
                "Related Categories:",
                ", ".join(result["categories"])
            )

        else:
            st.warning("Please enter customer feedback.")

    st.divider()
    st.subheader("Feedback Analytics")

    records = get_feedback()

    if records:

        feedback_df = pd.DataFrame(records)

        left, right = st.columns(2)

        with left:

            fig = px.pie(
                feedback_df,
                names="sentiment",
                title="Sentiment Distribution",
                hole=0.5,
                template="plotly_dark",
                color="sentiment",
                color_discrete_map={
                    "Positive": "#22c55e",
                    "Negative": "#ef4444",
                    "Neutral": "#f59e0b"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

        with right:

            categories = (
                feedback_df["category"]
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Count")
            )

            fig = px.bar(
                categories,
                x="Category",
                y="Count",
                title="Feedback Categories",
                color="Category",
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            feedback_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Submit feedback to generate analytics.")


# MODEL PERFORMANCE

elif page == "Model Performance":

    st.title("Machine Learning Model Performance")

    with open("models/model_metrics.json", "r") as file:
        metrics = json.load(file)

    st.success(
        f"Selected Model: {metrics['best_model']}"
    )

    test = metrics["test_metrics"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Test Accuracy", f"{test['accuracy'] * 100:.2f}%")
    c2.metric("Precision", f"{test['precision'] * 100:.2f}%")
    c3.metric("Recall", f"{test['recall'] * 100:.2f}%")
    c4.metric("F1 Score", f"{test['f1_score']:.4f}")

    st.metric("ROC-AUC", f"{test['roc_auc']:.4f}")

    comparison = pd.DataFrame(metrics["comparison"])

    st.subheader("Model Comparison")

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        comparison,
        x="model",
        y=["accuracy", "precision", "recall", "f1_score"],
        barmode="group",
        title="Validation Performance Comparison",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Model Input Features")

    st.dataframe(
        pd.DataFrame({"Features": FEATURES}),
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "The model was trained and evaluated using synthetic data. "
        "Real-world performance has not been validated."
    )
elif page == "Live Shopping Simulator":

    show_simulator()

st.divider()
st.caption("JourneyAI • Machine Learning | NLP | Gemini AI | Streamlit • Synthetic demonstration data")
