import streamlit as st
import pandas as pd
from datetime import datetime

from ai_assistant import analyze_customer
from database import save_analysis


def initialize_simulator():

    st.session_state["sim_data"] = {
        "product_views": 0,
        "search_count": 0,
        "cart_items": 0,
        "cart_removals": 0,
        "payment_failures": 0,
        "delivery_charge": 0,
        "delivery_days": 2,
        "checkout_attempts": 0,
        "session_duration": 0
    }

    st.session_state["sim_events"] = []
    st.session_state["sim_completed"] = False
    st.session_state["sim_saved"] = False


def record_event(event, feature=None):

    data = st.session_state["sim_data"]

    if feature:
        data[feature] += 1

    data["session_duration"] += 30

    st.session_state["sim_events"].append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        "Activity": event
    })


def show_simulator():

    st.title("Live Customer Shopping Simulator")

    st.caption(
        "Simulate shopping activities and monitor "
        "customer abandonment risk in real time."
    )

    if "sim_data" not in st.session_state:
        initialize_simulator()

    customer_id = st.number_input(
        "Customer ID",
        min_value=1,
        value=2001
    )

    if st.button("Start New Shopping Session"):
        initialize_simulator()
        st.rerun()

    data = st.session_state["sim_data"]

    completed = st.session_state["sim_completed"]

    left, right = st.columns(2)

    with left:

        st.subheader("Shopping Activities")

        if st.button(
            "View Product",
            use_container_width=True,
            disabled=completed
        ):
            record_event(
                "Product Viewed",
                "product_views"
            )

        if st.button(
            "Search Product",
            use_container_width=True,
            disabled=completed
        ):
            record_event(
                "Product Searched",
                "search_count"
            )

        if st.button(
            "Add to Cart",
            use_container_width=True,
            disabled=completed or data["product_views"] == 0
        ):
            record_event(
                "Product Added to Cart",
                "cart_items"
            )

        if st.button(
            "Remove from Cart",
            use_container_width=True,
            disabled=completed or data["cart_items"] == 0
        ):
            data["cart_items"] -= 1

            record_event(
                "Product Removed from Cart",
                "cart_removals"
            )

        if st.button(
            "Start Checkout",
            use_container_width=True,
            disabled=completed or data["cart_items"] == 0
        ):
            record_event(
                "Checkout Started",
                "checkout_attempts"
            )

        if st.button(
            "Payment Failed",
            use_container_width=True,
            disabled=completed or data["checkout_attempts"] == 0
            or data["cart_items"] == 0
        ):
            record_event(
                "Payment Failed",
                "payment_failures"
            )

        if st.button(
            "Payment Successful",
            use_container_width=True,
            disabled=completed or data["checkout_attempts"] == 0
            or data["cart_items"] == 0
        ):
            record_event("Payment Successful")
            st.session_state["sim_completed"] = True
            st.rerun()

    with right:

        st.subheader("Delivery Conditions")

        charge = st.select_slider(
            "Delivery Charge (Rs.)",
            options=[0, 40, 80, 150, 250, 350],
            value=data["delivery_charge"],
            disabled=completed
        )

        days = st.slider(
            "Estimated Delivery Days",
            1, 14,
            value=data["delivery_days"],
            disabled=completed
        )

        if st.button(
            "Apply Delivery Conditions",
            disabled=completed
        ):
            data["delivery_charge"] = charge
            data["delivery_days"] = days

            record_event(
                f"Delivery quote: Rs. {charge}, {days} days"
            )

        st.subheader("Current Session")

        st.json(data)

    st.divider()

    st.subheader("Live Customer Journey Timeline")

    events = st.session_state["sim_events"]

    if events:
        st.dataframe(
            pd.DataFrame(events),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Perform a shopping activity to begin.")

    st.divider()

    st.subheader("Real-Time AI Analysis")

    if st.session_state["sim_completed"]:

        st.success("Purchase Completed Successfully!")

        st.info(
            "The customer completed the purchase. "
            "Abandonment prediction is no longer required."
        )

        return

    if not events:
        return

    result = analyze_customer(data)

    risk = result["risk"]["probability"]
    level = result["risk"]["risk_level"]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Abandonment Risk",
        f"{risk}%"
    )

    c2.metric("Risk Level", level)

    c3.metric(
        "Friction Points",
        len(result["friction"])
    )

    st.progress(min(risk / 100, 1.0))

    if level == "High":
        st.error("High abandonment risk detected!")
    elif level == "Medium":
        st.warning("Medium abandonment risk detected.")
    else:
        st.success("Low abandonment risk.")

    st.info(result["explanation"])

    st.subheader("Detected Friction Points")

    if not result["friction"]:
        st.success("No predefined friction detected.")

    for item in result["friction"]:

        st.warning(
            f"{item['type']} — {item['reason']}"
        )

    st.subheader("Recovery Recommendations")

    for item in result["recommendations"]:

        with st.expander(item["action"]):

            st.write("Priority:", item["priority"])
            st.write("Evidence:", item["reason"])
            st.info(item["message"])

    if st.button("Save Current Customer Analysis"):

        analysis_id = save_analysis(
            int(customer_id),
            data,
            result
        )

        st.success(
            f"Analysis {analysis_id} saved successfully!"
        )