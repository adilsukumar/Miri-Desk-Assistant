"""Adil API: free task routing and optional two-draft review."""
import json
import re
import reasoning
import decision_checks
import verification
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import cloud
import blockrun
import route_health
import answer_quality
import turn_focus
import voice_race
import inference_check
import answer_checks
import natural_chat
import comfort
import slot_math
import shared_context
import adil_dialogue
import catalog
import quota
import free_reference
from adil_benchmark import REPORT

AUTO='adil/auto'
COMPARE='adil/compare'
lock=Lock()
cooldown={}
observations={}
first_words={}
public_requests={}

def available_public(models=cloud.PUBLIC):
    with lock:
        now=time.monotonic()
        return [m for m in models if cooldown.get(m,0)<=now and
                sum(t>now-60 for t in public_requests.get(m,[]))<2]

def results():
    try:
        return json.loads(REPORT.read_text(encoding='utf8'))
    except (OSError,ValueError):
        return []

def task_for(d):
    text=d['text'].lower()
    if re.search(r'\b(python|typescript|javascript|html|debug|algorithm|compiler|sql|unit test|firmware|arduino|code|esp32)\b',text):
        return 'code'
    if re.search(r'\b(prove|derive|equation|algebra|integral|probability|theorem|calculus)\b',text):return 'reasoning'
    if adil_dialogue.personal_turn(d):return 'writing'
    if adil_dialogue.listening(text):return 'support'
    if re.search(r'\b(write|compose|rewrite|draft)\b.*\b(story|email|poem|song|letter|message)\b',text):return 'writing'
    if d.get('style')=='listen' or re.search(r'\b(scared|lonely|exhausted|proud|sad|anxious|worried|heartbroken)\b',text):return 'support'
    if re.search(r'[\u0900-\u0dff\u0600-\u06ff]|\b(mera|meri|mujhe|kaise|kya|batao|samjhao|hain|matlab|nahi|abhi)\b',text):
        return 'language'
    if re.search(r'\b(time|plan|schedule|minutes?|hours?|divide|calculate|budget|steps?)\b',text):
        return 'planning'
    if d.get('style')=='listen' or re.search(r'\b(feel|scared|lonely|exhausted|proud|excited|sad|anxious|worried)\b',text):
        return 'support'
    if re.search(r'\b(explain|teach|understand|learn|summarize)\b',text):return 'learning'
    if len(text)<100 and re.search(r'\b(that|this|it|instead|again|shorter|more|same|continue)\b',text) and d.get('context'):
        for h in reversed(d.get('history',[])):
            if h.get('role')=='user':return task_for({'text':h['content']})
    return 'general'

def direct_answer(d,task):
    """Reserve extended reasoning for nontrivial work. No smaller model substitution."""
    if task in ('code','reasoning') or d.get('depth')=='deep' or d.get('review'):return False
    text=d['text'].lower()
    if len(text)>400 or len(d.get('facts',[]))>4:return False
    if re.search(r'\b(?:symptoms?|treatment|chest pain|hurt myself|kill myself|emergency|insulin|medication|prescription|loans?|lawyer|taxes|wiring|voltage|battery|diagnosis|contract)\b',text):return False
    if d.get('context') and d.get('history') and re.search(r'\d', text):
        if re.search(r'\b(?:more|less|fewer|extra|instead|same|increase|decrease|kam|zyada)\b|कम|अधिक|और खर्च', text):
            return False
    if len(text)<90 and d.get('context') and re.search(r'\b(it|same|that|this|why|again|instead)\b',text):
        prev=next((h['content'] for h in reversed(d.get('history',[])) if h.get('role')=='user'),'')
        if prev and not direct_answer({'text':prev},task_for({'text':prev})):return False
    if re.search(r'\b(prove|tradeoffs?|verify|diagnos\w*|medical|legal|invest\w*|safety|dose|contraindications|debug|optimi[sz]\w*|derive|calculate|step.by.step|compare|constraints?|complex|analy[sz]\w*|independent|double.check|cross.check)\b',text):return False
    if len(re.findall(r'\d+(?:\.\d+)?',text))>=3:return False
    return True

