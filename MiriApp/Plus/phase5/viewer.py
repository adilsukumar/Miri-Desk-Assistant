"""Build an offline three-vote comparison of actual previous and current responses."""

import hashlib
import json
import sys
from pathlib import Path

from probes import QUESTIONS

ROOT = Path(__file__).resolve().parent


def build():
    folder = ROOT / "runs"
    before = json.loads((folder / "before.json").read_text(encoding="utf8"))
    after = json.loads((ROOT.parent / "voice-test" / "phase5.json").read_text(encoding="utf8"))
    if not [r["question"] for r in before] == [r["question"] for r in after] == QUESTIONS:
        raise ValueError("Expected the matching trial")
    if "--retest" in sys.argv:
        replay = json.loads((ROOT.parent / "voice-test" / "phase5-retest.json").read_text(encoding="utf8"))
        if [r["question"] for r in replay] != QUESTIONS[3:]:
            raise ValueError("Expected the second conversation in order")
        after[3:] = replay
    cards = []
    for index in (0, 4, 5):
        a, b = before[index], after[index]
        if not a["answer"] or not b["reply"] or not any(r["model"] for r in b["attempts"]):
            raise ValueError(f"Missing live answers on turn {index + 1}")
        cards.append(
            {
                "question": a["question"].removeprefix("Miri, "),
                "earlier": QUESTIONS[index - index % 3 : index],
                "answers": [a["answer"], b["reply"][0]],
                "models": [a["model"], next(r["model"] for r in reversed(b["attempts"]) if r["model"])],
            }
        )
    data = json.dumps(cards, ensure_ascii=False).replace("<", r"\u003c")
    html = (ROOT / "template.html").read_text(encoding="utf8")
    output = folder / "compare.html"
    output.write_text(
        html.replace("TRIAL_ID", hashlib.sha256(data.encode()).hexdigest()[:12]).replace("TRIAL_DATA", data),
        encoding="utf8",
    )
    print(output)


if __name__ == "__main__":
    build()
