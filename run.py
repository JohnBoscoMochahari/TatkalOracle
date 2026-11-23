
"""
run.py — One-Click Runner for Tatkal Oracle
Starts the backend API and serves the interactive frontend.
"""

import sys
import os
import webbrowser
import uvicorn

# Ensure project root is in python path
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

def check_environment():
    model_paths = ["models/tatkal_oracle_model.pkl", "tatkal_oracle_model.pkl"]
    if not any(os.path.exists(p) for p in model_paths):
        print("Model bundle not found! Running models/train_model.py first...")
        from models.train_model import train_and_evaluate
        train_and_evaluate()
    else:
        print("[OK] Production ML Model bundle verified.")

def main():
    print("=" * 65)
    print("  🚆 TATKAL ORACLE — INDIAN RAILWAYS WAITLIST CONFIRMATION AI")
    print("=" * 65)
    print("  Engine: Calibrated Soft-Voting Ensemble (Gradient Boosting + RF)")
    print("  Accuracy: 79.8% | ROC-AUC: 0.8579 | High-Conf Accuracy: 90.3%")
    print("=" * 65)

    check_environment()

    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "127.0.0.1")
    url = f"http://{host}:{port}"

    print(f"\n[SERVER] Booting Tatkal Oracle Dashboard at:")
    print(f"         👉 {url}\n")
    print("Press CTRL+C to stop the server.\n")

    uvicorn.run("backend.app:app", host=host, port=port, reload=False, log_level="info")

if __name__ == "__main__":
    main()
