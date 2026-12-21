# src/rag.py - Part D spec padi
import json, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "data" / "raw" / "policies.md"
STORE_DIR = ROOT / "data" / "processed"
CHUNKS_PATH = STORE_DIR / "policy_chunks.jsonl"
EMB_PATH = STORE_DIR / "policy_embeddings.npy"
MODEL_NAME = "all-MiniLM-L6-v2"

_model = None
def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model

def chunk_section(text: str):
    # Section chunker: ## P01 - Title nu split pannu
    chunks = []
    # ## Pxx - Title + body
    parts = re.split(r"(?m)^##\s+(P\d+)\s*-\s*(.+)$", text)
    # parts: [pre, id1, title1, body1, id2, title2, body2, ...]
    for i in range(1, len(parts), 3):
        pid, title, body = parts[i].strip(), parts[i+1].strip(), parts[i+2].strip()
        if body:
            chunks.append({"id": pid, "title": title, "text": body, "type": "section"})
    return chunks

def chunk_fixed(text: str, size: int = 200):
    # Fixed-size chunker: 200 chars, non-overlapping, non-empty
    chunks = []
    text = text.strip()
    for i in range(0, len(text), size):
        c = text[i:i+size].strip()
        if c:
            assert len(c) <= size
            chunks.append(c)
    return chunks

def cosine_sim(a, b):
    # Naama ezhudhum cosine - sklearn kooda compare panna
    a = np.asarray(a, dtype=float); b = np.asarray(b, dtype=float)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)

def build_store():
    text = POLICY_PATH.read_text(encoding="utf-8")
    chunks = chunk_section(text)
    assert len(chunks) == 12, f"Expected 12, got {len(chunks)}"
    model = _get_model()
    texts = [f"{c['title']}. {c['text']}" for c in chunks]
    embs = model.encode(texts, normalize_embeddings=False)
    assert embs.shape[1] == 384, f"Expected 384, got {embs.shape[1]}"
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c) + "\n")
    np.save(EMB_PATH, np.asarray(embs))
    print(f"Saved {len(chunks)} chunks, embs {embs.shape}")
    return chunks, embs

def _load_store():
    chunks = [json.loads(l) for l in open(CHUNKS_PATH, encoding="utf-8")]
    embs = np.load(EMB_PATH)
    return chunks, embs

def retrieve(query: str, k: int = 3, store=None):
    if store is None:
        if not CHUNKS_PATH.exists():
            build_store()
        chunks, embs = _load_store()
    else:
        chunks, embs = store
    model = _get_model()
    q_emb = model.encode([query])[0]
    scores = [cosine_sim(q_emb, e) for e in embs]
    idx = np.argsort(scores)[::-1][:k]
    out = []
    for i in idx:
        out.append({"id": chunks[i]["id"], "title": chunks[i]["title"], "text": chunks[i]["text"], "score": float(scores[i])})
    return out

# Backwards compat - pazhaya code ku
def answer(query: str, k: int = 3):
    hits = retrieve(query, k=k)
    cites = ", ".join([h["id"] for h in hits])
    ctx = " ".join([h["text"] for h in hits])
    return {"query": query, "answer": f"Based on [{cites}]: {ctx}", "citations": cites, "retrieved": hits}

if __name__ == "__main__":
    chunks, embs = build_store()
    print("Chunk test:", chunk_fixed("x"*450))
    for q in ["my refund has not come", "food arrived late", "gold membership benefits"]:
        print(f"\nQ: {q}")
        for r in retrieve(q, k=3):
            print(f"  {r['id']} {r['score']:.3f} {r['title']}")