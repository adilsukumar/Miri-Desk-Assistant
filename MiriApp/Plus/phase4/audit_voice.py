"""Audit generated audio onset and replay final text checks on saved synthetic trials."""

import json
import statistics
import sys
from pathlib import Path

from probes import QUESTIONS

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import comfort
import verification


def audit(files):
    by_prompt = {}
    for file in files:
        for row in json.loads(Path(file).read_text(encoding="utf8")):
            by_prompt[row["question"]] = row
    groups = {"local": [], "cloud": []}
    history = []
    for i, q in enumerate(QUESTIONS):
        if i % 3 == 0:
            history = []
        row = by_prompt[q]
        assert len(row["reply"]) == 1, q
        events = row["events"]
        audio = next(ms for kind, ms, _ in events if kind == "audio")
        spoken = next(line for kind, _, line in events if kind == "tts")
        decoded = [line for kind, _, line in events if kind == "stt" and line][-1]
        answer = row["reply"][0]
        assert audio > 0 and answer.startswith(spoken.strip()), q
        provider = "cloud" if any(k == "cloud" for k, _, _ in events) else "local"
        if provider == "cloud":
            if row.get("shortened"):
                assert row["attempts"][-1].get("problem") and row["attempts"][-1]["first"] is not None
                print("Completed sentences recovered after a timeout")
            else:
                assert any(a.get("model") and not a.get("problem") for a in row["attempts"])
        else:
            assert not row["attempts"]
        groups[provider].append(audio)
        print(i + 1, provider, audio, spoken)
        if i in (6, 7, 8):
            intro, _, details = answer.partition("\n\n")
            reply = {"spoken": intro, "details": details}
            verification.clean_held(reply, decoded, history, i == 8, i != 8)
            if i != 8:
                assert comfort.grounded_reflection(reply, decoded, history)
            else:
                assert not verification.unsupported_return(reply, decoded, history)
            print("Replay", reply)
        history.append({"role": "user", "content": decoded})
    for name, values in groups.items():
        print(name, len(values), statistics.median(values), max(values), sum(v <= 2000 for v in values))


if __name__ == "__main__":
    audit(sys.argv[1:])
