"""Build a local preference exercise from published synthetic voice trials."""
from pathlib import Path
import json
import sys

ROOT=Path(__file__).parent/'voice-test'/'results'


def pair(left,right,index):
    rows=[json.loads((ROOT/(name+'.json')).read_text(encoding='utf8'))[index] for name in (left,right)]
    assert rows[0]['question']==rows[1]['question']
    return [rows[0]['question'],*[dict(text=r['reply'][0],model=r['attempts'][-1]['model']) for r in rows]]


def build(path):
    pairs=[pair('conversation-mixed','conversation-first',i) for i in (0,1,2)]
    pairs.extend(pair('book-trial','book-retest',i) for i in (0,4))
    html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Miri • Listening notes</title><style>
body{margin:5vh auto;max-width:950px;padding:0 5%;background:#fcf7ef;color:#212d34;font:17px/1.55 system-ui}
h1{font:normal clamp(30px,5vw,52px)/1.1 Georgia}small{color:#046b62;font-weight:bold;letter-spacing:2px}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:22px 0}article{white-space:pre-wrap;padding:21px;background:white;border:1px solid #dfdacf;border-radius:16px}
button{border:0;background:#15594f;color:white;padding:13px 22px;font:inherit;border-radius:30px;cursor:pointer;margin:4px}
button:focus,button:hover{background:#843b28}textarea{box-sizing:border-box;width:100%;font:inherit;border-radius:10px;padding:12px}pre{white-space:pre-wrap;font:inherit}
@media(max-width:650px){section{grid-template-columns:1fr}}
</style><main><small id=step></small><h1>Who would you keep talking to?</h1>
<p>Five pairs of real Miri replies to fictional prompts. Prior turns and versions vary. Pick the reply you prefer, or reject both. This page stays on your device.</p>
<h2 id=q></h2><section><article id=a></article><article id=b></article></section>
<label for=note>What felt right or wrong?</label><textarea rows=2 id=note></textarea>
<div id=buttons><button>Prefer A</button><button>Prefer B</button><button>Neither</button></div><pre id=result></pre></main>
<script>
const pairs=DATA,results=[],el=id=>document.getElementById(id);
let i=0;
function show(){
 const row=pairs[i];
 if(Math.random()<0.5)[row[1],row[2]]=[row[2],row[1]];
 el('step').textContent='MIRI   /   '+(i+1)+' OF 5';
 el('q').textContent=row[0];
 el('a').textContent='A  ·  '+row[1].text;el('b').textContent='B  ·  '+row[2].text;
 el('note').value='';window.scrollTo(0,0)
}
for(const button of document.querySelectorAll('button'))button.onclick=()=>{
 const row=pairs[i];
 results.push([row[0],button.textContent,el('note').value,'A — '+row[1].model,'B — '+row[2].model].join('\\n'));
 if(++i<pairs.length)return show();
 document.querySelector('main').replaceChildren(el('result'));
 el('result').textContent='Miri · Your choices. Copy these notes before closing.\\n\\n'+results.join('\\n\\n')
};
show()</script></html>"""
    Path(path).write_text(html.replace("DATA",json.dumps(pairs,ensure_ascii=False).replace("<","\\u003c")),encoding="utf8")


if __name__=="__main__":
    build(sys.argv[1])
