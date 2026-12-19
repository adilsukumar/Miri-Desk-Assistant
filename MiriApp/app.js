'use strict';
const $=id=>document.getElementById(id);
const token=document.querySelector('meta[name=session]').content;
const on=(id,fn)=>$(id).onclick=fn;
const node=(name,text,cls='')=>{let el=document.createElement(name);el.textContent=text;el.className=cls;return el};
let toast;
function tell(text){clearTimeout(toast);$('notice').textContent=text;toast=setTimeout(()=>$('notice').textContent='',6500)}
async function api(path,body={},signal){
 const audio=body instanceof Blob;
 const r=await fetch('/'+path,{method:'POST',signal,headers:{'X-Miri':token,'Content-Type':audio?'application/octet-stream':'application/json'},body:audio?body:JSON.stringify(body)});
 if(!r.ok)throw Error(path);return r.json()
}
function tab(id){
 document.querySelectorAll('article').forEach(a=>a.hidden=a.id!==id);
 document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===id));
 if(id!=='chat')stopAudio();
}
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));

// Differential drive, centimetres, seconds and radians. No physical motor output.
const bot={x:45,y:28,a:Math.PI/2,v:0,target:null,auto:false,left:0,right:0};
const obstacle={x:62,y:29,r:5};
let sleep=false,mood='Curious',until=0,petTime=0,look=0;
function brake(reason='Parked'){
 Object.assign(bot,{v:0,left:0,right:0,target:null,auto:false});
 $('driveState').textContent=reason;$('roam').textContent='Explore'
}
function safe(x,y){
 return x>=11&&x<=79&&y>=11&&y<=45&&(!$('block').checked||Math.hypot(x-62,y-29)>16)
}
function drive(x,y,auto=false){
 if(sleep)return tell('Wake Miri first.');
 if(!safe(x,y))return brake('Outside safe area');
 bot.target={x,y};bot.auto=auto;$('driveState').textContent=auto?'Exploring':'Rolling';
 $('roam').textContent=auto?'Pause':'Explore'
}
function randomGoal(){
 for(let i=0;i<20;i++){
  const x=12+66*Math.random(),y=12+32*Math.random();
  if(safe(x,y)&&Math.hypot(x-bot.x,y-bot.y)>12)return drive(x,y,true)
 }
 brake()
}
function step(dt){
 if(!safe(bot.x,bot.y))return brake('Obstacle stop');
 if(!bot.target)return;
 const dx=bot.target.x-bot.x,dy=bot.target.y-bot.y,d=Math.hypot(dx,dy);
 if(d<.4){if(bot.auto){bot.v=0;return randomGoal()}return brake('Arrived')}
 const err=Math.atan2(dy,dx)-bot.a,angle=Math.atan2(Math.sin(err),Math.cos(err));
 const omega=Math.max(-1.65,Math.min(1.65,angle*4));
 const cap=+$('speed').value;
 const desired=Math.abs(angle)>.32?0:Math.min(cap,Math.sqrt(2*14*d),d*3);
 bot.v+=Math.max(-20*dt,Math.min(14*dt,desired-bot.v));
 const scale=Math.max(1,(Math.abs(bot.v)+Math.abs(omega)*5.5)/cap);
 bot.left=(bot.v+omega*5.5)/scale;bot.right=(bot.v-omega*5.5)/scale;
 bot.a+=(bot.left-bot.right)/11*dt;
 const travel=(bot.left+bot.right)*.5*dt;
 const x=bot.x+travel*Math.cos(bot.a),y=bot.y+travel*Math.sin(bot.a);
 if(!safe(x,y))return brake('Obstacle stop');
 bot.x=x;bot.y=y
}
on('brake',()=>brake());on('home',()=>drive(45,28));on('roam',()=>bot.auto?brake():randomGoal());
$('speed').oninput=()=>$('speedOut').textContent=$('speed').value+' cm/s';
document.addEventListener('keydown',e=>{if(e.code==='Space'&&!/INPUT|TEXTAREA|BUTTON|SELECT/.test(e.target.tagName)){brake();e.preventDefault()}});
on('map',e=>{const b=$('map').getBoundingClientRect();drive((e.clientX-b.left)/b.width*90,(e.clientY-b.top)/b.height*56)});
function oval(c,x,y,w,h,color){
 c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2);c.fillStyle=color;c.fill()
}
function box(c,x,y,w,h,r,color){c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function line(c,x,y,u,v,width,color){c.beginPath();c.lineCap='round';c.strokeStyle=color;c.lineWidth=width;c.moveTo(x,y);c.lineTo(u,v);c.stroke()}
function map(){
 const c=$('map').getContext('2d');c.setTransform(8,0,0,8,0,0);c.clearRect(0,0,90,56);
 box(c,11,11,68,34,2,'#dce9db');
 for(let x=5;x<90;x+=5)for(let y=3;y<56;y+=5)oval(c,x,y,.12,.12,'#9db0a0');
 if($('block').checked){oval(c,62,29,16,16,'#db603125');oval(c,62,29,5,5,'#b46749')}
 if(bot.target){line(c,bot.x,bot.y,bot.target.x,bot.target.y,.32,'#568171');oval(c,bot.target.x,bot.target.y,1.2,1.2,'#d15435')}
 c.save();c.translate(bot.x,bot.y);c.rotate(bot.a);oval(c,0,0,8.5,8.5,'#225348');oval(c,0,0,7.5,7.5,'#fffbef');box(c,3,-4,3,8,1.5,'#225348');oval(c,4.5,-2,.6,.6,'#bfffd2');oval(c,4.5,2,.6,.6,'#bfffd2');c.restore();
 $('coords').textContent=bot.x.toFixed(1)+' × '+bot.y.toFixed(1)+' cm'
}
function react(name,text,duration=4000){
 if(sleep&&name!=='Asleep')return;
 mood=name;until=performance.now()+duration;$('mood').textContent=name;$('reaction').textContent=text
}
function pet(){if(sleep)return wake();petTime=performance.now();react('Loved','Mmm. Right there, please. ♡')}
function wake(){sleep=false;$('rest').textContent='Sleep';react('Curious','Hi again, you.')}
on('pet',pet);on('hug',()=>{brake();react('Snuggled','A little longer like this?',5500)});
on('yay',()=>react('Delighted','Tiny parade time! ✦'));
on('rest',()=>{if(sleep)return wake();brake();lock();sleep=true;$('rest').textContent='Wake up';react('Asleep','Z z z',Infinity)});
const wc=$('world'),c=wc.getContext('2d');
let displayMode=false;
function faceMode(value){
 displayMode=value;
 document.body.classList.toggle('faceOnly',value);
 wc.width=value?720:1080;wc.height=value?720:940;
 if(value){brake();stopAudio();wc.requestFullscreen?.().catch(()=>{})}
 else if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
}
on('faceOnly',()=>faceMode(true));
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement&&displayMode)faceMode(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&displayMode)faceMode(false)});
wc.ondblclick=()=>{if(displayMode)faceMode(false)};
let cx=540,cy=480,stroke=false,originX;
function cursor(e){
 const b=wc.getBoundingClientRect(),s=Math.min(b.width/1080,b.height/940);
 if(displayMode){const scale=Math.min(b.width,b.height)/562;return [(e.clientX-b.left-b.width/2)/scale,(e.clientY-b.top-b.height/2)/scale]}
 return [(e.clientX-b.left-b.width/2)/s+540-cx,(e.clientY-b.top-b.height/2)/s+470-cy]
}
wc.onpointerdown=e=>{
 const [x,y]=cursor(e);if(Math.hypot(x,y)>385)return;
 wc.setPointerCapture(e.pointerId);stroke=true;originX=x;
 if(sleep)return wake();
 if(y< -100)pet();else{look=x>0?1:-1;react('Playful','Boop!',1500)}
};
wc.onpointermove=e=>{const [x,y]=cursor(e);if(stroke&&y< -80&&Math.abs(x-originX)>50){pet();originX=x}};
wc.onlostpointercapture=()=>stroke=false;
function gradient(x,y,r,stops){
 const g=c.createRadialGradient(x,y,0,x,y,r);stops.forEach(([pos,col])=>g.addColorStop(pos,col));return g
}
function arc(x,y,w,h,width,color){
 c.beginPath();c.strokeStyle=color;c.lineWidth=width;c.lineCap='round';c.moveTo(x-w,y);c.quadraticCurveTo(x,y+h,x+w,y);c.stroke()
}
function star(x,y,r,color){
 c.save();c.translate(x,y);c.fillStyle=color;c.beginPath();c.moveTo(0,-r);
 for(let i=0;i<4;i++){c.quadraticCurveTo(r*.12,-r*.12,r,0);c.rotate(Math.PI/2)}
 c.fill();c.restore()
}
function draw(t){
 c.clearRect(0,0,1080,940);
 const happy=mood==='Delighted',soft=['Loved','Snuggled'].includes(mood),sad=mood==='Gentle',busy=mood==='Thinking';
 const bounce=happy?Math.pow(Math.sin(t*7),2)*29:0;
 cx=540+(bot.x-45)*3.7;cy=480+(bot.y-28)*2.1;
 c.save();
 if(displayMode){
  c.fillStyle='#10272b';c.fillRect(0,0,720,720);
  c.translate(360,360);c.scale(360/281,360/281);
  c.beginPath();c.arc(0,0,281,0,Math.PI*2);c.clip()
 }else{
 c.translate(cx,cy);
 c.save();c.scale(1,.155);oval(c,0,2240,450,450,gradient(0,2240,450,[[0,'#843b2190'],[1,'#843b2100']]));c.restore();
 for(let side of [-1,1]){
  box(c,side*176-62,226,124,128,44,'#513d36');
  for(let i=0;i<4;i++)line(c,side*176-40,301+i*12,side*176+40,301+i*12,4,'#372a27')
 }
 box(c,-207,210,414,122,52,'#be7350');box(c,-193,200,386,110,48,'#ed996e');
 line(c,-36,300,36,300,9,sleep?'#98573f':'#fff5cd');
 c.translate(0,-26+Math.sin(t*2)*5-bounce);
 c.rotate((soft?.10:happy?Math.sin(t*7)*.11:sad?-.09:Math.sin(t*.9)*.026)+Math.cos(bot.a)*.08);
 const shell=gradient(-117,-208,592,[[0,'#fffef6'],[.53,'#fff7de'],[.77,'#f8dfbf'],[.92,'#e5b394'],[1,'#c78b6f']]);
 for(let side of [-1,1]){
  oval(c,side*319,13,69,103,'#c97955');
  oval(c,side*328,4,60,94,gradient(side*335,-49,150,[[0,'#ffcca2'],[.7,'#ed9067'],[1,'#c67857']]))
 }
 oval(c,0,0,351,344,shell);
 arc(-8,-327,64,-20,8,'#fcffef');
 const faceX=Math.cos(bot.a)*32;
 c.translate(faceX,0);
 oval(c,0,4,289,289,'#fff5dd');oval(c,0,0,287,287,'#ac7860');
 }
 oval(c,0,0,281,281,gradient(-106,-170,485,[[0,'#304747'],[.45,'#162f32'],[.85,'#10272b'],[1,'#254143']]));
 arc(-108,-206,50,-50,10,'#ffffff13');
 const blink=Math.max(0,Math.min(1,(Math.abs(t%4.35-2.8)-.03)*11));
 const ink=sleep?'#72918c':'#aff9d9';
 for(let side of [-1,1]){
  const x=side*111+(busy?17:mood==='Playful'?look*19:Math.sin(t*.85)*5),y=busy?-49:-16;
  if(!sleep){
   c.save();c.translate(side*174,48);c.scale(1,.61);oval(c,0,0,75,75,gradient(0,0,75,[[0,soft?'#ff908c':'#f19887c9'],[1,'#fd987b00']]));c.restore()
  }
  c.shadowColor='#92f9cd';c.shadowBlur=sleep?0:17;
  if(soft||happy)arc(x,y+18,48,-84,23,ink);
  else if(sleep||mood==='Playful'&&look===side)arc(x,y,42,22,15,ink);
  else{
   let h=5+blink*(sad?37:63);oval(c,x,y,Math.min(h+20,37),h,ink);
   if(h>32)oval(c,x-8,y-h*.48,11,13,'#effff3');
   if(sad)line(c,x-side*32,-85,x+side*24,-69,10,ink)
  }
  c.shadowBlur=0;
 }
 if(happy||speaking)oval(c,0,69,32,happy?36:15+10*Math.sin(t*24),'#ffc7ae');
 else arc(0,55,sleep?15:33,sad?-12:sleep?5:36,12,sleep?ink:'#fff2da');
 if(busy)for(let i=-1;i<2;i++)oval(c,i*32,146,8,8+4*Math.sin(t*6+i),'#fff3cd');
 if(happy||soft){star(-191,-113,24+6*Math.sin(t*6),'#ffc76d');star(174,-158,30+7*Math.sin(t*7),'#fff8c9')}
 c.restore();
 if(happy&&!displayMode){for(let i=0;i<9;i++){let a=i*2.4+t*.22;star(cx+Math.cos(a)*409,cy+Math.sin(a)*386,12+8*Math.sin(i+t*9),'#fffef0')}}
}
let last=0;
function frame(now){
 requestAnimationFrame(frame);if(now-last<31)return;
 const dt=Math.min(.065,(now-last)/1000);last=now;step(dt);
 if(now>until)react('Content','I’m here with you.',Infinity);
 draw(now/1000);if(!$('motion').hidden)map()
}
// The vault lives encrypted on disk. Plaintext and passphrase exist only in the unlocked session.
let cards=[],selected=new Set(),password='',exists=false,editing=null,inactive=Date.now(),version=0;
function status(){
 $('unlock').hidden=!!password;$('inside').hidden=!password;
 $('again').hidden=exists;$('again').required=!exists;
 $('openVault').textContent=exists?'Unlock':'Create vault';
 $('passNote').textContent=exists?'Forgotten passphrases cannot be recovered.':'Use a unique passphrase. There is no recovery key. To import a backup, first create an empty vault.';
 render()
}
function btn(label,fn){const b=node('button',label);b.type='button';b.onclick=fn;return b}
function resetEditor(){editing=null;$('editor').reset();$('save').textContent='Save card'}
function render(){
 $('cards').replaceChildren();$('picks').replaceChildren();
 const search=$('search').value.trim().toLowerCase();
 const enabled=cards.filter(a=>a.enabled);
 $('context').textContent=selected.size?selected.size+' selected · Review context':'No memories selected';
 if(!enabled.length)$('picks').append(node('p',password?'Add or enable a card in Memory.':'Unlock Memory to select cards.'));
 for(const item of cards){
  if(item.enabled){
   const pick=node('label',''),check=node('input','');check.type='checkbox';check.checked=selected.has(item.id);
   check.onchange=()=>{
    if(check.checked&&selected.size>=5){check.checked=false;return tell('Choose up to five cards.')}
    if(check.checked)selected.add(item.id);else{selected.delete(item.id);clearChat()}
    render()
   };
   pick.append(check,document.createTextNode(' '+item.text));$('picks').append(pick)
  }
  if(!(item.text+' '+item.type).toLowerCase().includes(search))continue;
  const card=node('div','','card'),row=node('div','','row');
  card.append(node('small',item.type+' · '+item.date),node('p',item.text));
  row.append(btn(item.enabled?'Disable':'Enable',()=>commit(cards.map(a=>a===item?{...a,enabled:!a.enabled}:a))),
   btn('Edit',()=>{editing=item.id;$('note').value=item.text;$('kind').value=item.type;$('save').textContent='Update';$('note').focus()}),
   btn('Delete',()=>{if(confirm('Delete this memory and clear the chat?'))commit(cards.filter(a=>a!==item))}));
  card.append(row);$('cards').append(card)
 }
 if(!cards.length)$('cards').append(node('p','No saved memories.'));
}
function lock(){
 version++;password='';cards=[];selected.clear();clearChat();resetEditor();
 $('unlock').reset();for(const id of ['search','newpass','newpass2','filepass','file'])$(id).value='';
 $('review').replaceChildren();$('voice').value='';status()
}
for(const name of ['keydown','pointerdown','wheel'])document.addEventListener(name,()=>inactive=Date.now());
setInterval(()=>{if(Date.now()-inactive>=600000){lock();brake();inactive=Date.now();tell('Session cleared after inactivity.')}},5000);
async function commit(next){
 const v=version;
 try{
  const saved=await api('save',{password,cards:next,previous:cards});
  if(v!==version)return;
  cards=saved.cards;selected.clear();resetEditor();clearChat();render();$('review').replaceChildren();
  tell('Vault updated. Chat cleared. Select cards in Talk to share them.')
 }catch{tell('Could not save. Lock and reopen to check for changes.')}
}
$('unlock').onsubmit=async e=>{
 e.preventDefault();const pass=$('password').value,v=version;
 if(!exists&&pass!==$('again').value)return tell('Passphrases differ.');
 $('unlock').reset();
 try{
  const r=await api(exists?'open':'create',{password:pass});if(v!==version)return;
  password=pass;cards=r.cards;exists=true;status()
 }catch{tell('Unable to open. Check the passphrase or refresh the app.')}
};
$('editor').onsubmit=e=>{
 e.preventDefault();const text=$('note').value.trim();if(!text)return;
 const a={text,type:$('kind').value,date:new Date().toLocaleDateString()};
 commit(editing?cards.map(c=>c.id===editing?{...c,...a}:c):[{...a,id:crypto.randomUUID(),enabled:true},...cards])
};
on('cancelEdit',resetEditor);on('lock',lock);$('search').oninput=render;
on('private',()=>{selected.clear();clearChat();render()});
on('backup',async()=>{
 try{
  const {data}=await api('backup',{password});
  const a=node('a','');a.download='Miri-'+Date.now()+'.miri';a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))]));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }catch{tell('Export failed.')}
});
on('preview',async()=>{
 const f=$('file').files[0],v=version;if(!f||f.size>4000000)return tell('Choose a .miri backup under 4 MB.');
 $('review').replaceChildren();
 try{
  const bytes=new Uint8Array(await f.arrayBuffer());
  let str='';for(const n of bytes)str+=String.fromCharCode(n);
  const r=await api('preview',{password:$('filepass').value,data:btoa(str)});
  if(v!==version)return;
  for(const a of r.cards)$('review').append(node('p',a.text));
  $('review').append(btn('Replace with '+r.cards.length+' cards',()=>{if(confirm('Replace every current memory?'))commit(r.cards)}))
 }catch{tell('Incorrect password or invalid backup.')}finally{$('filepass').value=''}
});
on('rotate',async()=>{
 const next=$('newpass').value;if(next.length<10||next!==$('newpass2').value)return tell('Use matching passphrases of at least 10 characters.');
 try{await api('change',{password,next});lock();tell('Passphrase changed.')}catch{tell('Change failed.')}
});
on('erase',async()=>{
 if(prompt('Type ERASE to permanently delete the local vault. Exported copies will remain.')!=='ERASE')return;
 try{await api('erase',{password});exists=false;lock();tell('Local vault removed.')}catch{tell('Erase failed.')}
});

