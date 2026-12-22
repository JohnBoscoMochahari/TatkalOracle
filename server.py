from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from api.index import TicketRequest, health_check, predict_ticket

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Tatkal Oracle",
    description="Web UI and FastAPI ML backend for predicting Indian Railways waitlist confirmation probability.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def serve_index():
    return FileResponse(BASE_DIR / "index.html", media_type="text/html")


@app.get("/train.csv")
def serve_train_csv():
    return FileResponse(BASE_DIR / "train.csv", media_type="text/csv")


@app.get("/api")
@app.get("/api/")
@app.get("/api/health")
def api_health():
    return health_check()


@app.post("/predict")
@app.post("/api/predict")
def api_predict(ticket: TicketRequest):
    return predict_ticket(ticket)
