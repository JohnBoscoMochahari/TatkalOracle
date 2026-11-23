"""
Tatkal Oracle — Main Application Entry Point
Mounts and runs the full FastAPI backend and interactive frontend.
"""

import sys
import os
import uvicorn

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Import the production FastAPI instance
from backend.app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Starting Tatkal Oracle Server on http://127.0.0.1:{port} ...")
    uvicorn.run("backend.app:app", host="127.0.0.1", port=port, reload=False)
