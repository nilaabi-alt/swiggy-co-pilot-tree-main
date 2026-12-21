# src/tests/test_rag.py
from src.rag import retrieve
from src.llm import answer_with_rag as answer
from src.eval_rag import eval_rag

def test_rag_retrieves_refund():
    res = retrieve("my refund has not come", k=3)
    ids = [r["id"] for r in res]
    assert "P02" in ids

def test_rag_answer_has_citation():
    res = answer("payment failed but amount deducted")
    assert "P05" in res["citations"]
    assert "deducted" in res["answer"].lower()

def test_rag_rejects_off_topic():
    res = answer("what is the capital of france")
    assert res["grounded"] is False
    assert "No policy found" in res["answer"]

def test_rag_recall():
    assert eval_rag(k=2) >= 0.8