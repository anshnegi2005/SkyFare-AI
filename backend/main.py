
from pathlib import Path
from datetime import datetime
from typing import Optional

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PREDICTIONS_FILE = DATA_DIR / "predictions.csv"

MODEL_FILE = BASE_DIR / "flight_model.pkl"
COLUMNS_FILE = BASE_DIR / "model_columns.pkl"

DATA_DIR.mkdir(parents=True, exist_ok=True)

AIRLINES = [
    "IndiGo",
    "Air India",
    "Vistara",
    "SpiceJet",
    "GO FIRST",
    "AirAsia"
]

CITIES = [
    "Delhi",
    "Mumbai",
    "Bangalore",
    "Kolkata",
    "Hyderabad",
    "Chennai"
]

HISTORY_COLUMNS = [
    "time",
    "airline",
    "source",
    "destination",
    "stops",
    "days_left",
    "predicted_price"
]


app = FastAPI(
    title="SkyFare AI",
    description="Flight Fare Prediction API",
    version="1.0.0"
)


class PredictionRequest(BaseModel):
    airline: str
    source: str
    destination: str
    stops: int = Field(ge=0, le=2)
    days_left: int = Field(ge=1, le=45)


def load_model():
    if not MODEL_FILE.exists() or not COLUMNS_FILE.exists():
        raise HTTPException(
            status_code=503,
            detail="Model files not found. Please add flight_model.pkl and model_columns.pkl to the project root."
        )

    try:
        model = joblib.load(MODEL_FILE)
        model_columns = joblib.load(COLUMNS_FILE)
        return model, model_columns

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load model: {str(error)}"
        )


def validate_request(data: PredictionRequest):
    if data.airline not in AIRLINES:
        raise HTTPException(status_code=400, detail="Invalid airline")

    if data.source not in CITIES:
        raise HTTPException(status_code=400, detail="Invalid source city")

    if data.destination not in CITIES:
        raise HTTPException(status_code=400, detail="Invalid destination city")

    if data.source == data.destination:
        raise HTTPException(
            status_code=400,
            detail="Source and destination cannot be the same"
        )


def save_prediction(record: dict):
    try:
        if PREDICTIONS_FILE.exists():
            history = pd.read_csv(PREDICTIONS_FILE)
        else:
            history = pd.DataFrame(columns=HISTORY_COLUMNS)

        new_record = pd.DataFrame([record])
        history = pd.concat([history, new_record], ignore_index=True)

        history.to_csv(PREDICTIONS_FILE, index=False)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to save prediction: {str(error)}"
        )


@app.get("/")
def home():
    return {
        "message": "Welcome to SkyFare AI API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    model_ready = MODEL_FILE.exists() and COLUMNS_FILE.exists()

    return {
        "status": "healthy",
        "model_ready": model_ready
    }


@app.post("/api/predict")
def predict_fare(data: PredictionRequest):
    validate_request(data)

    model, model_columns = load_model()

    try:
        input_data = pd.DataFrame([{
            "stops": data.stops,
            "days_left": data.days_left,
            "airline": data.airline,
            "source": data.source,
            "destination": data.destination
        }])

        input_data = pd.get_dummies(input_data)

        input_data = input_data.reindex(
            columns=model_columns,
            fill_value=0
        )

        prediction = model.predict(input_data)[0]
        predicted_price = round(float(prediction), 2)

        record = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "airline": data.airline,
            "source": data.source,
            "destination": data.destination,
            "stops": data.stops,
            "days_left": data.days_left,
            "predicted_price": predicted_price
        }

        save_prediction(record)

        return {
            "success": True,
            "prediction": record
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


@app.get("/api/predictions")
def get_predictions():
    if not PREDICTIONS_FILE.exists():
        return {
            "success": True,
            "predictions": []
        }

    try:
        history = pd.read_csv(PREDICTIONS_FILE)
        history = history.fillna("")

        return {
            "success": True,
            "predictions": history.to_dict(orient="records")
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to fetch predictions: {str(error)}"
        )


@app.get("/api/analytics")
def get_analytics():
    if not PREDICTIONS_FILE.exists():
        return {
            "total_predictions": 0,
            "average_price": 0,
            "lowest_price": 0,
            "highest_price": 0,
            "predictions": []
        }

    try:
        history = pd.read_csv(PREDICTIONS_FILE)

        if history.empty:
            return {
                "total_predictions": 0,
                "average_price": 0,
                "lowest_price": 0,
                "highest_price": 0,
                "predictions": []
            }

        prices = pd.to_numeric(
            history["predicted_price"],
            errors="coerce"
        ).dropna()

        return {
            "total_predictions": len(history),
            "average_price": round(float(prices.mean()), 2) if not prices.empty else 0,
            "lowest_price": round(float(prices.min()), 2) if not prices.empty else 0,
            "highest_price": round(float(prices.max()), 2) if not prices.empty else 0,
            "predictions": history.fillna("").to_dict(orient="records")
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Analytics failed: {str(error)}"
        )


@app.delete("/api/predictions")
def clear_predictions():
    try:
        if PREDICTIONS_FILE.exists():
            pd.DataFrame(columns=HISTORY_COLUMNS).to_csv(
                PREDICTIONS_FILE,
                index=False
            )

        return {
            "success": True,
            "message": "Prediction history cleared successfully"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to clear predictions: {str(error)}"
        )
