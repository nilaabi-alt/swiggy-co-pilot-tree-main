# src/memory.py
import json, os

MEM_FILE = "data/memory.json"

def load_memory():
    if not os.path.exists(MEM_FILE):
        return []
    try:
        with open(MEM_FILE) as f:
            return json.load(f)
    except:
        return []

def save_memory(mem):
    os.makedirs("data", exist_ok=True)
    with open(MEM_FILE, "w") as f:
        json.dump(mem, f, indent=2)