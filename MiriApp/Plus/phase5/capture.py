"""Capture comparison replies with the unmodified Adil API from the current checkout."""

import json
import sys
import time
from pathlib import Path

from probes import QUESTIONS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import adil
import miri


def capture(name):
    if not name.isalnum():
        raise ValueError(name)
    dest = ROOT / "phase5" / "runs" / (name + ".json")
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        raise FileExistsError(dest)
    key = miri.load_secret()
    rows = []
    for i, text in enumerate(QUESTIONS):
        if i % 3 == 0:
            history = []
        req = {
            "text": text.removeprefix("Miri, "),
            "cloud": True,
            "model": adil.AUTO,
            "history": history,
            "context": True,
            "continuity": True,
            "extraHistory": True,
            "extraRoutes": True,
            "block": True,
            "blockHistory": True,
            "fallback": True,
            "style": "auto",
            "depth": "adaptive",
            "tone": "warm",
        }
        start = time.monotonic()
        r = adil.reply(req, key, lambda event: None)
        answer = "\n\n".join(v for v in [r.get("spoken"), r.get("details")] if v)
        rows.append(
            {"question": text, "answer": answer, "model": r.get("model"), "problem": r.get("problem")}
        )
        print(i, r.get("model"), round(time.monotonic() - start, 2), r.get("problem"), flush=True)
        dest.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8")
        history.append({"role": "user", "content": req["text"]})
        if answer:
            history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    capture(sys.argv[1])
