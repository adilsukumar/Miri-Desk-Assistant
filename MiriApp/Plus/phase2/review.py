"""Build a private, offline side-by-side review from the actual saved replies."""
from html import escape
from statistics import median
from trial import root, cases, holdout, json

runs=root/'runs'
def read(name,turn):
    f=runs/name/(turn+'.json')
    if not f.exists():return None
    r=json.loads(f.read_text(encoding='utf8'))
    return r['text'],(r['spoken']+'\n\n'+r['details']).strip(),r['seconds']

html="""<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Miri · Conversation review</title>
<style>
body{font:17px/1.65 system-ui;color:#173933;background:#f6f4ed;margin:4% auto;max-width:1060px;padding:0 5%}
h1,h2{font-family:Georgia;font-weight:400;line-height:1.2}h1{font-size:2.8em;margin:.3em 0}
section{margin:25px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,355px),1fr));gap:16px}
article{background:white;white-space:pre-wrap;border-radius:14px;padding:24px}article:last-child{background:#e1efe7}
small,b{color:#20675a}a{display:inline-block;padding:5px 12px;margin:4px;border:1px solid #99b8a4;border-radius:24px;color:inherit;text-decoration:none}
h2{border-top:1px solid #99b8a4;padding-top:1em}h3{font-size:1.05em;font-weight:500}
</style><small>MIRI &nbsp; / &nbsp; PHASE 02</small><h1>How she listens</h1>
<p>Live NVIDIA Super via OpenRouter. Each answer includes the spoken opening and the rest of the display text. Timings cover full text generation only. Raw answers from the last complete comparison precede the final scene and fragment checks. The additional checks use the subsequent rerun except where labeled.</p>"""
titles=['A shopping list','Demo nerves','The bus home','Dosa geography','A saved seat','A nickname','First debate','Cycling']
html+=''.join(f'<a href="#c{i}">{name}</a>' for i,name in enumerate(titles))
for idx,chat in enumerate(cases+holdout):
    html+=f'<h2 id="c{idx}">{titles[idx]}</h2>'
    first=idx<len(cases)
    for j,t in enumerate(chat,1):
        key=f'{idx+1 if first else idx+1-len(cases)}-{j}'
        html+=f'<h3>{escape(t)}</h3><section>'
        for name,label in ([('before-or','Before'),('final-or','Updated')] if first else [('holdout2-or','Extra check') if key!='3-1' else ('holdout-or','Earlier cycling check')]):
            data=read(name,key)
            if data:
                q,reply,seconds=data
                assert q==t
                html+=f'<article><b>{label} · {len(reply.split())} words · {seconds}s</b>\n\n{escape(reply)}</article>'
            else:html+='<article>Unavailable</article>'
        html+='</section>'
(runs/'review.html').write_text(html,encoding='utf8')
for name in ['before-or','final-or','before-kilo','final-kilo']:
    rows=[read(name,key) for key in '1-1 1-2 2-1 2-2 3-1 3-2 5-1'.split()]
    if all(rows):
        words=[len(row[1].split()) for row in rows]
        print(name,words,median(words),median(r[2] for r in rows),max(r[2] for r in rows))
