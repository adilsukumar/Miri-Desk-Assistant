"""Select comfort guidance from this turn and permitted user history only."""
import re
import reflection_style
import conversation_focus
import turn_focus
import inference_check

BRIEF = re.compile(r"\b(?:keep (?:it|this) short|brief(?:ly)?|short answer|few words|(?:one|two|three|a single|[1-9]) (?:words?|lines?|sentences?)|\d+ words|be quiet|stay quiet|say nothing|no response|silence please|don't reply)\b")
LOSS = re.compile(r"\b(?:died|death|passed away|funeral|grief|grieving|bereaved|lost my (?:dad|mum|mom|father|mother|friend|dog|cat|grand\w+))\b")
PRESSURE = re.compile(r"\b(?:nervous|scared|stage fright|under pressure|terrified|anxious|panic|afraid|worr(?:y|ied)|darr|ghabra\w*)\b|പേടി|घबरा")
PERSONAL = re.compile(r"\b(?:i|i'm|my|me|we|mine|yaar|mujhe|mera|meri)\b|എന്റെ|എനിക്ക്|मुझे")
HURT = re.compile(r"\b(?:lonely|heartbroken|miserable|ashamed|embarrassed|exhausted|overwhelmed|homesick|cried|crying|guilty|feel awful|feel so (?:bad|alone)|i miss|left out|didn't get in)\b|സങ്കട|उदास")
MORE = re.compile(r"\b(?:stay with (?:me|that|this|it)|a bit longer|tell me more|more comfort|still hurts|i still feel bad|i still feel guilty|that's the part|what i miss|i still do|sit with (?:me|that|this|it))\b")
ASK = re.compile(r"\b(?:comfort me|reassur\w*|calm me down|help me feel|hold space|console me)\b")
TASK = re.compile(r"\b(?:calculate|translate|explain|summarize|define|debug|draft|compose|rewrite|write|remind me|set a timer|how (?:do|can|should)|what (?:should|can) i|give me (?:one|a|some)|advice please|need advice|want advice)\b")

def guidance(t, prior, listen, brief=False):
    """Return instructions only. Never place a person's words in the system prompt."""
    # A request to be listed on a form is not itself an emergency.
    # This affects only conversational guidance. Crisis and early-audio
    # checks still inspect the unmodified input.
    context=re.sub(r"\b(?:asked me to be|listed me as|named me as) (?:an|their|his|her|my) emergency contact\b","",t)
    if re.search(r"\b(?:emergency|unsafe|in danger|suicid\w*|self.harm|kill myself|hurt myself|end my life|overdose|chest pain|can't breathe)\b",context):
        return ""
    if BRIEF.search(t) or (not listen and TASK.search(t)):
        return ""
    if not (listen or ASK.search(t) or MORE.search(t)) and (
        '?' in t or re.search(r"\b(?:please help|tell me|suggest|plan|recommend|give me|can you|could you)\b",t)
        or re.search(r"\b(?:phone|battery|laptop|computer|server|engine|car|tablet|device) (?:just )?died\b",t)
    ):
        return ""
    past=" ".join(prior[-2:])
    current=bool(PERSONAL.search(t) and (PRESSURE.search(t) or LOSS.search(t) or HURT.search(t)))
    follow=bool(MORE.search(t) and (LOSS.search(past) or PRESSURE.search(past) or HURT.search(past)))
    if not (current or follow or listen or ASK.search(t)):
        return ""
    if len(t.split())<4 and not (current or follow or ASK.search(t) or past):
        return ""
    note=(" Speak directly to the user. Miri is your name. Start with a fresh thought about why a specific detail matters, never a recap. "
          "If they corrected you, center the new detail immediately. Draw on a relevant earlier user detail when it makes this moment clearer. "
          "Do not assume how an object was used, its sentimental history, who will meet or when. Match the intensity of their actual feelings. Never add a farewell, debt, obligation or dramatic consequence to someone's kindness. Don't name emotions they rejected. No assumed backstory, made-up scene, predictions, pet names, stock phrases about holding space or promises to always be there. ")
    if not brief:
        note+=("Unless they request a different length, write 110 to 165 words across two or three short paragraphs for the whole reply. "
               "Give each paragraph a new purpose. Follow the small detail into why it might matter, then offer relief from a specific pressure or room for mixed feelings. "
               "When using JSON keep the opening in spoken and continue the reflection in details. ")
    if LOSS.search(t) or ((follow or listen or HURT.search(t)) and LOSS.search(past)):
        note+=("Stay close to the ordinary memory. Let the funny, irritating or tender part survive alongside the loss. "
               "Never claim what someone meant, felt or would say. No moral, grief lesson or silver lining. ")
    elif re.search(r"\b(?:afraid|scared|worried|fear)\b",t):
        note+="Respect uncertainty. A feared outcome has not necessarily happened. Keep any possible change conditional. "
    elif PRESSURE.search(t) or ASK.search(t) or (follow and PRESSURE.search(past)):
        note+=("Make it okay to be nervous without demanding confidence or predicting success. Read encouragement idiomatically. "
               "Ease the particular expectation they feel, without turning reassurance into coaching. ")
    if listen or follow or ASK.search(t):
        note+="No advice, instructions, questions, drafts or exercises. Let the last line land without asking anything of them."
    return note+" "+nuance(t,prior)+" "+reflection_style.stance(t)

