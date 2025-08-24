import hashlib

# simple candidate pool for MVP (weights must sum to 1)
CANDIDATES = [
    {"id": "cheap-model", "weight": 0.8},
    {"id": "premium-model", "weight": 0.2},
]

def hash_to_float(hex_digest: str) -> float:
    short = hex_digest[:15]
    val = int(short, 16)
    maxv = 16 ** len(short)
    return val / maxv

def select_model_deterministic(canonical_prompt: str):
    h = hashlib.sha256(canonical_prompt.encode()).hexdigest()
    r = hash_to_float(h)
    acc = 0.0
    for m in CANDIDATES:
        acc += m["weight"]
        if r < acc:
            return {"model_id": m["id"], "hash": h}
    return {"model_id": CANDIDATES[-1]["id"], "hash": h}
