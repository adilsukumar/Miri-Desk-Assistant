"""Shared checks for sensitive answer types, independent of the model's identity."""
import re

FLOAT = re.compile(r"\b(?:buoyan\w*|float(?:s|ing|ed)?|displac\w*|hull|raft|pontoon|ship|boat)\b", re.I)
WATER = re.compile(r"\b(?:water|liquid|sea|ocean|fluid|buoyan\w*|displac\w*|weighs?|weight|newtons?|sinks?|sinking|floods?|flooding|afloat)\b", re.I)
CHANGE = re.compile(r"\b(?:now|instead|actually|still|what if|change[sd]?|add|remove|those|then)\b",re.I)


def spoken_units(text):
    """Only repair a numeric unit in a force or weight question."""
    if re.search(r"\b(?:weighs?|weighing|weight|force|buoyancy|thrust)\b",text,re.I):
        return re.sub(r"(?<=\d)\s+nautons\b"," newtons",text,flags=re.I)
    return text


def buoyancy(text, history):
    if re.search(r"\b(?:float32|python|css|javascript|software|shipping|code|programming)\b",text,re.I):
        return False
    if re.search(r"\b(?:net force|let go|release|displaced water|downward push)\b",text,re.I):
        prior=[h["content"] for h in history if h.get("role")=="user"][-4:]
        subject=" ".join(prior+[text])
        return bool(FLOAT.search(subject) and WATER.search(subject))
    prior=[h["content"] for h in history if h.get("role")=="user"][-1:]
    subject=" ".join(prior+[text]) if CHANGE.search(text) or FLOAT.search(text) else text
    return bool(FLOAT.search(subject) and WATER.search(subject))


def rules(text,history):
    parts=[]
    if re.search(r"\b(?:verify|source|citation|current|today|latest|recent|search|browse|live)\b",text,re.I):
        parts.append("Do not claim to have browsed, consulted a live source or verified a URL. Say what is uncertain.")
    if re.search(r"\b(?:correction|actually|update|changed to|moved to)\b",text,re.I) or any(
            re.search(r"\b(?:correction|actually|update|changed to|moved to)\b",h["content"],re.I)
            for h in history[-24:] if h.get("role")=="user"):
        parts.append("Use the last explicit correction for each detail. Do not repeat superseded claims from your own earlier answers. Never assume a loan has been returned. Paying for someone's expense does not imply reimbursement, debt or a prior plan for the money. For a requested note, include only requested details and no invented outcome. If the correction received no reply, still treat it as authoritative.")
    if buoyancy(text,history):
        parts.append("For free flotation at rest with only gravity and buoyancy, the weight of displaced fluid "
                     "equals the total supported weight. Use force units. Distinguish actual displacement from "
                     "maximum displacement. Added load increases draft. Flooding removes effective enclosed volume "
                     "or adds carried water, never count it twice. Sinking depends on remaining reserve buoyancy. "
                     "A stationary downward push adds to the force supported by buoyancy. Immediately upon "
                     "release the displaced volume has not changed. Keep prior loads unless removed. "
                     "At equilibrium do not say a vessel weighs less than the water it displaces.")
    if CHANGE.search(text) and history:
        parts.append("Use the latest correction over older assumptions. Change only the specified condition. "
                     "Identify which facts remain true before computing or advising. Do not assume motives.")
    if re.search(r"\b(?:commut\w*|travel\w*|trip|ride|drive)\b",text,re.I):
        parts.append("Keep travel times as stated. Never assume each way, round trip, frequency or distance.")
    if re.search(r"\b(?:how many|how much|how long|calculate|per|total|ratio|weighs|percent|average|what is the weight)\b|\d\s*[-+*/×÷]\s*\d",text,re.I):
        parts.append("Calculate before speaking. Check dimensions, units, excluded time and percentage bases. "
                     "Verify by substitution. Give the result first, then a concise check.")
        parts.append("Put the answer in a short opening sentence. For a single calculation, show the units and check in two or three more sentences unless more depth was requested.")
    return "".join("\n"+p for p in parts)


def contradiction(answer):
    text=" ".join((answer.get('spoken','')+" "+answer.get('details','')).lower().replace("*","").split())
    for sentence in re.split(r"[.!?]\s+",text):
        if re.search(r"\b(?:sinks|sinking|accelerating|maximum|can displace|could displace|not true|incorrect|wrong)\b",sentence):
            continue
        sentence=re.sub(r"\b(?:not|never) (?:weigh|be|is) ", "negated ", sentence)
        if re.search(r"\b(?:weighs?|weight is|weight of the (?:ship|boat|raft) is|is)\s+(?:strictly |slightly )?(?:less|more|lighter|heavier) than (?:the )?(?:weight of (?:the )?)?(?:displaced (?:water|fluid)|(?:water|fluid) (?:it|the \w+) displaces)",sentence):
            return True
        if re.search(r"\bbuoyant force (?:exceeds|is (?:greater|less) than) (?:its|the|their) weight\b",sentence) and re.search(r"equilibrium|at rest|floating",sentence):
            return True
    return False