def request(*, structured):
    """Make listening depth explicit beside the turn, away from older instructions."""
    prompt=("Style guidance only. Respond warmly in conversational English, about 130 words. "
            "Speak to one detail that matters and what it might feel like. Keep possibilities uncertain. "
            "Avoid assuming effort, habits, causes, or what anyone else thinks. No solutions or instructions. "
            "Don't describe how you'll respond. No questions.")
    if structured:
        return prompt+" Give only a short, specific first sentence in spoken, then two substantial paragraphs in details. Set the face field separately. Never use a face label as a name."
    return prompt+" Write three flowing paragraphs."

# Clarify likely performance idioms only in model-facing copies. Preserve the
# original utterance for recall and for requests involving exact quotations.
def clarify(text):
    if (re.search(r"\b(?:debate|pitch|demo|demonstrat\w*|perform\w*|audition|exam|speech|recital|concert|presentation|stage|interview)\b",text,re.I)
            and not re.search(r"\b(?:verbatim|quote|literal\w*|break|broke|drop|damage|destroy|threat\w*|warn\w*)\b",text,re.I)):
        return re.sub(r"(?i)(\b(?:saying|says|telling me|said|told me) (?:i|you)['’]ll )(?:smash|crush|kill|nail) it\b",
                      r"\1do really well",text)
    return text

_SCENE = re.compile(
    r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|kitchen|bedroom|"
    r"living room|bedtime|empty chair|quiet house|alone with the cleanup|stood there alone|sat there alone|hallway|porch|garden|backyard|garage|balcony|goodbye|farewell|owe (?:him|her|them) your life|(?:hours|nights|days) (?:he|she|they) spent|that hour|pen in hand|actually played|held evenings|evening ritual|daily ritual|every night|every evening|each night|every morning|each morning|in the morning|in the afternoon|in the evening)\b",re.I)
_IMAGINED = re.compile(
    r"\b(?:i can (?:almost )?(?:picture|imagine) (?:you|him|her|them)|"
    r"(?:she|he|they) (?:pictured|imagined|waited for) you|you used to hate|used to annoy you)\b",re.I)


def unsupported_source(sentence,evidence):
    return bool(re.search(r"\bsecond[- ]?hand\b",sentence,re.I) and not re.search(r"\b(?:second[- ]?hand|someone else told me|heard (?:it )?from)\b",evidence,re.I))