def ranking(task,nim=False):
    probes={r['model']:r for r in results() if r['task']==task}
    candidates=[r['id'] for r in catalog.rows if r['route']=='free' or
                (r['route']=='developer' and nim)]
    if not candidates:candidates=[cloud.MODELS[1],cloud.MODELS[0],*cloud.PLAIN]
    affinity={'code':['glm','qwen','kimi','ultra','super'],'reasoning':['ultra','glm','super'],
              'writing':['kimi','gemma-4-31','glm','super'],'language':['glm','qwen','super'],
              'learning':['super','glm','gemma-4-31'],'support':['super','gemma-4-31'],
              'planning':['super','lightning'],'general':['super','lightning','glm']}[task]
    def priority(model):
        row=probes.get(model)
        if not row:
            rank=next((i for i,k in enumerate(affinity) if k in model),20)
            return (1,rank,observations.get((task,model),60))
        if row['error']:return (3,0,0)
        return (0 if row['score']==2 else 1,-row['score'],first_words.get((task,model),row['first'] or row['seconds']))
    with lock:
        return [m for m in sorted(candidates,key=priority) if cooldown.get(m,0)<=time.monotonic()]

def first_action(response):
    """Keep a standalone coaching action, never split instructions in arbitrary answers."""
    spoken=response.get("spoken","").strip()
    if not re.match(r"(?i)^(?:write|list|pick|choose|name|take|set|jot|put|close|open|pause|breathe|focus|start)\b",spoken):
        return
    first=re.split(r"(?i)(?:[,;.]?\s+(?:and )?then\s+|[,;.]?\s+and\s+(?=(?:set|pick|choose|write|do|start|take|put|focus|list|circle|try)\b)|(?<=[.!])\s+)",spoken,1)[0]
    if len(first.split())>=3 and not re.search(r"(?i)\b(?:if|unless|before|after|except|avoid|don't)\b",spoken):
        response["spoken"]=first.rstrip(" ,;") + ("" if first.endswith((".","!")) else ".")
        response["details"]=""


