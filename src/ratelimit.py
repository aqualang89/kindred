import time
from collections import defaultdict, deque
from . import config

_hits = defaultdict(deque)


def allow(chat_id):
    now = time.time()
    dq = _hits[chat_id]
    while dq and dq[0] < now - 86400:
        dq.popleft()
    per_min = sum(1 for t in dq if t > now - 60)
    if per_min >= config.RATE_PER_MIN or len(dq) >= config.RATE_PER_DAY:
        return False
    dq.append(now)
    return True