def grounded_reflection(answer,text,history):
    """Remove unsupported scenery from held comfort replies before speech.
    This is a narrow check, not a general factual verifier.
    """
    evidence=" ".join([text]+[h["content"] for h in history if h.get("role")=="user"]).casefold()
    conversation_focus.clean_blocks(answer)
    if LOSS.search(evidence) and answer.get("face") in ("Proud","Delighted"):
        answer["face"]="Gentle"
    def grounded(sentence):
        if (turn_focus.presumes_decision(sentence,text)
                or turn_focus.misplaced_hurt(sentence,text)
                or turn_focus.volunteered(sentence,evidence)
                or conversation_focus.ungrounded_preference(sentence,evidence)
                or conversation_focus.unsupported_comparison(sentence,evidence)
                or conversation_focus.contradicts(sentence,text)
                or conversation_focus.empty_opening(sentence)
                or unsupported_source(sentence,evidence)):
            return False
        if inference_check.unsupported_reassurance(sentence,evidence):return False
        if re.search(r"\b(?:he|she|they) (?:was|were) thinking about you\b",sentence,re.I) and not re.search(r"\bthinking about me\b",evidence):
            return False
        if re.search(r"\b(?:awful|guilty|ashamed|anxious|worried|scared)\b",text,re.I) and not re.search(r"\b(?:relief|relieved)\b",text,re.I):
            if re.search(r"\b(?:such a relief|genuine relief|weight (?:lifting|lifted) off|you (?:must |probably )?feel relieved|you(?:'re| are) relieved)\b",sentence,re.I):
                return False
        if LOSS.search(evidence):
            # Keep counterfactual thoughts and reactions attributed to the
            # speaker. A shared activity does not tell us how someone felt.
            for match in re.finditer(
                r"\b(?:she|he|they|your (?:aunt|uncle|mother|father|mom|mum|dad|friend|sister|brother|grandma|grandpa))"
                r"(?:['’]d| would| must)(?: have|['’]ve)? (?:really |absolutely |definitely |so )?"
                r"(?:lov\w*|underst\w*|want\w*|say|said|think|thought|smil\w*|laugh\w*|be(?:en)? (?:so |very )?(?:proud|thrilled|happy))\b",
                sentence,re.I):
                if match[0].casefold().replace("’","'") not in evidence.replace("’","'"):
                    return False
        if reflection_style.reversed_intent(sentence,text) or misplaced(sentence,text) or invented_event(sentence,evidence):return False
        # Remove stock closers without substituting canned comfort.
        if re.match(r"^(?:both (?:things|feelings|moments|reactions)|these two things|those two feelings) can (?:sit|stand|exist|live|coexist|be true)\b|^i(?: am|'m) here with (?:exactly )?what you shared\b|^you can leave both right where they landed\b",sentence,re.I):
            return False
        if re.fullmatch(r"(?:both|those|these)(?: two)? (?:things|feelings|wishes) (?:can )?(?:sit|stand|exist|live|be true) (?:side by side|together|at once) without cancel(?:l)?ing (?:each other|one another) out[.! ]*", sentence,re.I):
            return False
        # A loan does not establish that something came back. Possibilities
        # about another person's habits can also invent a backstory.
        if re.search(r"\b(?:lent|loaned|borrowed)\b",evidence) and re.search(r"\b(?:coming back|returned|getting .{1,28} back)\b",sentence,re.I) and not re.search(r"\b(?:coming back|returned|getting .{1,28} back)\b",evidence):
            return False
        if re.search(r"\b(?:he|she|they|his|her|their|you)\b",sentence,re.I):
            for cue in re.finditer(r"\b(?:everyday life|actually (?:play|use|wear)\w*|after a long day|alone in a room|daily routine|every single day|every weekend|used to practice|spent hours)\b",sentence,re.I):
                if cue[0].casefold() not in evidence:return False
        for pattern in (_SCENE,_IMAGINED):
            for match in pattern.finditer(sentence):
                if match.group().casefold() not in evidence:
                    return False
        return True
    for field in ("spoken","details"):
        if answer.get(field):
            answer[field]=re.sub(r"(?:^|(?<=[.!?]))\s*(?:the )?details:\s*(?=\n|$)","",answer[field],flags=re.I).strip()
    if not reflection_style.advance(answer,text,history):return False
    parts=[answer["spoken"],answer.get("details","")]
    if (len(" ".join(parts).split())<14 and re.search(
            r"\b(?:those|these|the|that your|because|when you|with a|and the)\s*$",parts[0],re.I)):
        return False
    paragraphs=[]
    changed=False
    for part in parts:
        for para in part.strip().split("\n\n"):
            sentences=re.split(r"(?<=[.!?])\s+",para)
            keep=[s for s in sentences if grounded(s)]
            changed=changed or len(keep)!=len(sentences)
            if keep and any(keep):
                paragraphs.append(" ".join(keep))
    if changed:
        if len(" ".join(paragraphs).split())<12:
            return False
        first=re.split(r"(?<=[.!?])\s+",paragraphs[0],maxsplit=1)
        answer.update(spoken=first[0],details="\n\n".join(first[1:]+paragraphs[1:]))
    return reflection_style.advance(answer,text,history) if changed else True


