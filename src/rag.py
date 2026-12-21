# src/rag.py
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.text import preprocess

ROOT = Path(__file__).resolve().parents[1]

# Help articles - namma knowledge base (ground truth)
DOCS = [
    {"id": "REFUND_01", "title": "Refund Status", "text": "Refund status refund money refund amount. If refund is promised, it takes 3 to 5 business days to reflect in your original payment method. Check bank statement for refund. If refund not received after 5 days, raise ticket with order id."},
    {"id": "LATE_01", "title": "Late Delivery", "text": "If order is late by more than 20 minutes, you are eligible for a voucher. Check promised ETA vs actual delivery time in app. Contact support for compensation."},
    {"id": "WRONG_01", "title": "Wrong Item", "text": "If you got wrong item, take photo, do not eat it, raise ticket within 2 hours. Refund or replacement will be issued after verification."},
    {"id": "COLD_01", "title": "Cold Food", "text": "If food arrived cold, raise ticket with photo. You will get partial refund or voucher based on delay and temperature issue."},
    {"id": "CHARGE_01", "title": "Double Charge", "text": "If charged twice, check bank statement for duplicate transaction. One charge auto-reverses in 3 days. If both settled, raise ticket with transaction id."},
    {"id": "PARTNER_01", "title": "Partner Behaviour", "text": "If delivery partner was rude, report with order id and time. Behaviour issues are reviewed within 24 hours and partner is counselled."},
]

def build_index():
    docs_df = pd.DataFrame(DOCS)
    docs_df["clean"] = docs_df["text"].apply(preprocess)
    vectorizer = TfidfVectorizer(max_features=500)
    X = vectorizer.fit_transform(docs_df["clean"])
    return docs_df, vectorizer, X

def retrieve(query: str, k: int = 2):
    docs_df, vectorizer, X = build_index()
    q = vectorizer.transform([preprocess(query)])
    sims = cosine_similarity(q, X)[0]
    top_idx = sims.argsort()[::-1][:k]
    results = []
    for i in top_idx:
        results.append({"id": docs_df.iloc[i]["id"], "title": docs_df.iloc[i]["title"], "text": docs_df.iloc[i]["text"], "score": float(sims[i])})
    return results

def answer(query: str, k: int = 2):
    hits = retrieve(query, k=k)
    # Simple grounded answer - retrieved docs la irundhu mattum
    context = " ".join([h["text"] for h in hits])
    # Citation kooda kudukurom
    cites = ", ".join([h["id"] for h in hits])
    return {
        "query": query,
        "answer": f"Based on our help articles [{cites}]: {context}",
        "citations": cites,
        "retrieved": hits
    }

if __name__ == "__main__":
    tests = [
        "my refund has not come yet",
        "my food arrived very late",
        "i got wrong item paneer instead of chicken",
        "i was charged twice",
    ]
    for q in tests:
        res = answer(q, k=2)
        print(f"\nQ: {q}")
        print(f"A: {res['answer'][:200]}...")
        print(f"Cites: {res['citations']}")