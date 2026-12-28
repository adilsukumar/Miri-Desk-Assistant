"""Build an offline comparison page. Raw replies stay in the ignored runs directory."""
from review import answers,models,prompts,ROOT,json
data=json.dumps([prompts,{n:d for n,d in answers.items() if d},models],ensure_ascii=False).replace('<',r'\u003c')
html=r"""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Miri · Listening room</title>
<style>
body{margin:5% auto;padding:0 5%;max-width:1080px;color:#1c3038;background:#f7f5ee;font:17px/1.55 system-ui}
h1,h2{font:normal 2em Georgia;margin:.5em 0}small{color:#30655b;font-weight:bold;letter-spacing:.08em}
#grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr))}
article{background:white;border:1px solid #deded8;padding:20px;border-radius:16px;overflow-wrap:anywhere}
button,select{font:inherit;padding:8px 14px;margin:4px;border-radius:10px;border:1px solid #ccc;max-width:96%;cursor:pointer}
button{color:white;background:#17564f}button:hover{background:#2b7167}p{white-space:pre-wrap}summary{cursor:pointer}#result{font-weight:bold;color:#17564f}
</style>
<small>MIRI &nbsp; / &nbsp; PHASE 01</small><h1>Which answer feels right?</h1>
Choose the reply you’d want to hear, or choose neither. Names appear after voting. Votes stay in this tab until you save a copy.<br>
<select id="turn" aria-label="Turn"></select><button id="next">Next →</button><button id="download">Save votes</button>
<details><summary>Earlier messages in this conversation</summary><p id="past"></p></details>
<h2 id="question"></h2><div id="grid"></div><button id="none">None of these</button><button id="reveal">Reveal names</button><p id="result"></p>
<script>
const [qs,db,names]=DATA, el=id=>document.getElementById(id), votes={}, menu=el('turn');
const keys=Object.keys(qs).sort(), order={};
for(const key of keys){
 menu.add(new Option(key+' · '+qs[key].slice(0,49),key));
 const list=Object.keys(db).filter(n=>db[n][key]);
 for(let i=list.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[list[i],list[j]]=[list[j],list[i]]}
 order[key]=list;
}
function render(show=false){
 const key=menu.value;
 el('past').textContent=keys.filter(t=>t[0]===key[0]&&t<key).map(t=>qs[t]).join('\n')||'First turn';
 el('question').textContent=qs[key];el('grid').replaceChildren();
 order[key].forEach((n,i)=>{
 const card=document.createElement('article'),b=document.createElement('button'),p=document.createElement('p'),label=document.createElement('div');
 p.textContent=db[n][key]; b.textContent='Choose '+String.fromCharCode(65+i);
 b.onclick=()=>vote(n); if(show||votes[key])label.textContent=n+' · '+names[n];
 card.append(b,label,p);el('grid').append(card);
 });
 el('result').textContent=Object.keys(votes).length+' / 72 rated'+(votes[key]?' · '+votes[key]:'');
}
function vote(n){votes[menu.value]=n;render(true)}
menu.onchange=()=>render();el('reveal').onclick=()=>render(true);el('none').onclick=()=>vote('Neither');
el('next').onclick=()=>{menu.selectedIndex=(menu.selectedIndex+1)%keys.length;render();menu.focus()};
el('download').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({votes,names},null,2)]));a.download='Miri-votes.json';a.click()};
render();
</script>"""
out=ROOT/'runs'/'compare.html'
out.write_text(html.replace('=DATA','= '+data),encoding='utf8')
print(out)
