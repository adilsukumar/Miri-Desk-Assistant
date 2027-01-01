"""Bounded exact arithmetic, explicit ambiguity and conservative answer consistency checks."""

import re
from fractions import Fraction

_NUM = r"(?:\d{1,9}(?:\.\d{1,6})?)"
_START = re.compile(rf"(?:please )?(?:start(?:ing)? with|begin with|take) (-?{_NUM})")
_OP = re.compile(rf"(add|subtract|multiply by|divide by|increase by|decrease by) (-?{_NUM})(%| percent)?")
_SEP = re.compile(r"(?:,\s*(?:(?:and )?then |and )?| (?:and )?then | and |[.;] (?:then )?)")
_ASK = re.compile(
    r"(?:what (?:is|was) (?:the )?(?:answer|result|total|final value)|what do i get|show (?:the )?(?:work|steps))"
)
_LABEL = re.compile(
    r"^(?:the )?(?:final |combined |grand )?(total|answer|result|cost|balance|fee)(?: is| comes to|:)\s*([₹$€£]?)(-?\d{1,12}(?:\.\d{1,6})?)(?: (rupees|dollars|euros|minutes|hours|people|items))?[.!]?$",
    re.IGNORECASE,
)


def calculate(text):
    """Consume the entire instruction or defer. Never evaluate a partial plan."""
    line = " ".join(text.lower().split()).rstrip(".?!")
    parts = _SEP.split(line)
    if parts and _ASK.fullmatch(parts[-1]):
        parts.pop()
    if not 2 <= len(parts) <= 13:
        return
    start = _START.fullmatch(parts[0])
    if not start:
        return
    operations = [_OP.fullmatch(step) for step in parts[1:]]
    if not all(operations):
        return
    value = Fraction(start[1])
    work = []
    for match in operations:
        step = match[0]
        op, amount, pct = match.groups()
        n = Fraction(amount)
        before = value
        if pct:
            if op in ("multiply by", "divide by") or n < 0 or value < 0:
                return
            n = value * n / 100
        if op in ("add", "increase by"):
            value += n
        elif op in ("subtract", "decrease by"):
            value -= n
        elif op == "multiply by":
            value *= n
        elif not n:
            return "Division by zero is undefined.", f"The value before that division was {before}."
        else:
            value /= n
        if len(str(value)) > 35:
            return
        work.append(f"{before} → {step} → {value}")
    return f"The result is {value}.", "\n".join(work)


def claims(reply):
    found = {}
    for field in ("spoken", "details"):
        for line in re.split(r"\n|(?<=[.!?])\s+", reply.get(field, "")):
            m = _LABEL.fullmatch(line.strip(" *"))
            if m:
                label, symbol, number, unit = m.groups()
                unit = (unit or "").lower()
                if symbol and unit:
                    continue
                unit = {"₹": "rupees", "$": "dollars", "€": "euros"}.get(symbol, symbol or unit)
                found.setdefault((label.lower(), unit), set()).add(Fraction(number))
    return found


def disagreement(a, b):
    first, second = claims(a), claims(b)
    return any(first[k] != second[k] for k in first.keys() & second.keys())


def inconsistent(reply):
    return any(len(values) > 1 for values in claims(reply).values())


_SPLIT = re.compile(
    r"(?:please )?(?:split|divide|share) ([₹$£€]?)(\d{1,9}(?:\.\d{1,2})?)( (?:rupees|dollars|euros|minutes|hours))? (?:equally|evenly)(?: (?:between|among) us)?[.?!]*",
    re.IGNORECASE,
)


def missing_split(text):
    match = _SPLIT.fullmatch(text.strip())
    return bool(match and not (match[1] and match[3]))


def split_followup(previous, current):
    if not missing_split(previous):
        return
    shares = re.fullmatch(r"(?:there are )?([1-9]\d{0,5})(?: (?:of us|people|shares|ways))?[.?!]*", current)
    if not shares:
        return
    symbol, total, unit = _SPLIT.fullmatch(previous.strip()).groups()
    count = int(shares[1])
    value = Fraction(total) / count
    # Avoid silently rounding a remainder or assigning it to one recipient.
    exact = str(value) if (value * 100).denominator != 1 else f"{float(value):.2f}".rstrip("0").rstrip(".")
    return f"Each share is {symbol}{exact}{unit or ''}.", f"{total} ÷ {count} = {exact}."


