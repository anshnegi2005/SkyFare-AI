
import streamlit as st

st.set_page_config(
    page_title="SkyFare AI",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

dashboard = st.Page(
    "pages/dashboard.py",
    title="Dashboard",
    icon="🏠",
    url_path="dashboard",
    default=True
)

prediction = st.Page(
    "pages/prediction_analysis.py",
    title="Prediction and Analysis",
    icon="🔮",
    url_path="prediction-analysis"
)

data_analysis = st.Page(
    "pages/data_analysis.py",
    title="Data Analysis",
    icon="📊",
    url_path="data-analysis"
)

navigation = st.navigation({
    "MAIN MENU": [
        dashboard,
        prediction,
        data_analysis
    ]
})

navigation.run()