def complete_reflection(part, text, history, *, explanation=False):
    """Preserve completed prose on a transport timeout, never raw JSON or a fragment."""
    intro=part.get("spoken","").strip()
    if not part.get("introComplete") or not intro.endswith((".","!")):
        return
    details=part.get("details","")
    end=max((m.end() for m in re.finditer(r"[.!](?=\s|$)",details)),default=0)
    rest=details[:end].strip()
    body=intro+" "+rest
    if (len(rest.split())<10 if explanation else len(body.split())<32) or any(c in body for c in "{}[]<>?"):
        return
    # Require overlap with the latest message and avoid salvaging high-stakes advice.
    words=set(re.findall(r"[a-z]{5,}",text.lower()))
    if not words.intersection(re.findall(r"[a-z]{5,}",body.lower())):
        return
    evidence=" ".join([text,*[h["content"] for h in history if h.get("role")=="user"]])
    if re.search(r"\b(?:health|medicin\w*|dosage|abuse|emergency|unsafe|suicid\w*|self.harm|hurt myself|overdose|danger|police|legal|medical|doctor)\b",evidence+" "+body,re.I):
        return
    return dict(spoken=intro,details=rest)

# Keep tone cues independent of provider and never interpolate user text into instructions.
def nuance(text, prior):
    cues = [
        "Write like someone in a conversation. Start with a self-contained 6 to 12 word sentence about one concrete detail from this turn. Use that detail to say something kind they didn't already say. No greeting, echo, summary or therapy vocabulary.",
        "Stay in the listener's role. Never speak as if the user's experience happened to you. No imaginary props, private routines, predictions, or mind reading. Avoid stock lines about holding space, feelings coexisting, or permission to feel. Instead of balancing two feelings in every reply, notice what made this particular moment different. End on the person or event."
    ]
    if re.search(r"\b(?:not|isn't|wasn't|don't|actually|instead|i meant|what i miss|it's more)\b",text):
        cues.append("Follow their distinction. Drop a feeling they denied completely. Spend your words on what they say matters now.")
    if re.search(r"\b(?:waiting|hasn't heard|pending|waiting list|no answer yet)\b",text):
        cues.append("A pending outcome is genuinely unknown. Don't turn someone else's wait into a rejection. Leave room for the user's own joy.")
    if re.search(r"\b(?:won|passed|got in|selected|made it|promoted|accepted|scholarship|proud|excited)\b",text):
        cues.append("Acknowledge the good news warmly in its own right, even if sharing it feels complicated.")
    if re.search(r"\b(?:expected|expecting|imagined|almost heard)\b",text):
        cues.append("An expectation is not an event. Preserve the difference between hoping to hear someone and actually hearing them.")
    if LOSS.search(" ".join([*prior[-2:],text])):
        cues.append("Stay with the particular person and ordinary moment. Don't generalize about how grief works, give them a message from the deceased, or romanticize the loss.")
        if re.search(r"\b(?:laugh\w*|smil\w*|funny|joke\w*)\b",text):
            cues.append("Respond to what was genuinely funny about the memory. Let affection come through in the humor. Never make the loss itself the punchline.")
    if prior:
        cues.append("Move forward from the previous response. Do not recycle its first sentence, metaphor or ending.")
    return " ".join(cues)

def invented_event(sentence, evidence):
    """Keep anticipated speech hypothetical and avoid inventing extra objects."""
    s=sentence.casefold()
    e=evidence.casefold()
    if re.search(r"\b(?:expected|expecting|imagined|almost heard|thought i would hear)\b",e):
        if (re.search(r"\b(?:mum|mom|dad|mother|father|she|he|they|grandma|grandpa) (?:shouted|yelled|called|replied|said|answered|spoke|sang)\b",s)
                and not re.search(r"\b(?:expected|imagined|thought|almost|as if|wish|remember|used to)\b",s)):
            return True
    for prop in re.findall(r"\b(?:acceptance|rejection|offer|admission) (letter|email|envelope|packet)\b",s):
        if not re.search(r"\b"+prop+r"s?\b",e):return True
    if re.search(r"\b(?:those|that|the) studios?\b",s) and not re.search(r"\bstudios?\b",e):
        return True
    for m in re.finditer(r"\b(?:second|third|another) (?:letter|ticket|call|message|envelope|award)\b",s):
        if m[0] not in e:return True
    return False


def assumed_outcome(message,source):
    """Do not promise a future win in a draft to someone waiting for a decision."""
    if not re.search(r"\b(?:still waiting|pending|hasn't heard|waiting for results)\b",source,re.I):
        return False
    return bool(re.search(r"\b(?:when yours (?:comes|arrives)|when you (?:win|get in|get yours)|you(?:'ll|’ll| will) (?:win|get in|get yours)|celebrate yours)\b",message,re.I))


