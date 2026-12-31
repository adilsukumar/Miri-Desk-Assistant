"""Inspect all Phase 10 turns. Never treat a local calculation as a cloud win."""

import json
import statistics
from pathlib import Path

if __package__:
    from .probes import QUESTIONS
else:
    from probes import QUESTIONS


def measure(row):
    events = row["events"]

    def first(kind):
        return next(((ms, s) for k, ms, s in events if k == kind and ms >= 0), (None, None))

    start, _ = first("cloud")
    voice, opening = first("tts")
    audio, _ = first("audio")
    local = row.get("local_reasoning") or row.get("calculator")
    cloud = any(a.get("model") and not a.get("problem") for a in row.get("attempts", []))
    source = "local" if local else "cloud" if cloud and start is not None else "unconfirmed"
    complete = bool(
        row.get("reply")
        and not row.get("shortened")
        and source != "unconfirmed"
        and opening
        and audio is not None
        and voice <= audio
        and (local or start <= voice)
    )
    return source, start, voice, audio, opening, complete


def report(rows):
    if [r["question"] for r in rows] != QUESTIONS:
        raise ValueError("Need all nine prompts in their original order")
    results = [measure(r) for r in rows]
    print("Turn | source | dispatch | synthesis request | onset in ms | opening | complete")
    for i, result in enumerate(results, 1):
        print(i, *result, sep=" | ")
    for group in ("all", "cloud", "local", "unconfirmed"):
        subset = [r for r in results if group == "all" or r[0] == group]
        times = [r[3] for r in subset if r[5]]
        if subset:
            print(
                group,
                len(times),
                "complete,",
                sum(ms <= 2000 for ms in times),
                "started by 2s out of",
                len(subset),
                "median onset for complete replies",
                statistics.median(times) if times else None,
            )
    print("Check the opening and full reply manually for meaning and accuracy.")


if __name__ == "__main__":
    report(
        json.loads(
            (Path(__file__).resolve().parents[1] / "voice-test" / "phase10.json").read_text(encoding="utf8")
        )
    )
