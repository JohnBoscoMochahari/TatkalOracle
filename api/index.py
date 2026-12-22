import json
import math
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Load exact StandardScaler + LogisticRegression weights exported from tatkal_oracle_tuned.pkl
WEIGHTS_PATH = Path(__file__).resolve().parent / "model_weights.json"
with WEIGHTS_PATH.open("r", encoding="utf-8") as f:
    MODEL_DATA = json.load(f)

FEATURE_COLUMNS = MODEL_DATA["columns"]
MEANS = MODEL_DATA["mean"]
SCALES = MODEL_DATA["scale"]
COEFS = MODEL_DATA["coef"]
INTERCEPT = MODEL_DATA["intercept"]

NUMERIC_FIELDS = {
    "source_is_junction",
    "destination_is_junction",
    "days_before_journey",
    "departure_month",
    "departure_day",
    "is_weekend",
    "is_festival_season",
    "booking_wl_position",
    "current_wl_position",
    "num_passengers",
}

app = FastAPI(
    title="Tatkal Oracle API",
    description="AI/ML backend for predicting Indian Railways waitlist confirmation probability.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TicketRequest(BaseModel):
    train_number: Optional[str] = "N/A"
    train_type: str
    source_code: str
    source_zone: str
    source_is_junction: int
    destination_code: str
    destination_zone: str
    destination_is_junction: int
    days_before_journey: int
    departure_month: Optional[int] = 1
    departure_day: Optional[int] = 1
    day_of_week: str
    is_weekend: int
    is_festival_season: int
    travel_class: str
    quota: str
    waitlist_type: str
    booking_wl_position: int
    current_wl_position: int
    num_passengers: int


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1.0 + exp_z)


def _predict_probability(ticket_data: dict) -> float:
    # Build the exact same sparse feature map as pd.get_dummies on a 1-row DataFrame
    features = {}
    for key, val in ticket_data.items():
        if key in NUMERIC_FIELDS:
            features[key] = float(val) if val is not None else 0.0
        elif val is not None:
            features[f"{key}_{val}"] = 1.0

    z = INTERCEPT
    for col, mean, scale, coef in zip(FEATURE_COLUMNS, MEANS, SCALES, COEFS):
        x = features.get(col, 0.0)
        z += coef * ((x - mean) / scale)
    return _sigmoid(z)


@app.get("/")
@app.get("/api")
@app.get("/api/")
@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "service": "Tatkal Oracle AI/ML API",
        "model_loaded": True,
        "features": len(FEATURE_COLUMNS),
    }


@app.post("/predict")
@app.post("/api/predict")
def predict_ticket(ticket: TicketRequest):
    try:
        ticket_data = ticket.model_dump()
        train_number = ticket_data.pop("train_number", "N/A")

        prob = _predict_probability(ticket_data)
        prob_pct = round(prob * 100, 2)

        if prob >= 0.80:
            verdict = "HIGH CHANCE (Likely to Confirm)"
            confidence = "High"
        elif prob <= 0.20:
            verdict = "LOW CHANCE (Unlikely to Confirm)"
            confidence = "High"
        elif prob_pct >= 45:
            verdict = "MODERATE CHANCE (Borderline / Possible RAC)"
            confidence = "Moderate"
        else:
            verdict = "LOW CHANCE (Unlikely to Confirm)"
            confidence = "Moderate"

        return {
            "train_number": train_number,
            "probability_pct": prob_pct,
            "confirmed_prediction": int(prob >= 0.50),
            "confidence": confidence,
            "verdict": verdict,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
