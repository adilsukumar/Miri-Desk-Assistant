"""Build a local, offline scorecard from the recorded twelve-turn trial."""

import base64
import json
import sys
from html import escape
from pathlib import Path
from statistics import median

from probes import QUESTIONS

# Reviewer notes on the three progressive guest-chat batches. No invented transcript.
NOTES = [
    "Calculated 30 km/h. It used two 60 km legs to show why the slower leg matters more.",
    "Calculated 40 km/h and compared that with the earlier 30 km/h.",
    "Recomputed both averages correctly after the correction, about 26.67 and 30 km/h.",
    "Identified Venus and explained the role of its thick atmosphere.",
    "Gave approximately 243 Earth days per spin and 225 per orbit.",
    "Distinguished a 117-day solar day from rotation relative to the stars and explained retrograde rotation.",
    "Acknowledged both gratitude and guilt and offered relief from pressure to repay. Assumed the guitar mattered to the brother.",
    "Accepted the loan and savings correction. Offered reassurance and speculated about the effort behind those savings.",
    "Mentioned the ticket and savings without reviving the guitar story. Added an introduction and commentary around the note.",
]
TITLES = ["A cyclist changes speed", "A day on Venus", "Receiving help from a brother", "Cities and capitals"]
STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f7f5ef;color:#19332d;font:17px/1.55 system-ui}
main{max-width:1040px;margin:auto;padding:54px 5%}h1,h2{font:normal clamp(2rem,5vw,3.7rem)/1.05 Georgia;margin:18px 0}
h2{font-size:2.2rem;padding-top:28px}small,b,summary{font-size:.84rem;color:#116452}
header,section{border-top:1px solid #c6d1c4;margin:26px 0}header{display:flex;gap:24px;flex-wrap:wrap;padding-top:18px}
strong{display:block;font-size:1.6rem}audio{width:100%;margin:10px 0}
article{padding:20px 24px;margin:15px 0;background:white;border:1px solid #d9e0d7;border-radius:18px}
h3{font-size:1.05rem;margin:8px 0 20px}aside{border-left:3px solid #e6b661;background:#fff9ed;padding:12px 16px;margin:16px 0}
p{white-space:pre-line;overflow-wrap:anywhere}summary{cursor:pointer}a{color:#116452}
@media print{article{break-inside:avoid}audio{display:none}}
"""


def build(root, include_retest=False):
    rows = json.loads((root / "phase4.json").read_text(encoding="utf8"))
    if [r["question"] for r in rows] != QUESTIONS:
        raise ValueError("Use one complete twelve-turn run with the matching questions.")
    pieces = []
    timings = {"Local": [], "Cloud": []}
    for i, row in enumerate(rows):
        if i % 3 == 0:
            pieces.append(f'<section id="c{i // 3}"><h2>{i // 3 + 1:02d} · {TITLES[i // 3]}</h2></section>')
        events = row["events"]
        source = "Cloud" if any(k == "cloud" for k, _, _ in events) else "Local"
        first = next((ms for k, ms, _ in events if k == "audio"), None)
        reply = "\n".join(row["reply"])
        decoded = next((line for k, _, line in reversed(events) if k == "stt"), "")
        if first is not None and reply:
            timings[source].append(first)
            timing = f"First audio {first / 1000:.2f} s"
        else:
            timing = "No completed spoken reply"
        model = next((a["model"] for a in row["attempts"] if a.get("model") and not a.get("problem")), source)
        if row.get("shortened"):
            model = row["attempts"][-1]["requested"] + " · shortened after timeout"
        note = (
            f"<aside><b>ChatGPT guest · reviewer summary</b><br>{NOTES[i]}</aside>" if i < len(NOTES) else ""
        )
        pieces.append(f"""<article><small>{i + 1:02d} / 12 &nbsp; · &nbsp; {timing}</small>
        <h3>{escape(row["question"])}</h3><b>Miri · {escape(model)}</b>
        <p>{escape(reply or row["timing"])}</p>{note}
        <details><summary>Recognition and timing</summary><p>{escape(decoded or "No transcript")}</p>
        <p>{escape(row["timing"])}</p></details></article>""")
    counts = sum(map(len, timings.values()))
    stats = "".join(
        f"<div><strong>{median(v) / 1000:.2f} s</strong>{k} median · {len(v)} replies</div>"
        for k, v in timings.items()
        if v
    )
    audio = base64.b64encode((root / "phase4.webm").read_bytes()).decode("ascii")
    replay = ""
    if include_retest:
        extra = json.loads((root / "phase4-retest.json").read_text(encoding="utf8"))
        if [r["question"] for r in extra] != QUESTIONS[6:9]:
            raise ValueError("Expected the three support turns.")
        sound = base64.b64encode((root / "phase4-retest.webm").read_bytes()).decode("ascii")
        replay = f'<section id="retest"><h2>Support conversation replay</h2></section><p>After the full run, Miri’s display filter was changed to remove only the sentence containing an unsupported memory claim when enough context remains. The replay is separate from the totals above.</p><audio controls preload="metadata" src="data:audio/webm;base64,{sound}"></audio>'
        for row in extra:
            reply = " ".join(row["reply"])
            replay += f"<article><h3>{escape(row['question'])}</h3><p>{escape(reply or 'No complete answer')}</p><small>{escape(row['timing'])}</small></article>"
    content = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Miri · Voice review</title><style>{STYLE}</style><main>
    <small>MIRI &nbsp; / &nbsp; PHASE 04 &nbsp; / &nbsp; VOICE REVIEW</small>
    <h1>What Miri heard and said</h1>
    Synthetic microphone in Edge. Latency runs from the last input sound to the first output sound, which may precede the answer itself.
    <header><div><strong>{counts}/12</strong>Spoken replies</div>{stats}</header>
    <audio controls preload="metadata" src="data:audio/webm;base64,{audio}"></audio>
    <p>Listen to the test above. The display can contain more text than Miri reads aloud. ChatGPT received the first nine prompts in three text batches. The last three test Miri alone. No ChatGPT audio timing was measured.</p>
    {"".join(pieces)}{replay}</main></html>"""
    (root / "phase4.html").write_text(content, encoding="utf8")


if __name__ == "__main__":
    build(Path(__file__).resolve().parents[1] / "voice-test", "--retest" in sys.argv)
