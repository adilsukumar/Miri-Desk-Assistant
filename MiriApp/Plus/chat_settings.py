"""Per-install conversation settings. Never store a transcript, credential or password."""
import json
import threading

FLAGS = frozenset("""cloudOn freeFallback blockRoute publicRoute extraRoutes blockHistory
extraHistory continuity reference shareHistory shareLocal shareMemory horde cloudPreview
recent earlyVoice factCache shortVoice barge rememberKey""".split())
_lock = threading.Lock()


def valid(flags):
    return type(flags) is dict and flags.keys() == FLAGS and all(type(v) is bool for v in flags.values())


def load(path):
    if path is None:
        return None
    try:
        flags=json.loads(path.read_text(encoding="utf8"))
        if valid(flags):
            return flags
    except (OSError, ValueError):
        pass
    # Corrupt or missing defaults cannot turn on providers.
    return dict.fromkeys(FLAGS,False)


def save(path, flags):
    if path is None or not valid(flags):
        raise ValueError("Invalid conversation settings")
    with _lock:
        path.parent.mkdir(exist_ok=True)
        tmp=path.with_suffix(".tmp")
        tmp.write_text(json.dumps(flags,sort_keys=True),encoding="utf8")
        tmp.replace(path)
