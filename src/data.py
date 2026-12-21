# src/data.py
from pathlib import Path
import pandas as pd

RAW = Path("data/raw")

def load_orders():
    df = pd.read_csv(RAW / "orders.csv", parse_dates=["order_date"])
    return df

def load_tickets():
    df = pd.read_csv(RAW / "tickets.csv")
    return df

def load_policies():
    return (RAW / "policies.md").read_text(encoding="utf-8")

def load_all():
    orders = load_orders()
    tickets = load_tickets()
    return orders, tickets

if __name__ == "__main__":
    orders, tickets = load_all()
    print("orders:", orders.shape)
    print("tickets:", tickets.shape)
    print(orders.head(2).to_string())
    print(tickets.head(2).to_string())