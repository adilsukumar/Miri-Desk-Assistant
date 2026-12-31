"""Compare observed win rates using only explicit user scores. No prediction."""

import re
from fractions import Fraction

_SCORE = re.compile(
    r"(?:the )?([a-z]{2,22} team|team [a-z]{1,22}) won (\d{1,6}) (?:out of|of) (\d{1,6}) (?:games|matches)"
)
_ASK = re.compile(r"(?:which team|who) (?:has|had) (?:the )?(?:higher|better) win rate(?: now)?[.?!]*$")
_UPDATE = re.compile(r"^(?:correction|actually|update)[,.!: ]+")


def parse(line):
    line = re.sub(r"^miri[,.! ]+", "", line)
    ask = _ASK.search(line)
    if not ask:
        return
    facts = line[: ask.start()].strip(" .,;!")
    update = bool(_UPDATE.match(facts))
    facts = _UPDATE.sub("", facts)
    parts = re.split(r"(?:[.,;!]+ +(?:and |while |but )?| (?:and|while|but) )", facts)
    scores = {}
    for part in parts:
        match = _SCORE.fullmatch(part)
        if not match:
            return
        name, hits, total = match.groups()
        hits, total = int(hits), int(total)
        if name in scores or total == 0 or hits > total:
            return
        scores[name] = (hits, total)
    if len(scores) == 2 or (update and len(scores) == 1):
        return scores


_HEARD = re.compile(
    r"\b([a-z]{2,22} team|team [a-z]{1,22}) (1[ -]?\d{1,5}) ((?:out of|of) (\d{1,6}) (?:games|matches))\b"
)


def spoken_comparison(lines):
    """ASR can transcribe 'won five' as '1-5' or '15'. Never silently change the score."""
    if not _ASK.search(lines[-1]):
        return
    interpreted = []
    ambiguous = False

    def repair(match):
        nonlocal ambiguous
        name, number, tail, total = match.groups()
        wins = int(number[1:].strip(" -"))
        if wins > int(total) or (number.isdigit() and int(number) <= int(total)):
            return match[0]
        ambiguous = True
        return f"{name} won {wins} {tail}"

    for line in reversed(lines):
        fixed = _HEARD.sub(repair, line)
        row = parse(fixed)
        if not row:
            break
        interpreted.insert(0, fixed)
        if len(row) == 2:
            break
    if ambiguous and interpreted:
        result = compare(interpreted)
        if result:
            answer, details = result
            scores = " and ".join(f"{name.title()} {a} of {b}" for name, (a, b) in merge(interpreted).items())
            return f"{answer.rstrip('.')} if that was {scores}.", details
    explicit = re.findall(r"\bwon (\d{1,6}) (?:out of|of) (\d{1,6}) (?:games|matches)", lines[-1])
    if _HEARD.search(lines[-1]) or any(int(a) > int(b) or int(b) == 0 for a, b in explicit):
        return (
            "Could you repeat the wins and games played for each team?",
            "I couldn't verify those scores, so I haven't ranked the teams.",
        )


def merge(lines):
    """Only contiguous user comparisons can supply a missing side of a correction."""
    scores = {}
    for line in reversed(lines):
        row = parse(line)
        if not row:
            return
        if len(row) == 2:
            if not scores.keys() <= row.keys():
                return
            scores = row | scores
            break
        scores = row | scores
    else:
        return
    return scores


def compare(lines):
    scores = merge(lines)
    if not scores:
        return
    rates = {k: Fraction(*v) for k, v in scores.items()}
    a, b = rates
    if rates[a] == rates[b]:
        answer = "They have the same win rate."
    else:
        winner = max(rates, key=rates.get)
        answer = f"{winner.title()} has the higher win rate."
    evidence = [
        f"{name.title()} won {won} of {total} ({float(rates[name]):.2%})."
        for name, (won, total) in scores.items()
    ]
    if scores[a][1] != scores[b][1]:
        evidence.append("Comparing wins per game accounts for the different numbers of games.")
    return answer, " ".join(evidence)
