# src/features.py
import pandas as pd
from src.data import load_all

def build_features():
    orders, tickets = load_all()

    df = orders.copy()

    # 1. Delay feature
    df["delay_min"] = df["actual_delivery_min"] - df["promised_eta_min"]
    df["is_late"] = (df["delay_min"] > 0).astype(int)
    df["is_very_late"] = (df["delay_min"] > 20).astype(int)

    # 2. Value per item
    df["value_per_item"] = df["order_value_inr"] / df["items_count"]

    # 3. Ticket count per order
    ticket_counts = tickets.groupby("order_id").size().rename("ticket_count")
    df = df.merge(ticket_counts, on="order_id", how="left")
    df["ticket_count"] = df["ticket_count"].fillna(0).astype(int)
    df["has_ticket"] = (df["ticket_count"] > 0).astype(int)

    # 4. Is weekend
    df["is_weekend"] = df["order_date"].dt.dayofweek.isin([5, 6]).astype(int)

    return df

if __name__ == "__main__":
    df = build_features()
    print(df.shape)
    print(df[["order_id", "delay_min", "is_late", "value_per_item", "ticket_count", "has_ticket"]].head().to_string())
    print(df[["is_late", "has_ticket", "refund_requested"]].mean())