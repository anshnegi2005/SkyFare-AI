
import requests
import streamlit as st
import pandas as pd


API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="SkyFare AI - Dashboard",
    page_icon="✈️",
    layout="wide"
)


def get_analytics():
    try:
        response = requests.get(
            f"{API_URL}/api/analytics",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        st.error(
            "Backend connection failed. Please start the FastAPI server."
        )
        return None


def get_health():
    try:
        response = requests.get(
            f"{API_URL}/api/health",
            timeout=5
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException:
        return None


st.title("✈️ SkyFare AI Dashboard")
st.write("Flight Fare Prediction and Analytics Dashboard")

st.divider()

health = get_health()

if health is None:
    st.error("Backend is not connected.")
else:
    if health.get("model_ready"):
        st.success("Backend connected | Prediction model files found")
    else:
        st.warning(
            "Backend connected, but model files are missing. "
            "Add flight_model.pkl and model_columns.pkl to the project root."
        )

analytics = get_analytics()

if analytics is not None:
    total = analytics.get("total_predictions", 0)
    average = analytics.get("average_price", 0)
    lowest = analytics.get("lowest_price", 0)
    highest = analytics.get("highest_price", 0)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Predictions",
            value=total
        )

    with col2:
        st.metric(
            label="Average Fare",
            value=f"₹{average:,.2f}"
        )

    with col3:
        st.metric(
            label="Lowest Fare",
            value=f"₹{lowest:,.2f}"
        )

    with col4:
        st.metric(
            label="Highest Fare",
            value=f"₹{highest:,.2f}"
        )

    st.divider()

    st.subheader("Recent Flight Predictions")

    predictions = analytics.get("predictions", [])

    if predictions:
        df = pd.DataFrame(predictions)

        if "time" in df.columns:
            df = df.sort_values(
                by="time",
                ascending=False
            )

        display_columns = [
            "time",
            "airline",
            "source",
            "destination",
            "stops",
            "days_left",
            "predicted_price"
        ]

        available_columns = [
            column for column in display_columns
            if column in df.columns
        ]

        df = df[available_columns].head(10)

        if "predicted_price" in df.columns:
            df["predicted_price"] = pd.to_numeric(
                df["predicted_price"],
                errors="coerce"
            )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = pd.DataFrame(predictions).to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Prediction History",
            data=csv_data,
            file_name="flight_predictions.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "No predictions available yet. "
            "Make your first prediction to see dashboard analytics."
        )

st.divider()

if st.button("Refresh Dashboard", use_container_width=True):
    st.rerun()
