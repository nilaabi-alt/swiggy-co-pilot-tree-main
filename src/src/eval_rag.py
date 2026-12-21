# src/eval_rag.py
from src.rag import retrieve

# (question, expected_doc_id)
GOLD = [
    ("my refund has not come yet", "REFUND_01"),
    ("food arrived very late", "LATE_01"),
    ("got wrong item", "WRONG_01"),
    ("food was cold", "COLD_01"),
    ("charged twice for same order", "CHARGE_01"),
    ("delivery partner was rude", "PARTNER_01"),
]

def eval_rag(k=2):
    hits_at_1 = 0
    hits_at_k = 0
    for q, expected in GOLD:
        res = retrieve(q, k=k)
        ids = [r["id"] for r in res]
        if ids[0] == expected:
            hits_at_1 += 1
        if expected in ids:
            hits_at_k += 1
    n = len(GOLD)
    print(f"Recall@{k}: {hits_at_k}/{n} = {hits_at_k/n:.2f}")
    print(f"Hit@1: {hits_at_1}/{n} = {hits_at_1/n:.2f}")
    return hits_at_k/n

if __name__ == "__main__":
    eval_rag(k=2)