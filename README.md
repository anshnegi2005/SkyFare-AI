# ✈️ SkyFare AI – Flight Fare Prediction System

SkyFare AI is an AI-powered Flight Fare Prediction System built using Python, Machine Learning, FastAPI, and Streamlit.

It predicts estimated flight ticket prices based on airline, source city, destination city, number of stops, and days left before departure. It also provides an interactive analytics dashboard to explore flight fare patterns and prediction trends.

## 🚀 Features

- AI-based Flight Fare Prediction
- Multiple Airline Selection
- Source and Destination City Selection
- Non-stop, 1-stop, and 2-stop Flight Options
- Booking Window Selection
- Interactive Analytics Dashboard
- Airline-wise Fare Comparison
- Route-wise Fare Analysis
- Booking Window Analysis
- Fare Distribution Visualization
- Prediction History Management
- CSV Download Functionality
- Delete All Prediction Records
- FastAPI Backend Integration

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core Programming |
| Scikit-learn | Machine Learning |
| FastAPI | Backend Development |
| Streamlit | Frontend Development |
| HTML | Frontend Structure |
| CSS | Frontend Styling |
| Pandas | Data Processing |
| NumPy | Numerical Computing |
| Plotly | Interactive Visualizations |
| Joblib | Model Loading |

## 📁 Project Structure

```text
SkyFare-AI/
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── app.py
│   └── pages/
│       ├── dashboard.py
│       ├── prediction_analysis.py
│       └── data_analysis.py
│
├── data/
│   └── predictions.csv
│
├── flight_model.pkl
├── model_columns.pkl
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/anshnegi2005/SkyFare-AI.git
```

### 2. Navigate to Project Directory

```bash
cd SkyFare-AI
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## ▶️ Run the Application

### Start Backend (FastAPI)

Open the first terminal and navigate to the project directory:

```bash
cd C:\Users\Ansh\Desktop\SkyFare-AI
```

Start the backend:

```bash
uvicorn backend.main:app --reload
```

**Backend URL:**

http://127.0.0.1:8000

**API Documentation:**

http://127.0.0.1:8000/docs

### Start Frontend (Streamlit)

Open a second terminal.

Navigate to the main project directory:

```bash
cd C:\Users\Ansh\Desktop\SkyFare-AI
```

Start the Streamlit frontend:

```bash
streamlit run frontend/app.py
```

**Frontend URL:**

http://localhost:8501

## 💾 Data Storage

Prediction history is stored locally in:

```text
data/predictions.csv
```

This file stores generated flight fare predictions and is used for displaying prediction history and analytics.

## 👨‍💻 Author

**Ansh Singh Negi**

GitHub: [anshnegi2005](https://github.com/anshnegi2005)

LinkedIn: [Ansh Negi](https://www.linkedin.com/in/ansh-negi-160198290/)

---

⭐ If you like this project, consider giving it a star!
