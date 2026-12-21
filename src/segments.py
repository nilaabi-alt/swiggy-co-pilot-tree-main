# src/segments.py
import joblib
import pandas as pd
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from src.features import build_features

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
PROCESSED.mkdir(parents=True, exist_ok=True)
MODELS.mkdir(parents=True, exist_ok=True)

def build_segments():
    df = build_features()

    # Customer-level table - 1 row per customer
    cust = df.groupby("customer_id").agg(
        orders_last_90d=("order_id", "count"),
        avg_order_value_inr=("order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "max"),
    ).reset_index()
    print(f"Customers: {len(cust)}")

    cols = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]
    scaler = StandardScaler()
    X = scaler.fit_transform(cust[cols])

    # Try K = 2 to 6
    print("K | Inertia | Silhouette")
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X)
        sil = silhouette_score(X, labels)
        print(f"{k} | {km.inertia_:.1f} | {sil:.3f}")

    # Choose K = 3 (usually best balance - unakku vandha score paathu maathalam)
    K = 3
    kmeans = KMeans(n_clusters=K, random_state=42, n_init=10)
    cust["segment"] = kmeans.fit_predict(X)

    # Join back to order-level
    df = df.merge(cust[["customer_id", "segment"]], on="customer_id", how="left")

    # Profile table
    profile = df.groupby("segment").agg(
        n_customers=("customer_id", "nunique"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean"),
        refund_rate=("refund_requested", "mean"),
    ).reset_index()
    print(profile.to_string())

    df.to_csv(PROCESSED / "orders_model.csv", index=False)
    cust[["customer_id", "segment"]].to_csv(PROCESSED / "customer_segments.csv", index=False)
    joblib.dump({"scaler": scaler, "kmeans": kmeans}, MODELS / "segmenter.pkl")
    print("Saved orders_model.csv, customer_segments.csv, segmenter.pkl")
    return df, cust

if __name__ == "__main__":
    build_segments()