"""Reference routing. Curated readings are distinct from live lookups."""

import json
import re
from functools import lru_cache
from pathlib import Path

import free_reference

NASA = "https://science.nasa.gov/"
PERIODS = {"venus": (243, 225, -1), "mercury": (59, 88, 1)}


def astronomy(text):
    s = text.casefold()
    if re.search(
        r"\b(?:fiction|translate|write|poem|imagine|hypothetical|if|universe|galaxy|exoplanet|outside|change|twice|other systems?|satellite|moon)\b",
        s,
    ):
        return
    if re.search(r"\bhottest planet\b", s) and ("mercury" in s or "solar system" in s or "venus" in s):
        return (
            "Venus is the hottest planet in our solar system.",
            "Mercury is closer to the Sun. The difference is what happens to the heat. Venus has a dense, carbon dioxide rich atmosphere that traps heat very effectively. Mercury has almost no atmosphere to retain it.",
            "mercury/facts/",
        )
    bodies = re.findall(r"\b(venus|mercury|mars|jupiter|saturn|uranus|neptune)\b", s)
    if len(bodies) != 1 or bodies[0] not in PERIODS:
        return
    body = bodies[0]
    if not re.search(r"\b(?:solar day|sidereal|rotate|rotation|spin|orbit|year|day on)\b", s):
        return
    if re.search(
        r"\b(?:distance|shape|radius|mass|how fast|temperature|degrees|tilt|eccentricity|hours?|season|life|night|axial|direction|age)\b",
        s,
    ):
        return
    if not re.search(
        r"\b(?:how long|earth days|how many days|longer|shorter|duration|length|period|solar day)\b", s
    ):
        return
    spin, year, sign = PERIODS[body]
    # Mean solar day is the beat period of the spin and orbital frequencies.
    # Use the observed Mercury 3:2 resonance instead of its rounded spin.
    solar = round(1 / abs(sign / spin - 1 / year)) if sign < 0 else 2 * year
    periods = f"{body.title()} takes about {spin} Earth days to spin once relative to the stars and {year} to orbit the Sun."
    day = f"A solar day on {body.title()} is about {solar} Earth days, {'shorter' if solar < year else 'longer'} than its {year}-day year."
    why = (
        "It spins in the opposite direction to its orbit, so the Sun returns to the same place in the sky sooner."
        if sign < 0
        else "It spins three times in two orbits. The Sun returns to the same place in the sky once every two orbits."
    )
    path = "venus/venus-facts/" if sign < 0 else "mercury/facts/"
    if "solar day" in s:
        return day, periods + " " + why, path
    return periods, day + " " + why, path


def reference(text, enabled):
    """Only send a separately parsed short topic when permission is present."""
    query = re.fullmatch(
        r"(?:please )?(?:verify|fact[ -]?check|look up|check wikipedia for)[:, ]+(.*)",
        text.strip(),
        re.IGNORECASE,
    )
    if not query:
        return
    topic = query[1].strip()
    # Check a simple classification against the opening definition. Only
    # the subject can leave the device. Never put the claim in the URL.
    claim = re.fullmatch(
        r"(?:that )?([a-z][a-z -]{0,63}?) is (?:a|an) ([a-z][a-z -]{1,48})[?.!]*", topic, re.IGNORECASE
    )
    if not claim:
        claim = re.fullmatch(
            r"is ([a-z][a-z -]{0,63}?) (?:a|an) ([a-z][a-z -]{1,48})[?.!]*", topic, re.IGNORECASE
        )
    if claim:
        topic = claim[1].strip()
    question = topic if free_reference.topic(topic) else "What is " + topic
    name = free_reference.topic(question)
    if not name or re.search(
        r"\b(?:is|are|was|were|did|does|has|had|will|can|should|personal|number|account|friend|brother|sister|mum|dad|mom|family|home|passcode)\b",
        name,
        re.IGNORECASE,
    ):
        return unavailable(
            "I can't verify that claim from a short encyclopedia lookup.",
            "Ask me to look up a specific public topic or share a source for the claim.",
        )
    if not enabled:
        return unavailable(
            "Wikipedia lookup is off.", "Enable free fallbacks and Wikipedia in Tools for a source lookup."
        )
    article = free_reference.lookup(question)
    if not article:
        return unavailable(
            "I couldn't retrieve a clear reference for that topic.",
            "Try a more specific article title. I haven't verified the answer.",
        )
    if claim:
        lead = article["spoken"]
        # No keyword overlap or substring matching. Reject more specific
        # compounds, negations, quotations and alternative subjects.
        predicate = claim[2].strip()
        supported = re.match(
            re.escape(name)
            + r" is (?:an?|the (?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)) "
            + re.escape(predicate)
            + r"(?=[.,]| (?:in|of|that|which|with|from|located|situated)\b)",
            lead,
            re.IGNORECASE,
        )
        verdict = (
            "The opening definition supports that claim."
            if supported
            else "I couldn't confirm that exact claim from the opening definition."
        )
        return dict(
            article,
            spoken=verdict,
            details=lead,
            task="Reference check" if supported else "Unverified",
            attempted=["Wikipedia"],
        )
    return dict(article, attempted=["Wikipedia"])


