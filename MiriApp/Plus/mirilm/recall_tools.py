"""Small, deterministic recall for user statements. No disk, network or model access."""
import re
if __package__:
    from . import indic_recall
else:
    import indic_recall

_COLOUR = (r"(?:black|blue|brown|gold|green|grey|gray|maroon|navy|orange|pink|purple|"
           r"red|silver|teal|turquoise|violet|white|yellow)")
_OBJECT = (r"(?:bicycle|bike|cycle|ukulele|car|scooter|helmet|laptop|phone|tablet|wallet|watch|"
           r"notebook|backpack|bag|mug|scarf|camera|jacket|pencil case|sketchbook|"
           r"umbrella|lunchbox|robot|guitar|dog|cat|puppy|kitten|project|boat)")
_DAY = r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
_NAME = r"[A-Za-z][A-Za-z'-]{0,30}"
_ROOM = r"[a-z]?\d{1,5}[a-z]?"
_DATE = (r"(?:\d{4}-\d{2}-\d{2}|(?:January|February|March|April|May|June|July|"
         r"August|September|October|November|December) \d{1,2}(?:,? \d{4})?)")
_FIELDS = dict(colour="colour", name="name", date="purchase date", place="purchase location", room="room",
               day="day", teacher="teacher's name")


def _parse(s):
    """Accept a complete assertion, never extract a claim from a hypothetical."""
    correction = re.match(r"^(?:actually|correction|update|no)[:,]? +", s, re.I)
    if correction:
        s = s[correction.end():]
    purchase = re.fullmatch(rf"I bought my (?:({_COLOUR}) )?({_OBJECT}) (?:at|from|in) ([a-z][a-z'-]*(?: [a-z][a-z'-]*){{0,3}})", s, re.I)
    if purchase and not re.search(r"\b(?:on|and|or|maybe|but|not|yesterday|today|last|january|february|march|april|may|june|july|august|september|october|november|december)\b",purchase[3],re.I):
        data = {"place":purchase[3]}
        if purchase[1]:
            data["colour"] = purchase[1]
        return purchase[2].lower(), data, set(data) if correction else set()
    indic = indic_recall.assertion(s)
    if indic:
        subject, data, _ = indic
        return subject, data, set(data) if correction else set()
    rename = re.fullmatch(rf"I renamed my (?:({_COLOUR}) )?({_OBJECT}) from {_NAME} to ({_NAME})",s,re.I)
    if rename:
        data = {"name":rename[3]}
        if rename[1]:
            data["colour"] = rename[1]
        return rename[2].lower(), data, set(data) if correction else {"name"}
    match = re.fullmatch(
        rf"(?:(I named|I call|I bought) )?my (?:(?P<colour>{_COLOUR}) )?"
        rf"(?P<item>{_OBJECT})(?: is (?:now )?(?P<paint>{_COLOUR})|"
        rf"(?: is (?:called|named)| called| named)? (?P<name>{_NAME})"
        rf"(?:,? then (?:changed its name to|renamed it) (?P<rename>{_NAME}))?|"
        rf" on (?P<date>{_DATE}))?", s, re.I)
    if match:
        prefix = (match[1] or "").lower()
        if prefix in ("i named", "i call") and not match["name"]:
            return None
        if match["name"] and not prefix and not re.search(r" (called|named) ", s, re.I):
            return None
        if match["date"] and prefix != "i bought":
            return None
        if prefix == "i bought" and not match["date"]:
            return None
        if match["paint"] and match["colour"]:
            return None
        data = dict(colour=match["paint"] or match["colour"],
                    name=match["rename"] or match["name"], date=match["date"])
        subject = match["item"].lower()
        changed = {"name"} if match["rename"] else set()
        if " is now " in s.lower():
            changed.add("colour")
    else:
        match = re.fullmatch(
            rf"my (?P<item>(?:[a-z]{{1,20}} ){{0,2}}(?:class|meeting|lesson|practice))"
            rf" is(?: on (?P<day>{_DAY}))?(?: in room (?P<room>{_ROOM}))?"
            rf"(?: with (?P<teacher>{_NAME}))?", s, re.I)
        if not match:
            return None
        data = {k: match[k] for k in ("room", "day", "teacher")}
        subject = match["item"].lower()
        changed = set()
    data = {k: v for k, v in data.items() if v}
    if not data:
        return None
    return subject, data, set(data) if correction else changed


