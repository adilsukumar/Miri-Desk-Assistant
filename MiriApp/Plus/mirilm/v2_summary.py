"""Recompute V2 timings. Manual judgments and rubric live beside the transcripts."""
import json
from pathlib import Path
from statistics import median
from bench import CASES
from v2_data import EXTRA

ROOT = Path(__file__).with_name("results") / "v2"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text("utf8"))


def summarize(name, rows, cases):
    expected = [(case, i, text) for case, prompts in cases for i, text in enumerate(prompts, 1)]
    if [(r["case"], r["turn"], r["prompt"]) for r in rows] != expected:
        raise ValueError(f"{name} prompt mismatch")
    for r in rows:
        if not r["answer"].strip() or not 0 < r["first_s"] <= r["total_s"]:
            raise ValueError(f"{name} incomplete response")
        if r.get("selected", r["model"]) != r["model"]:
            raise ValueError(f"{name} route changed")
    first = [r["first_s"] for r in rows]
    print(name, len(rows), "median first", median(first), "median full",
          median(r["total_s"] for r in rows), "within 2s", sum(x <= 2 for x in first),
          "max first", max(first), "capped", sum(r.get("truncated", False) for r in rows))


if __name__ == "__main__":
    cases = CASES + EXTRA
    summarize("Nemotron", read("super"), cases)
    summarize("Adil replay", read("super-recheck"),
              [c for c in cases if c[0] in ("planning", "recall", "budget")])
    for name in ("Qwen-base", "MiriLM-V2"):
        rows = [r for r in read("conversations") if r["model"] == name]
        summarize(name, rows, cases)
        summarize(name + " original subset", rows[:8], CASES)
