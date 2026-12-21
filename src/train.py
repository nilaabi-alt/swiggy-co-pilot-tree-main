# src/train.py
import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
MODELS.mkdir(parents=True, exist_ok=True)

def train():
    df = pd.read_csv(PROCESSED / "orders_model.csv")

    # Features - leakage illaadha features mattum
    features = ["delay_min", "is_late", "is_very_late", "value_per_item", "items_count",
                "order_value_inr", "orders_last_90d", "avg_order_value_inr",
                "customer_tenure_days", "is_weekend", "ticket_count", "has_ticket", "segment"]
    X = df[features]
    y = df["refund_requested"]

    # Split 80/20, customer leak avoid panna - random split for now
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Train: {len(X_train)}, Test: {len(X_test)}, Refund rate train: {y_train.mean():.3f}")

    results = []

    # 1. Logistic Regression
    scaler = StandardScaler()
    Xtr_s = scaler.fit_transform(X_train)
    Xte_s = scaler.transform(X_test)
    lr = LogisticRegression(max_iter=1000)
    lr.fit(Xtr_s, y_train)
    prob = lr.predict_proba(Xte_s)[:, 1]
    pred = (prob >= 0.5).astype(int)
    results.append(["Logistic", roc_auc_score(y_test, prob), accuracy_score(y_test, pred), f1_score(y_test, pred), precision_score(y_test, pred, zero_division=0), recall_score(y_test, pred)])
    joblib.dump({"model": lr, "scaler": scaler, "features": features}, MODELS / "logistic.pkl")

    # 2. Random Forest
    rf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    prob = rf.predict_proba(X_test)[:, 1]
    pred = (prob >= 0.5).astype(int)
    results.append(["RandomForest", roc_auc_score(y_test, prob), accuracy_score(y_test, pred), f1_score(y_test, pred), precision_score(y_test, pred, zero_division=0), recall_score(y_test, pred)])
    joblib.dump({"model": rf, "features": features}, MODELS / "random_forest.pkl")

    # 3. XGBoost - try pannu, illa na skip
    try:
        from xgboost import XGBClassifier
        xgb = XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.1, eval_metric="logloss")
        xgb.fit(X_train, y_train)
        prob = xgb.predict_proba(X_test)[:, 1]
        pred = (prob >= 0.5).astype(int)
        results.append(["XGBoost", roc_auc_score(y_test, prob), accuracy_score(y_test, pred), f1_score(y_test, pred), precision_score(y_test, pred, zero_division=0), recall_score(y_test, pred)])
        joblib.dump({"model": xgb, "features": features}, MODELS / "xgboost.pkl")
    except Exception as e:
        print(f"XGBoost skip: {e}")

    res_df = pd.DataFrame(results, columns=["model", "auc", "accuracy", "f1", "precision", "recall"])
    print(res_df.to_string(index=False))
    res_df.to_csv(PROCESSED / "model_comparison.csv", index=False)
    print("Saved model_comparison.csv")

if __name__ == "__main__":
    train()