def _extract(text):
    # A second sentence may revise the preceding schedule, but a standalone
    # "it" is never linked across arbitrary archive entries.
    parts = re.split(r"(?<=[.!?।]) +", text)
    found = []
    for part in parts:
        s = part.rstrip(".!।")
        item = _parse(s)
        if item:
            found.append(item)
        elif len(found) == 1:
            move = re.fullmatch(rf"(?:the teacher|they) moved it to ({_DAY})", s, re.I)
            if move and "day" in found[0][1]:
                found[0][1]["day"] = move[1]
                found[0][2].add("day")
    # Later corrections within one turn take precedence like later turns.
    return [("bicycle" if key == "cycle" else key, data, edits)
            for key, data, edits in reversed(found)]


def _clean(text):
    return " ".join(text.replace("’", "'").split())


def recall(text, previous, records):
    """Return an answer with verbatim supporting records, or defer to normal chat.

    Pass only permitted user statements, newest first. The immediately preceding
    user turn supplies pronouns. Nothing learned here survives a call.
    """
    if not isinstance(text, str) or len(text) > 2048:
        return None
    q = _clean(text)
    q = re.sub(r"(?i)[.?! ]+(?:please )?don't guess[.!]?$", "", q).rstrip("?.!")
    head, _, question = q.replace("। ", ". ").rpartition(". ")
    question = indic_recall.question(question.lower())
    question = re.sub(r"\bcycle\b", "bicycle", question)
    if not re.match(r"^(?:what|which|when|where|who|do you remember|remind me)\b", question):
        return None
    if re.search(r"\b(?:would|could|should|might|can|will|if|why|recommend|suggest)\b", question):
        return None
    fields = []
    if re.search(r"\bcolou?r\b", question):
        fields.append("colour")
    if re.search(r"\broom\b", question):
        fields.append("room")
    if re.search(r"\bteacher\b", question):
        fields.append("teacher")
    if re.search(r"\bday\b", question):
        fields.append("day")
    if re.search(r"\b(?:where|purchase location)\b",question) and re.search(r"\b(?:buy|bought|purchase|purchased)\b",question):
        fields.append("place")
    if re.search(r"\b(?:buy|bought|purchase date|purchased)\b", question) and ("place" not in fields or re.search(r"\b(?:when|date)\b",question)):
        fields.append("date")
    if "teacher" not in fields and re.search(r"\b(?:call|called|name|named)\b", question):
        fields.append("name")
    if not fields:
        return None

    def parse(row):
        return _extract(_clean(row)) if isinstance(row, str) and len(row) <= 2048 else []

    focus = text if head else previous
    anchor = parse(focus)
    pronoun = re.search(r"\b(?:it|its)\b", question)
    if re.search(r"\b(?:his|her|their|your|another|somebody|someone)\b", question):
        return None
    # Permit only the user's own object possessive, never someone else's.
    question = re.sub(rf"\b(my {_OBJECT})'s (?=colou?r\b|name\b)", r"\1 ", question)
    if re.search(r"\w's\b", question.replace("what's", "what is").replace("teacher's name", "teacher name")):
        return None
    if pronoun and len(anchor) != 1:
        return None
    # Limit archive scans to explicit subject references. Never guess a pronoun
    # from a different conversation or the newest saved memory.
    subjects = set()
    facts = []
    seen = set()
    for source in (focus, previous, *records):
        if not source or source in seen:
            continue
        seen.add(source)
        for key, values, changes in parse(source):
            facts.append((key, source, values, changes))
            if pronoun:
                if key != anchor[0][0]:
                    continue
            else:
                names = [key]
                if "name" in values:
                    names.append(values["name"].lower())
                if not any(re.search(r"\b" + re.escape(n) + r"\b", question) for n in names):
                    continue
            subjects.add(key)

    if len(subjects) != 1:
        return None
    subject = next(iter(subjects))
    facts = [(s, v, c) for key, s, v, c in facts if key == subject]
    if any(obj != subject for obj in re.findall(rf"\b{_OBJECT}\b", question)):
        return None
    if any(k in fields for k in ("day", "room", "teacher")) and re.fullmatch(_OBJECT, subject):
        return None
    purchase_query = fields in (["place"], ["date"]) and re.search(
        r"\b(?:did i|i bought|i purchased|purchase date|purchase location)\b", question)
    if not purchase_query and not any(k in v for _, v, _ in facts for k in fields):
        return None
    answers, sources = [], []
    for field in fields:
        values = {}
        for source, data, changes in facts:
            if field in data:
                values.setdefault(data[field].lower(), (data[field], source))
                if field in changes:
                    break
        label = _FIELDS[field]
        if not values:
            answers.append(f"I don't know the {label}.")
        elif len(values) > 1:
            answers.append(f"I found conflicting notes about the {label}. Which is right?")
        else:
            value = next(iter(values.values()))[0]
            answers.append(f"Room {value}." if field == "room" else f"The {label} is {value}.")
        for _, source in values.values():
            if source not in sources:
                sources.append(source)
    return dict(answer=" ".join(answers), sources=sources)
