"""Short-lived, per-task evidence from the existing answer checks. No message storage."""

from threading import Lock
from time import monotonic

_guard = Lock()
_scores = {}
TTL = 600


def record(task, model, accepted):
    key = (task, model)
    with _guard:
        now = monotonic()
        score, expiry = _scores.get(key, (0, 0))
        if now >= expiry:
            score = 0
        score = max(0, score - 1) if accepted else min(3, score + 2)
        if score:
            _scores[key] = score, now + TTL
        else:
            _scores.pop(key, None)


def penalty(task, model):
    with _guard:
        score, expiry = _scores.get((task, model), (0, 0))
        return score if monotonic() < expiry else 0