def misplaced(sentence, text):
    """Claims of shared experience or contradicting a user's stated feelings."""
    if re.search(r"\b(?:i (?:remember|recall|used to|keep catching|lost my|went through|was there|know exactly|saw you)|when my (?:dad|mum|mom|father|mother)|my own (?:family|grief))\b",sentence,re.I):
        return True
    if re.search(r"\b(?:waiting|hasn't heard|pending)\b",text,re.I) and re.search(r"\b(?:she|he|they|your friend) (?:failed|lost|got rejected|didn't get|was rejected|missed out)\b",sentence,re.I):
        return True
    if re.search(r"\b(?:she|he|they) (?:knows?|wants?|feels?|thinks?|wishes?|believes?)\b",sentence,re.I) and not re.search(r"\b(?:she|he|they) (?:knows?|wants?|feels?|thinks?|wishes?|believes?)\b",text,re.I):
        return True
    for emotion in re.findall(r"\b(?:i'm not|i am not|i don't feel|i wasn't) (?:really )?(ashamed|jealous|angry|sad|guilty|scared|nervous|upset)\b",text.casefold().replace("’","'")):
        if re.search(r"\b(?:you feel|you're|you are|being|feeling) "+emotion+r"\b",sentence,re.I):
            return True
    return False

def opening(part, text, history):
    """Return only a checked, finished sentence, never a generated greeting or fragment."""
    raw=part.get("spoken","").strip()
    sentence=re.match(r"^[^.!?？\n]{15,144}[.!](?=\s|$)",raw)
    if not sentence or (not part.get("introComplete") and sentence.end()==len(raw)):
        return
    first=sentence[0]
    if reflection_style.echo(first,text,history):
        # Wait for a complete alternative rather than playing the echo.
        if not part.get("introComplete"):return
        candidate=dict(spoken=raw,details=part.get("details",""))
        if not reflection_style.advance(candidate,text,history):return
        first=candidate["spoken"]
        if not re.fullmatch(r"[^.!?？\n]{15,144}[.!]",first):return
    if re.search(r"\bsaved\b",first,re.I) and not (
        re.search(r"\bsaved\b",text,re.I) and re.search(r"\b(?:he|she|they|you) saved\b",first,re.I)
        and not re.search(r"\b(?:i|we|memory|logged|stored)\b",first,re.I)
    ):return
    if len(first.split())<5 or re.search(r"[\[\]{}<>:“”]|\d|\b(?:should|must|try|please|advice|you could|recommend|probably|definitely|certainly|always|never|remember|actually|clearly|instead|looked up|you told me|i can see|i know|take a|want you to)\b|^(?:hey|okay|oh|sure|well|thanks|you can|just|that sounds|it sounds|i hear)\b",first,re.I):
        return
    evidence=" ".join([h["content"] for h in history if h.get("role")=="user"]+[text])
    if re.search(r"\b(?:medical|medicine|legal|police|suicid\w*|kill|harm|danger|unsafe|abuse|emergency|violence|overdose|hurt myself|diagnos\w*|threat\w*)\b",evidence,re.I):
        return
    if (conversation_focus.ungrounded_preference(first,evidence)
            or conversation_focus.unsupported_comparison(first,evidence)
            or conversation_focus.contradicts(first,text)
            or unsupported_source(first,evidence) or invented_event(first,evidence)):return
    def words(s):
        return set(re.findall(r"[a-z]{4,}",s.casefold()))-set("this that with would should could have from been then still just listen what when really very about think feel your here today first time into know were like there something being need please".split())
    anchors=words(text)
    # Accept close inflections without accepting a greeting or generic validation.
    for group in ({"guilt","guilty"},{"hope","hoping","hoped"},{"cry","cried","crying","tears"},{"hurt","hurts","hurting"}):
        if anchors & group:
            anchors.update(group)
    # Short concrete nouns still supply evidence; pronouns and fillers do not.
    short={"bus","car","dad","mum","mom","cat","dog","job","win","art","pet","son","tea"}
    shared_short=short.intersection(re.findall(r"[a-z]+",text.lower())).intersection(re.findall(r"[a-z]+",first.lower()))
    previous=[h["content"] for h in history if h.get("role")=="user"]
    if previous and re.search(r"\b(?:actually|what i meant|i wanted|i meant|not worried)\b",text,re.I):
        anchors.update(words(previous[-1]))
    if not shared_short and not anchors.intersection(words(first)):
        # Accept basic word variants like laughing/laughed and rehearsing/rehearse.
        stems={w[:5] for w in words(text) if len(w)>=5}
        if not any(w[:5] in stems for w in words(first)):return
    check={"spoken":first,"details":""}
    if grounded_reflection(check,text,history) and check["spoken"]==first:
        return first
