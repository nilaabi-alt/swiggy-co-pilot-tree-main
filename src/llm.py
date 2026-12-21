# src/llm.py
from pathlib import Path
from src.rag import retrieve

MIN_SCORE = 0.30
SYSTEM_PROMPT = (Path(__file__).resolve().parents[1] / "prompts" / "system_prompt.md").read_text(encoding="utf-8")

def mock_llm(system_prompt, user_prompt):
    # Mock LLM - context la irundhu mattum answer, pudhusa invent pannaadhu
    return user_prompt

def answer_with_rag(query: str, k: int = 3):
    hits = retrieve(query, k=k)
    if not hits or hits[0]["score"] < MIN_SCORE:
        return {"answer": "No policy found for this question.", "citations": "", "retrieved": hits, "grounded": False}
    ctx = "\n".join([f"[{h['id']}] {h['text']}" for h in hits])
    prompt = f"{SYSTEM_PROMPT}\n\nContext:\n{ctx}\n\nQuestion: {query}"
    ans = mock_llm(SYSTEM_PROMPT, ctx)
    cites = ", ".join([h["id"] for h in hits])
    return {"answer": f"Based on [{cites}]: {ans}", "citations": cites, "retrieved": hits, "grounded": True}