def unavailable(spoken, details):
    return {
        "spoken": spoken,
        "details": details,
        "task": "Unverified",
        "model": "Local check",
        "face": "Calm",
        "attempted": [],
    }


def live_question(text):
    return bool(
        re.search(
            r"\b(?:latest|today['’]?s?|right now|currently|live|current|this morning|tonight)\b",
            text,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(?:weather|temperature|exchange rate|stock price|share price|score|standings|market price|headlines|news|gold rate|train status|flight status|election results)\b",
            text,
            re.IGNORECASE,
        )
        and re.search(
            r"^(?:please |miri,? )*(?:what|which|how|who|tell|check|give|show|is|are|can you)|\?$",
            text.strip(),
            re.IGNORECASE,
        )
        and not re.search(
            r"\b(?:explain|why|calculate|translate|write|suppose|if|meaning|affect|difference|definition)\b",
            text,
            re.IGNORECASE,
        )
    )


# Only explicit, single-valued slots. Free prose is not a database.
SLOT = re.compile(
    r"\b(?:the |our |my )?(venue|deadline|meeting room|room number|project name|start time|team name|pickup point|launch date|destination|budget|ticket price) (?:is|was|has changed to|changed to|moved to|will be) (?:now )?([^.,;?!\n]{1,55})",
    re.IGNORECASE,
)
CORRECTION = re.compile(
    r"\b(?:actually|correction|correcting|instead|changed to|moved to|now|update)\b", re.IGNORECASE
)


def revisions(history, text):
    """Return old/current pairs only for explicitly updated facts in allowed turns."""
    current = {}
    replaced = {}
    for row in [*history[-24:], {"role": "user", "content": text}]:
        if row.get("role") != "user":
            continue
        s = row["content"].casefold()
        if not s.strip():
            current.clear()
            replaced.clear()
        for match in SLOT.finditer(s):
            key, value = match.groups()
            value = value.strip()
            if (
                re.search(r"\b(?:or|and|not|maybe|either|unless|if|unknown|actually|possibly)\b", value)
                or len(value.split()) > 5
                or s[match.end() :].startswith("?")
            ):
                current.pop(key, None)
                replaced.pop(key, None)
                continue
            if key in current and value != current[key]:
                if CORRECTION.search(s):
                    replaced.setdefault(key, set()).add(current[key])
                else:
                    replaced.pop(key, None)
            current[key] = value
    return [
        (key, old, current[key])
        for key, values in replaced.items()
        for old in values
        if old not in current.values()
    ]


def stale(response, changes):
    body = response["spoken"] + "\n" + response.get("details", "")
    for key, old, new in changes:
        for line in re.split(r"[\n.!?]", body.casefold()):
            if re.search(
                r"\b(?:formerly|was|previous|from|original|before|not|old|instead|changed|no longer)\b", line
            ):
                continue
            if key not in line and (old.isdigit() or len(old) < 4):
                continue
            if re.search(r"(?<!\w)" + re.escape(old) + r"(?!\w)", line) and new not in line:
                return True
    return False


