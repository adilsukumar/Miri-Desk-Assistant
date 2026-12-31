"""Keyless, opt-in BlockRun. No wallet, redirects, router key or stored notes."""
import json
import adil_dialogue
import natural_chat
import shared_context
import re

HOST = "blockrun.ai"
MODELS = tuple("block:" + m for m in (
    "poolside/laguna-xs-2.1", "nvidia/nemotron-3-super-120b", "nvidia/nemotron-3.5-lightning",
    "nvidia/nemotron-3-ultra-550b", "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"))
SECRET = re.compile(r"(?i)(?:sk-or-|sk-free-|gsk_|kilo_pat_|nvapi-|ghp_|github_pat_|Bearer |sk-proj-|hf_[a-zA-Z0-9]{20})")
SYSTEM = natural_chat.VOICE + """
For factual questions, give the actual answer up front, then explain with specific reasoning and examples as useful.
When asked to listen, no advice or questions.
When asked for just one thing, give exactly one. Before opening with a number, calculate it and
check that it matches the explanation. If a premise changes, answer the changed case first.
Do not assume an unstated level of preparation, cause, feeling or personal detail.
Only use earlier turns when relevant. For drafts match the stated relationship. Never add
declarations of love, promises, blame or apologies the user did not request. Never invent memories or claim to perform actions.
Always use English for speech, including when addressed in Indian languages. Use plain text for speech. Never output hidden reasoning, JSON or thought tags."""


def payload(d):
    if d.get("cloud") is not True or d.get("block") is not True or d.get("fallback") is not True or d.get("model") not in MODELS:
        raise ValueError("BlockRun permission or model missing")
    guidance = SYSTEM+adil_dialogue.voice_style(d)
    if d.get("depth") == "brief":
        guidance += " Keep the entire answer short."
    elif d.get("depth") == "deep":
        guidance += " Develop the explanation in depth."
    if d.get("style") == "listen":
        guidance += " Listen without giving unsolicited advice."
    messages = [dict(role="system", content=guidance)]
    history=shared_context.shared(d,"blockHistory",6)
    if history:
        messages[0]["content"]+=shared_context.RULE
        messages.extend(history)
    messages[0]["content"]+=adil_dialogue.attune(d["text"],messages[1:],brief=d.get("depth")=="brief",prefer_listen=d.get("style")=="listen",voice=d.get("voiceStream") is True)
    messages.append(dict(role="user", content=adil_dialogue.plain_input(d,history)))
    if any(not isinstance(m["content"], str) or SECRET.search(m["content"]) for m in messages):
        raise ValueError("Unsafe content")
    if not d["text"].strip() or len(json.dumps(messages, ensure_ascii=False).encode()) > 48000:
        raise ValueError("Invalid message length")
    return dict(model=d["model"][6:], messages=messages, stream=True, max_tokens=2048,
                reasoning={"enabled": False})


def read(response, emit, requested, *, reflection=False):
    """Process plain-text SSE from a permitted provider without speaking reasoning."""
    raw = ""
    model = "unreported"
    spoken = ""
    finish = None
    sent_clause = False
    for line in response:
        if not line.startswith(b"data:"):
            continue
        event = line[5:].strip()
        if event == b"[DONE]":
            break
        chunk = json.loads(event)
        if chunk.get("error"):
            raise ValueError("Provider error")
        if not chunk.get("choices"):
            continue
        if isinstance(chunk.get("model"), str) and re.fullmatch(r"[\w./:-]{1,150}",chunk["model"]):
            model = chunk["model"]
        choice = chunk["choices"][0]
        finish = choice.get("finish_reason") or finish
        token = choice.get("delta", {}).get("content")
        if not token:
            continue
        if not isinstance(token, str):
            raise ValueError("Unexpected content")
        raw += token
        if len(raw) > 48000 or re.search(r"<(?:think|analysis|reasoning)\b",raw,re.I):
            raise ValueError("Invalid stream")
        if not spoken:
            if raw.lstrip().startswith(("<", "{", "[", "```")):
                raise ValueError("Unexpected reply format")
            boundary = re.search(r"(?<=[.!?])\s+|\n\n",raw)
            if not boundary and len(raw)>18:
                # Let the existing browser speech queue start on a complete clause.
                clause=re.search(r"^.{18,70}?(?:[,;:]\s+\S|\s+(?:because|but|since|so that)\s+\S)",raw,re.I)
                if clause and emit and not sent_clause:
                    emit({"partial":dict(spoken=raw.strip(),details="")})
                    sent_clause=True
            if boundary and re.fullmatch(r"(?:hey|hi|hello|sure|okay|of course)[.!]+",raw[:boundary.start()].strip(),re.I):
                # A greeting alone is not an answer. Keep the next sentence
                # in the same spoken opening, including across paragraphs.
                boundary=re.compile(r"(?<=[.!?])\s+|\n\n").search(raw,boundary.end())
            if boundary and raw[:boundary.start()].strip():
                spoken = raw[:boundary.start()].strip()
                if emit:
                    emit({"partial":dict(spoken=spoken, details="", introComplete=True)})
        elif reflection and emit and re.search(r"[.!?]\s",raw[-len(token)-1:]):
            # A held opening may be an echo. Supply complete follow-up sentences
            # to the same validation buffer without bypassing it.
            details=raw.lstrip()[len(spoken):].strip()
            if details:
                emit({"partial":dict(spoken=spoken, details=details, introComplete=True)})
    if finish != "stop" or not raw.strip():
        raise ValueError("Incomplete stream")
    return dict(spoken=spoken or raw.strip(), details=raw.lstrip()[len(spoken):].strip() if spoken else "",
                model=requested.split(":")[0]+":"+model, face="Gentle", requested=requested)
