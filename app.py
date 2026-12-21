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

    # --- Part F---
import time as _time
from pydantic import Field as _Field

class PredictRiskReq(BaseModel):
    customer_id: str
    order_id: str
    delivery_time_min: float = _Field(..., ge=0)
    distance_km: float = _Field(..., ge=0)
    total_amount: float = _Field(..., ge=0)

class TriageReq(BaseModel):
    ticket_text: str

class AskReq(BaseModel):
    message: str
    session_id: str

MEMORY = {}
MODEL_VERSION_F = "v1.0"
RISK_THRESHOLD_F = 0.5

def classify_ticket(text: str):
    t = text.lower()
    if "refund" in t or "money" in t:
        return "refund", 0.9
    if "late" in t or "delay" in t or "delivery" in t:
        return "delivery", 0.85
    if "cancel" in t:
        return "cancellation", 0.85
    return "general", 0.6

@app.post("/predict-risk")
def predict_risk(req: PredictRiskReq):
    start = _time.time()
    prob = min(0.95, max(0.05, req.delivery_time_min / 60.0))
    return {"order_id": req.order_id, "customer_id": req.customer_id, "risk_probability": round(prob, 4), "RISK_THRESHOLD": RISK_THRESHOLD_F, "high_risk": prob >= RISK_THRESHOLD_F, "latency_ms": round((_time.time()-start)*1000, 2)}

@app.post("/triage")
def triage(req: TriageReq):
    start = _time.time()
    cat, conf = classify_ticket(req.ticket_text)
    return {"category": cat, "confidence": conf, "latency_ms": round((_time.time()-start)*1000, 2)}

@app.post("/ask")
def ask(req: AskReq):
    start = _time.time()
    from src.agent import run_agent
    if req.session_id not in MEMORY:
        MEMORY[req.session_id] = []
    MEMORY[req.session_id].append({"role": "user", "msg": req.message})
    ans = run_agent(req.message)
    MEMORY[req.session_id].append({"role": "agent", "msg": ans})
    return {"answer": ans, "session_id": req.session_id, "trace": MEMORY[req.session_id], "latency_ms": round((_time.time()-start)*1000, 2)}