def draft_request(text):
    return bool(
        re.search(r"\b(?:write|draft|compose|send)\b", text, re.IGNORECASE)
        and re.search(
            r"\b(?:thank[ -]?you|thanks|apology|message|note|text|invitation)\b", text, re.IGNORECASE
        )
    )


def unsupported_return(response, text, history):
    evidence = " ".join([h["content"] for h in history if h["role"] == "user"] + [text])
    if not re.search(r"\b(?:lent|loaned|borrowed)\b", evidence, re.IGNORECASE):
        return False
    returned = r"\b(?:returned|gave (?:it|them) back|(?:get|got|getting|have|has|had|enjoying) [\w'’ -]{1,32} back)\b"
    return not re.search(returned, evidence, re.IGNORECASE) and bool(
        re.search(returned, response["spoken"] + " " + response.get("details", ""), re.IGNORECASE)
    )


def clean_held(response, text, history, draft, listen):
    """Remove empty model annotations and ungrounded sign-offs before speech."""
    body = " ".join([h["content"] for h in history if h.get("role") == "user"] + [text])
    if (draft or listen) and not re.search(r"\b(?:json|schema|code)\b", text, re.IGNORECASE):
        for field in ("spoken", "details"):
            if response.get(field):
                response[field] = re.sub(
                    r'\s*\{\s*"reaction"\s*:\s*(?:"[\w -]{0,32}"|null)\s*\}\s*$',
                    "",
                    response[field],
                    flags=re.IGNORECASE,
                )
    if draft:
        # A request to ask about a first event need not imply it happened.
        event = re.search(r"\bask (?:\w+ )?about (?:her|his|their|your) first (\w+)\b", text, re.I)
        if event and not any(
            re.search(r"\b(?:already|had|was|went|yesterday|finished|attended|last|happened)\b", sentence, re.I)
            and re.search(r"\b" + re.escape(event[1]) + r"\b", sentence, re.I)
            for sentence in re.split(r"[.!?\n]", body)
        ):
            question = re.compile(r"\bHow was (your first " + re.escape(event[1]) + r")\?", re.I)
            for field in ("spoken", "details"):
                if response.get(field):
                    response[field] = question.sub(r"Any news about \1?", response[field])
        # Don't silently volunteer the sender's home as an invitation venue.
        if re.search(r"\b(?:invite|invitation|ask them over)\b", text, re.IGNORECASE) and not re.search(
            r"\b(?:my|our|your) (?:place|home|house|apartment|flat)|\bat home\b|\bcome over\b|\bhost(?:ing)?\b|\bask them over\b",
            body,
            re.IGNORECASE,
        ):
            for field in ("spoken", "details"):
                if response.get(field):
                    response[field] = re.sub(
                        r"\s+at (?:my|our|your) (?:place|home|house|apartment|flat)(?=[?!.]|$)",
                        "",
                        response[field],
                        flags=re.IGNORECASE,
                    )
        # In a short thank-you, drop a trailing tangent only once the
        # requested items are already present in the preceding sentences.
        focus = re.search(
            r"\bmentions? (?:the |my |your )?(\w+) and (?:the |my |your |his |her |their )?(\w+)",
            text,
            re.IGNORECASE,
        )
        if focus and re.search(r"\bshort thank[ -]?you\b", text, re.IGNORECASE):
            parts = re.split(r"(?<=[.!?])\s+", response["spoken"])
            for i in range(1, len(parts)):
                prefix = " ".join(parts[:i])
                if all(
                    re.search(r"\b" + re.escape(item) + r"\b", prefix, re.IGNORECASE)
                    for item in focus.groups()
                ) and re.search(r"\bthank", prefix, re.IGNORECASE):
                    response["spoken"] = prefix
                    break
        if re.fullmatch(
            r"(?:\(?no (?:extra |additional |further )?(?:details?|explanation|context)(?: (?:is )?(?:needed|required|necessary))?\)?|n/a|none)[.! ]*",
            response.get("details", "").strip(),
            re.IGNORECASE,
        ):
            response["details"] = ""
        if not re.search(r"\b(?:see you|seeing|meeting|visit|meet up|tomorrow)\b", body, re.IGNORECASE):
            for field in ("spoken", "details"):
                trimmed = re.sub(
                    r"(?<=[.!?])\s+(?:see you|catch you) (?:soon|then|tomorrow)[.! ]*$",
                    "",
                    response.get(field, ""),
                    flags=re.IGNORECASE,
                )
                if trimmed:
                    response[field] = trimmed
    if listen:
        # Payment for someone's expense does not establish an earlier debt.
        # Restore a single explicit object only when the payer role matches.
        paid = re.findall(
            r"\b(he|she|they) paid for my ([a-z]+)(?= (?:with|using|from)\b|[.!?,]|$)", text, re.IGNORECASE
        )
        if len(paid) == 1 and not re.search(
            r"\b(?:owe\w*|debt|refund\w*|reimburs\w*|repaid|paid \w+ back)\b", body, re.IGNORECASE
        ):
            subject, item = paid[0]
            for field in ("spoken", "details"):
                response[field] = re.sub(
                    r"(\b" + subject + r"\b[^.!?]{0,55}?\b)paid you back\b",
                    lambda m: (
                        m[0]
                        if re.search(r"\b(?:he|she|they|i|you|we)\b", m[1][len(subject) :], re.IGNORECASE)
                        else m[1] + "paid for your " + item
                    ),
                    response.get(field, ""),
                    flags=re.IGNORECASE,
                )
        response["spoken"] = re.sub(
            r"^(?:oh,? i see|oh,? okay|oh,? that changes things|got it|thanks for clarifying)[.!]\s+(?=\S)",
            "",
            response["spoken"],
            flags=re.IGNORECASE,
        )


