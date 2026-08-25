import json
import os
import time
from . import config

FILE = os.path.join(os.path.dirname(config.DB_PATH) or ".", "usage.jsonl")

# $ per 1M tokens (in, out). Fireworks returns no cost field, so we price it ourselves.
PRICES = {
    "accounts/fireworks/models/qwen3p7-plus": (0.4, 1.6),
    "accounts/fireworks/models/glm-5p2": (1.4, 4.4),
    "accounts/fireworks/models/kimi-k2p6": (0.6, 2.5),
}


def log(model, usage, ms, wasted=False):
    if usage is None:
        return
    g = lambda k: getattr(usage, k, 0) or 0
    pd = getattr(usage, "prompt_tokens_details", None)
    inp, out = g("prompt_tokens"), g("completion_tokens")
    pin, pout = PRICES.get(model, (0, 0))
    row = {
        "t": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "model": model,
        "in": inp,
        "hit": getattr(pd, "cached_tokens", 0) or 0 if pd else 0,
        "out": out,
        "cost": round(inp / 1e6 * pin + out / 1e6 * pout, 6),
        "ms": ms,
        "wasted": wasted,
    }
    try:
        with open(FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def read():
    try:
        with open(FILE, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    except OSError:
        return []