def call(d,key,model,emit=None):
    start=time.monotonic()
    if model in cloud.PUBLIC+blockrun.MODELS:
        with lock:
            recent=[t for t in public_requests.get(model,[]) if t>start-60]
            if len(recent)>=2:return {'problem':'Anonymous model cooling down.'}
            public_requests[model]=recent+[start]
    # A streamed draft can reach speech before the final JSON is available.
    # Hold just the omission-sensitive turns until both fields are checked.
    terms=adil_dialogue.draft_limits(d)
    # Verify contradictory time deficits before speaking any part of a schedule.
    schedule=bool(re.search(r"\b(?:minutes?|hours?)\b",d['text'],re.I) and
                  re.search(r"\b(?:slack|enough time|make it|on time|late|deadline|closes)\b",d['text'],re.I))
    history=d.get("history",[]) if d.get("context") is True else []
    if model in blockrun.MODELS:
        history=shared_context.shared(d,"blockHistory",6)
    elif model in cloud.FREE_ACCOUNTS or model in cloud.EXTRA or model==cloud.KILO_SUPER:
        history=shared_context.shared(d,"extraHistory",4)
    elif model in cloud.PUBLIC+cloud.HORDE:
        history=[]
    import social_cues
    kind=adil_dialogue.social_turn(d["text"],history)
    if kind and emit:
        send_event=emit
        def expressive(event):
            if event.get("partial"):
                event=dict(event,partial=dict(event["partial"],face=social_cues.face(kind)))
            return send_event(event)
        emit=expressive
    timing=slot_math.slots(d["text"],history)
    schedule=schedule or timing is not None
    short_draft=adil_dialogue.single_message(d["text"])
    physics=answer_checks.buoyancy(d["text"],history)
    numeric=reasoning.quantitative(d["text"]) or bool(d.get("review")) or bool(decision_checks.consistency_question(d["text"]))
    changes=verification.revisions(history,d["text"])
    from reflection_style import broken_boundary, message_request
    draft=verification.draft_request(d["text"]) or message_request(d["text"])
    listen=adil_dialogue.listening(d["text"]) or (
        d.get("style")=="listen" and not short_draft and d.get("mode")!="advice")
    # Use only history this route was allowed to see. Hold personal grief
    # follow-ups for the same pre-speech checks as explicit listening.
    reflection=adil_dialogue.comfort_mode(d["text"],history,d.get("depth")=="brief")
    if reflection and comfort.MORE.search(d["text"].casefold()):
        listen=True
    # A name in the prompt need not be the recipient. For a Malayalam
    # draft, keep an unverified Latin-script name out of the greeting.
    check_greeting='സന്ദേശം' in d['text'] and 'എഴുത' in d['text']
    limit=None if draft or short_draft or listen or terms or check_greeting else natural_chat.question_limit(
        d["text"],d.get("history",[]) if d.get("context") else [])
    introduction=adil_dialogue.introduction(d["text"])
    preference=re.match(r"(?i)^(?:actually,? )?my favou?rite (?:drink|food|snack|meal|dessert) is ",d["text"])
    if introduction:
        limit=0
    tribute=natural_chat.dedication(d["text"]) and not listen
    coaching=bool(d.get("style")=="help" and not short_draft and
                  re.search(r"\b(?:overwhelmed|stressed|anxious|overloaded)\b",d["text"],re.I) and
                  re.search(r"\b(?:one|a single) (?:practical |small |concrete )?step\b",d["text"],re.I))
    invitation=bool(re.search(r"\b(?:write|compose|draft)\b.*\b(?:invitation|invite)\b",d["text"],re.I)
                    and not re.search(r"\bmiri\b",d["text"],re.I))
    cheer=kind=='cheer'
    motive=inference_check.inferred_motive(d['text'])
    scoped=turn_focus.survey_scope(d["text"],history)
    evidence_check=(decision_checks.missing_evidence(d["text"]) or decision_checks.one_alternative(d["text"])) and not draft
    hold=bool(evidence_check or scoped or motive or cheer or reflection or changes or draft or preference or invitation or coaching or tribute or terms or schedule or short_draft or physics or numeric or listen or check_greeting or limit is not None)
    # After a clarification, release a complete declarative opening while the
    # longer explanation loads. Keep all other withheld categories atomic.
    early=bool(not evidence_check and emit and not scoped and limit==0 and not (motive or cheer or reflection or changes or draft or introduction or preference or invitation or coaching or tribute or schedule or physics or numeric or listen or short_draft or terms or check_greeting))
    released=False
    def statement(event):
        nonlocal released
        part=event.get("partial",{})
        intro=part.get("spoken","").strip()
        if released or not part.get("introComplete") or not intro.endswith((".","!")) or re.search(r"[?？؟]",intro):
            return False
        released=True
        emit({"partial":dict(spoken=intro,details="",introComplete=True)})
    prefix=None
    preview=""
    fast_listen=bool(not evidence_check and emit and not scoped and d.get("voiceStream") is True and (cheer or (listen and reflection))
        and not (changes or draft or introduction or preference or invitation or coaching or tribute
                 or schedule or physics or numeric or short_draft or terms or check_greeting or d.get("review")))
    fast_motive=bool(not evidence_check and motive and not scoped and emit and d.get("voiceStream") is True and not
        (listen or reflection or changes or draft or terms or schedule or numeric or physics or d.get("review")))
    def buffer(event):
        nonlocal prefix,preview
        part=event.get("partial",{})
        if listen and reflection and part.get("introComplete") and not (draft or terms or numeric or physics or schedule):
            prefix=part
        if fast_motive and part.get("introComplete"):
            prefix=part
        if fast_motive and not preview and part.get("introComplete"):
            intro=part.get("spoken","").strip()
            if (intro.endswith((".","!")) and not inference_check.unsupported_claim(intro,d["text"])
                    and re.search(r"\b(?:doesn't|does not|can't|cannot|isn't|not enough|is not|not necessarily|no evidence)\b",intro,re.I)
                    and not re.search(r"[?{}\[\]]",intro)):
                preview=intro
                emit({"checkedOpening":True,"partial":dict(spoken=preview,details="",introComplete=True)})
        if fast_listen and not preview:
            checked=comfort.opening(part,d["text"],history)
            if checked:
                preview=checked
                emit({"checkedOpening":True,"partial":dict(spoken=checked,details="",introComplete=True)})
    forward=statement if early else buffer if hold and emit else emit
    started=route_health.start(model)
    response={}
    try:
        response=cloud.reply(dict(d,model=model,_hold=hold and not early,_reflection=fast_listen,_motive=fast_motive),key,forward)
    except Exception:
        route_health.finish(model,started,{})
        raise
    # Only a network timeout may use the already completed, user-facing
    # listening paragraph. It still passes every normal pre-speech check.
    if prefix and response.get("timeout"):
        excerpt=comfort.complete_reflection(prefix,d["text"],history,explanation=fast_motive)
        if excerpt:
            response=dict(excerpt,face="Gentle",model=model,shortened=True)
    if preview and response.get("timeout"):
        response=dict(spoken=preview,details="",face="Gentle",model=model,shortened=True)
    def rejected():
        route_health.finish(model,started,{})
        stop=d.get("_raceStop")
        if not (stop and stop.is_set()):
            answer_quality.record(task_for(d),model,False)
    if hold and "problem" not in response:
        if scoped:
            turn_focus.narrow_claims(response,history)
        if motive and not inference_check.clean(response,d["text"]):
            rejected()
            return {"problem":"The reply inferred an unsupported motive."}
        if cheer or draft or listen:
            verification.clean_held(response,d["text"],history,draft,listen)
        if cheer:
            from reflection_style import advance
            if not advance(response,d["text"],history):
                rejected()
                return {"problem":"The provider only repeated the announcement."}
            # Keep a short exclamation and its actual reason together in
            # short-voice mode instead of leaving the detail on screen only.
            if len(response["spoken"].split())<=5 and response.get("details"):
                first=re.match(r"^([^.!?\n]{12,170}[.!])(?:\s+|$)",response["details"])
                if first and not re.search(r"[{}<>]",first[1]):
                    response["spoken"]+=" "+first[1]
                    response["details"]=response["details"][first.end():].strip()
        if introduction or preference:
            message=response["spoken"]+" "+response.get("details","")
            role=introduction and re.search(r"(?i)\b(?:have|has|having|got) (?:a |such a |an? \w+ )?(?:brother|sister)\b|\byou(?: are|'re) (?:\w+ ){0,3}(?:brother|sister)\b",message)
            invented=preference and re.search(r"(?i)\b(?:my (?:go[- ]to|favou?rite|usual)|i (?:always|usually|often) (?:eat|drink|have)|i (?:love|like) [^.!?]{1,40} too)\b",message)
            if role or invented:
                rejected()
                return {"problem":"Unsupported personal detail in the provider reply."}
        if invitation:
            for field in ("spoken","details"):
                response[field]=re.sub(r"(?i)(?:^|\n)\s*[-–—]?\s*miri[.!]?\s*$","",response.get(field,"")).strip()
            for field in ("details","spoken"):
                if response[field]:
                    response[field]=re.sub(r"(?i)(?:^|\n)\s*(?:love|best|regards|cheers|sincerely),\s*$","",response[field]).strip()
                    break
            if (re.search(r"\brecording\b",d["text"],re.I)
                and re.search(r"\b(?:I|we)(?:['’]ve| have)? (?:already )?recorded\b",response["spoken"]+" "+response.get("details",""),re.I)
                and not any(re.search(r"\brecorded\b",t,re.I) for t in
                            [d["text"]]+[h["content"] for h in history if h.get("role")=="user"])):
                rejected()
                return {"problem":"The invitation assumes a recording has already been made."}
            if not response["spoken"]:
                rejected()
                return {"problem":"Missing invitation text."}
        if coaching:
            first_action(response)
        if listen and not natural_chat.check_questions(response,0):
            rejected()
            return {"problem":"The provider asked a question while listening."}
        if reflection and not draft and not comfort.grounded_reflection(response,d["text"],history):
            rejected()
            return {"problem":"The reflection introduced unsupported scene details."}
        if not natural_chat.specific(response,d["text"],listen,tribute):
            rejected()
            return {"problem":"The reply lacked a grounded personal detail."}
        if limit is not None and not natural_chat.check_questions(response,limit):
            rejected()
            return {"problem":"The provider asked again without answering."}
        if draft:
            if broken_boundary(response["spoken"]+" "+response.get("details",""),d["text"]):
                rejected()
                return {"problem":"Draft violated the user's requested boundary."}
        if draft and history:
            source=" ".join([h["content"] for h in history if h.get("role")=="user"]+[d["text"]])
            pattern=r"\bturn(?:ed|ing)? (?:it|that|the \w+) (up|down|on|off)\b"
            if comfort.assumed_outcome(response["spoken"]+" "+response.get("details",""),source):
                rejected()
                return {"problem":"The draft promises an unconfirmed outcome."}
            directions=set(re.findall(pattern,source.lower()))
            result=set(re.findall(pattern,(response["spoken"]+" "+response.get("details","")).lower()))
            if len(directions)==1 and any({a,b} in ({"up","down"},{"on","off"}) for a in directions for b in result):
                rejected()
                return {"problem":"The draft reversed a direction in the conversation."}
        if ((changes and verification.stale(response,changes)) or
                (draft and verification.unsupported_return(response,d["text"],history))):
            rejected()
            return {"problem":"The reply used superseded or unconfirmed details."}
        if evidence_check and decision_checks.excess_options(d["text"],response):
            rejected()
            return {"problem":"The response offered multiple alternatives when one was requested."}
        if evidence_check and decision_checks.unsupported_status(response,d["text"],history):
            rejected()
            return {"problem":"Missing evidence does not establish the decision."}
        if numeric and decision_checks.contradictory_verdict(d["text"],response):
            rejected()
            return {"problem":"The verdict contradicts the explanation."}
        if numeric and reasoning.invalid_math(response):
            rejected()
            return {"problem":"An exact equation failed arithmetic verification."}
        if physics and answer_checks.contradiction(response):
            rejected()
            return {"problem":"The flotation explanation failed the force balance check."}
        if listen and re.search(r"(?:[?？]|\b(?:you should|you could try|try to|my advice|i recommend)\b)",
                                response["spoken"]+" "+response.get("details",""),re.I):
            rejected()
            return {"problem":"The reply offered advice or a question after a request to listen."}
        if check_greeting:
            # Validate the whole withheld draft before sending any speech.
            from draft_guard import check_offer
            if not check_offer(d["text"],response):
                rejected()
                return {"problem":"The draft changed who was offering the recording or introduced an unverified subject."}
            response["spoken"]=re.sub(r"^((?:Hi|Hello|Hey) )([A-Z][a-zA-Z'-]{1,32})(?=[,!])",
                                     lambda m:m[0] if re.search(r"\b"+re.escape(m[2])+r"\b",d["text"]) else m[1].strip(),
                                     response["spoken"],count=1)
        if short_draft:
            # Strip a separate explanation, preserving punctuation and the actual draft.
            response["spoken"]=re.split(r"(?:<br\s*/?>|\n\s*\n)",response["spoken"],1,flags=re.I)[0].strip()
            # A single message may contain several sentences. Preserve the
            # continuation unless the user explicitly requested one line/sentence.
            rest=response.get("details","").strip()
            if (re.search(r"\b(?:sentence|line)\b",d["text"],re.I)
                or re.match(r"(?i)^(?:this (?:approach|wording|message)|here.s why|i find it helpful|word count|this works)",rest)):
                response["details"]=""
        if schedule:
            if not slot_math.matches(response,timing):
                rejected()
                return {"problem":"The answer did not match the verified time available."}
            deficits=set(re.findall(r"\b(\d+)\s+minutes?\s+short\b",
                                    response['spoken']+" "+response.get('details',''),re.I))
            if len(deficits)>1:
                rejected()
                return {"problem":"The model gave conflicting time estimates."}
        if terms and adil_dialogue.violates(response,terms):
            rejected()
            return {"problem":"Draft withheld because it mentioned a topic you asked to omit."}
        if emit:
            emit({"partial":dict(spoken=response["spoken"],details=response.get("details",""),introComplete=True)})
    if kind and "problem" not in response:
        response["face"]=social_cues.face(kind)
    route_health.finish(model,started,response)
    if d.get("_raceStop") and d["_raceStop"].is_set() and not response.get("scope"):
        return response
    if response.get('scope')=='account':
        quota.remember(key,response)
        response.update(quota.status(key))
    elif response.get('problem'):
        delay=max(1,response['reset']-time.time()) if response.get('reset') else ((75 if model=='freeai:auto' else 5) if response.get('timeout') else 120)
        with lock:
            until=time.monotonic()+delay
            group=blockrun.MODELS if model in blockrun.MODELS and response.get('scope')=='route' else [model]
            if model.startswith('kilo:') and response.get('scope')=='route':
                group=[cloud.KILO_SUPER]+[m for m in cloud.EXTRA if m.startswith('kilo:')]
            for route in group:cooldown[route]=max(cooldown.get(route,0),until)
    else:
        pair=task_for(d),model
        if hold and not response.get("shortened"):
            answer_quality.record(*pair,True)
        elapsed=time.monotonic()-start
        with lock:observations[pair]=.7*observations.get(pair,elapsed)+.3*elapsed
    return response

