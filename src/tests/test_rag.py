from src.rag import retrieve, answer
from src.eval_rag import eval_rag

def test_rag_retrieves_refund():
    res = retrieve("my refund has not come", k=2)
    ids = [r["id"] for r in res]
    assert "REFUND_01" in ids

def test_rag_answer_has_citation():
    res = answer("i was charged twice")
    assert "CHARGE_01" in res["citations"]
    assert "charged twice" in res["answer"].lower() or "duplicate" in res["answer"].lower()

def test_rag_recall():
    assert eval_rag(k=2) >= 0.8