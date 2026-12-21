# src/tune.py
import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, train_test_split

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"

def tune():
    df = pd.read_csv(PROCESSED / "orders_model.csv")
    features = ["delay_min", "is_late", "is_very_late", "value_per_item", "items_count",
                "order_value_inr", "orders_last_90d", "avg_order_value_inr",
                "customer_tenure_days", "is_weekend", "ticket_count", "has_ticket", "segment"]
    X = df[features]
    y = df["refund_requested"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    # Fairness ku test set oda original columns va venum
    test_df = df.iloc[X_test.index].copy()
    test_df["prob"] = 0.0

    # 1. Tuning - Random Forest GridSearch
    param_grid = {"n_estimators": [200, 300], "max_depth": [None, 10], "min_samples_leaf": [1, 2]}
    grid = GridSearchCV(RandomForestClassifier(random_state=42, n_jobs=-1), param_grid, cv=3, scoring="roc_auc")
    grid.fit(X_train, y_train)
    print(f"Best params: {grid.best_params_}, Best CV AUC: {grid.best_score_:.3f}")
    best = grid.best_estimator_
    prob = best.predict_proba(X_test)[:, 1]
    test_df["prob"] = prob

    # 2. Threshold tuning - F1 ku best threshold
    print("\nThreshold | Precision | Recall | F1")
    best_thr, best_f1 = 0.5, 0
    for thr in [0.2, 0.3, 0.4, 0.5, 0.6]:
        pred = (prob >= thr).astype(int)
        f1 = f1_score(y_test, pred)
        print(f"{thr} | {precision_score(y_test, pred, zero_division=0):.3f} | {recall_score(y_test, pred):.3f} | {f1:.3f}")
        if f1 > best_f1:
            best_f1, best_thr = f1, thr
    print(f"Chosen threshold: {best_thr}, F1: {best_f1:.3f}")

    # 3. Fairness - city_tier & segment wise
    test_df["pred"] = (test_df["prob"] >= best_thr).astype(int)
    test_df["y_true"] = y_test.values
    for col in ["city_tier", "segment"]:
        print(f"\nFairness by {col}:")
        fair = test_df.groupby(col).apply(lambda g: pd.Series({
            "n": len(g),
            "auc": roc_auc_score(g["y_true"], g["prob"]) if g["y_true"].nunique() > 1 else 0,
            "recall": recall_score(g["y_true"], g["pred"], zero_division=0),
            "precision": precision_score(g["y_true"], g["pred"], zero_division=0),
        }), include_groups=False)
        print(fair.to_string())

    joblib.dump({"model": best, "features": features, "threshold": best_thr, "best_params": grid.best_params_}, MODELS / "best_model.pkl")
    print(f"\nSaved best_model.pkl with threshold {best_thr}")

if __name__ == "__main__":
    tune()