def routes(d,key,task):
    nim=bool(d.get('_nim') or cloud.NVIDIA_KEY)
    blocked=quota.status(key) or not key
    candidates=ranking(task,nim)
    direct=[m for m in candidates if m.startswith(catalog.NIM)]
    normal=[m for m in candidates if not m.startswith(catalog.NIM)]
    public=available_public() if d.get('public') is True else []
    independent=[]
    if d.get('block') is True and d.get('fallback') is True:
        independent=available_public(blockrun.MODELS)
        independent.sort(key=lambda m:first_words.get((task,m),2.5 if m==blockrun.MODELS[0] else 5))
    horde=d.get('horde') is True
    extended=(d.get('extraRoutes') is True or horde) and d.get('fallback') is True and d.get('model')==AUTO
    if extended:
        with lock:
            extras=[]
            if d.get('extraRoutes') is True:
                if cooldown.get('freeai:auto',0)<=time.monotonic():extras.append('freeai:auto')
                kilo=next((m for m in (cloud.KILO_SUPER,*cloud.EXTRA)
                           if m.startswith('kilo:') and cooldown.get(m,0)<=time.monotonic()),None)
                if kilo:extras.append(kilo)
                extras.extend(m for m in cloud.FREE_ACCOUNTS if cloud.FREE_KEYS.get(m)
                              and cooldown.get(m,0)<=time.monotonic())
        # Prefer a provider with the permitted context on follow-ups.
        followup=d.get("extraHistory") is True and d.get("context") is True and d.get("history")
        backups=independent[:1]+public[:1]+extras
        if followup:
            backups=(independent[:1]+extras if d.get("blockHistory") is True
                     else extras+independent[:1])+public[:1]
        if extras:
            # Keep providers that can see this follow-up ahead of stateless calls.
            def speed(model):
                block=model in blockrun.MODELS
                shared=d.get('blockHistory' if block else 'extraHistory') is True
                history=bool(d.get('context') and d.get('history'))
                estimate=1.4 if model=='freeai:auto' else 2 if model==cloud.KILO_SUPER else 4 if block else 8 if model in cloud.PUBLIC else 6
                return (history and (not shared or model in cloud.PUBLIC),bool(route_health.penalty(model)),
                        route_health.recently_timed_out(model),answer_quality.penalty(task,model),
                        first_words.get((task,model),route_health.estimate(model,estimate))+route_health.penalty(model))
            with lock:backups.sort(key=speed)
        # Keep a second context-capable model for model-specific failures only.
        if cloud.KILO_SUPER in extras:
            with lock:
                alternate=next((m for m in cloud.EXTRA if m.startswith('kilo:')
                                and cooldown.get(m,0)<=time.monotonic()),None)
            if alternate:
                backups.insert(next((i for i,m in enumerate(backups) if m in cloud.PUBLIC),len(backups)),alternate)
        # Anonymous OVH allowances are per model. Keep retries bounded on outages.
        backups.extend(public[1:3])
        if horde and not (d.get('context') and d.get('history')):
            backups+=[m for m in cloud.HORDE if cooldown.get(m,0)<=time.monotonic()][:1]
        if blocked:return direct[:1]+backups
    public=independent+public
    if blocked:
        if not d.get('fallback'):return public[:1] if not key else []
        return direct[:1]+public+direct[1:]
    if d.get('_quick') and (task!='writing' or adil_dialogue.personal_turn(d)):
        with lock:
            # Prefer schema support until the plain route proves faster on this task.
            def estimate(model):
                measured=first_words.get((task,model))
                if model==cloud.MODELS[1]:
                    return measured if measured is not None else 1.15
                if measured is None or (task,model) not in observations:
                    return float("inf")
                return measured+0.25
            fast=sorted([m for m in normal if m in (cloud.MODELS[1],cloud.PLAIN[1])],
                        key=estimate)
        normal=fast+[m for m in normal if m not in fast]
    with lock:
        if cooldown.get('openrouter/free',0)<=time.monotonic():normal.append('openrouter/free')
    if normal:
        family=normal[0].split('/')[0]
        others=[m for m in normal[1:] if m.split('/')[0]!=family]
        others.sort(key=lambda m:(m.startswith('liquid/'),m=='openrouter/free',not (catalog.eligible(m) or {}).get('schema')))
        if others:normal.insert(1,normal.pop(normal.index(others[0])))
    if d.get('model')==AUTO and cloud.MODELS[1] in normal:
        normal.remove(cloud.MODELS[1])
        normal.insert(0,cloud.MODELS[1])
    if extended and (direct or backups):
        return normal[:1]+direct[:1]+backups
    return normal+(direct+public if d.get('fallback') else [])

