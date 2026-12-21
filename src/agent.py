# src/agent.py
import re
from src.tools import check_safety, lookup_order, search_policies
from src.memory import load_memory, save_memory

def run_agent(user_msg: str):
    safety = check_safety(user_msg)
    if safety["unsafe"]:
        return f"Sorry, I can't help with that. Matched: {safety['matched']}"
    m = re.search(r"(ORD\d+|\d{3,})", user_msg, re.IGNORECASE)
    if m and "order" in user_msg.lower():
        return f"Order details: {lookup_order(m.group(0))}"
    if any(w in user_msg.lower() for w in ["refund", "return", "cancel", "policy", "delivery"]):
        return f"Policy info: {search_policies(user_msg, k=2)}"
    return "Hi! Ask me about your order status or refund / delivery policy. Eg: 'order ORD000902 status?'"

if __name__ == "__main__":
    print("Swiggy Co-Pilot started! Type 'exit' to quit.")
    mem = load_memory()
    while True:
        q = input("You: ")
        if q.lower() in ["exit", "quit"]:
            break
        ans = run_agent(q)
        print("Agent:", ans)
        mem.append({"q": q, "a": ans})
        save_memory(mem)