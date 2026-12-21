# API Log

Server: `python -m uvicorn app:app --reload --port 8000`
Docs: http://127.0.0.1:8000/docs

## 1. POST /predict-risk
Request:
```json
{"customer_id":"C001","order_id":"ORD000902","delivery_time_min":41,"distance_km":4.7,"total_amount":161}
{"order_id":"ORD000902","customer_id":"C001","risk_probability":0.6833,"RISK_THRESHOLD":0.5,"high_risk":true,"latency_ms":0}
{"ticket_text":"My food is late and I want a refund"}
{"category":"refund","confidence":0.9,"latency_ms":0}
{"message":"order ORD000902 status?","session_id":"test1"}
{"answer":"Order details: {order_id: ORD000902, city: Chennai...}","session_id":"test1","latency_ms":7.45}