def capital(text):
    if not re.search(r"\bcapital of\b", text, re.IGNORECASE) or re.search(
        r"\b(?:was|former|historical|financial|largest|first|before|future|economic|why|move|moved|since|new capital|if|when|current|today)\b|\d",
        text,
        re.IGNORECASE,
    ):
        return
    if len(re.findall(r"\bcapital of\b", text, re.IGNORECASE)) != 1:
        return
    name = re.split(r"\bcapital of\s+", text, 1, flags=re.IGNORECASE)
    if len(name) != 2:
        return
    name = re.sub(
        r"[.,?!]\s*(?:can you )?(?:verify (?:that|this)|is that (?:true|right|correct))\W*$",
        "",
        name[1],
        flags=re.IGNORECASE,
    )
    name = name.strip().casefold().removeprefix("the ").rstrip(".?! ").replace("’", "'")
    snapshot = directory()
    aliases = {
        "bahamas": "BHS",
        "gambia": "GMB",
        "iran": "IRN",
        "north korea": "PRK",
        "somalia": "SOM",
        "venezuela": "VEN",
        "yemen": "YEM",
        "puerto rico": "PRI",
        "saint lucia": "LCA",
        "saint kitts and nevis": "KNA",
        "saint vincent and the grenadines": "VCT",
        "democratic republic of the congo": "COD",
        "republic of the congo": "COG",
        "usa": "USA",
        "us": "USA",
        "uk": "GBR",
        "south korea": "KOR",
        "uae": "ARE",
        "russia": "RUS",
        "egypt": "EGY",
        "vietnam": "VNM",
    }
    for code, (country, city) in snapshot.get("entries", {}).items():
        if name != country.casefold().rstrip(".").replace("’", "'") and aliases.get(name) != code:
            continue
        label = "the " + country if code in {"USA", "GBR", "NLD", "ARE", "PHL"} else country
        return (
            f"The World Bank lists {city} as the capital of {label.rstrip('.')}.",
            f"Country directory · {code} · local copy retrieved {snapshot['retrieved']}. This field gives a single city. Some countries divide government functions across cities.",
            f"https://api.worldbank.org/v2/country/{code}?format=json",
        )


@lru_cache(maxsize=1)
def directory():
    try:
        return json.loads(
            Path(__file__).with_name("phase4").joinpath("capitals.json").read_text(encoding="utf8")
        )
    except (OSError, ValueError):
        return {}
