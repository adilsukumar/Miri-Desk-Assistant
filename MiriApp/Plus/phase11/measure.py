"""Report all requested cloud turns, counting missing or local answers as misses."""

import json
import statistics
from pathlib import Path

if not __package__:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase10.measure import measure
from phase11.probes import QUESTIONS


def report(rows):
    if [r["question"] for r in rows] != QUESTIONS:
        raise ValueError("Expected all nine new prompts in order")
    times = []
    print("Turn | dispatch | TTS request | first audio | full display | opening")
    for n, row in enumerate(rows, 1):
        source, start, voice, audio, opening, complete = measure(row)
        display = next((ms for k, ms, _ in row["events"] if k == "display" and ms >= 0), None)
        print(n, start, voice, audio, display, opening, sep=" | ")
        if source == "cloud" and complete:
            times.append(audio)
    print(len(times), "complete cloud replies out of", len(rows))
    print(sum(ms <= 2000 for ms in times), "started by two seconds out of", len(rows))
    if times:
        print("Median", statistics.median(times), "ms. Maximum", max(times), "ms.")
    print("Inspect answer quality separately, including false assumptions, filler and missing context.")


if __name__ == "__main__":
    report(
        json.loads(
            (Path(__file__).resolve().parents[1] / "voice-test" / "phase11.json").read_text(encoding="utf8")
        )
    )
