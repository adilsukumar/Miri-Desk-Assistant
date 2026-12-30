"""Report timing and verbatim replies for the two fictional conversations."""

import json
from pathlib import Path
from statistics import median

from probes import QUESTIONS


def report(rows):
    if [row["question"] for row in rows] != QUESTIONS:
        raise ValueError("Expected both Phase 8 conversations, in order.")
    delays = []
    local = []
    remote = []
    for i, row in enumerate(rows, 1):
        events = row["events"]
        heard = next((s for k, ms, s in reversed(events) if k == "stt"), "")
        ms = next((t for k, t, _ in events if k == "audio" and t >= 0), None)
        first = next((s for k, t, s in events if k == "tts" and t >= 0), "")
        models = [a["model"] for a in row["attempts"] if a.get("model")]
        print(i, heard)
        print("First audio", ms, "ms", first)
        print("Provider responses", models)
        print("Displayed", *row["reply"])
        if ms is not None and first and row["reply"]:
            delays.append(ms)
            (remote if any(e[0] == "cloud" for e in events) else local).append(ms)
    for label, times in (("Local", local), ("Cloud", remote)):
        if times:
            print(label, "first audio ms", times, "median", median(times))
    print("Delivered", len(delays), "of", len(rows))
    if delays:
        print("Median ms", median(delays), "Range ms", min(delays), max(delays))
    print("Within 2s", sum(ms <= 2000 for ms in delays), "of", len(rows))
    print("Timing includes any greeting. Review the opening and full response for relevance.")


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "voice-test"
    report(json.loads((folder / "phase8.json").read_text(encoding="utf8")))
