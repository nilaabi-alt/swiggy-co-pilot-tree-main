# app.py
import joblib
import pandas as pd
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="Swiggy Co-Pilot - Refund Prediction API")

# Load model
bundle = joblib.load(ROOT / "models" / "best_model.pkl")
model = bundle["model"]
FEATURES = bundle["features"]
THRESHOLD = bundle.get("threshold", 0.2)

class OrderInput(BaseModel):
    delay_min: float = 20
    is_late: int = 1
    is_very_late: int = 0
    value_per_item: float = 200
    items_count: int = 2
    order_value_inr: float = 400
    orders_last_90d: float = 5
    avg_order_value_inr: float = 350
    customer_tenure_days: float = 200
    is_weekend: int = 0
    ticket_count: int = 1
    has_ticket: int = 1
    segment: int = 0

@app.get("/health")
def health():
    return {"status": "ok", "model": "RandomForest", "threshold": THRESHOLD}

@app.post("/predict")
def predict(inp: OrderInput):
    df = pd.DataFrame([inp.model_dump()])[FEATURES]
    prob = float(model.predict_proba(df)[0, 1])
    pred = int(prob >= THRESHOLD)
    risk = "HIGH" if prob >= 0.5 else ("MEDIUM" if prob >= 0.2 else "LOW")
    return {
        "refund_probability": round(prob, 3),
        "refund_predicted": pred,
        "risk_level": risk,
        "threshold_used": THRESHOLD,
        "recommendation": "Offer proactive voucher / priority support" if pred == 1 else "No action needed"
    }