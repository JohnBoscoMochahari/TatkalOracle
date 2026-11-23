"""
app.py — Production FastAPI Backend for Tatkal Oracle
Provides RESTful APIs for waitlist probability predictions, route explorer, and simulations.
"""

import os
from contextlib import asynccontextmanager
from typing import Optional
from datetime import datetime, date, timedelta

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.predictor import TatkalOraclePredictor
from backend.stations_data import (
    STATIONS,
    TRAINS,
    ZONES,
    CLASSES,
    QUOTAS,
    WAITLIST_TYPES,
    FESTIVAL_CALENDAR,
)

# Global predictor instance populated during app lifespan
oracle: Optional[TatkalOraclePredictor] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize ML model cleanly during FastAPI startup."""
    global oracle
    oracle = TatkalOraclePredictor()
    yield
    oracle = None


# Initialize FastAPI App
app = FastAPI(
    title="Tatkal Oracle API — Indian Railways Waitlist Confirmation Intelligence",
    description="State-of-the-art AI/ML probability oracle predicting ticket confirmation odds before chart preparation.",
    version="2.0.0",
    lifespan=lifespan,
)

# Enable CORS for cross-origin frontend support
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_oracle() -> TatkalOraclePredictor:
    if oracle is None:
        raise HTTPException(status_code=503, detail="Prediction engine is still initializing.")
    return oracle


class PredictRequest(BaseModel):
    train_no: Optional[str] = Field(None, description="IRCTC 5-digit train number (e.g., '12301')")
    source: Optional[str] = Field("NDLS", description="Origin station code (e.g., 'NDLS', 'HWH')")
    destination: Optional[str] = Field("HWH", description="Destination station code (e.g., 'HWH', 'CSMT')")
    railway_zone: Optional[str] = Field(None, description="Railway Zone (e.g., 'NR', 'ER')")
    distance_km: Optional[int] = Field(None, description="Journey distance in kilometers")
    travel_class: Optional[str] = Field("3A", description="Travel class (1A, 2A, 3A, 3E, CC, SL)")
    quota: Optional[str] = Field("GN", description="Quota (GN, TQ, SS, LD, PT)")
    waitlist_type: Optional[str] = Field("GNWL", description="Waitlist type (GNWL, RLWL, PQWL, TQWL, RSWL)")
    booking_date: Optional[str] = Field(None, description="Date ticket was booked (YYYY-MM-DD)")
    journey_date: Optional[str] = Field(None, description="Date of train departure (YYYY-MM-DD)")
    initial_wl_position: int = Field(25, description="Initial waitlist number at time of booking")
    current_wl_position: int = Field(15, description="Current waitlist number right now")
    wl_movement_velocity: Optional[float] = Field(None, description="Daily waitlist clearance velocity (optional)")
    is_festival_season: Optional[int] = Field(None, description="1 if festival season, 0 if normal season")


class QuickCheckRequest(BaseModel):
    pnr: Optional[str] = Field(None, description="10-digit IRCTC PNR number (optional)")
    train_no: Optional[str] = Field("12301", description="Train number")
    travel_class: str = Field("3A", description="Class code")
    waitlist_type: str = Field("GNWL", description="Waitlist type")
    current_wl: int = Field(15, description="Current waitlist number")
    days_to_go: int = Field(7, description="Days remaining until departure")


class WhatIfRequest(BaseModel):
    base_request: PredictRequest
    wl_adjustment: int = Field(0, description="Hypothetical change in waitlist position (+/-)")
    days_adjustment: int = Field(0, description="Hypothetical change in days to departure (+/-)")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Tatkal Oracle Intelligence API",
        "version": "2.0.0",
        "model_loaded": oracle is not None,
        "engine": "Calibrated Soft-Voting Ensemble (Gradient Boosting + Random Forest)",
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/meta")
def get_metadata():
    """Returns Indian Railways domain catalogue for dynamic frontend dropdowns."""
    return {
        "stations": list(STATIONS.values()),
        "trains": list(TRAINS.values()),
        "zones": ZONES,
        "classes": CLASSES,
        "quotas": QUOTAS,
        "waitlist_types": WAITLIST_TYPES,
        "festival_calendar": FESTIVAL_CALENDAR,
    }


@app.post("/predict")
def predict_confirmation(req: PredictRequest):
    """Computes calibrated confirmation odds, velocity trajectory, drop-dead date, and recommendations."""
    predictor = get_oracle()
    try:
        req_dict = req.model_dump()
        return predictor.predict(req_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/quick-check")
def quick_check(req: QuickCheckRequest):
    """Fast estimation based on PNR or simplified travel snapshot."""
    predictor = get_oracle()
    today = date.today()
    j_date = today + timedelta(days=max(1, req.days_to_go))

    predict_payload = {
        "train_no": req.train_no,
        "travel_class": req.travel_class,
        "waitlist_type": req.waitlist_type,
        "initial_wl_position": int(req.current_wl * 1.3),
        "current_wl_position": req.current_wl,
        "booking_date": today.isoformat(),
        "journey_date": j_date.isoformat(),
    }

    result = predictor.predict(predict_payload)
    return {
        "pnr": req.pnr or "SIMULATED",
        "probability": result["probability"],
        "speedometer_zone": result["speedometer_zone"],
        "zone_label": result["zone_label"],
        "zone_color": result["zone_color"],
        "verdict": result["verdict"],
        "cancellation_info": result["cancellation_info"],
        "key_factors": result["factors"][:3],
        "alternatives": result["alternatives"],
    }


@app.post("/simulate-what-if")
def simulate_what_if(req: WhatIfRequest):
    """Explores hypothetical scenarios (e.g. if WL drops faster, or date shifted)."""
    predictor = get_oracle()
    base_dict = req.base_request.model_dump()

    # 1. Base prediction
    base_res = predictor.predict(base_dict)

    # 2. Adjusted prediction
    adjusted_dict = base_dict.copy()
    adjusted_dict["current_wl_position"] = max(1, base_dict["current_wl_position"] + req.wl_adjustment)

    if req.days_adjustment != 0:
        try:
            curr_j_dt = datetime.strptime(
                base_dict.get("journey_date") or date.today().isoformat(), "%Y-%m-%d"
            ).date()
            new_j_dt = curr_j_dt + timedelta(days=req.days_adjustment)
            adjusted_dict["journey_date"] = new_j_dt.isoformat()
        except Exception:
            pass

    adjusted_res = predictor.predict(adjusted_dict)

    prob_diff = round(adjusted_res["probability"] - base_res["probability"], 1)

    return {
        "original_probability": base_res["probability"],
        "simulated_probability": adjusted_res["probability"],
        "probability_difference": prob_diff,
        "simulated_zone": adjusted_res["speedometer_zone"],
        "simulated_zone_color": adjusted_res["zone_color"],
        "insight": (
            f"If waitlist moves by {req.wl_adjustment} spots, your confirmation odds shift by "
            f"{'+' if prob_diff > 0 else ''}{prob_diff}%."
        ),
    }


# Path setup for static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


@app.get("/")
def serve_root():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Tatkal Oracle API is running. Frontend index.html not found."}


@app.get("/classic")
def get_classic_ui():
    classic_path = os.path.join(static_dir, "classic.html")
    if os.path.exists(classic_path):
        return FileResponse(classic_path)
    return RedirectResponse(url="/")


# Mount static assets under /static prefix to avoid query parameter loop conflicts
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")