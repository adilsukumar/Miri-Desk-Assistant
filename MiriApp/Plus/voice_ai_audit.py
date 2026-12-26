"""Check provider provenance and onset of the three live two-turn voice trials."""
from pathlib import Path
from statistics import median
import json
import sys

from voice_probes import QUESTIONS


def audit(rows):
    if [r["question"] for r in rows] not in (QUESTIONS[24:30],QUESTIONS[30:36],QUESTIONS[36:42],QUESTIONS[42:48],QUESTIONS[44:46]):
        raise ValueError("Expected a complete paired voice set")
    start=QUESTIONS.index(rows[0]["question"])
    onset = []
    for i, row in enumerate(rows):
        success = [a for a in row["attempts"] if a.get("model") and not a.get("problem")]
        audio = [t for k,t,_ in row["events"] if k == "audio"]
        generated = len(success) == 1 and bool(row["reply"]) and any(
            k == "cloud" for k,_,_ in row["events"])
        if not generated or not audio:
            print(i+start, "missing AI reply or speech")
            continue
        provider = success[0]
        if provider["history"] != (i % 2)*2:
            print(i+start, "conversation history mismatch")
            continue
        voice = next((v for k,_,v in row["events"] if k=="tts"), "")
        # Mirror say() before checking the opening against the displayed reply.
        shown = " ".join(row["reply"][0].replace("*","").replace("#","").split())
        if not voice or not shown.startswith(voice.strip()) or audio[0]<0:
            print(i+start, "unverified spoken opening")
            continue
        if voice.strip().lower().rstrip(":!.") in {"here’s one","here's one","i'm listening","i'm here","i won't say anything"}:
            print(i+start, "generic opening excluded from answer timing")
            continue
        onset.append(audio[0])
        print(i+start, provider["model"], audio[0], "ms", voice)
    print("Verified", len(onset), "of",len(rows), "median ms",median(onset) if onset else None,
          "under or at two seconds", sum(ms<=2000 for ms in onset))
    return len(onset)==len(rows)


if __name__=="__main__":
    passed = [audit(json.loads(Path(name).read_text(encoding="utf8")))
              for name in sys.argv[1:] or ["voice-test/fresh.json"]]
    sys.exit(0 if all(passed) else 1)
