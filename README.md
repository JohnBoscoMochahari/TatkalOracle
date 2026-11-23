# 🚆 Tatkal Oracle: Indian Railways Waitlist Confirmation Forecaster

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-v0.110%2B-009688.svg)](https://fastapi.tiangolo.com)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-v1.4%2B-orange.svg)](https://scikit-learn.org)
[![Model Accuracy](https://img.shields.io/badge/ROC--AUC-0.8579-success.svg)]()
[![High-Conf Accuracy](https://img.shields.io/badge/High--Conf%20Accuracy-90.27%25-brightgreen.svg)]()

> **The Problem:** Millions of travelers booking train tickets for holidays face high waitlist numbers with zero clarity on whether their seats will confirm before final chart preparation.
> 
> **The Solution:** Tatkal Oracle is an AI-powered confirmation probability engine and travel decision oracle. By analyzing route distance, coach class turnover, booking dates, festival rushes, waitlist quota hierarchy, and daily clearing velocity, Tatkal Oracle predicts calibrated confirmation odds, plots day-by-day trajectory curves, warns travelers of the IRCTC drop-dead cancellation deadline, and recommends smart travel alternatives.

---

## 🏗️ Architecture & Project Organization

```text
JONNY/
├── backend/
│   ├── app.py                 # Production FastAPI server with RESTful endpoints
│   ├── predictor.py           # Core ML inference, probability calibration & trajectory engine
│   └── stations_data.py       # Indian railway station metadata, train catalog & festival dates
├── data/
│   └── All_India_IRCTC_Waitlist_Dataset_5000.csv  # 5,000 real-world simulated train booking records
├── models/
│   ├── tatkal_oracle_model.pkl    # Production Calibrated Soft-Voting Ensemble model bundle
│   ├── train_model.py             # Reproducible training & calibration script
│   ├── evaluate_model.py          # Comprehensive validation & metrics report generator
│   └── model_metrics.json         # Persisted test-set benchmarks & confusion matrix
├── notebooks/
│   └── Tatkal_Oracle_Model_Development.ipynb  # Interactive Jupyter notebook for exploration & EDA
├── static/
│   ├── index.html             # Futuristic glassmorphism travel oracle web app
│   ├── css/
│   │   └── style.css          # Responsive design system with dark/light themes
│   └── js/
│       └── app.js             # Interactive controller, live gauge animator & Chart.js graph
├── app.py                     # Root FastAPI entry point
├── run.py                     # One-click startup runner
├── requirements.txt           # Verified Python dependencies
└── README.md                  # Comprehensive project documentation
```

---

## 🧠 Machine Learning Methodology

### 1. The Challenge of Raw Probabilities in Travel
Standard tree-based models (such as uncalibrated Random Forests or Gradient Boosting) output skewed probability distributions that cluster toward 0 or 1. For a traveler deciding whether to cancel a waitlist ticket before charting, a prediction of **75%** must reliably mean that **75 out of 100 similar tickets confirm**.

### 2. Calibrated Soft-Voting Ensemble
Tatkal Oracle deploys an ensemble that combines:
1. **Gradient Boosting Classifier (`GBDT`)**:
   - `n_estimators=180`, `learning_rate=0.06`, `max_depth=4`, `subsample=0.85`
   - Captures non-linear thresholds in waitlist clearing velocity and holiday retention.
2. **Random Forest Classifier (`RF`)**:
   - `n_estimators=200`, `max_depth=12`, `min_samples_split=5`
   - Reduces variance and prevents overfitting on small sub-quotas.
3. **Platt Sigmoid Probability Calibration (`CalibratedClassifierCV`)**:
   - Both models are fitted with 5-fold cross-validated sigmoid scaling to minimize Brier score loss.
4. **Soft Voting Aggregator**:
   - Aggregates calibrated probabilities with weights `[0.65 GBDT, 0.35 RF]`.

### 3. Key Engineered Features
- **`velocity_ratio`**: $\frac{\text{Clearing Velocity}}{\text{Needed Cancellations / Day} + 0.05}$ (Most critical confirmation predictor: 18.6% importance)
- **`cancellations_needed_per_day`**: $\frac{\text{Current WL}}{\text{Days to Departure} + 1}$
- **`wl_reduction`**: Initial WL position minus Current WL position
- **`wl_drop_ratio`**: Proportion of initial waitlist queue already eliminated
- **`is_festival_season`**: Automatically flagged using a calendar of 14 major Indian holidays (Diwali, Chhath, Durga Puja, Holi, Summer rush)
- **`is_weekend`**: Saturday/Sunday travel surge detection
- **`waitlist_type`**: Priority hierarchy (`GNWL` > `RLWL` > `PQWL` > `RSWL` > `TQWL`)

### 4. Benchmark Performance (Holdout Test Set)

| Metric | Result | Benchmark Quality |
| :--- | :--- | :--- |
| **ROC-AUC Score** | **0.8579** | Outstanding discrimination |
| **Brier Score Loss** | **0.1372** | Highly calibrated ($< 0.15$ target) |
| **Overall Accuracy** | **79.80%** | Robust generalization |
| **High-Confidence Coverage** | **63.7%** | Covers vast majority of passenger queries |
| **High-Confidence Accuracy** | **90.27%** | >90% precision on actionable Green/Red verdicts |
| **F1 Score** | **0.8595** | Balanced precision & recall |

---

## 🎨 Interactive Frontend Features

1. **Animated Confirmation Speedometer Gauge**:
   - Semi-circular SVG gauge with animated needle and dynamic glowing zones:
     - 🟢 **Green Zone ($\ge 70\%$)**: High confirmation odds. Passenger can hold ticket with confidence.
     - 🟡 **Yellow Zone ($40\% - 69\%$)**: 50/50 borderline. Daily monitoring and Tatkal fallback recommended.
     - 🔴 **Red Zone ($< 40\%$)**: High risk. Urgent booking of alternate travel required.
2. **Dynamic Route & Distance Autocomplete**:
   - Select from 36 Indian railway stations and 34 real trains (Rajdhani, Shatabdi, Vande Bharat, Superfast).
   - One-click station swapping with auto-populated rail distances and zones.
3. **Automatic Festival Rush Detection**:
   - Automatically cross-references travel dates with Indian festival dates (Diwali, Chhath, Holi, Durga Puja, Eid, etc.) and alerts users of suppressed cancellation rates.
4. **Drop-Dead Cancellation Alert**:
   - Calculates the exact 48-hour deadline to cancel tickets before higher IRCTC cancellation charges (25% or 50%) kick in.
5. **Day-by-Day Trajectory Curve**:
   - Responsive Chart.js timeline showing projected confirmation probability evolution up to final charting.
6. **Explainable AI Factor Cards**:
   - Transparent impact scores showing why a ticket is likely or unlikely to confirm.
7. **Interactive "What-If" Sensitivity Slider**:
   - Drag a slider in real time to simulate what happens if 5, 10, or 20 more seats clear.
8. **Instant PNR Audit Mode**:
   - Fast audit tab for users who just want to enter their 10-digit PNR and current waitlist number.
9. **Dark / Light Theme Toggle**:
   - Clean, persistent aesthetic switching with custom CSS design tokens.

---

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure Python 3.10+ is installed on your system.

### 2. Installation
```bash
# Clone or navigate to the repository
cd JONNY

# Install dependencies
pip install -r requirements.txt
```

### 3. Launching the Application
```bash
# Start the full application (Backend + Frontend)
python run.py
```
Open your browser and navigate to:
```
http://127.0.0.1:8000
```

---

## 📡 API Reference

### 1. Predict Confirmation Odds
`POST /predict`
```json
{
  "train_no": "12301",
  "source": "HWH",
  "destination": "NDLS",
  "travel_class": "3A",
  "quota": "GN",
  "waitlist_type": "GNWL",
  "booking_date": "2026-11-10",
  "journey_date": "2026-12-05",
  "initial_wl_position": 35,
  "current_wl_position": 12
}
```
**Response:**
```json
{
  "probability": 92.6,
  "probability_range": { "lower": 89.4, "upper": 95.8, "confidence_margin": 3.2 },
  "speedometer_zone": "GREEN",
  "zone_label": "High Confirmation Odds",
  "zone_color": "#10b981",
  "verdict": "Very High Chance of Confirmation! Your seat is on track to confirm before final chart preparation.",
  "cancellation_info": {
    "flat_penalty_deadline": "2026-12-03 08:00",
    "days_to_travel": 16,
    "refund_advice": "Cancel before 48 hours to incur only flat clerkage fee..."
  },
  "factors": [ ... ],
  "trajectory": [ ... ],
  "alternatives": [ ... ]
}
```

### 2. Fast PNR Audit
`POST /quick-check`
```json
{
  "pnr": "4591180832",
  "train_no": "12301",
  "travel_class": "3A",
  "waitlist_type": "GNWL",
  "current_wl": 15,
  "days_to_go": 7
}
```

### 3. What-If Simulation
`POST /simulate-what-if`
```json
{
  "base_request": { ... },
  "wl_adjustment": -10,
  "days_adjustment": 0
}
```

---

## 🛠️ Retraining & Evaluation Scripts

To retrain the model and regenerate metrics at any time:
```bash
# Retrain and calibrate the production model
python models/train_model.py

# Run comprehensive validation benchmarks
python models/evaluate_model.py
```

---

## 📜 License
This project is licensed under the MIT License. Developed for railway passenger empowerment.
