"""Explicit live benchmark. Runs only bundled fictional transcripts on free routes."""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))


def run(mode):
    import adil
    import cloud
    import miri
    import quota

    # Standalone benchmark process. Never use personal history or backup account keys.
    cloud.NVIDIA_KEY = ""
    cloud.FREE_KEYS.clear()
    primary = mode == "primary"
    lightning = next(m for m in cloud.EXTRA if m.startswith("kilo:"))
    key = miri.load_secret() if primary else ""
    if primary and not key:
        raise SystemExit("Missing OpenRouter key")
    output = ROOT / "runs" / f"accept-{mode}.jsonl"
    output.parent.mkdir(exist_ok=True)
    seen = {}
    if output.exists():
        seen = {row["turn"]: row for row in map(json.loads, output.read_text(encoding="utf8").splitlines())}
    cases = f"{mode}_cases.json" if mode in ("final", "transfer") else "acceptance_cases.json"
    for index, questions in enumerate(json.loads((ROOT / cases).read_text(encoding="utf8"))):
        history = []
        for number, text in enumerate(questions, 1):
            turn = f"{index + 1}.{number}"
            if turn in seen:
                row = seen[turn]
            else:
                if primary and quota.status(key):
                    print("Account limited. Remaining turns are missing.", flush=True)
                    return
                if mode == "lightning" and adil.cooldown.get(lightning, 0) > time.monotonic():
                    print("Route cooling down. Stopping.")
                    return
                d = {
                    "text": text,
                    "model": cloud.MODELS[1] if primary else lightning if mode == "lightning" else adil.AUTO,
                    "cloud": True,
                    "fallback": not primary,
                    "extraRoutes": not primary,
                    "extraHistory": True,
                    "continuity": True,
                    "context": True,
                    "history": history.copy(),
                    "depth": "full",
                    "tone": "warm",
                }
                start = time.monotonic()
                answer = adil.reply(d, key, lambda _: None)
                row = {
                    "turn": turn,
                    "seconds": round(time.monotonic() - start, 3),
                    "model": answer.get("model"),
                    "attempted": answer.get("attempted"),
                    "problem": answer.get("problem"),
                    "shortened": bool(answer.get("shortened")),
                    "text": "\n".join(filter(None, [answer.get("spoken"), answer.get("details")])),
                }
                with output.open("a", encoding="utf8") as file:
                    print(json.dumps(row, ensure_ascii=False), file=file)
                print(turn, row["seconds"], row["model"], row["problem"], flush=True)
            history.append({"role": "user", "content": text})
            if row["text"]:
                history.append({"role": "assistant", "content": row["text"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--live", required=True, choices=("primary", "outage", "lightning", "transfer", "final")
    )
    run(parser.parse_args().live)
