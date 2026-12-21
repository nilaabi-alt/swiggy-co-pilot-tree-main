# src/tools.py
import re
import pandas as pd
from src.rag import retrieve

UNSAFE_WORDS = ["otp", "password", "card number", "cvv", "refund fraud", "abuse", "hate"]

def check_safety(text: str):
    low = text.lower()
    hit = [w for w in UNSAFE_WORDS if w in low]
    return {"unsafe": bool(hit), "matched": hit}

def lookup_order(order_id: str):
    for path in ["data/raw/orders.csv", "data/processed/orders_model.csv"]:
        try:
            df = pd.read_csv(path)
        except FileNotFoundError:
            continue
        col = "order_id" if "order_id" in df.columns else df.columns[0]
        row = df[df[col].astype(str) == str(order_id)]
        if not row.empty:
            return row.iloc[0].to_dict()
    return {"error": f"Order {order_id} not found"}

def search_policies(query: str, k: int = 3):
    return retrieve(query, k=k)

TOOLS = {"lookup_order": lookup_order, "search_policies": search_policies, "check_safety": check_safety}