def consistency_question(text):
    """Return the polarity asked about, excluding negative and compound questions."""
    match = re.search(
        r"(?:^|[.?!]\s+)(?:are|is) (?:all |both )?(?:the |these |those |my )?"
        r"(?:clues|claims|statements|facts|numbers|conditions|assumptions|results|they|this|that|it) "
        r"(?:mutually )?(consistent|compatible|inconsistent|contradictory)"
        r"(?:\?\s+(?:explain|show why|why)(?: briefly)?)?[?.!]*$",
        text.strip(),
        re.IGNORECASE,
    )
    return match[1].lower() if match else None


def contradictory_verdict(question, reply):
    """Only flag explicit polar verdicts that conflict with their own explanation."""
    kind = consistency_question(question)
    if not kind:
        return False
    text = (reply.get("spoken", "") + "\n" + reply.get("details", "")).lower().strip()
    intro = re.match(r"^(yes|no)\b", text)
    if not intro:
        return False
    claims_consistent = (intro[1] == "yes") == (kind in ("consistent", "compatible"))
    conflict = re.search(
        r"\b(?:this|which|that|it) (?:directly )?contradicts\b|\b(?:cannot|can't) all be true\b|\b(?:there is|there's) a contradiction\b|\b(?:are|is) (?:inconsistent|incompatible|contradictory)\b",
        text,
    )
    agrees = re.search(
        r"\b(?:there is|there's) no contradiction\b|\bcan all be true\b|\b(?:are|is) (?:fully |mutually )?(?:consistent|compatible)\b",
        text,
    )
    return bool(conflict and not agrees) if claims_consistent else bool(agrees and not conflict)


def missing_evidence(text):
    return bool(
        re.search(
            r"\b(?:no (?:\w+ ){0,3}(?:on (?:file|record)|record(?:ed)?|listed|documented)|not (?:on (?:file|record)|listed|recorded|documented)|"
            r"nothing (?:on (?:file|record)|listed)|(?:no|without|missing) (?:evidence|documentation|records?|confirmation))\b",
            text,
            re.IGNORECASE,
        )
    )


def unsupported_status(answer, text, history):
    """Lack of a record does not establish a particular underlying decision."""
    if not missing_evidence(text):
        return False
    source = (
        " ".join([h["content"] for h in history if h.get("role") == "user"] + [text])
        .casefold()
        .replace("’", "'")
    )
    statement = " ".join(answer.get(k, "") for k in ("spoken", "details")).casefold().replace("’", "'")
    decision = r"(?:we|they) (?:haven't|have not) (?:decided|agreed|set|chosen)|no decision has been made"
    return bool(
        re.search(
            r"\b(?:it (?:just |only )?means|therefore|so|that means|this means) (?:" + decision + r")\b",
            statement,
        )
        and not re.search(r"\b(?:" + decision + r")\b", source)
    )


def retracted_work(reply):
    """Do not publish an abandoned calculation alongside its replacement."""
    text = "\n".join(reply.get(k, "") for k in ("spoken", "details"))
    return bool(
        re.search(r"\d", text)
        and re.search(
            r"\b(?:let me (?:redo|recalculate|start over|correct myself)|"
            r"wait[,.! ]+(?:that (?:only|doesn['’]t|is wrong)|i (?:made|miscounted|forgot))|"
            r"i (?:made a calculation error|miscalculated))\b",
            text,
            re.IGNORECASE,
        )
    )


def one_alternative(text):
    return bool(
        re.search(
            r"\b(?:give|offer|suggest|name) (?:exactly |just )?one (?:other )?(?:alternative|example|possibility|reason)\b",
            text,
            re.IGNORECASE,
        )
    )


def excess_options(text, reply):
    if not one_alternative(text):
        return False
    body = " ".join(reply.get(k, "") for k in ("spoken", "details"))
    return bool(
        re.search(r"\b(?:alternatively|or (?:maybe|perhaps|possibly))\b", body, re.IGNORECASE)
        or re.search(
            r"\b(?:could (?:have|be)|might (?:have|be)|possibility is|for example,?)\b[^.?!]{1,110}\bor\b",
            body,
            re.IGNORECASE,
        )
    )
