"""
train_model.py — Production ML Model Training Script
Trains, calibrates, and evaluates the Tatkal Oracle ML Model.
"""

import os
import sys
import json
from datetime import datetime
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import (
    accuracy_score, roc_auc_score, brier_score_loss, log_loss,
    f1_score, precision_score, recall_score, confusion_matrix, classification_report
)
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline


def find_dataset_path():
    candidates = [
        "All_India_IRCTC_Waitlist_Dataset_5000.csv",
        "data/All_India_IRCTC_Waitlist_Dataset_5000.csv",
        "../data/All_India_IRCTC_Waitlist_Dataset_5000.csv",
        "../All_India_IRCTC_Waitlist_Dataset_5000.csv"
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Could not locate All_India_IRCTC_Waitlist_Dataset_5000.csv")


def engineer_features(df_raw: pd.DataFrame) -> pd.DataFrame:
    df = df_raw.copy()
    df["journey_date"] = pd.to_datetime(df["journey_date"])
    df["booking_date"] = pd.to_datetime(df["booking_date"])
    
    df["train_number"] = df["train_number"].astype(str)
    df["journey_month"] = df["journey_date"].dt.month
    df["day_of_week"] = df["journey_date"].dt.strftime("%A")
    
    # Feature engineering for waitlist clearance dynamics
    df["wl_reduction"] = np.maximum(0, df["initial_wl_position"] - df["current_wl_position"])
    df["cancellations_needed_per_day"] = df["current_wl_position"] / (df["days_to_departure"] + 1.0)
    df["velocity_ratio"] = df["wl_movement_velocity"] / (df["cancellations_needed_per_day"] + 0.05)
    df["wl_drop_ratio"] = df["wl_reduction"] / (df["initial_wl_position"] + 1.0)
    df["is_last_minute"] = (df["days_to_departure"] <= 3).astype(int)
    
    return df


def train_and_evaluate():
    print("=" * 70)
    print("Tatkal Oracle ML Model Training & Probability Calibration")
    print("=" * 70)

    dataset_path = find_dataset_path()
    print(f"Loading dataset from: {dataset_path}")
    raw_df = pd.read_csv(dataset_path)
    print(f"Dataset shape: {raw_df.shape}")

    df = engineer_features(raw_df)

    categorical_cols = [
        "train_number", "source_station", "destination_station", "railway_zone",
        "travel_class", "quota", "waitlist_type", "day_of_week"
    ]
    numeric_cols = [
        "distance_km", "days_to_departure", "is_weekend", "is_festival_season",
        "initial_wl_position", "current_wl_position", "wl_movement_velocity",
        "journey_month", "wl_reduction", "cancellations_needed_per_day",
        "velocity_ratio", "wl_drop_ratio", "is_last_minute"
    ]

    all_features = categorical_cols + numeric_cols
    X = df[all_features]
    y = df["confirmed"]

    print(f"Features: {len(all_features)} ({len(categorical_cols)} categorical, {len(numeric_cols)} numeric)")
    print(f"Class Distribution: Confirmed = {y.sum()} ({y.mean()*100:.1f}%), Waitlisted/Cancelled = {len(y) - y.sum()} ({(1-y.mean())*100:.1f}%)")

    # Stratified Train/Test Split (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"Training samples: {len(X_train)}, Testing samples: {len(X_test)}")

    # Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_cols),
            ("num", StandardScaler(), numeric_cols)
        ]
    )

    # 1. Base Gradient Boosting Classifier
    gb = GradientBoostingClassifier(
        n_estimators=180,
        learning_rate=0.06,
        max_depth=4,
        subsample=0.85,
        random_state=42
    )

    # 2. Base Random Forest Classifier
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_split=5,
        random_state=42
    )

    # Calibrate both estimators with 5-fold cross-validation via Platt Sigmoid Scaling
    print("Calibrating Gradient Boosting (Platt Sigmoid)...")
    cal_gb = CalibratedClassifierCV(estimator=gb, method="sigmoid", cv=5)
    print("Calibrating Random Forest (Platt Sigmoid)...")
    cal_rf = CalibratedClassifierCV(estimator=rf, method="sigmoid", cv=5)

    # Soft Voting Ensemble
    ensemble = VotingClassifier(
        estimators=[("gb", cal_gb), ("rf", cal_rf)],
        voting="soft",
        weights=[0.65, 0.35]
    )

    full_pipeline = Pipeline(steps=[
        ("prep", preprocessor),
        ("clf", ensemble)
    ])

    print("Fitting production pipeline...")
    full_pipeline.fit(X_train, y_train)

    # Train standalone GBDT on full features to extract clean feature importances
    print("Extracting feature importances from base estimator...")
    X_train_trans = preprocessor.transform(X_train)
    gb_standalone = GradientBoostingClassifier(
        n_estimators=150, learning_rate=0.06, max_depth=4, random_state=42
    )
    gb_standalone.fit(X_train_trans, y_train)

    cat_feature_names = preprocessor.named_transformers_["cat"].get_feature_names_out(categorical_cols).tolist()
    all_transformed_names = cat_feature_names + numeric_cols
    feature_importances = dict(zip(all_transformed_names, [float(x) for x in gb_standalone.feature_importances_]))

    # Top features
    top_features = sorted(feature_importances.items(), key=lambda x: x[1], reverse=True)[:15]
    print("\nTop 10 Influential Features:")
    for f, imp in top_features[:10]:
        print(f"  - {f:35s}: {imp*100:5.2f}%")

    # Evaluation on Holdout Test Set
    test_probs = full_pipeline.predict_proba(X_test)[:, 1]
    test_preds = (test_probs >= 0.50).astype(int)

    acc = float(accuracy_score(y_test, test_preds))
    auc = float(roc_auc_score(y_test, test_probs))
    brier = float(brier_score_loss(y_test, test_probs))
    ll = float(log_loss(y_test, test_probs))
    f1 = float(f1_score(y_test, test_preds))
    prec = float(precision_score(y_test, test_preds))
    rec = float(recall_score(y_test, test_preds))
    cm = confusion_matrix(y_test, test_preds).tolist()

    # High Confidence Subsets (Green >= 75% or Red <= 25%)
    high_conf_mask = (test_probs >= 0.75) | (test_probs <= 0.25)
    high_conf_cov = float(high_conf_mask.mean())
    high_conf_acc = float(accuracy_score(y_test[high_conf_mask], test_preds[high_conf_mask]))

    print("\n" + "=" * 50)
    print("MODEL EVALUATION RESULTS (Test Set)")
    print("=" * 50)
    print(f"Overall Accuracy:           {acc * 100:.2f}%")
    print(f"ROC-AUC Score:              {auc:.4f}")
    print(f"Brier Score Loss:           {brier:.4f} (lower is better, calibrated < 0.15)")
    print(f"Log Loss:                   {ll:.4f}")
    print(f"Precision:                  {prec:.4f}")
    print(f"Recall:                     {rec:.4f}")
    print(f"F1-Score:                   {f1:.4f}")
    print(f"High-Confidence Coverage:   {high_conf_cov * 100:.1f}%")
    print(f"High-Confidence Accuracy:   {high_conf_acc * 100:.2f}%")
    print("\nConfusion Matrix:")
    print(f"  [TN={cm[0][0]}, FP={cm[0][1]}]")
    print(f"  [FN={cm[1][0]}, TP={cm[1][1]}]")
    print("\nClassification Report:\n", classification_report(y_test, test_preds))

    # Reliability Curve Check
    prob_true, prob_pred = calibration_curve(y_test, test_probs, n_bins=10)
    print("Calibration Curve Bins (Predicted Prob vs Empirical True Prob):")
    for pp, pt in zip(prob_pred, prob_true):
        print(f"  Pred: {pp*100:5.1f}% -> True: {pt*100:5.1f}% (Diff: {abs(pp-pt)*100:4.1f}%)")

    # Bundle artifacts
    model_bundle = {
        "pipeline": full_pipeline,
        "categorical_cols": categorical_cols,
        "numeric_cols": numeric_cols,
        "all_features": all_features,
        "transformed_feature_names": all_transformed_names,
        "feature_importances": feature_importances,
        "metrics": {
            "accuracy": acc,
            "roc_auc": auc,
            "brier_score": brier,
            "log_loss": ll,
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "high_conf_coverage": high_conf_cov,
            "high_conf_accuracy": high_conf_acc,
            "confusion_matrix": cm
        },
        "version": "2.0.0-production",
        "trained_at": datetime.now().isoformat()
    }

    # Save to models/ and root
    os.makedirs("models", exist_ok=True)
    model_save_path = "models/tatkal_oracle_model.pkl"
    joblib.dump(model_bundle, model_save_path)
    print(f"\nSaved production model bundle to: {model_save_path}")

    # Also update root model for legacy compatibility
    joblib.dump(model_bundle, "tatkal_oracle_model.pkl")
    print("Updated root 'tatkal_oracle_model.pkl' for seamless backward compatibility!")

    # Save metrics JSON
    with open("models/model_metrics.json", "w", encoding="utf-8") as f:
        json.dump(model_bundle["metrics"], f, indent=2)
    print("Saved evaluation metrics to models/model_metrics.json")

    return model_bundle


if __name__ == "__main__":
    train_and_evaluate()
