"""Exact capacity planning from consecutive user statements. No stored state."""

import re

GROUP = re.compile(
    r"\b(\d{1,5}) (students?|teachers?|chaperones?|adults?|children|kids?|parents?|passengers?|people|players?|staff|volunteers?|guests?|participants?)\b"
)
VEHICLE = r"(?:van|bus|minibus|car|coach|shuttle|taxi|boat)"
UNIT = VEHICLE + r"(?:es|s)?"
SIZE = re.compile(
    r"\b(?:each|every|one|1|a) ("
    + VEHICLE
    + r") (?:can )?(?:holds?|seats?|takes?|carr(?:y|ies)|fits?|has) (\d{1,4}) (?:people|persons|seats|passengers|students|adults|kids)\b"
)
REQUEST = re.compile(r"\b(?:how many|how much|enough|fit|need|why|can we|will we|would we)\b")
UNSAFE = re.compile(
    r"\b(?:excluding|except|including|less|rather than|roughly|around|approximately|instead of|at most|at least|not attending|not going|either|reserved|unavailable|another|no longer|optional|if|unless|buy|translate|compare|new topic|different|ratio|lost|remaining students|some|half|twice|rounds?|driver|drivers|wheelchairs?|luggage|round trips?|trips?|separate|per day|at least \d|more than|less than|extra|additional|left behind|cancelled|drop out|fewer|more students|minus|absent|not coming|staying home|hypothetically|suppose|cost|price|fuel|hours?|minutes?|percent)\b|[-.]\d|\d[.,]\d|%"
)


def plan(lines):
    """Return (spoken, work) only if the counts and the question are unambiguous."""
    lines = [re.sub(r"\b(van|car|shuttle|taxi|boat)'s\b", r"\1s", s) for s in lines]
    current = lines[-1]
    if not REQUEST.search(current) or not re.search(r"\b" + UNIT + r"\b|\b(?:seats?|spaces?)\b", current):
        return
    counts = {}
    unit = None
    size = None
    for line in lines:
        capacity = list(SIZE.finditer(line))
        if capacity:
            counts = {}
            unit = None
        if len(capacity) > 1 or UNSAFE.search(line):
            unit = None
            counts = {}
            continue
        if capacity:
            unit = capacity[0][1]
            size = int(capacity[0][2])
            line = SIZE.sub(" ", line)
        if not unit or not size:
            continue
        groups = GROUP.findall(line)
        if not groups and not REQUEST.search(line):
            unit = None
            continue
        if not groups and not re.search(r"\b" + UNIT + r"\b|\b(?:seats?|spaces?)\b", line):
            unit = None
            continue
        if re.search(
            r"\b(?:plus|and|with) (?:some |the )?(?:teachers|students|adults|children|parents|volunteers|staff|kids|players|guests)\b",
            line,
        ):
            unit = None
            continue
        seen = set()
        for n, g in groups:
            label = g.rstrip("s") if g not in ("staff", "children", "people", "coaches") else g
            if label in seen or (
                label in counts
                and not re.search(r"\b(?:correction|actually|only|instead|now|changed|update)\b", line)
            ):
                unit = None
                break
            seen.add(label)
            counts[label] = int(n)
        if len(counts) > 1 and set(counts) & {"people", "passenger", "participant"}:
            unit = None
        remainder = GROUP.sub(" ", line)
        remainder = re.sub(r"\b\d{1,5} " + UNIT + r"\b|\b1 (?:sentence|line)\b", " ", remainder)
        if re.search(r"\d", remainder):
            unit = None
    if not unit or not counts or not sum(counts.values()):
        return
    plural = unit + ("es" if unit.endswith(("s", "ch")) else "s")
    if any(v not in (unit, plural) for v in re.findall(r"\b" + UNIT + r"\b", current)):
        return
    total = sum(counts.values())
    needed = (total + size - 1) // size
    proposed = re.findall(r"\b(\d+) (?:" + unit + "|" + plural + r")\b", current)
    if len(proposed) > 1:
        return
    n = int(proposed[0]) if proposed else needed
    seats = n * size
    diff = seats - total
    word = unit if n == 1 else plural
    tally = " + ".join(map(str, counts.values())) + " = " if len(counts) > 1 else ""
    detail = f"{tally}{total} people. {n} × {size} = {seats} passenger seats."
    if proposed:
        if diff < 0:
            answer = f"{n} {word} would seat only {seats} of {total} people, leaving {-diff} without a seat."
        else:
            answer = f"{n} {word} can fit all {total} people with {diff} seats to spare."
        if re.search(r"\b1 (?:sentence|line)\b", current):
            detail = ""
    elif re.search(
        r"\b(?:empty|spare|unused|left|free|remaining) (?:seats?|spaces?)\b|\bseats? (?:left|empty|free|unused)\b",
        current,
    ):
        answer = f"You'll have {diff} empty {'seat' if diff == 1 else 'seats'} across {n} {word}."
    elif re.search(r"\bhow many " + UNIT + r"\b", current):
        answer = f"You need {n} {word} for {total} people."
        detail += f" One fewer would leave {size - diff} without a seat."
    else:
        return
    return answer, detail
