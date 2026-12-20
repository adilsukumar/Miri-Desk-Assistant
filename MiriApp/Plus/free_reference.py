"""Opt-in reference lookup. No API key, conversation history, or vault text."""
import http.client
import json
import re
from urllib.parse import quote


def topic(text):
    match=re.fullmatch(r"(?:what (?:is|are)|what's|explain|tell me about|define|who (?:is|was)) (?:an? |the )?([a-zA-Z][a-zA-Z -]{1,64})[.?!]*",text.strip(),re.I)
    if not match:
        return
    name=match[1].strip()
    if not 1<=len(name.split())<=6 or re.search(r"\b(?:my|your|our|his|her|their|me|i|we|they|it|that|this|password|address|private|email|phone|key|secret|where|when|today|tomorrow|latest|now|vs|versus|and|in|for|of|if|to|you|a|an|on)\b",name,re.I):
        return
    return name[0].upper()+name[1:]


def lookup(text):
    name=topic(text)
    if not name:
        return
    conn=http.client.HTTPSConnection("en.wikipedia.org",timeout=4)
    try:
        conn.request("GET","/api/rest_v1/page/summary/"+quote(name.replace(" ","_"),safe=""),
                     headers={"User-Agent":"MiriDeskAssistant/1.0 (https://github.com/adilsukumar/Miri-Desk-Assistant)"})
        resp=conn.getresponse()
        if resp.status!=200:
            return
        page=json.loads(resp.read(196608))
        if page["type"]!="standard" or page["namespace"]["id"]!=0:
            return
        link=page["content_urls"]["desktop"]["page"]
        if not link.startswith("https://en.wikipedia.org/wiki/"):
            return
        extract=page["extract"].strip()
        if not 20<=len(extract)<=6000:
            return
        sentences=re.split(r"(?<=[.!?])\s+(?=[A-Z])",extract,1)
        return dict(spoken=sentences[0],details=sentences[1] if len(sentences)>1 else "",
                    source=link,model="Wikipedia",face="Curious",task="Reference")
    except (OSError,http.client.HTTPException,ValueError,TypeError,KeyError,AttributeError):
        return
    finally:
        conn.close()
