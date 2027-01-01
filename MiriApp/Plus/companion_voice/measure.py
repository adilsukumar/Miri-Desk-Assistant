"""Check three independent voice trials. Inspect the words as well as the time."""

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from companion_voice.probes import QUESTIONS
from phase10.measure import measure


def inspect(normal, capped, holdout):
    if (
        [r["question"] for r in normal] != QUESTIONS[:3]
        or [r["question"] for r in capped] != QUESTIONS[3:6]
        or [r["question"] for r in holdout] != QUESTIONS[6:]
    ):
        raise ValueError("Expected three distinct three-turn conversations.")
    if any(
        not a["requested"].startswith(("kilo:", "freeai:", "block:", "ovh:", "horde:"))
        for row in capped + holdout
        for a in row["attempts"]
    ):
        raise ValueError("Unexpected provider during the capped run.")
    rows = normal + capped + holdout
    results = [measure(r) for r in rows]
    for n, (source, start, tts, onset, first, complete) in enumerate(results, 1):
        print(n, source, start, tts, onset, first, complete)
    times = [m[3] for m in results if m[0] == "cloud" and m[5]]
    print("Complete cloud answers", len(times), "of", len(rows))
    print("Audio onset by 2s", sum(t <= 2000 for t in times), "of", len(rows))
    if times:
        print("Median", statistics.median(times), "ms, maximum", max(times), "ms")
    print("Manually review for filler, echo, wrong assumptions and missed instructions.")


if __name__ == "__main__":
    inspect(
        *(
            json.loads((ROOT / "voice-test" / f"companion_voice{suffix}.json").read_text(encoding="utf8"))
            for suffix in ("", "-capped", "-capped-holdout")
        )
    )
