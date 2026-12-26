"""Check Malayalam recording invitations before releasing a generated English draft."""
import re


def check_offer(text, response):
    # An explicit request to receive a recording has the opposite direction.
    if not all(t in text for t in ("റെക്കോർഡ", "കേൾക്കാമോ", "ചോദി")) or any(
            t in text for t in ("എനിക്ക് കേൾക്ക", "എനിക്കു കേൾക്ക", "എനിക്ക് അയ", "എനിക്കയ", "എനിക്ക് കിട്ട")):
        return True
    draft = "\n\n".join(filter(None, [response["spoken"], response.get("details")])).strip()
    # Keep the quoted message if a model wrapped it in an offer to edit.
    quoted = re.match(r"(?is)^(?:here(?:'s| is)|sure\b)[^:\n]{0,120}:\s*[“\"]([^”\"]+)[”\"]", draft)
    if quoted:
        draft = quoted[1].strip()
    if re.search(r"\b(?:can|could|may|would) I (?:please )?(?:get|hear|listen|have|receive)|"
                 r"\b(?:send|share|give) (?:me|it with me)\b|"
                 r"\b(?:available|possible) (?:to me|afterwards)|"
                 r"\bI(?:'d| would) (?:love|like) to (?:hear|listen)", draft, re.I):
        return False
    if any(name not in text for name in re.findall(r"\b(?:about|starring|featuring) ([A-Z][a-zA-Z'-]+)", draft)):
        return False
    if not re.search(r"\b(?:hear|listen|listening|check it out|give it a listen|take a listen)\b", draft, re.I):
        return False
    # A generated signature must not impersonate the sender.
    if "miri" not in text.casefold():
        for field in ("spoken", "details"):
            if response.get(field):
                response[field] = re.sub(r"(?i)(?:^|\n+)\s*[-–—]?\s*Miri[.!]?\s*$", "", response[field]).strip()
        draft = re.sub(r"(?i)\n+\s*[-–—]?\s*Miri[.!]?\s*$", "", draft).strip()
    if quoted or not response["spoken"]:
        response.update(spoken=draft, details="")
    return True
