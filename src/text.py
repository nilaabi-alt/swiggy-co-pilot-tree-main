# src/text.py
import re
import joblib
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

STOP = set(ENGLISH_STOP_WORDS)
ROOT = Path(__file__).resolve().parents[1]

def clean_text(s: str) -> str:
    if not isinstance(s, str):
        return ""
    s = s.lower()
    s = re.sub(r"http\S+|www\.\S+", " ", s)  # web addresses
    s = re.sub(r"@\w+", " ", s)  # mentions
    s = re.sub(r"#\w+", " ", s)  # hashtags
    s = re.sub(r"#?ord\d+", " ", s)  # order refs like #ORD000123 / ORD000123
    s = re.sub(r"[^a-z\s]", " ", s)  # punctuation + digits remove
    tokens = s.split()
    tokens = [t for t in tokens if t not in STOP]
    return " ".join(tokens)

def preprocess(s: str) -> str:
    # NLTK illaama, simple stemming: -ing, -ed, -s remove
    # Ithu dhaan namma chose panna technique: STEMMING
    cleaned = clean_text(s)
    out = []
    for w in cleaned.split():
        if len(w) > 4 and w.endswith("ing"):
            w = w[:-3]
        elif len(w) > 3 and w.endswith("ed"):
            w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return " ".join(out)

def tfidf_manual(corpus, doc_index, term):
    # corpus = list of preprocessed docs (strings)
    docs = [d.split() for d in corpus]
    doc = docs[doc_index]
    if term not in doc:
        return 0.0
    tf = doc.count(term) / len(doc) if len(doc) > 0 else 0
    import math
    df = sum(1 for d in docs if term in d)
    idf = math.log(len(docs) / df) if df > 0 else 0
    return tf * idf

def classify_ticket(text: str):
    # Chosen classifier ah load pannu
    model_path = ROOT / "models" / "ticket_tfidf_v1.pkl"
    bundle = joblib.load(model_path)
    pipe = bundle["pipeline"] if isinstance(bundle, dict) else bundle
    pred = pipe.predict([preprocess(text)])[0]
    prob = pipe.predict_proba([preprocess(text)])[0].max()
    return (str(pred), float(prob))

if __name__ == "__main__":
    df = pd.read_csv(ROOT / "data" / "raw" / "tickets.csv")
    print(df["category"].value_counts())
    print("clean example:")
    for t in df["ticket_text"].head(3):
        print("ORIG:", t)
        print("CLEAN:", preprocess(t))
        print()
    print("classify test:", classify_ticket("my order has not arrived and it is late") if (ROOT / "models" / "ticket_tfidf_v1.pkl").exists() else "model not trained yet")