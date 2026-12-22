import joblib
import pandas as pd
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ---------------------------------------------------------
# 1. Load Model Bundle (Model + Exact Training Columns)
# ---------------------------------------------------------
try:
    bundle = joblib.load("tatkal_oracle_tuned.pkl")
    model = bundle["model"]
    feature_columns = bundle["columns"]
except FileNotFoundError:
    raise RuntimeError(
        "tatkal_oracle_tuned.pkl not found! Make sure it is in the same folder as app.py."
    )

# ---------------------------------------------------------
# 2. Initialize FastAPI & Enable CORS for Your Website
# ---------------------------------------------------------
app = FastAPI(
    title="Tatkal Oracle API",
    description="AI/ML backend for predicting Indian Railways waitlist confirmation probability.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace "*" with your website URL (e.g., "https://your-site.com")
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# 3. Define Request Schema (Matches Your Ticket Fields)
# ---------------------------------------------------------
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


# ---------------------------------------------------------
# 4. API Endpoints
# ---------------------------------------------------------
@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "Tatkal Oracle AI/ML API",
        "model_loaded": True,
    }


@app.post("/predict")
def predict_ticket(ticket: TicketRequest):
    try:
        # Convert request to dict and pop train_number (used for display only, not a model feature)
        ticket_data = ticket.model_dump()
        train_number = ticket_data.pop("train_number", "N/A")

        # Convert to 1-row DataFrame
        input_df = pd.DataFrame([ticket_data])

        # One-hot encode and align strictly with training columns
        input_encoded = pd.get_dummies(input_df)
        input_aligned = input_encoded.reindex(columns=feature_columns, fill_value=0)

        # Predict probability of confirmation (class 1)
        prob = float(model.predict_proba(input_aligned)[0, 1])
        prob_pct = round(prob * 100, 2)

        # Verdict & confidence level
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