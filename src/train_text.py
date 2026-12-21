# src/train_text.py
import joblib
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from src.text import preprocess

ROOT = Path(__file__).resolve().parents[1]

def train_text():
    df = pd.read_csv(ROOT / "data" / "raw" / "tickets.csv")
    df["clean"] = df["ticket_text"].apply(preprocess)
    print(df["category"].value_counts())

    X_train, X_test, y_train, y_test = train_test_split(
        df["clean"], df["category"], test_size=0.2, random_state=42, stratify=df["category"]
    )

    # Model 1: TF-IDF + Logistic (chosen)
    pipe_lr = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=3000, ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    pipe_lr.fit(X_train, y_train)
    pred = pipe_lr.predict(X_test)
    print("\n--- TF-IDF + Logistic ---")
    print(classification_report(y_test, pred))
    print("Macro F1:", f1_score(y_test, pred, average="macro"))
    print(confusion_matrix(y_test, pred))

    # Model 2: TF-IDF + Naive Bayes (baseline compare)
    pipe_nb = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=3000, ngram_range=(1, 2))),
        ("clf", MultinomialNB()),
    ])
    pipe_nb.fit(X_train, y_train)
    pred_nb = pipe_nb.predict(X_test)
    print("\n--- TF-IDF + Naive Bayes ---")
    print("Macro F1:", f1_score(y_test, pred_nb, average="macro"))

    # Save best (Logistic)
    joblib.dump({"pipeline": pipe_lr}, ROOT / "models" / "ticket_tfidf_v1.pkl")
    print("\nSaved ticket_tfidf_v1.pkl")

    # Predict 10 new tickets - demo
    samples = [
        "my food arrived cold and late",
        "i was charged twice for same order",
        "wrong item delivered, got paneer instead of chicken",
        "i need refund, money not returned",
        "delivery partner was rude",
    ]
    for s in samples:
        p = pipe_lr.predict([preprocess(s)])[0]
        prob = pipe_lr.predict_proba([preprocess(s)])[0].max()
        print(f"{s} -> {p} ({prob:.2f})")

if __name__ == "__main__":
    train_text()