def live_answer(d,key,emit,task,models):
    # A voice turn can overlap two permitted routes before speech starts.
    attempted=[]
    sent=False
    opening=""
    def progress(event):
        nonlocal sent,opening
        if event.get("checkedOpening"):
            opening=event["partial"]["spoken"]
        if not sent:
            elapsed=time.monotonic()-start
            route_health.first_answer(model,elapsed)
            with lock:
                previous=first_words.get((task,model),elapsed)
                first_words[task,model]=0.7*previous+0.3*elapsed
        sent=True
        emit(event)
    limited=quota.status(key)
    reference=d.get('reference') is True and d.get('fallback') is True
    checked=False
    extended=(d.get('extraRoutes') is True or d.get('horde') is True) and d.get('fallback') is True and d.get('model')==AUTO
    if reference and not extended and (limited or not key) and not any(m.startswith(catalog.NIM) for m in models):
        checked=True
        article=free_reference.lookup(d['text'])
        if article:return dict(article,attempted=[])
    answer=limited or {'problem':'Free routes are cooling down. Local tools still work.'}
    skip_router=False
    skip_block=False
    budget=d.get('answerBudgetMs',9000)
    if type(budget) not in (int,float):budget=9000
    deadline=time.monotonic()+min(9,max(0,budget/1000)) if emit else None
    if (deadline and extended and d.get("voiceStream") is True and d.get("extraRoutes") is True
            and not d.get("review") and not d.get("memory") and not d.get("facts")
            and deadline-time.monotonic()>1 and len(models)>=2):
        # Only enabled automatic providers. Avoid accounts, volunteer jobs and vaults.
        eligible={"freeai:auto",cloud.KILO_SUPER}
        if key and not limited:
            eligible.add(cloud.MODELS[1])
        if d.get("block") is True:
            eligible.update(blockrun.MODELS)
        pair=models[:2]
        if (all(m in eligible for m in pair)
                and route_health.provider(pair[0])!=route_health.provider(pair[1])):
            started=time.monotonic()
            def compete(route,publish,stop):
                window=deadline-.15
                return call(dict(d,_firstDeadline=window,_raceStop=stop),key,route,publish)
            def publish(route,event):
                nonlocal sent
                if not sent:
                    elapsed=time.monotonic()-started
                    route_health.first_answer(route,elapsed)
                    with lock:
                        first_words[task,route]=.7*first_words.get((task,route),elapsed)+.3*elapsed
                sent=True
                emit(event)
            selection=min(deadline,started+5.8) if len(models)>2 else deadline
            elapsed_ms=d.get("voiceElapsedMs")
            delay=voice_race.backup_delay(elapsed_ms,limited or not key)
            with lock:
                observed=first_words.get((task,pair[0]))
            delay=voice_race.adjust_delay(delay,elapsed_ms,observed,answer_quality.penalty(task,pair[0]))
            won,tried=voice_race.race(pair,compete,publish,deadline,delay=delay,selection_deadline=selection)
            attempted.extend(tried)
            if won is not None:
                return dict(won,attempted=attempted,task=task,quick=bool(d.get("_quick")))
            models=models[len(tried):]
    for index,model in enumerate(models):
        if skip_block and model in blockrun.MODELS:continue
        if model.startswith("kilo:"):
            # A 429/402 may have blocked the whole provider during this turn.
            with lock:
                if cooldown.get(model,0)>time.monotonic():continue
        if not model.startswith(catalog.NIM) and model not in cloud.PUBLIC+blockrun.MODELS and model not in cloud.EXTRA and model not in cloud.FREE_ACCOUNTS and model not in cloud.HORDE and model!=cloud.KILO_SUPER and (skip_router or quota.status(key)):continue
        start=time.monotonic()
        request=d
        if deadline:
            left=deadline-start
            if left<.15:
                answer={'problem':'No provider answered within the time budget.'}
                break
            # Reserve time for a second route, never replay a spoken draft.
            later=index+1<len(models)
            preferred=model in (cloud.MODELS[1],cloud.KILO_SUPER)
            # A withheld answer needs a complete response. Leave enough
            # budget for another provider even after slow speech decoding.
            if preferred and later and left>=5 and route_health.recently_timed_out(model):
                window=min(3.2,left-2.6)
            elif preferred and later and left>=6 and (comfort.MORE.search(d["text"].casefold()) or verification.draft_request(d["text"])):
                window=min(5.5,left-2.6)
            elif preferred and later and left>=6 and d.get("voiceStream") is True:
                # Keep a real retry window even if recognition consumed a
                # fraction of the budget before the first provider started.
                window=min(6.4,left-2.5)
            elif preferred and left < 8.5:
                window=left
            else:
                window=min(left,6.4 if preferred else 3.5) if later and left>4.5 else left
            request=dict(d,_firstDeadline=start+window)
        attempted.append(model)
        answer=call(request,key,model,progress if emit else None)
        if sent or 'problem' not in answer or (not extended and len(attempted)>=2):break
        if model in blockrun.MODELS and answer.get('scope')=='route':
            skip_block=True
        if 'key' in answer['problem'].lower() or 'No free capacity' in answer['problem']:
            skip_router=True
    if 'problem' in answer and not sent and reference and not checked and (not deadline or deadline-time.monotonic()>4):
        article=free_reference.lookup(d['text'])
        if article:return dict(article,attempted=attempted)
    if opening and 'problem' in answer:
        answer=dict(spoken=opening,details="",face="Gentle",model=model,shortened=True)
    if sent and 'problem' in answer:answer=dict(answer,partialSent=True)
    if extended and not sent and 'problem' in answer and len(attempted)>1:
        names=list(dict.fromkeys('Free.ai' if m.startswith('freeai:') else 'Kilo' if m.startswith('kilo:')
                    else 'BlockRun' if m in blockrun.MODELS else 'OVHcloud' if m in cloud.PUBLIC
                    else 'Groq' if m.startswith('groq:') else 'Gemini' if m.startswith('gemini:')
                    else 'AI Horde' if m in cloud.HORDE else 'NVIDIA' if m.startswith(catalog.NIM) else 'OpenRouter' for m in attempted))
        answer=dict(answer,problem='No complete AI answer from '+', '.join(names)+'. '+answer['problem'])
    return dict(answer,task=task,attempted=attempted,quick=bool(d.get('_quick')))

