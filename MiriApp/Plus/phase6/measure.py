"""Measure the full voice path without counting a greeting as an answer."""

import json
import re
import statistics
from pathlib import Path

from probes import QUESTIONS


def measure(rows):
    if [r["question"] for r in rows] != QUESTIONS:
        raise ValueError("Run both Phase 6 conversations in order")
    delivered = []
    for i, row in enumerate(rows, 1):
        stamps = {
            kind: next((ms for k, ms, _ in row["events"] if kind == k and ms >= 0), None)
            for kind in ("cloud", "tts", "audio")
        }
        first = next((s for k, ms, s in row["events"] if k == "tts" and ms >= 0), "")
        print(i, stamps, first)
        if (
            row["reply"]
            and stamps["audio"] is not None
            and first
            and not re.fullmatch(r"(?:hi|hey|hello|okay|sure|i see|alright|of course)[\W]*", first, re.IGNORECASE)
        ):
            delivered.append(stamps["audio"])
    print(
        "First audio within two seconds, excluding standalone greetings",
        sum(t <= 2000 for t in delivered),
        "of",
        len(rows),
    )
    if delivered:
        print("Median ms", statistics.median(delivered), "Maximum ms", max(delivered))
    print("Review the replies separately for relevance and meaning.")


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "voice-test" / "phase6.json"
    measure(json.loads(path.read_text(encoding="utf8")))