// Voice is opt-in. Browser speech recognition and network voices are never used.
let recording=null,speaking=false,voices=[],listenId=0,request=null,historyTurns=[],ready=false;
function listVoices(){
 const chosen=$('voice').value;voices=window.speechSynthesis?.getVoices().filter(v=>v.localService&&v.lang.startsWith('en'))||[];
 $('voice').replaceChildren(new Option('Voice off',''));
 voices.forEach(v=>$('voice').add(new Option(v.name,v.voiceURI)));
 if(voices.some(v=>v.voiceURI===chosen))$('voice').value=chosen
}
if(window.speechSynthesis){speechSynthesis.onvoiceschanged=listVoices;listVoices()}
function say(text){
 const voice=voices.find(v=>v.voiceURI===$('voice').value);
 if(!voice)return;
 speechSynthesis.cancel();
 const u=new SpeechSynthesisUtterance(text);u.voice=voice;u.lang=voice.lang;u.pitch=1.08;u.rate=.98;
 u.onstart=()=>speaking=true;u.onend=u.onerror=()=>speaking=false;speechSynthesis.speak(u)
}
on('testVoice',()=>{if(!$('voice').value)return tell('Choose a locally installed English voice first.');say('Hey, you. Tell me one tiny thing that made you smile today.')});
$('voice').onchange=()=>window.speechSynthesis?.cancel();
function stopAudio(){
 listenId++;window.speechSynthesis?.cancel();speaking=false;
 if(mood==='Listening')react('Content','Recording stopped.',1500);
 if(recording){if(recording.state!=='inactive')recording.stop();recording=null}
 $('mic').textContent='Record';$('mic').disabled=false
}
function stop(){
 stopAudio();request?.abort();request=null;$('go').disabled=false;$('pending').textContent='';
 react('Content','Right here.',1200)
}
on('stop',stop);
on('mic',async()=>{
 if(recording){recording.stop();return}
 stop();if(sleep)wake();
 const id=listenId;$('mic').disabled=true;
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:true,video:false});
  const close=()=>stream.getTracks().forEach(t=>t.stop());
  if(id!==listenId){close();return}
  let r;try{r=new MediaRecorder(stream)}catch(e){close();throw e}
  const chunks=[];r.ondataavailable=e=>chunks.push(e.data);
  r.onstop=async()=>{
   clearTimeout(timer);close();if(id!==listenId)return;
   recording=null;$('mic').textContent='Record';$('mic').disabled=true;
   $('pending').textContent='Transcribing locally…';
   try{
    const res=await api('listen',new Blob(chunks,{type:r.mimeType}));
    if(id!==listenId)return;
    if(res.text)$('message').value=($('message').value+' '+res.text).trim().slice(0,1200);
    tell(res.text?'Review the transcript and press Send.':'No clear speech detected.')
   }catch{if(id===listenId)tell('Local speech recognition failed.')}
   finally{if(id===listenId){$('pending').textContent='';$('mic').disabled=false;react('Curious','Did I get that right?')}}
  };
  recording=r;const timer=setTimeout(()=>{if(r.state==='recording')r.stop()},30000);
  try{r.start()}catch(e){clearTimeout(timer);close();recording=null;throw e}
  $('mic').disabled=false;$('mic').textContent='● Finish recording';react('Listening','Listening for up to 30 seconds…',31000)
 }catch{if(id===listenId){$('mic').disabled=false;tell('Microphone unavailable. You can still type.')}}
});
document.addEventListener('visibilitychange',()=>{if(document.hidden){brake();stop()}});
window.addEventListener('pagehide',()=>{brake();lock()});
function bubble(text,mine=false,refs=[]){
 const b=node('div',text,'bubble'+(mine?' mine':''));
 if(mine)b.append(btn('Save memory',()=>{
  tab('vault');
  if(!password)return tell('Unlock or create a vault, then return to Talk and choose Save memory again.');
  resetEditor();$('note').value=text.slice(0,600);$('note').focus();if(text.length>600)tell('Review the first 600 characters before saving.')
 }));
 if(b.lastChild?.tagName==='BUTTON')b.lastChild.className='mini';
 if(refs.length){const info=node('details','');info.append(node('summary','Cards supplied · '+refs.length));refs.forEach(f=>info.append(node('p',f)));b.append(info)}
 $('feed').append(b);$('feed').scrollTop=$('feed').scrollHeight
}
function clearChat(){
 stop();historyTurns=[];$('feed').replaceChildren();$('message').value='';
 reviewContext();
 bubble('Hey, you ♡ What’s the little thing you’ve been wanting to tell me?')
}
function reviewContext(){
 const panel=$('historyReview');panel.replaceChildren();
 if(!$('recent').checked)return;
 for(const h of historyTurns)panel.append(node('p',(h.role==='user'?'You · ':'Miri · ')+h.content.slice(0,600)))
}
$('recent').onchange=()=>{stop();historyTurns=[];reviewContext();tell('Previous turns removed from future prompts.')};
on('clear',clearChat);
function emotion(text){
 const t=text.toLowerCase();
 if(/\b(sad|tired|lonely|hurt|anxious|bad day|broke|broken|failed|lost|scared|worried|exhausted|not happy|crying|upset|awful)\b/.test(t))return ['Gentle','I’m listening.']
 if(/\b(won|finally|excited|happy|fixed|passed|did it|got it|proud|amazing|yay|works|working now)\b/.test(t))return ['Delighted','Oh! Tell me everything.']
 if(/\b(love|hug|missed you|cute|cuddle)\b/.test(t))return ['Loved','Aww. ♡']
 return ['Curious','You have my attention.']
}
function reflex(text,facts,name){
 if(/\b(remember|recall|know about me)\b/i.test(text)){
  return facts.length?'Here’s what you shared with me for this turn. '+facts.join(' '):'I have no memory cards selected. You can save one below your message.'
 }
 const lines={
  Gentle:['That sounds hard. Would you like quiet company for a bit?', 'I’m here. Take your time. ♡'],
  Loved:['Sending a tiny robot cuddle your way. ♡','Aww, come a little closer.'],
  Delighted:['Oh, you did it! Which bit made you smile the most?', 'Tiny parade time! I’m cheering for you.'],
  Curious:['Tell me one more little detail.','What was that like for you?']
 };
 if($('tone').value==='quiet')return 'I’m right here with you. ♡';
 if(/^(hey|hi|hello)\b/i.test(text))return 'Hi, you! How’s your day going?';
 return lines[name][Math.floor(Math.random()*2)]
}
$('message').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('send').requestSubmit()}};
$('send').onsubmit=async e=>{
 e.preventDefault();
 const text=$('message').value.trim();if(!text||request)return;
 if(sleep)wake();stopAudio();
const job=new AbortController();request=job;$('go').disabled=true;
 const facts=cards.filter(c=>c.enabled&&selected.has(c.id)).map(c=>c.text);
 const feeling=emotion(text);react(...feeling,2500);
 bubble(text,true,facts);$('message').value='';$('pending').textContent='Thinking locally…';
 const timer=setTimeout(()=>{if(request===job)react('Thinking','Just a moment…',120000)},2200);
 try{
  const {answer}=ready?await api('chat',{text,facts,history:historyTurns,tone:$('tone').value},job.signal):{answer:reflex(text,facts,feeling[0])};
  if(request!==job)return;
  if($('recent').checked){historyTurns.push({role:'user',content:text},{role:'assistant',content:answer});historyTurns=historyTurns.slice(-6)}
  reviewContext();
  bubble(answer);react(...feeling,6000);say(answer)
 }catch{if(request===job)tell('The local model did not answer. Check the server and try again.')}
 finally{clearTimeout(timer);if(request===job){request=null;$('pending').textContent='';$('go').disabled=false}}
};
on('closeApp',async()=>{lock();brake();try{await api('quit')}finally{document.body.replaceChildren(node('h2','Miri has gone to sleep. You can close this tab.'))}});
function tick(){$('clock').textContent=new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}
tick();setInterval(tick,10000);clearChat();react('Curious','Try stroking my head or tapping my cheek.',10000);requestAnimationFrame(frame);
api('status').then(data=>{ready=data.ready;exists=data.exists;$('engine').textContent=ready?'●  Local Qwen · 1.7B':'Scripted mode · AI unavailable';status()}).catch(()=>tell('Reopen Miri with the launcher.'));
