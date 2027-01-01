
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="SkyFare AI | Data Intelligence",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .main-title {
        font-size: 34px;
        font-weight: 800;
        letter-spacing: -1px;
    }
    .sub-title {
        color: #8b95a5;
        font-size: 15px;
    }
    div[data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        padding: 18px;
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.15);
    }
</style>
""", unsafe_allow_html=True)


def fetch_predictions():
    try:
        response = requests.get(
            f"{API_URL}/api/predictions",
            timeout=15
        )
        response.raise_for_status()
        result = response.json()
        return result.get("predictions", [])

    except requests.exceptions.ConnectionError:
        st.error("Backend is not connected. Start FastAPI first.")
        return None

    except requests.exceptions.Timeout:
        st.error("Backend request timed out.")
        return None

    except requests.exceptions.RequestException as error:
        st.error(f"Unable to load data: {error}")
        return None


def money(value):
    return f"₹{value:,.0f}"


def chart_layout(fig, height=390):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=65, b=25),
        font=dict(
            family="Arial",
            size=12
        ),
        title_font=dict(size=18),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="white",
            font_size=13
        )
    )
    return fig


st.markdown(
    '<div class="main-title">📊 Flight Data Intelligence</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Explore fare patterns, airline comparisons, routes and booking trends from your prediction history.</div>',
    unsafe_allow_html=True
)

st.write("")

predictions = fetch_predictions()

if predictions is None:
    st.stop()

if not predictions:
    st.info(
        "No prediction records found. Make flight predictions first "
        "to generate analytics."
    )
    st.stop()


df = pd.DataFrame(predictions)

required_columns = [
    "airline",
    "source",
    "destination",
    "stops",
    "days_left",
    "predicted_price"
]

missing = [
    column for column in required_columns
    if column not in df.columns
]

if missing:
    st.error(
        "Required columns are missing: " + ", ".join(missing)
    )
    st.stop()


df["predicted_price"] = pd.to_numeric(
    df["predicted_price"],
    errors="coerce"
)

df["days_left"] = pd.to_numeric(
    df["days_left"],
    errors="coerce"
)

df["stops"] = pd.to_numeric(
    df["stops"],
    errors="coerce"
)

df = df.dropna(
    subset=["predicted_price"]
)

if df.empty:
    st.warning("No valid fare records are available.")
    st.stop()


df["route"] = (
    df["source"].astype(str)
    + " → "
    + df["destination"].astype(str)
)

df["stop_label"] = df["stops"].map({
    0: "Non-stop",
    1: "1 Stop",
    2: "2 Stops"
}).fillna("Other")


if "time" in df.columns:
    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )


st.divider()

st.subheader("Executive Overview")

total_records = len(df)
average_fare = df["predicted_price"].mean()
median_fare = df["predicted_price"].median()
lowest_fare = df["predicted_price"].min()
highest_fare = df["predicted_price"].max()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Predictions",
        f"{total_records:,}"
    )

with col2:
    st.metric(
        "Average Predicted Fare",
        money(average_fare)
    )

with col3:
    st.metric(
        "Median Predicted Fare",
        money(median_fare)
    )

with col4:
    st.metric(
        "Lowest Predicted Fare",
        money(lowest_fare)
    )


st.caption(
    "All fare values represent model predictions saved in your project, "
    "not verified live airline ticket prices."
)

st.divider()

st.subheader("Explore Your Prediction Data")

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    airlines = sorted(
        df["airline"].dropna().astype(str).unique().tolist()
    )
    selected_airlines = st.multiselect(
        "Filter Airlines",
        airlines,
        default=airlines
    )

with filter_col2:
    routes = sorted(
        df["route"].dropna().unique().tolist()
    )
    selected_routes = st.multiselect(
        "Filter Routes",
        routes,
        default=routes
    )

with filter_col3:
    stop_options = sorted(
        df["stop_label"].dropna().unique().tolist()
    )
    selected_stops = st.multiselect(
        "Filter Stops",
        stop_options,
        default=stop_options
    )


filtered_df = df[
    df["airline"].astype(str).isin(selected_airlines)
    & df["route"].isin(selected_routes)
    & df["stop_label"].isin(selected_stops)
].copy()


if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()


st.caption(
    f"Showing {len(filtered_df):,} of {len(df):,} prediction records."
)

st.divider()


st.subheader("1. Airline Fare Comparison")

airline_data = (
    filtered_df.groupby("airline", as_index=False)
    .agg(
        average_fare=("predicted_price", "mean"),
        median_fare=("predicted_price", "median"),
        prediction_count=("predicted_price", "count")
    )
    .sort_values("average_fare", ascending=True)
)

fig_airline = px.bar(
    airline_data,
    x="average_fare",
    y="airline",
    orientation="h",
    color="average_fare",
    color_continuous_scale="Blues",
    text="average_fare",
    hover_data={
        "median_fare": ":,.0f",
        "prediction_count": True,
        "average_fare": ":,.0f"
    },
    labels={
        "average_fare": "Average Fare (₹)",
        "airline": "Airline",
        "median_fare": "Median Fare (₹)",
        "prediction_count": "Number of Predictions"
    },
    title="Average Predicted Fare by Airline"
)

fig_airline.update_traces(
    texttemplate="₹%{x:,.0f}",
    textposition="outside"
)

fig_airline.update_layout(
    coloraxis_showscale=False
)

st.plotly_chart(
    chart_layout(fig_airline),
    use_container_width=True
)

if len(airline_data) >= 2:
    cheapest_airline = airline_data.iloc[0]
    expensive_airline = airline_data.iloc[-1]

    st.info(
        f"Insight: Among the selected records, "
        f"{cheapest_airline['airline']} has the lowest average predicted fare "
        f"({money(cheapest_airline['average_fare'])}), while "
        f"{expensive_airline['airline']} has the highest "
        f"({money(expensive_airline['average_fare'])})."
    )


st.divider()


st.subheader("2. Booking Window Analysis")

booking_data = (
    filtered_df.dropna(subset=["days_left"])
    .groupby("days_left", as_index=False)
    .agg(
        average_fare=("predicted_price", "mean"),
        median_fare=("predicted_price", "median"),
        prediction_count=("predicted_price", "count")
    )
    .sort_values("days_left")
)

if not booking_data.empty:
    fig_booking = go.Figure()

    fig_booking.add_trace(
        go.Scatter(
            x=booking_data["days_left"],
            y=booking_data["average_fare"],
            mode="lines+markers",
            name="Average Fare",
            line=dict(width=3),
            marker=dict(size=8),
            hovertemplate=(
                "Days before departure: %{x}<br>"
                "Average fare: ₹%{y:,.0f}<extra></extra>"
            )
        )
    )

    fig_booking.add_trace(
        go.Scatter(
            x=booking_data["days_left"],
            y=booking_data["median_fare"],
            mode="lines+markers",
            name="Median Fare",
            line=dict(width=2, dash="dash"),
            hovertemplate=(
                "Days before departure: %{x}<br>"
                "Median fare: ₹%{y:,.0f}<extra></extra>"
            )
        )
    )

    fig_booking.update_layout(
        title="Predicted Fare vs Days Left Before Departure",
        xaxis_title="Days Left Before Departure",
        yaxis_title="Predicted Fare (₹)",
        hovermode="x unified"
    )

    st.plotly_chart(
        chart_layout(fig_booking),
        use_container_width=True
    )

    st.caption(
        "This chart compares the average and median predicted fares "
        "for each recorded booking window."
    )
else:
    st.info("Booking window information is unavailable.")


st.divider()


st.subheader("3. Most Expensive Flight Routes")

route_data = (
    filtered_df.groupby("route", as_index=False)
    .agg(
        average_fare=("predicted_price", "mean"),
        prediction_count=("predicted_price", "count")
    )
)

route_data = route_data.sort_values(
    "average_fare",
    ascending=False
).head(10)

if not route_data.empty:
    fig_routes = px.bar(
        route_data.sort_values("average_fare"),
        x="average_fare",
        y="route",
        orientation="h",
        color="average_fare",
        color_continuous_scale="Teal",
        text="average_fare",
        hover_data={
            "prediction_count": True,
            "average_fare": ":,.0f"
        },
        labels={
            "average_fare": "Average Fare (₹)",
            "route": "Flight Route",
            "prediction_count": "Predictions"
        },
        title="Top 10 Routes by Average Predicted Fare"
    )

    fig_routes.update_traces(
        texttemplate="₹%{x:,.0f}",
        textposition="outside"
    )

    fig_routes.update_layout(
        coloraxis_showscale=False
    )

    st.plotly_chart(
        chart_layout(fig_routes),
        use_container_width=True
    )


st.divider()


st.subheader("4. Fare Comparison by Number of Stops")

stop_data = (
    filtered_df.groupby("stop_label", as_index=False)
    .agg(
        average_fare=("predicted_price", "mean"),
        median_fare=("predicted_price", "median"),
        prediction_count=("predicted_price", "count")
    )
)

stop_order = [
    "Non-stop",
    "1 Stop",
    "2 Stops",
    "Other"
]

stop_data["sort_order"] = stop_data["stop_label"].map(
    {name: index for index, name in enumerate(stop_order)}
)

stop_data = stop_data.sort_values("sort_order")

fig_stops = px.bar(
    stop_data,
    x="stop_label",
    y="average_fare",
    color="stop_label",
    text="average_fare",
    hover_data={
        "median_fare": ":,.0f",
        "prediction_count": True
    },
    labels={
        "stop_label": "Number of Stops",
        "average_fare": "Average Fare (₹)",
        "median_fare": "Median Fare (₹)",
        "prediction_count": "Predictions"
    },
    title="Average Predicted Fare by Stops"
)

fig_stops.update_traces(
    texttemplate="₹%{y:,.0f}",
    textposition="outside"
)

st.plotly_chart(
    chart_layout(fig_stops),
    use_container_width=True
)


st.divider()


st.subheader("5. Predicted Fare Distribution")

fig_distribution = px.histogram(
    filtered_df,
    x="predicted_price",
    nbins=25,
    marginal="box",
    color_discrete_sequence=["#3182CE"],
    labels={
        "predicted_price": "Predicted Fare (₹)",
        "count": "Number of Predictions"
    },
    title="Distribution of Predicted Flight Fares"
)

fig_distribution.update_layout(
    xaxis_title="Predicted Fare (₹)",
    yaxis_title="Number of Predictions",
    bargap=0.08
)

st.plotly_chart(
    chart_layout(fig_distribution, 450),
    use_container_width=True
)

st.caption(
    "The histogram shows how predicted fares are distributed. "
    "The box plot helps identify spread and unusually high or low values."
)


st.divider()


st.subheader("6. Airline and Route Fare Relationship")

fig_scatter = px.scatter(
    filtered_df,
    x="days_left",
    y="predicted_price",
    color="airline",
    size="predicted_price",
    hover_name="route",
    hover_data=[
        "stops",
        "days_left"
    ],
    labels={
        "days_left": "Days Left Before Departure",
        "predicted_price": "Predicted Fare (₹)",
        "airline": "Airline"
    },
    title="Fare Patterns Across Airlines and Booking Windows",
    opacity=0.75
)

st.plotly_chart(
    chart_layout(fig_scatter, 450),
    use_container_width=True
)


st.divider()


st.subheader("7. Automatic Data Insights")

highest_record = filtered_df.loc[
    filtered_df["predicted_price"].idxmax()
]

lowest_record = filtered_df.loc[
    filtered_df["predicted_price"].idxmin()
]

insight_col1, insight_col2 = st.columns(2)

with insight_col1:
    st.markdown("**Highest Predicted Fare**")
    st.metric(
        "Most Expensive Recorded Prediction",
        money(highest_record["predicted_price"])
    )
    st.write(
        f"Airline: {highest_record['airline']}"
    )
    st.write(
        f"Route: {highest_record['route']}"
    )

with insight_col2:
    st.markdown("**Lowest Predicted Fare**")
    st.metric(
        "Lowest Recorded Prediction",
        money(lowest_record["predicted_price"])
    )
    st.write(
        f"Airline: {lowest_record['airline']}"
    )
    st.write(
        f"Route: {lowest_record['route']}"
    )


st.divider()


st.subheader("8. Complete Prediction Records")

display_columns = [
    column for column in [
        "time",
        "airline",
        "source",
        "destination",
        "stops",
        "days_left",
        "predicted_price"
    ]
    if column in filtered_df.columns
]

st.dataframe(
    filtered_df[display_columns].sort_values(
        "predicted_price",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)


csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Analysis Data",
    data=csv_data,
    file_name="skyfare_analysis.csv",
    mime="text/csv",
    use_container_width=True
)


st.write("")

delete_col1, delete_col2 = st.columns(2)

with delete_col1:
    confirm_delete = st.checkbox(
        "I confirm that I want to delete all prediction records."
    )

with delete_col2:
    if st.button(
        "🗑️ Delete All CSV Data",
        use_container_width=True,
        disabled=not confirm_delete,
        type="primary"
    ):
        try:
            response = requests.delete(
                f"{API_URL}/api/predictions",
                timeout=15
            )
            response.raise_for_status()

            st.success("All prediction records deleted successfully!")
            st.rerun()

        except requests.exceptions.RequestException as error:
            st.error(f"Unable to delete prediction data: {error}")



st.caption(
    "SkyFare AI | Analytics generated from saved model predictions."
)
