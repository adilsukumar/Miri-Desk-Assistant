"""Check paired prompts and recompute text latency for the published trial offline."""
import json
from pathlib import Path
from statistics import median

from bench import CASES


def read(name):
    path = Path(__file__).with_name("results") / (name + ".json")
    return json.loads(path.read_text(encoding="utf8"))


def main():
    expected = [(case, i, prompt) for case, prompts in CASES
                for i, prompt in enumerate(prompts, 1)]
    gpu = read("conversations")
    for name in ("Qwen-base", "MiriLM", "super"):
        rows = read(name) if name == "super" else [r for r in gpu if r["model"] == name]
        assert [(r["case"], r["turn"], r["prompt"]) for r in rows] == expected
        assert all(r["answer"].strip() and 0 < r["first_s"] <= r["total_s"] for r in rows)
        if name == "super":
            assert all(r["selected"] == r["model"] for r in rows)
        first = [r["first_s"] for r in rows]
        total = [r["total_s"] for r in rows]
        print(name, "median first", median(first), "median total", median(total),
              "first within 2s", sum(t <= 2 for t in first), "max first", max(first))


if __name__ == "__main__":
    main()
