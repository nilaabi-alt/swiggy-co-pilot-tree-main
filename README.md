# Swiggy Care Copilot

A lightweight, browser-based support workspace that helps a care agent assess refund risk, triage incoming tickets, and draft answers grounded in a small, inspectable policy library.

> **Prototype notice:** This project uses fictional sample orders, tickets, and illustrative policies. It is not connected to Swiggy systems and must not be used to make real customer or refund decisions. Risk scores are transparent heuristics, not a trained or validated model. Refund decisions always require human review.

## What it does

- **Refund risk:** calculates a 0–100 heuristic score from order value, reported issue, delivery delay, prior claims, and evidence. Shows the factors behind the score and a review recommendation; never issues a refund automatically.
- **Ticket triage:** assigns an issue category, urgency, suggested team, and response-time target from the ticket details. Agents can filter, search, open, and update tickets.
- **Policy assistant:** retrieves relevant passages from the bundled illustrative policy library and drafts a response with its source. It explicitly asks for human help when no policy supports an answer.
- **Agent workspace:** provides an inbox, case details, suggested reply, and a policy Q&A panel in a responsive single-page interface.

## Run locally

No build step, package installation, API key, or external service is required. From the project directory, start Python's static file server:

```powershell
python -m http.server 8000
```

Open [http://localhost:8000](http://localhost:8000).

## Risk scoring

The score starts at 12 and adds bounded, inspectable signals:

| Signal | Points |
| --- | ---: |
| Order value: ₹1,500+ / ₹700+ / below | +28 / +18 / +8 |
| Customer reports a missing or incorrect item | +18 |
| Delivery delay: 60+ / 30+ / under 30 minutes | +20 / +12 / +4 |
| Prior refund claims: 3+ / 1–2 / none | +20 / +8 / 0 |
| Customer supplied photo or other evidence | −8 |

The result is clamped to 0–100. Scores below 35 are labelled low, 35–64 medium, and 65+ high. A high score means **review carefully**, not deny a claim. This deliberately simple heuristic is for demonstrating explainable workflow design; it has no predictive validity.

## Project structure

- `index.html` — accessible single-page application shell
- `styles.css` — responsive visual system
- `app.js` — sample data, triage/risk logic, policy retrieval, and interactions
- `tests/test_app.py` — dependency-free structural smoke tests

## Validation

```powershell
python -m unittest discover -s tests -v
```

All data is local, synthetic, and reset when the page reloads. No customer information is collected, stored, or sent anywhere.

## Part D - RAG
- `python -m src.rag` - builds embeddings (12 chunks, 384-dim)
- `python -m src.eval_rag` - Hit@3: 12/12 = 1.00
- `python -m pytest -q` - 11 passed
- Mock LLM answers ONLY from policy context, cites [Pxx]. Off-topic -> "No policy found"

## Part E - FastAPI

```powershell
python -m uvicorn app:app --reload --port 8000

Docs: http://127.0.0.1:8000/docs

- `POST /predict-risk` -> risk 0.6833, high_risk true, 200 OK
- `POST /triage` -> refund, confidence 0.9, 200 OK
- `POST /ask` -> trace + latency 7.45 ms, 200 OK

Full log: `docs/api_log.md`

