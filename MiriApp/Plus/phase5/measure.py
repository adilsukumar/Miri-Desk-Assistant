"""Report first detected output audio, counting missing replies as misses."""

import json
import statistics
from pathlib import Path

from probes import QUESTIONS


def report():
    rows = json.loads(
        (Path(__file__).resolve().parents[1] / "voice-test" / "phase5.json").read_text(encoding="utf8")
    )
    if [row["question"] for row in rows] != QUESTIONS:
        raise ValueError("A complete six-turn run is required.")
    delays = []
    for i, row in enumerate(rows, 1):
        audio = next((ms for kind, ms, _ in row["events"] if kind == "audio"), None)
        opening = next((line for kind, _, line in row["events"] if kind == "tts"), None)
        if audio is not None and audio >= 0 and row["reply"] and opening:
            delays.append(audio)
            print(i, audio, "ms", "shortened" if row["shortened"] else "", opening)
        else:
            print(i, "Missing audio or answer")
    print("Within two seconds", sum(ms <= 2000 for ms in delays), "of", len(rows))
    if delays:
        print("Median of delivered answers", statistics.median(delays), "ms")
    if len(delays) != len(rows):
        raise SystemExit(1)


if __name__ == "__main__":
    report()