def reply(d,key,emit=None):
    if d.get("model")==AUTO and d.get("cloud") is True and isinstance(d.get("text"),str):
        proof=reasoning.resolve(d["text"],d.get("history",[]) if d.get("context") is True else [],voice=d.get("voiceStream") is True)
        if proof:
            return dict(spoken=proof["answer"],details=proof["details"],face="Calm",
                        task=proof["kind"],model="Local reasoning",attempted=[],source=proof.get("source"))
        article=verification.reference(d["text"],d.get("reference") is True and d.get("fallback") is True)
        if article:return article
        arithmetic=slot_math.calculate(d["text"],d.get("history",[]) if d.get("context") is True else [])
        if arithmetic:return arithmetic
    independent=d.get('fallback') is True and (d.get('horde') is True or d.get('block') is True or d.get('extraRoutes') is True or d.get('reference') is True or d.get('_nim') or cloud.NVIDIA_KEY)
    if not d.get('cloud') or (not key and d.get('public') is not True and not independent):
        return {'problem':'Connect a free key first.'}
    if d.get('model') in cloud.PUBLIC+blockrun.MODELS:return live_answer(d,key,emit,task_for(d),[d['model']])
    if d.get('model') not in (AUTO,COMPARE):
        if not d['model'].startswith(catalog.NIM) and quota.status(key):return quota.status(key)
        return call(d,key,d['model'],emit)
    task=task_for(d)
    deep=bool(re.search(r'\b(?:cross[- ]?check|double[- ]?check|independently verify|compare (?:these|both)|weigh (?:the )?tradeoffs)\b',d['text'],re.I))
    d=dict(d,_quick=not deep and d['model']==AUTO and direct_answer(d,task))
    models=routes(d,key,task)
    if d['model']==AUTO or len(models)<2 or any(m in cloud.PUBLIC+blockrun.MODELS for m in models[:2]):
        return live_answer(d,key,emit,task,models if d.get('fallback') else models[:1])
    # Compare is deliberately opt-in. Never speak a draft before review.
    with ThreadPoolExecutor(max_workers=2) as pool:
        drafts=list(pool.map(lambda m:call(d,key,m),models[:2]))
    valid=[a for a in drafts if 'problem' not in a]
    valid=[a for a in valid if not decision_checks.inconsistent(a)]
    if len(valid)==2:
        if decision_checks.disagreement(*valid):
            return dict(spoken="The two answers disagree on the result.",details="I couldn't verify which figure is correct. Check the inputs before relying on it.",face="Calm",model="Local check",task="Unverified",compared=True)
        if all(valid[0].get(k,"").strip()==valid[1].get(k,"").strip() for k in ("spoken","details")):
            return dict(valid[0],task=task,compared=True)
    if quota.status(key) and not models[0].startswith(catalog.NIM):return dict(valid[0],task=task,compared=False) if valid else quota.status(key)
    if not valid:return {'problem':'Both free models are unavailable. Try again later.'}
    if len(valid)==1:return dict(valid[0],task=task,compared=False)
    request=dict(d)
    request['review']=[{'spoken':a['spoken'][:500],'details':a['details'][:2500]} for a in valid]
    try:
        reviewed=call(request,key,models[0],emit)
    except ValueError:
        reviewed={'problem':'Context too large for review.'}
    if 'problem' in reviewed:return dict(valid[0],task=task,compared=False)
    return dict(reviewed,task=task,compared=True,drafts=valid)
