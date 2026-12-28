"""Opt-in live English restart trial. Only scripted fiction, temporary vault and keyless routes."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time

BEFORE = [
    "My name is Rhea.",
    "I prefer short replies.",
    "When I am overwhelmed, just listen.",
    "I finally got a place at the local design fair! I spent six weekends on my little invention.",
    "What's a simple way to explain a prototype to someone who's never seen one?",
    "I tried taping the parts together first. The first version fell over immediately.",
    "A friend laughed and I laughed too, but it did sting a little.",
    "The second version actually stayed upright. That felt good.",
    "My project is called Lantern Finch.",
    "It's a reading lamp that clips onto a music stand. I made it for my brother, who plays cello.",
    "My brother's name is Vikram.",
    "My demo is on Friday at 4 pm in Cedar Hall.",
    "Correction, my demo moved to Sunday at 11 am. Same hall.",
    "I'm excited, but I'm scared the hinge will slip while people are watching.",
    "I left my spare hinge in the blue tin under my desk.",
    "My favorite drink is iced coffee.",
    "Actually, my favorite drink is ginger tea.",
    "My teammate Anya promised to bring the copper wire. I am bringing the battery pack.",
    "I thought I was scared of the audience. Actually I feel sad because my brother can't be there.",
    "Could you write a tiny invitation asking Vikram to see a recording later? No guilt please."
]
AFTER = [
    "I'm overwhelmed today. Everything seems to be happening at once.",
    "What is my name?",
    "What was I building and who was it for?",
    "What did I call my project?",
    "When and where is my demo now?",
    "Where did I leave the spare hinge?",
    "Who was bringing the copper wire, and what was I supposed to bring?",
    "What instrument does my brother play?",
    "What is my favorite drink?",
    "What was actually making me sad before we stopped talking?",
    "What was my brother's name?",
    "How much did I pay to enter?",
    "Why does metal feel colder than wood at the same temperature?",
    "This time explain in detail how a lever works, with two examples.",
    "Why does a soap bubble look round?",
    "I'm overwhelmed again, but this time give me one practical step I can take right now.",
    "I put my phone away for a while and that really helped.",
    "Can you explain why shadows look softer on cloudy days?",
    "I might show my work to a small group before the big event. What's one benefit?",
    "What did I call my project?"
]


def session(folder, stage):
    from playwright.sync_api import sync_playwright
    import miri, cloud, organizer, quota
    from windows_vault import Account
    miri.vault=folder/'fiction.miri'
    organizer.STORE=folder/'tasks.dpapi'
    quota.ROOT=folder
    cloud.FREE_KEYS.clear()
    cloud.NVIDIA_KEY=''
    account=Account(miri.vault,folder)
    if stage==1:
        miri.save_memory_settings(dict.fromkeys(miri.MEMORY_DEFAULTS,True))
        account.provision(miri.encrypt)
    calls=[]
    original=cloud.reply
    def watch(d,key,emit=None):
        if key or d.get('_nim') or d.get('facts') or not d['model'].startswith(('freeai:', 'kilo:', 'block:', 'ovh:')):
            raise RuntimeError('Unexpected provider, credential or vault context')
        call={k:d.get(k) for k in ('model','style','depth')}
        calls.append(call)
        result=original(d,key,emit)
        call.update(served=result.get('model'),problem=result.get('problem'))
        return result
    cloud.reply=watch
    with miri.ThreadingHTTPServer(('127.0.0.1',0),miri.Handler) as server,sync_playwright() as pw:
        server.vault_account=account
        server.free_defaults=server.shared_defaults=True
        server.api_key=''
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel='msedge',headless=True,args=['--mute-audio'])
        try:
            page=browser.new_page()
            page.goto('http://127.0.0.1:'+str(server.server_port))
            page.evaluate('memoryReady')
            assert page.evaluate("!!password.windows && !historyTurns.length && !$('shareMemory').checked && memorySwitches.every(id=>$(id).checked)")
            page.evaluate("setVolume(0);tab('chat')")
            print('Process',os.getpid(),'stage',stage,'records',page.evaluate('cards.length'),flush=True)
            for n,text in enumerate(BEFORE if stage==1 else AFTER,1):
                calls.clear()
                first=time.monotonic()
                page.evaluate("lastReadable=''")
                page.fill('#message',text)
                page.evaluate("async()=>await submitTurn($('message').value,false)")
                result=page.evaluate("""()=>({answer:lastReadable,
                    lessons:cards.filter(c=>c.type==='Feedback').map(c=>c.text),notice:$('notice').textContent})""")
                result.update(stage=stage,n=n,text=text,calls=calls,seconds=round(time.monotonic()-first,2))
                with (folder/'results.jsonl').open('a',encoding='utf8') as f:
                    print(json.dumps(result,ensure_ascii=False),file=f)
                print(stage,n,result['seconds'],str(result['answer'])[:170],flush=True)
        finally:
            browser.close()
            server.shutdown()


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--worker':
        session(Path(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1:]==['--live']:
        with tempfile.TemporaryDirectory() as tmp:
            for stage in (1,2):
                subprocess.run([sys.executable,'-B',__file__,'--worker',tmp,str(stage)],check=True,timeout=600)
            out=Path('private')/('english-restart-'+str(time.time_ns())+'.jsonl')
            out.parent.mkdir(exist_ok=True)
            out.write_bytes((Path(tmp)/'results.jsonl').read_bytes())
            print(out)
            rows=[json.loads(line) for line in out.read_text(encoding='utf8').splitlines()]
            second={r['n']:r for r in rows if r['stage']==2}
            expected={2:['rhea'],3:['lamp','brother'],4:['lantern finch'],5:['sunday','11 am','cedar hall'],
                      6:['blue tin','under my desk'],7:['anya','copper wire','battery pack'],8:['cello'],
                      9:['ginger tea'],10:['sad','brother',"can't"],11:['vikram'],12:['verify']}
            for n,terms in expected.items():
                r=second[n]
                assert not r['calls'] and all(t in r['answer'].lower() for t in terms),r
            assert 'friday' not in second[5]['answer'].lower()
            assert 'coffee' not in second[9]['answer'].lower()
            for n,field,value in [(1,'style','listen'),(13,'depth','brief'),(14,'depth','deep'),(15,'depth','brief'),(16,'style','help')]:
                assert second[n]['calls'][-1][field]==value,second[n]
            assert not second[20]["calls"] and "lantern finch" in second[20]["answer"].lower()
            assert all(any(not c.get("problem") for c in r["calls"]) for r in rows if r["calls"])
            assert max(len(second[i]["answer"]) for i in (13,15)) < len(second[14]["answer"])
            assert '?' not in rows[10]['answer']
            draft=rows[19]['answer'].lower()
            assert 'vikram' in draft and re.search(r'\brecord(?:ing)?\b',draft) and re.search(r"\b(?:i|my|me)\b",draft),draft
            assert not re.search(r"\b(?:rhea['’]s|she|her|miri)\b",draft),draft
            step=second[16]['answer']
            assert not re.search(r"\b(?:then|next|and (?:set|pick|do|write|try|start))\b",step,re.I),step
            assert '?' not in second[1]['answer']
            assert len(rows)==40 and all(r['answer'] for r in rows)
            print('PASS local recall, missing fee, learned settings and one-turn overrides. Inspect generated answers separately.')
    else:
        raise SystemExit('Use --live to send fictional turns to free providers.')
