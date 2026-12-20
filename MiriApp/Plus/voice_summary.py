"""Summarize the virtual microphone traces without counting missing audio as fast."""
from pathlib import Path
from statistics import median
import json
import sys
from voice_probes import QUESTIONS


def summarize(rows):
    times=[]
    slow=[]
    silent=[]
    controls=[]
    invalid=[]
    for row in rows:
        n=QUESTIONS.index(row["question"])
        events=row["events"]
        cloud=any(k=="cloud" for k,_,_ in events)
        speech=[s for k,_,s in events if k=="tts"]
        audio=[t for k,t,_ in events if k=="audio"]
        if n in (0,10,16):
            if cloud or speech or audio:
                raise ValueError(f"Unexpected activation on clip {n}")
            controls.append(n)
            continue
        if not audio:
            silent.append(n)
            continue
        if not speech or audio[0]<0:
            raise ValueError(f"Invalid timing on clip {n}")
        if "reply" in row and not row["reply"]:
            invalid.append(n)
            continue
        times.append(audio[0])
        if audio[0]>2000:
            slow.append(n)
        print(n,"cloud" if cloud else "local",audio[0],speech[0])
    print("Under or at 2s",len(times)-len(slow),"of",len(times)+len(silent)+len(invalid),
          "median audible ms",median(times) if times else None,
          "slow",slow,"silent",silent,"invalid",invalid,"wake controls",controls)


if __name__=="__main__":
    for file in sys.argv[1:] or ["voice-test/fresh.json"]:
        print(file)
        summarize(json.loads(Path(file).read_text(encoding="utf8")))
