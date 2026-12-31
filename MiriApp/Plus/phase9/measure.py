"""All six turns count, including timeouts, local replies and incomplete replies."""

import json
import re
import statistics
from pathlib import Path

if __package__:
    from .probes import QUESTIONS
else:
    from probes import QUESTIONS


def timing(row):
    events = row["events"]

    def first(kind):
        return next((ms for k, ms, _ in events if k == kind and ms >= 0), None)

    cloud = first("cloud")
    tts = first("tts")
    audio = first("audio")
    opening = next((s for k, ms, s in events if k == "tts" and ms >= 0), "")
    success = any(a.get("model") and not a.get("problem") for a in row.get("attempts", []))
    delivered = bool(
        success
        and row.get("reply")
        and cloud is not None
        and tts is not None
        and audio is not None
        and cloud <= tts <= audio
        and opening
    )
    useful = (
        delivered
        and not row.get("shortened")
        and not re.fullmatch(
            r"(?:hi|hey|sure|okay|one moment|of course|let me check|give me a moment|here[’\x27]s a (?:practical )?test)[\W]*",
            opening,
            re.IGNORECASE,
        )
    )
    return {
        "cloud_start": cloud,
        "generation": tts - cloud if delivered else None,
        "synthesis": audio - tts if delivered else None,
        "audio": audio,
        "opening": opening,
        "delivered": delivered,
        "within_target": bool(useful and audio <= 2000),
    }


def report(rows):
    if [r["question"] for r in rows] != QUESTIONS:
        raise ValueError("Expected six matching voice prompts")
    metrics = [timing(r) for r in rows]
    for i, (row, m) in enumerate(zip(rows, metrics, strict=True), 1):
        print(i, m)
        print(*row["reply"])
    delays = [m["audio"] for m in metrics if m["delivered"]]
    print("Delivered", len(delays), "of", len(rows))
    print(
        "Candidate cloud starts within two seconds", sum(m["within_target"] for m in metrics), "of", len(rows)
    )
    if delays:
        print("Median onset ms", statistics.median(delays), "Maximum ms", max(delays))
    print("Review the actual opening for relevance. The timing check cannot grade meaning.")


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "voice-test" / "phase9.json"
    report(json.loads(path.read_text(encoding="utf8")))
