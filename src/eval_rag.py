# src/eval_rag.py
from src.rag import retrieve

GOLD = [
    ("food arrived very late", "P01"),
    ("my refund has not come", "P02"),
    ("i got wrong item missing", "P03"),
    ("food was cold and bad", "P04"),
    ("payment failed but amount deducted", "P05"),
    ("cash on delivery available?", "P06"),
    ("how to cancel order", "P07"),
    ("promo code not working", "P08"),
    ("how to change mobile number account", "P09"),
    ("app is crashing not working", "P10"),
    ("gold membership benefits", "P11"),
    ("how to escalate complaint", "P12"),
]


def eval_rag(k=3):
    h1 = h3 = 0
    for q, exp in GOLD:
        ids = [r["id"] for r in retrieve(q, k=k)]
        if ids[0] == exp: h1 += 1
        if exp in ids: h3 += 1
    print(f"Hit@1: {h1}/{len(GOLD)} = {h1/len(GOLD):.2f}")
    print(f"Hit@3: {h3}/{len(GOLD)} = {h3/len(GOLD):.2f}")
    for q, exp in GOLD:
        ids = [r["id"] for r in retrieve(q, k=3)]
        print(f"  {q} -> {ids} expected {exp} {'OK' if exp in ids else 'MISS'}")
    return h3/len(GOLD)

if __name__ == "__main__":
    eval_rag(k=3)