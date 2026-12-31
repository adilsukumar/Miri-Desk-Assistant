'use strict';
const $=id=>document.getElementById(id);
let routeModel='adil/auto',nimKey='',limitState={},nimAvailable=false,lastReadable='';
const token=document.querySelector('meta[name=session]').content;
const on=(id,fn)=>$(id).onclick=fn;
const node=(name,text,cls='')=>{let el=document.createElement(name);el.textContent=text;el.className=cls;return el};
let toast;
function tell(text){clearTimeout(toast);$('notice').textContent=text;toast=setTimeout(()=>$('notice').textContent='',6500)}
async function api(path,body={},signal){
 const audio=body instanceof Blob;
 const r=await fetch('/'+path,{method:'POST',signal,keepalive:path==='memory-settings'||path==='windows-lock'||path==='windows-release'||path==='chat-settings',headers:{'X-Miri':token,'X-Lang':$('lang').value,'Content-Type':audio?'application/octet-stream':'application/json'},body:audio?body:JSON.stringify(body)});
 if(!r.ok)throw Error(path);return r.json()
}
function tab(id){
 if(id==='vault')renderLearning();
 if(id==='chat')habitSuggestion();
 document.querySelectorAll('article').forEach(a=>a.hidden=a.id!==id);
 document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===id));
 if(id!=='chat')stopAudio();if(id==='tools')tasks({op:'view'}).catch(()=>tell('Cannot load organizer.'));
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
function pet(){if(sleep)return wake();chime();petTime=performance.now();react('Loved','Mmm. Right there, please. ♡')}
function wake(){sleep=false;if(resumeChat)restoreChat();$('rest').textContent='Sleep';react('Curious','Hi again, you.')}
on('pet',pet);on('hug',()=>{brake();react('Snuggled','A little longer like this?',5500)});
on('yay',()=>react('Delighted','Tiny parade time! ✦'));
on('rest',()=>{if(sleep)return wake();brake();if(cycle.running)changeCycle('pause');lock();sleep=true;$('rest').textContent='Wake up';react('Asleep','Z z z',Infinity)});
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
Round.bind(wc,()=>displayMode);
on('popScreen',()=>{if(!Round.open())tell('Allow the robot display window in this browser.')});
$('robotOnly').onchange=()=>{
 if($('robotOnly').checked&&!Round.connected()&&!Round.open())$('robotOnly').checked=false;
 $('feed').hidden=$('robotOnly').checked
};
setInterval(()=>{
 if($('robotOnly').checked&&!Round.connected()){
  $('robotOnly').checked=false;$('feed').hidden=false;tell('Robot window closed. Talk is visible here again.')
 }
},1000);
window.addEventListener('pagehide',()=>Round.show(''));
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
 if(displayMode&&Round.reading())return;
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
 const happy=['Delighted','Proud'].includes(mood),soft=['Loved','Snuggled','Relieved','Calm','Grateful'].includes(mood),sad=['Gentle','Reassuring','Bittersweet','Tender','Overloaded','Homesick','Compassionate'].includes(mood),busy=mood==='Thinking';
 const power=$('still').checked?0:+$('intensity').value/100;
 if(!power)t=1;
 const bounce=happy?power*Math.pow(Math.sin(t*7),2)*29:0;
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
 c.translate(0,-26+Math.sin(t*2)*5*power-bounce);
 c.rotate(power*(soft?.10:happy?Math.sin(t*7)*.11:sad?-.09:Math.sin(t*.9)*.026)+Math.cos(bot.a)*.08);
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
 const ink=sleep?'#72918c':({Tender:'#ffc2dc',Homesick:'#d5bdff',Grateful:'#ffe395',Drained:'#c4c9fa',Compassionate:'#ffcfb8',Overloaded:'#a6e0ee',Steady:'#ffc894',Proud:'#ffe19e',Reassuring:'#bdd8ff',Bittersweet:'#e4caff',Gentle:'#a8d9fa',Amazed:'#fff4b2',Sleepy:'#c9bbfd',Loved:'#ffcedc',Calm:'#b2dfef'}[mood]||'#aff9d9');
 if(ritual==='breathe'){c.strokeStyle='#badfea99';c.lineWidth=6;c.beginPath();c.arc(0,0,220+35*(1-Math.cos((Date.now()-ritualStart)*Math.PI/5000))/2,0,Math.PI*2);c.stroke()}
 for(let side of [-1,1]){
  const x=side*111+(busy?17:mood==='Playful'?look*19:Math.sin(t*.85)*5),y=busy?-49:-16;
  if(!sleep){
   c.save();c.translate(side*174,48);c.scale(1,.61);oval(c,0,0,75,75,gradient(0,0,75,[[0,soft?'#ff908c':'#f19887c9'],[1,'#fd987b00']]));c.restore()
  }
  c.shadowColor='#92f9cd';c.shadowBlur=sleep?0:17;
  if(['Sleepy','Drained'].includes(mood))arc(x,y,41,30,18,ink);else if(soft||happy)arc(x,y+18,48,-84,23,ink);
  else if(sleep||mood==='Playful'&&look===side)arc(x,y,42,22,15,ink);
  else{
   let h=5+blink*(sad?37:mood==='Amazed'?84:mood==='Steady'?34:63);oval(c,x,y,Math.min(h+20,37),h,ink);
   if(h>32)oval(c,x-8,y-h*.48,11,13,'#effff3');
   if(mood==='Steady')line(c,x-side*31,-62,x+side*28,-77,9,ink);if(sad)line(c,x-side*32,-85,x+side*24,-69,10,ink)
  }
  c.shadowBlur=0;
 }
 if(mood==='Amazed')oval(c,0,70,21,28,'#ffceb2');else if(happy||speaking)oval(c,0,69,32,happy?36:15+10*Math.sin(t*24),'#ffc7ae');
 else arc(0,55,sleep?15:33,mood==='Bittersweet'?17:sad?-12:sleep?5:36,12,sleep?ink:'#fff2da');
 if(['Grateful','Tender','Loved'].includes(mood)){
  c.save();c.translate(0,-135+power*Math.sin(t*3)*6);c.fillStyle='#ffa5b9';c.beginPath();
  c.moveTo(0,19);c.bezierCurveTo(-56,-13,-12,-36,0,-12);c.bezierCurveTo(12,-36,56,-13,0,19);c.fill();c.restore()
 }
 if(busy)for(let i=-1;i<2;i++)oval(c,i*32,146,8,8+4*Math.sin(t*6+i),'#fff3cd');
 if(happy||soft){star(-191,-113,24+6*Math.sin(t*6),'#ffc76d');star(174,-158,30+7*Math.sin(t*7),'#fff8c9')}
 c.restore();
 if(happy&&!displayMode&&power>.2){for(let i=0;i<9;i++){let a=i*2.4+t*.22;star(cx+Math.cos(a)*409,cy+Math.sin(a)*386,12+8*Math.sin(i+t*9),'#fffef0')}}
}
let last=0;
function frame(now){
 requestAnimationFrame(frame);if(now-last<31)return;
 const dt=Math.min(.065,(now-last)/1000);last=now;step(dt);
 if(now>until)react('Content','I’m here with you.',Infinity);
 draw(now/1000);Round.state(mood,!!ambient);if(displayMode&&!sleep)Round.paint(c);if(!$('motion').hidden)map()
}
// The vault lives encrypted on disk. Plaintext and passphrase exist only in the unlocked session.
let cards=[],selected=new Set(),password='',exists=false,editing=null,inactive=Date.now(),version=0;
let windowsAvailable=false,windowsEnabled=false;
function status(){
 $('resumeWindows').hidden=!!password||!windowsEnabled||!exists;
 $('enableWindows').hidden=!password||!windowsAvailable||windowsEnabled;
 $('portable').hidden=typeof password!=='object';
 $('windowsHint').hidden=!windowsEnabled;
 $('unlock').hidden=!!password;$('inside').hidden=!password;
 $('again').hidden=exists;$('again').required=!exists;
 $('openVault').textContent=exists?'Unlock':'Create vault';
 $('passNote').textContent=exists?'Forgotten passphrases cannot be recovered.':'Use a unique passphrase. There is no recovery key. To import a backup, first create an empty vault.';
 render()
}
function btn(label,fn){const b=node('button',label);b.type='button';b.onclick=fn;return b}
function resetEditor(){editing=null;correcting=false;$('editor').reset();$('save').textContent='Save card'}
function render(){
 renderLearning();
 $('cards').replaceChildren();$('picks').replaceChildren();
 const search=$('search').value.trim().toLowerCase(),filter=$('filter').value;
 const rows=cards.filter(a=>a.type!=='Feedback'&&[true,a.type==='You',a.type==='Miri',!['You','Miri'].includes(a.type),!a.enabled][$('filter').selectedIndex]&&
  (a.text+' '+a.type+' '+a.date).toLowerCase().includes(search));
 $('count').textContent=rows.length+' / '+cards.length;
 updateLedger();
 const pinned=cards.filter(a=>selected.has(a.id)&&a.enabled);
 for(const item of pinned)$('picks').append(btn('Unpin · '+item.text.slice(0,45),()=>togglePin(item)));
 if(!pinned.length)$('picks').append(node('p','Pin cards in Memory or turn on automatic search there.'));
 let rendered=0;
 function more(){
  for(const item of rows.slice(rendered,rendered+40)){
   const card=node('div','','card'),row=node('div','','row');
   card.append(node('small',item.type+' · '+item.date+(item.enabled?'':' · Excluded')));
   if(item.text.length>800){
    const view=node('details','');view.append(node('summary','Read full entry · '+item.text.length+' characters'),node('p',item.text));
    card.append(node('p',item.text.slice(0,180)+'…'),view)
   }else card.append(node('p',item.text));
   if(item.type!=='Miri'){
    row.append(btn(item.enabled?'Disable':'Enable',()=>commit(cards.map(a=>a===item?{...a,enabled:!a.enabled}:a))));
    if(item.enabled)row.append(btn(selected.has(item.id)?'Unpin':'Pin',()=>togglePin(item)));
    row.append(btn('Edit',()=>edit(item,false)),btn('Correct',()=>edit(item,true)))
   }
   row.append(btn('Delete',()=>{if(confirm('Delete this entry and clear chat? Other records and old exports are separate.'))commit(cards.filter(a=>a!==item))}));
   card.append(row);$('cards').append(card)
  }
  rendered+=40;
  if(rows.length>rendered){const b=btn('Load more',()=>{b.remove();more()});$('cards').append(b)}
 }
 more();
 if(!rows.length)$('cards').append(node('p','No matching entries.'));
}
let correcting=false,exact=false;
function togglePin(item){
 if(selected.has(item.id)){selected.delete(item.id);clearChat()}else selected.add(item.id);
 render()
}
function edit(item,correct){
 editing=item.id;correcting=correct;$('note').value=item.text;$('kind').value=correct?'Other':item.type;
 $('save').textContent=correct?'Replace & keep old disabled':'Update';$('note').focus()
}
function updateLedger(){
 $('ledger').textContent=($('journal').checked?'Archive on':'Archive off')+($('auto').checked?' · Auto recall':'');
 $('context').textContent=selected.size+' pinned · '+historyTurns.length+' turns · Review context';
}
let settingsSaved=Promise.resolve();
const memorySwitches=['journal','auto','adaptReplies','persistLearning'];
function rememberSettings(){
 if(!password)return;
 const settings=Object.fromEntries(memorySwitches.map(id=>[id,$(id).checked]));
 const auth=password,epoch=version;
 $('memoryStatus').textContent='Saving preferences…';
 settingsSaved=settingsSaved.then(()=>api('memory-settings',{password:auth,settings})).then(()=>{
  if(version===epoch)$('memoryStatus').textContent='Saved for the next unlock.'
 }).catch(()=>{
  if(version===epoch){
   $('memoryStatus').textContent='Settings only changed for this session. Check local storage and try again.';
   tell('Memory preferences could not be saved.')
  }
 })
}
function privateReset(){
 resetLearning();
 disableCloud();
 if(chatDefaults)rememberChat({target:$('cloudOn')});
 $('auto').checked=false;$('journal').checked=false;rememberSettings();selected.clear();clearChat();render()
}
$('filter').onchange=render;
$('journal').onchange=()=>{rememberSettings();updateLedger();tell($('journal').checked?'New messages and replies will be saved in the vault.':'Archiving paused. Saved entries remain.')};
$('auto').onchange=()=>{rememberSettings();if(!$('auto').checked)clearChat();render()};
on('recall',()=>{exact=!exact;$('recall').setAttribute('aria-pressed',String(exact));$('message').placeholder=exact?'Search exact memories or use "quoted phrases"…':'Message Miri…'});
async function archive(text,type,job){
 if(!password||!$('journal').checked)return;
 const item={id:job?.lm?.[type]||crypto.randomUUID(),type,text,date:new Date().toISOString(),enabled:type==='You'};
 const v=version;
 await api('append',{password,rows:[item],count:cards.length,head:cards[0]?.id||null});
 if(v===version){cards.unshift(item);render();return item.id}
}
function lock(idle=false,leaving=false){
 dismissMemoryReview();
 if(typeof password==='object')api(leaving?'windows-release':'windows-lock',{password}).catch(()=>tell('Could not confirm Windows lock. Close Miri to end the session.'));
 if(!resumeChat)resumeVoice=$('voice').value;
 resumeChat=!!chatDefaults;
 resetLearning();
 stopTrial();$('results').replaceChildren();
 $('freeKey').value='';
 $('horde').checked=false;$('blockRoute').checked=$('blockHistory').checked=false;$('blockHistory').disabled=true;$('extraRoutes').checked=false;$('extraHistory').checked=false;$('publicRoute').checked=false;$('reference').checked=false;disconnectButtons();clearNim();disableCloud();
 $('robotOnly').checked=false;$('feed').hidden=false;
 resetDevices();$('ring').checked=false;$('keepRoom').checked=false;$('pc').checked=false;$('addTask').reset();
 if(idle!==true){$('watchApps').checked=false;$('appSettings').hidden=true;resetCategory()}
 quietRoom(true);$('consent').checked=false;
 endRitual();$('journal').checked=$('auto').checked=false;$('signal').textContent='No current guess.';$('override').value='';version++;password='';cards=[];selected.clear();clearChat();resetEditor();
 $('unlock').reset();for(const id of ['search','newpass','newpass2','filepass','file','exportPass','exportAgain'])$(id).value='';
 $('review').replaceChildren();$('voice').value='';status();
 if(idle===true&&resumeChat&&!sleep)restoreChat()
}
for(const name of ['keydown','pointerdown','wheel'])document.addEventListener(name,()=>inactive=Date.now());
setInterval(()=>{if(Date.now()-inactive>=600000){lock(true);brake();inactive=Date.now();tell('Session cleared after inactivity.')}},5000);
async function commit(next,keepChat=false){
 const v=version;stop();
 try{
  const saved=await api('save',{password,cards:next,previous:cards});
  if(v!==version)return;
  cards=saved.cards;if(!keepChat){selected.clear();clearChat()}resetEditor();render();$('review').replaceChildren();
  tell(keepChat?'Memory saved.':'Vault updated. Temporary chat cleared.');return true
 }catch{tell('Could not save. Lock and reopen to check for changes.')}
}
function applyVault(pass,r){
  password=pass;cards=r.cards;exists=true;
  if(resumeChat)restoreChat();
  for(const id of memorySwitches)$(id).checked=r.settings?.[id]??['adaptReplies','persistLearning'].includes(id);
  $('memoryStatus').textContent='Changes here are remembered on this device.';
  lastReply=null;status()
}
async function openWindows(manual){
 const v=version;
 try{
  const r=await api('windows-open',{manual});
  if(v!==version||password){await api('windows-lock',{password:r.handle});return}
  applyVault(r.handle,r)
 }catch{tell('Windows could not open Memory. Check your account or use a recovery backup.')}
}
on('resumeWindows',()=>openWindows(true));
on('enableWindows',async()=>{
 if(!password||windowsEnabled||!confirm('Anyone using this signed-in Windows account can open Memory. Enable automatic unlock?'))return;
 const v=version;
 try{
  const r=await api('windows-enable',{password});
  if(v!==version)return;
  password=r.handle;windowsEnabled=true;status()
 }catch{tell('Could not enable Windows unlock. Your passphrase still works.')}
});
$('unlock').onsubmit=async e=>{
 e.preventDefault();const pass=$('password').value,v=version;
 if(!exists&&pass!==$('again').value)return tell('Passphrases differ.');
 $('unlock').reset();
 try{
  await settingsSaved;if(v!==version)return;
  const r=await api(exists?'open':'create',{password:pass});if(v!==version)return;
  applyVault(pass,r)
 }catch{tell('Unable to open. Check the passphrase or refresh the app.')}
};
$('editor').onsubmit=e=>{
 e.preventDefault();const text=$('note').value;if(!text.trim())return;
 const a={text,type:$('kind').value,date:new Date().toLocaleDateString()};
 if(correcting&&editing)return commit([{...a,id:crypto.randomUUID(),enabled:true},...cards.map(c=>c.id===editing?{...c,enabled:false}:c)]);
 commit(editing?cards.map(c=>c.id===editing?{...c,...a}:c):[{...a,id:crypto.randomUUID(),enabled:true},...cards])
};
on('cancelEdit',resetEditor);on('lock',lock);$('search').oninput=render;
on('private',privateReset);
on('backup',async()=>{
 try{
  const backupPassword=$('exportPass').value;
  if(typeof password==='object'&&(backupPassword.length<10||backupPassword!==$('exportAgain').value))return tell('Use matching backup passphrases of at least 10 characters.');
  $('exportPass').value=$('exportAgain').value='';
  const {data}=await api('backup',{password,backupPassword});
  const a=node('a','');a.download='Miri-'+Date.now()+'.miri';a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))]));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }catch{tell('Export failed.')}
});
on('preview',async()=>{
 const f=$('file').files[0],v=version;if(!f||f.size>33000000)return tell('Choose a .miri backup under 33 MB.');
 $('review').replaceChildren();
 try{
  const bytes=new Uint8Array(await f.arrayBuffer());
  let str='';for(const n of bytes)str+=String.fromCharCode(n);
  const r=await api('preview',{password:$('filepass').value,data:btoa(str)});
  if(v!==version)return;
  for(const a of r.cards)$('review').append(node('p',a.type+' · '+a.date+' · '+a.text));
  $('review').append(btn('Replace with '+r.cards.length+' cards',()=>{if(confirm('Replace every current memory?'))commit(r.cards)}))
 }catch{tell('Incorrect password or invalid backup.')}finally{$('filepass').value=''}
});
on('rotate',async()=>{
 const next=$('newpass').value;if(next.length<10||next!==$('newpass2').value)return tell('Use matching passphrases of at least 10 characters.');
 try{await api('change',{password,next});windowsEnabled=false;password='';lock();tell('Passphrase changed.')}catch{tell('Change failed.')}
});
on('erase',async()=>{
 if(prompt('Type ERASE to permanently delete the local vault. Exported copies will remain.')!=='ERASE')return;
 try{await api('erase',{password});windowsEnabled=false;password='';exists=false;lock();tell('Local vault removed.')}catch{tell('Erase failed.')}
});

// Voice is opt-in. Browser speech recognition and network voices are never used.
let recording=null,speaking=false,voices=[],listenId=0,request=null,historyTurns=[],ready=false;
// Tools receive parsed commands only. The LLM never gets a command channel.
let todo=[],controlKey='',enabled=[],expiry=0,seenDue=new Set(),tasksReady=false,remoteEpoch=0,pendingTool=null;
const when=d=>new Date(d).toLocaleString([],{dateStyle:'medium',timeStyle:'short'});
const deviceName={laptop:'MotoBook 60',phone:'Infinix Note 50s',tablet:'Moto Pad 60 Neo'};
async function tasks(payload){
 const data=await api('tasks',payload);todo=data.rows;tasksReady=true;renderTasks();return todo
}
function renderTasks(){
 const groups=[...new Set(todo.map(r=>r.group))];
 const choice=$('group').value;
 $('group').replaceChildren(new Option('All lists',''),...groups.map(g=>new Option(g,g)));
 if(groups.includes(choice))$('group').value=choice;
 $('taskRows').replaceChildren();
 const rows=todo.filter(a=>(!$('group').value||a.group===$('group').value)&&($('completed').checked||!a.done)).sort((a,b)=>(a.due||Infinity)-(b.due||Infinity));
 for(const a of rows){
  const div=node('div','','task'),row=node('div','','row');
  div.append(node('small',a.group+(a.due?' · '+when(a.due):'')+(a.done?' · Done':'')),node('p',a.name));
  const act=(op,extra={})=>tasks({op,id:a.id,...extra}).catch(()=>tell('Could not update that item. Check the date and reopen Tools.'));
  row.append(btn(a.done?'Reopen':'Done',()=>act(a.done?'reopen':'complete')));
  if(!a.done){
   if(a.due)row.append(btn('+10 min',()=>act('snooze')));
   const date=node('input','');date.type='datetime-local';date.hidden=true;
   const apply=btn('Save time',()=>{const due=new Date(date.value).getTime();if(!(due>Date.now()))return tell('Choose a future time.');act('reschedule',{due})});apply.hidden=true;
   row.append(btn('Set time',()=>{date.hidden=apply.hidden=!date.hidden}),date,apply)
  }
  row.append(btn('Delete',()=>{if(confirm('Delete this item?'))act('delete')}));
  div.append(row);$('taskRows').append(div)
 }
 if(!rows.length)$('taskRows').append(node('p','No items here yet.'));
 dueCheck()
}
function dueCheck(){
 if(!tasksReady)return;
 const overdue=todo.filter(a=>!a.done&&a.due&&a.due<=Date.now());
 $('dueBadge').hidden=!overdue.length||sleep;
 $('dueBadge').textContent=overdue.length+' due';
 for(const item of overdue){
  const key=item.id+'_'+item.due;
  if(seenDue.has(key))continue;
  seenDue.add(key);
  if(!sleep&&$('ring').checked&&!speaking&&!request&&!recording&&!ambient)say('Reminder due. Check Tools.',true)
 }
}
on('dueBadge',()=>{tab('tools');$('group').value='';renderTasks();$('taskRows').scrollIntoView({block:'center'})});
$('group').onchange=$('completed').onchange=renderTasks;
$('addTask').onsubmit=async e=>{
 e.preventDefault();
 const due=$('taskTime').value?new Date($('taskTime').value).getTime():null;
 if(due!==null&&!(due>Date.now()))return tell('Choose a future date and time.');
 try{
  $('group').value='';
  await tasks({op:'add',name:$('taskName').value,group:$('taskGroup').value,due});
  $('taskName').value='';$('taskTime').value='';tell('Saved on this computer.')
 }catch{tell('Item not saved. Check your Windows account and time.')}
};
tasks({op:'view'}).catch(()=>tell('Could not open the Windows organizer.'));
setInterval(dueCheck,1000);
function resetDevices(){
 const active=controlKey;
 remoteEpoch++;controlKey='';enabled=[];expiry=0;
 $('linkState').textContent='Controls off';
 if(active)api('devices',{op:'off',session:active}).catch(()=>{});
}
on('scan',async()=>{
 resetDevices();
 try{
  const {devices}=await api('devices',{op:'scan'});
  for(const k of ['phone','tablet'])$(k).replaceChildren(new Option('Disconnected',''),...devices.map(a=>new Option(a.name,a.id)));
  $('scanHint').textContent=devices.length?'Match each model and serial suffix. Use a different device for each slot.':'No authorized devices found. Check USB debugging and the Android approval prompt.'
 }catch{tell('Android device discovery failed. Check Platform Tools.')}
});
on('enableDevices',async()=>{
 const epoch=++remoteEpoch;
 try{
  const r=await api('devices',{op:'enable',pc:$('pc').checked,phone:$('phone').value,tablet:$('tablet').value});
  if(epoch!==remoteEpoch){await api('devices',{op:'off',session:r.session});return}
  controlKey=r.session;enabled=r.targets;expiry=Date.now()+600000;
  $('target').value=enabled[0];showRemote();$('linkState').textContent='Enabled for 10 minutes · '+enabled.map(t=>deviceName[t]).join(', ')
 }catch{tell('Select at least one device and check the connection.')}
});
for(const id of ['phone','tablet','pc'])$(id).onchange=resetDevices;
on('disableDevices',resetDevices);
setInterval(()=>{if(controlKey&&Date.now()>=expiry)resetDevices()},1000);
async function remote(target,action){
 if(!enabled.includes(target)||Date.now()>=expiry)return 'Controls are off for '+deviceName[target]+'. Enable it in Tools first.';
 if(!confirm('Send “'+Actions.labels[action]+'” to '+deviceName[target]+'?'))return 'Cancelled. Nothing sent.';
 try{await api('devices',{op:'run',session:controlKey,target,action});return 'Sent '+Actions.labels[action]+' to '+deviceName[target]+'.'}
 catch{return 'No confirmation from '+deviceName[target]+'. Check the connection or enable controls again.'}
}
function showRemote(){
 const target=$('target').value;
 $('remote').replaceChildren();
 for(const [action,label] of Object.entries(Actions.labels)){
  if(target==='laptop'?['back','home','wake','mirror'].includes(action):['calculator','notepad'].includes(action))continue;
  $('remote').append(btn(label,async()=>tell(await remote(target,action))))
 }
}
$('target').onchange=showRemote;showRemote();
async function perform(a){
 if(a.op==='reschedule'){
  const rows=await tasks(a),item=rows.find(r=>r.id===a.id);
  return 'Reminder set for '+when(a.due)+' · '+item.name
 }
 if(a.op==='volume'){
  setVolume(a.value??Math.max(0,Math.min(100,+$('volume').value+a.step)));
  return 'My volume is '+$('volume').value+'%.'
 }
 if(a.op==='device')return remote(a.target,a.action);
 if(a.reply)return a.reply;
 if(a.op==='add'){
  const saved=await tasks(a);
  const item=saved.find(r=>!r.done&&r.name===a.name&&r.group===a.group&&r.due===a.due);
  if(!a.due&&item)pendingTool={listId:item.id,time:Date.now()};
  return a.due?'I’ll remind you on '+when(a.due)+' · '+a.name:'On your '+a.group+' list · '+a.name
 }
 const rows=(await tasks({op:'view'})).filter(r=>!r.done);
 if(a.op==='brief'){
  const end=new Date();end.setHours(23,59,59,999);
  const upcoming=rows.filter(r=>r.due&&r.due<=end).sort((a,b)=>a.due-b.due);
  return [new Date().toLocaleDateString(undefined,{dateStyle:'full'}),upcoming.length+' due today or earlier · '+rows.filter(r=>!r.due).length+' unscheduled',...upcoming.map(r=>when(r.due)+' · '+r.name),cycle.label()+(cycle.phase==='idle'?' idle':'')].join('\n')
 }
 if(a.op==='groups')return [...new Set(rows.map(r=>r.group))].join(', ')||'No open lists.';
 const list=rows.filter(r=>a.group==='Reminders'?r.due:r.group.toLowerCase()===a.group.toLowerCase()).sort((x,y)=>(x.due||Infinity)-(y.due||Infinity));
 return list.length?list.map(r=>r.name+(r.due?' · '+when(r.due):'')).join('\n'):'No open items on '+a.group+'.'
}
let speechVersion=0,voiceChosen=false,lastVolume=65,cloudVersion=0;
function setVolume(n){
 if(voiceGain)voiceGain.gain.value=n/100;
 $('volume').value=$('quickVolume').value=n;
 $('volumeOut').value=$('quickLevel').value=n+'%';
 $('quickMute').textContent=$('muteSpeech').textContent=n?'Mute':'Unmute';
 if(n)lastVolume=n;else stopSpeech()
}
let queuedSpeech=0;
let neural=false,audioContext=null,voiceGain=null,soundSource=null,voiceFetch=null,playlist=[],pumping=false;
const presets=[['af_heart','Heart · warm'],['af_bella','Bella · bright'],['af_sky','Sky · gentle'],['bf_emma','Emma · British']];
function unlockAudio(){
 if(!neural)return;
 if(!audioContext){
  audioContext=new AudioContext();voiceGain=audioContext.createGain();
  duckGain=audioContext.createGain();voiceGain.connect(duckGain);duckGain.connect(audioContext.destination)
 }
 if(audioContext.state==='suspended')audioContext.resume().catch(()=>{})
}
for(const gesture of ['pointerdown','keydown'])document.addEventListener(gesture,unlockAudio);
let playing=Promise.resolve();
async function pump(){
 if(pumping)return;
 pumping=true;
 try{
  while(playlist.length){
   const item=playlist.shift();
   const {epoch,queue,part,voice,rate,pitch}=item;
   if(epoch!==speechVersion)continue;
   try{
    voiceFetch=new AbortController();
    const r=await fetch('/voice',{method:'POST',signal:voiceFetch.signal,
     headers:{'X-Miri':token,'Content-Type':'application/json'},body:JSON.stringify({text:part,voice,rate})});
    if(!r.ok)throw Error();
    unlockAudio();
    const buffer=await audioContext.decodeAudioData(await r.arrayBuffer());
    await playing;
    if(epoch!==speechVersion)continue;
    if(audioContext.state==='suspended')await audioContext.resume();
    if(epoch!==speechVersion)continue;
    if(audioContext.state!=='running')throw Error();
    const src=audioContext.createBufferSource();soundSource=src;src.buffer=buffer;
    src.playbackRate.value=pitch;src.connect(voiceGain);
    voiceGain.gain.value=+$('volume').value/100;
    const ended=new Promise(done=>src.onended=done);
    lastPlayed=part;lastPlayedAt=performance.now();src.start();item.started=true;
    playing=ended.then(()=>{
     lastPlayedAt=performance.now();src.disconnect();if(soundSource===src)soundSource=null;
     if(epoch===speechVersion)speaking=--queuedSpeech>0
    });
    queue?.started();
   }catch{
    if(epoch!==speechVersion||item.started)continue;
    // Retry only the local synthesis request. Never repeat a provider call or a playing clip.
    if(!item.retried&&!voiceFetch?.signal.aborted){
     item.retried=true;playlist.unshift(item);continue
    }
    if(epoch===speechVersion){speaking=--queuedSpeech>0;tell('Voice unavailable. Try Test voice or select a Windows voice.')}
   }
  }
 }finally{pumping=false}
}
function stopSpeech(){
 playlist=[];voiceFetch?.abort();
 if(soundSource){try{soundSource.stop()}catch{}}
 queuedSpeech=0;
 speechVersion++;window.speechSynthesis?.cancel();speaking=false;
}
for(const id of ['quickVolume','volume'])$(id).oninput=()=>setVolume(+$(id).value);
function robotButton(command){
 if(command==='MUTE'){
  if(+$('volume').value)return setVolume(0);
  setVolume(lastVolume);command='READ'
 }
 if(command==='READ'&&lastReadable&&!request&&+$('volume').value)say(lastReadable,true)
}
for(const id of ['quickMute','muteSpeech'])on(id,()=>robotButton('MUTE'));
window.addEventListener('keydown',e=>{
 if(!e.repeat&&['F8','F9'].includes(e.key)){
  e.preventDefault();robotButton(e.key==='F8'?'MUTE':'READ')
 }
});
let buttonReader=null;
function disconnectButtons(){lastReadable='';buttonReader?.cancel().catch(()=>{})}
window.addEventListener('pagehide',disconnectButtons);
on('connectButtons',async()=>{
 if(buttonReader){await buttonReader.cancel();return}
 if(!navigator.serial)return tell('USB buttons need Edge or Chrome. F8 and F9 also work.');
 const button=$('connectButtons');
 button.disabled=true;
 let port;
 try{
  port=await navigator.serial.requestPort();
  await port.open({baudRate:115200});
  buttonReader=port.readable.getReader();
  button.textContent='Disconnect buttons';button.disabled=false;
  const decoder=new TextDecoder();
  let buffer='',last=0;
  while(true){
   const {done,value}=await buttonReader.read();
   if(done)break;
   const lines=(buffer+decoder.decode(value,{stream:true})).split('\n');
   buffer=lines.pop();if(buffer.length>32)buffer='!';
   for(const line of lines){
    const key=line.trim();
    if(['MUTE','READ'].includes(key)&&Date.now()-last>220){last=Date.now();robotButton(key)}
   }
  }
 }catch{tell('USB buttons disconnected. F8 and F9 still work.')}
 finally{
  buttonReader?.releaseLock();buttonReader=null;
  if(port)await port.close().catch(()=>{});
  button.textContent='Connect robot buttons';button.disabled=false
 }
});
for(const id of ['pitch','rate'])$(id).oninput=()=>$(id+'Out').value=$(id).value+'×';
on('silence',stopSpeech);
on('previewSpeech',()=>$('testVoice').click());
on('handsFree',()=>{tab('room');$('roomStart').scrollIntoView({block:'center'})});
function listVoices(){
 const chosen=$('voice').value;
 voices=window.speechSynthesis?.getVoices().filter(v=>v.localService)||[];
 $('voice').replaceChildren(new Option('Voice off',''),...(neural?presets.map(([id,name])=>new Option(name,id)):[]),...voices.map(v=>new Option(v.name,v.voiceURI)));
 if(neural&&(!voiceChosen||presets.some(([id])=>id===chosen))){
  $('voice').value=voiceChosen?chosen:presets[0][0];return
 }
 const initial=voices.find(v=>/Zira/.test(v.name))||voices.find(v=>v.lang.startsWith('en'))||voices[0];
 if(voices.some(v=>v.voiceURI===chosen))$('voice').value=chosen;
 else if(initial&&!voiceChosen)$('voice').value=initial.voiceURI
}
function say(text,force=false,queue=null){
 if(!text||sleep)return;
 if(!force&&$('shortVoice').checked){
  text=text.split(/\n/)[0].trim();
  if(text.length>340)text=text.slice(0,300).replace(/\s+\S*$/,'')+'… See the screen for more.'
 }
 const voice=voices.find(v=>v.voiceURI===$('voice').value);
 const natural=neural&&presets.some(([id])=>id===$('voice').value);
 if((!natural&&!voice)||!+$('volume').value)return;
 if(!queue)stopSpeech();
 const epoch=speechVersion;
 if(queue&&queue.epoch!==epoch)return;
 const clean=text.replace(/[*#]/g,'').replace(/\s+/g,' ').trim();
 const parts=clean.match(/.{1,180}(?:\s+|$)|.{1,180}/gu)||[];
 if(natural){
  const pace=['Gentle','Calm','Reassuring'].includes(mood)?.94:['Delighted','Proud'].includes(mood)?1.03:1;
  const segments=(clean.startsWith('Hey, you. Tell me one tiny thing')?[clean]:clean.split(/(?<=[.!?])\s+(?=[A-Z“])/u)).flatMap(line=>{
   // Start long reference sentences at a phrase boundary while the rest synthesizes.
   if(line.length>125){
    const phrase=line.match(/^(.{24,57}?)\s+((?:by|through|that|in|when|which|where|from|with|for|into|to)\s+.+)$/iu);
    if(phrase)return [phrase[1],phrase[2]]
   }
   const clause=line.match(/^(.{14,60}?[,:;])\s+(.{16,})$/u);
   return clause&&line.length>65?[clause[1],clause[2]]:[line]
  }).flatMap(line=>line.match(/.{1,160}(?:\s+|$)|.{1,160}/gu)||[]);
  for(const part of segments){
   if(!/[\p{L}\p{N}]/u.test(part))continue;
   queuedSpeech++;speaking=true;
   playlist.push({part,queue,epoch,voice:$('voice').value,rate:+$('rate').value*pace,pitch:+$('pitch').value})
  }
  pump();return
 }
 for(const part of parts){
  const u=new SpeechSynthesisUtterance(part);u.voice=voice;u.lang=voice.lang;
  u.volume=+$('volume').value/100;u.rate=+$('rate').value;u.pitch=+$('pitch').value;
  queuedSpeech++;speaking=true;
  u.onstart=()=>{if(epoch===speechVersion)queue?.started()};
  u.onend=()=>{if(epoch===speechVersion)speaking=--queuedSpeech>0};
  u.onerror=()=>{if(epoch===speechVersion){speaking=--queuedSpeech>0;tell('Voice playback unavailable. Try another installed voice.')}};
  speechSynthesis.speak(u)
 }
}
if(window.speechSynthesis){speechSynthesis.onvoiceschanged=listVoices;listVoices()}
on('testVoice',()=>{if(!$('voice').value)return tell('Choose an installed local voice first.');say('Hey, you. Tell me one tiny thing that made you smile today.')});
$('voice').onchange=()=>{voiceChosen=true;stopSpeech()};
function stopAudio(){
 listenId++;stopSpeech();
 if(mood==='Listening')react('Content','Recording stopped.',1500);
 if(recording){if(recording.state!=='inactive')recording.stop();recording=null}
 $('mic').textContent='Record';$('mic').disabled=false
}
function stop(){
 if(roomNode){discardHearing++;lowerVoice(false);roomNode.port.postMessage({reset:true});roomStatus('Listening · say “Miri”')}
 stopAudio();request?.abort();request=null;$('go').disabled=false;$('pending').textContent='';
 react('Content','Right here.',1200)
}
on('stop',stop);
on('mic',async()=>{
 if(ambient)return tell('Stop the room microphone before recording a message.');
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
    if(res.text)$('message').value=($('message').value+' '+res.text).trim();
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
window.addEventListener('pagehide',()=>{brake();lock(false,true)});
function bubble(text,mine=false,refs=[],extended=false){
 $('feed').querySelector('.welcome')?.remove();
 if(!mine){lastReadable=text;if(extended)Round.extend(text);else Round.show(text)}
 const b=node('div',text,'bubble'+(mine?' mine':''));
 if(!mine){const play=btn('Read aloud',()=>say(text,true));play.className='mini';b.append(play)}
 if(mine)b.append(btn('Save memory',()=>{
  tab('vault');
  if(!password)return tell('Unlock or create a vault, then return to Talk and choose Save memory again.');
  resetEditor();$('note').value=text;$('note').focus()
 }));
 if(b.lastChild?.tagName==='BUTTON')b.lastChild.className='mini';
 if(refs.length){const info=node('details','');info.append(node('summary','Sources · '+refs.length));refs.forEach(f=>info.append(node('p',f)));b.append(info)}
 $('feed').append(b);$('feed').scrollTop=$('feed').scrollHeight
}
const checkIn=Dialogue.support();
function checkLabel(){$('checkIn').textContent=checkIn.active?'End check-in':'Talk it through'}
on('checkIn',()=>{
 if(request||exact||$('mode').value==='strict')return tell('Finish this turn and exit records mode first.');
 if(sleep)wake();
 const line=checkIn.active?checkIn.next('end check-in'):checkIn.start();
 checkLabel();bubble(line);say(line);$('message').focus()
});
let temporaryLessons=[],writingLesson=false,lastReply=null;
$('adaptReplies').onchange=()=>{rememberSettings();lastReply=null;renderLearning()};
async function learnReaction(plan,job){
 if(request!==job||!$('adaptReplies').checked||!plan.changes?.length)return;
 const changes=plan.changes;
 if(plan.keep&&password&&$('persistLearning').checked){
  const v=version;
  try{
   const result=await api('save',{password,cards:Mind.learning.merge(cards,changes),previous:cards});
   if(v!==version)return;
   cards=result.cards;
   temporaryLessons=Mind.learning.merge(temporaryLessons,changes).slice(changes.length);
   renderLearning();return
  }catch{
   if(v!==version)return;
   tell('Could only keep this preference in this chat. Check the vault.')
  }
 }
 if(request===job){temporaryLessons=Mind.learning.merge(temporaryLessons,changes);renderLearning()}
}
function resetLearning(){
 lastReply=null;
 $('habitHints').checked=false;
 temporaryLessons=[];$('persistLearning').checked=false;
 $('patterns').replaceChildren();$('patternPanel').open=false
}
function reviewExamples(){
 const box=$('lmRows');box.replaceChildren();
 const on=$('adaptReplies').checked;
 const recent=$('recent').checked?historyTurns.map(h=>({id:h.id,text:h.content,type:h.role==='user'?'You':'Miri',enabled:true})).reverse():[];
 const saved=password&&$('persistLearning').checked?cards:[];
 const items=on?Mind.learning.candidates([...recent,...saved]):[];
 $('lmCount').textContent=on?Mind.learning.continuity(sourceRows()).count+' searchable chat turns · '+items.length+' training candidates · review before exporting':'Learning paused';
 $('lmExport').disabled=!items.length;
 if(!$('lmReview').open)return;
 function page(offset){
  for(const item of items.slice(offset,offset+20)){
   const row=node('div','','task'),check=node('input',''),label=node('label',item.signal+' · verified for training');
   check.type='checkbox';label.prepend(check);row.append(label);
   for(const key of ['question','answer']){
    const edit=node('textarea','');edit.value=item[key];edit.maxLength=4000;
    edit.setAttribute('aria-label','Training '+key);edit.oninput=()=>{check.checked=false};row.append(edit)
   }
   box.append(row)
  }
  if(offset+20<items.length){
   const next=btn('More examples',()=>{next.remove();page(offset+20)});box.append(next)
  }
 }
 page(0)
}
$('lmReview').ontoggle=reviewExamples;
on('lmExport',()=>{
 if(!$('adaptReplies').checked)return;
 const lines=[];
 for(const check of $('lmRows').querySelectorAll('input:checked')){
  const [question,answer]=[...check.closest('.task').querySelectorAll('textarea')].map(e=>e.value.trim());
  if(!question||!answer||/<\|/.test(question+answer))return tell('Check empty fields or special tokens.');
  lines.push(JSON.stringify({question,answer,approved:true}))
 }
 if(!lines.length)return tell('Select a verified example first.');
 const link=node('a','');link.download='MiriLM-reviewed.jsonl';
 link.href=URL.createObjectURL(new Blob([lines.join('\n')+'\n'],{type:'application/x-ndjson'}));
 link.click();setTimeout(()=>URL.revokeObjectURL(link.href),10000)
});
function renderLearning(){
 reviewExamples();
 habitSuggestion();
 const box=$('lessons');box.replaceChildren();
 $('persistLearning').disabled=!password;
 const saved=cards.filter(r=>r.type==='Feedback');
 const active=[...temporaryLessons,...saved];
 if(active.length){
  for(const [topic,sample] of [['Support','I feel overwhelmed'],['Learning','Explain this'],['Planning','Plan tomorrow'],['Celebration','I passed'],['Conversation','Hello']]){
   const outcome=Mind.learning.profile($('persistLearning').checked?active:temporaryLessons,{tone:'warm',style:'auto',depth:'adaptive'},sample);
   if(outcome.signals.length)box.append(node('p',topic+' · '+outcome.signals.join(', ')))
  }
 }
 if(!active.length)box.append(node('p','No preferences yet. You can react naturally, like “too long” or “I just wanted to vent.”'));
 function more(offset){
 for(const item of active.slice(offset,offset+20)){
  const persisted=saved.includes(item);
  const row=node('div','','task');
  row.append(node('small',persisted?($('persistLearning').checked?'Vault':'Vault · paused'):'This chat'),node('p',item.text));
  const choices=node('select','');
  choices.setAttribute('aria-label','Change feedback');
  const [scope,label,...suffix]=item.text.split(' · ');
  for(const name of Object.keys(Mind.learning.options))choices.add(new Option(name,name,false,name===label));
  row.append(choices,btn('Update',()=>changeLesson(item,persisted,[scope,choices.value,...suffix].join(' · '))),
   btn('Forget',()=>changeLesson(item,persisted,null)));
  if(!persisted&&password)row.append(btn('Save in vault',async()=>{
   if(await changeLesson(null,true,item.text)){
    temporaryLessons=temporaryLessons.filter(r=>r!==item);renderLearning()
   }
  }));
  box.append(row)
 }
 if(offset+20<active.length){
  const next=btn('More feedback',()=>{next.remove();more(offset+20)});box.append(next)
 }
 }
 more(0);
 if(active.length)box.append(btn('Forget all feedback',async()=>{
  if(!confirm('Delete all feedback in this chat and unlocked vault? Original conversations and backups remain.'))return;
  if(saved.length&&!await changeLesson(null,true,null))return;
  temporaryLessons=[];renderLearning()
 }));
 $('patterns').replaceChildren();
 if($('patternPanel').open)renderPatterns()
}
function renderPatterns(){
 const box=$('patterns');box.replaceChildren();
 if(!$('patternPanel').open)return;
 const groups=Mind.learning.trends(sourceRows());
 if(!groups.length)box.append(node('p','No matching cues in the available messages.'));
 for(const {key,examples} of groups){
  const d=node('details','');
  d.append(node('summary',key+' · '+examples.length+' day(s)'+(examples.length>=3?' · recurring':'')));
  for(const r of examples.slice(0,10))d.append(node('p',new Date(r.date).toLocaleString()+' · '+r.text));
  if(examples.length>=3){
   const scope=key.startsWith('Focus')?'Planning':key.startsWith('Small wins')?'Celebration':'Support';
   d.append(btn('Choose a response for '+scope,()=>d.append(teachControls('',[],scope))))
  }
  box.append(d)
 }
}
$('patternPanel').ontoggle=renderPatterns;
$('persistLearning').onchange=()=>{rememberSettings();lastReply=null;renderLearning()};
function habitSuggestion(){
 $('habitHint')?.remove();
 if(!$('habitHints').checked)return;
 const hour=new Date().getHours(),period=hour<5||hour>=22?'late night':hour<12?'morning':hour<17?'afternoon':'evening';
 const match=Mind.learning.trends(sourceRows()).find(g=>g.examples.length>=3&&g.key.endsWith(' · '+period));
 if(!match)return;
 const focus=match.key.startsWith('Focus'),win=match.key.startsWith('Small wins');
 const hint=btn(focus?'Start focus?':win?'Share a win?':'Check in?',()=>{
  if(focus)changeCycle('start');
  else if(win){$('message').value='I’m proud of ';$('message').focus()}
  else if(!checkIn.active)$('checkIn').click();
  hint.remove()
 });
 hint.id='habitHint';hint.title=match.key+' on '+match.examples.length+' days. Review in Memory.';
 $('quick').append(hint)
}
$('habitHints').onchange=habitSuggestion;
async function changeLesson(item,persisted,text){
 if(writingLesson||request){tell('Please wait for the current turn to finish.');return false}
 const entry={id:item?.id||crypto.randomUUID(),type:'Feedback',text,enabled:true,date:new Date().toISOString()};
 if(!persisted){
  temporaryLessons=temporaryLessons.filter(r=>r!==item);
  if(text)temporaryLessons.unshift(entry)
 }else{
  if(!password)return false;
  const v=version;writingLesson=true;
  try{
   const next=item?cards.filter(r=>r!==item):text?[...cards]:cards.filter(r=>r.type!=='Feedback');
   if(text)next.unshift(entry);
   const result=await api('save',{password,cards:next,previous:cards});
   if(v!==version)return false;
   cards=result.cards
  }catch{tell('Feedback was not saved. Reopen the vault to check for changes.');return false}
  finally{writingLesson=false}
 }
 renderLearning();return true
}
function teachControls(text,signals,area=Mind.learning.situation(text),reply=null){
 const menu=node('details',''),choice=node('select',''),scope=node('select','');
 menu.append(node('summary','Teach Miri · '+area+(signals.length?' · '+signals.join(', '):'')));
 scope.setAttribute('aria-label','Apply feedback to');choice.setAttribute('aria-label','Reply preference');
 scope.add(new Option('For '+area.toLowerCase(),area));scope.add(new Option('For all replies','All'));
 for(const name of Object.keys(Mind.learning.options))choice.add(new Option(name,name));
 const result=node('p','');
 const apply=btn('Apply',async()=>{
  const keep=!!password&&$('persistLearning').checked;
  if(await changeLesson(null,keep,scope.value+' · '+choice.value)){
   result.textContent=(keep?'Saved in the vault.':'Applied for this chat.')+' Review in Memory.';
   apply.disabled=true
  }
 });
 menu.append(scope,choice,apply);
 if(reply){
  const worked=btn('This helped',async()=>{
   const keep=!!password&&$('persistLearning').checked;
   const label=reply.style==='listen'?'Just listen':reply.style==='help'?'Give practical steps':
    reply.style==='play'?'Keep it playful':reply.details?'More detail':'Keep it short';
   if(await changeLesson(null,keep,scope.value+' · '+label)){
    result.textContent='Reinforced “'+label+'” '+(keep?'in Memory.':'for this chat.');
    worked.disabled=true;apply.disabled=true
   }
  });
  menu.append(worked);
  apply.addEventListener('click',()=>{worked.disabled=true})
 }
 menu.append(result);return menu
}
const factAnswers=new Map();
function clearChat(){
 factAnswers.clear();
 lastReadable='';
 lastReply=null;
 temporaryLessons=[];
 checkIn.reset();checkLabel();
 previousCue="";dayIndex=0;pendingTool=null;
 stop();Round.show('');historyTurns=[];updateLedger();$('feed').replaceChildren();$('message').value='';
 $('signal').textContent='No current guess.';
 reviewContext();renderLearning();
 const intro=node('div','','welcome');
 intro.append(node('small','A MOMENT FOR YOU'),node('h2','How’s your day going?'),
 node('p','Type normally. For hands-free replies, start with “Miri”.'));
 for(const [label,value] of [['Share a little win','I finally '],['Make a plan','help me plan '],['Remember something','my favorite ']]){
  intro.append(btn(label,()=>{$('message').value='Miri, '+value;$('message').focus()}))
 }
 $('feed').append(intro);
 Round.show('')
}
function reviewContext(){
 const panel=$('historyReview');panel.replaceChildren();
 if(!$('recent').checked)return;
 panel.textContent='All user statements in this session are searchable. Generated replies use a bounded context. Exact recall bypasses generation.';
 updateLedger()
}
$('recent').onchange=()=>{lastReply=null;stop();Round.show('');historyTurns=[];updateLedger();reviewContext();renderLearning();tell('Previous turns removed from future prompts.')};
on('clear',clearChat);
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
 return (lines[name]||lines.Curious)[Math.floor(Math.random()*2)]
}
$('message').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('send').requestSubmit()}};
let ritual='',ritualStart=0,ritualTimer=null,contextAudio=null;
function endRitual(){
 if(ritual)react('Content','Here with you.',1500);
 ritual='';clearInterval(ritualTimer);$('ritualText').textContent=''
}
function startRitual(mode){
 if(sleep)wake();endRitual();brake();ritual=mode;ritualStart=Date.now();
 function tick(){
  const elapsed=Math.floor((Date.now()-ritualStart)/1000),left=(mode==='focus'?1500:60)-elapsed;
  if(left<=0){endRitual();react('Proud','We did it. Time for a little stretch.',7000);return}
  const prompt=(mode==='focus'?'Focus with me':elapsed%10<5?'Breathe in gently':'Breathe out slowly')+' · '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0');
  $('ritualText').textContent=prompt;react('Calm',prompt,2000)
 }
 tick();ritualTimer=setInterval(tick,1000)
}
on('breathe',()=>startRitual('breathe'));on('endRitual',endRitual);
function chime(){
 if(!$('chime').checked||ambient||recording||performance.now()-petTime<1200)return;
 contextAudio??=new AudioContext();
 for(const [n,hz] of [523,659].entries()){
  const o=contextAudio.createOscillator(),g=contextAudio.createGain(),t=contextAudio.currentTime+.1*n;
  o.frequency.value=hz;g.gain.setValueAtTime(.025,t);g.gain.exponentialRampToValueAtTime(.0001,t+.28);
  o.connect(g).connect(contextAudio.destination);o.start(t);o.stop(t+.29)
 }
}
Object.entries(Routine.lines).forEach(([key,values])=>Mind.moods[key]=values.slice(0,2));
const cycle=new Routine.Cycle();
let category='',since=0,lastSample=0,checking=false,appEpoch=0,previousCue='',lastPep=-Infinity,nightOffered='',dayIndex=0;
const hour=()=>new Date().getHours();
function language(){return $('replyLang').value==='auto'?$('lang').value:$('replyLang').value}
function coach(){return Routine.coach(language(),hour())}
function resetCategory(){category='';since=lastSample=0;appEpoch++;$('activeClass').textContent=''}
function minutes(id,fallback){const n=$(id);return n.value&&n.checkValidity()?Number(n.value):fallback}
function config(){return {focus:minutes('workMin',25),break:minutes('shortMin',5),long:minutes('longMin',15),repeat:$('repeat').checked}}
function paintTimer(){
 const active=cycle.phase!=='idle';
 $('timerLabel').textContent=cycle.label();$('cycle').classList.toggle('activeTimer',active);
 $('runCycle').textContent=cycle.running?'Pause':active?'Resume':'Start';
 $('stopCycle').hidden=!active;$('pauseCycle').disabled=!cycle.running;$('resetCycle').disabled=!active;
 $('focus').disabled=cycle.running;$('focus').textContent=active?'Resume':'Start focus';
 $('cycleWhy').textContent=cycle.why+' · '+cycle.rounds+' completed';
 document.title=active?cycle.label()+' · Miri':'Miri • Companion & focus';
}
function cue(line,emotion='Calm',speak=true){
 if(sleep)return;
 react(emotion,line,10000);
 // Routine events never initiate speech.
}
function changeCycle(action,why='manual'){
 const now=Date.now();if(sleep)wake();
 cycle.tick(now);
 if(action==='end'){cycle.reset();resetCategory();if($('watchApps').checked){$('watchApps').checked=false;$('appSettings').hidden=true}paintTimer();return 'Timer off. App detection is off.'}
 if(action==='status')return cycle.phase==='idle'?'No timer is running.':cycle.label()+' · '+cycle.rounds+' completed.';
 if(action==='pause'){
  if(!cycle.running)return cycle.phase==='idle'?'No timer is running.':cycle.label();
  cycle.pause(now,why)
 }else{
  if(action==='resume'&&cycle.phase==='idle')return 'There isn’t a paused timer. Say “start focus” when you’re ready.';
  if(cycle.running)return cycle.label()+' is already running.';
  cycle.start(config(),now,why==='app'?'Work app stayed active.':why==='text'?'You said you were working.':'Started by you.');
  brake()
 }
 paintTimer();return cycle.label()+' · '+cycle.why
}
function checkActivity(kind,now){
 if(!['work','rest'].includes(kind)){category='';since=0;return}
 if(kind!==category||now-lastSample>30000){category=kind;since=now}
 lastSample=now;
 const elapsed=now-since;
 if(kind==='work'&&elapsed>=120000&&(cycle.phase==='idle'||cycle.pausedBy==='app')){
  changeCycle('start','app');cue('Two minutes in a work app. Focus started.','Calm',false)
 }
 if(kind==='rest'&&elapsed>=60000&&cycle.phase==='focus'&&cycle.running){
  changeCycle('pause','app');cue('Relaxation app detected. Focus paused.','Calm',false)
 }
}
async function checkApp(){
 if(checking||sleep||!$('watchApps').checked)return;
 const epoch=appEpoch;checking=true;
 try{
  const r=await api('activity',{work:$('workApps').value,relax:$('restApps').value});
  if(epoch!==appEpoch||!$('watchApps').checked)return;
  checkActivity(r.category,Date.now());
  $('activeClass').textContent='Current category · '+(category||'neutral')
 }catch{if(epoch===appEpoch){resetCategory();$('activeClass').textContent='App detection unavailable.'}}
 finally{checking=false}
}
$('watchApps').onchange=()=>{resetCategory();$('appSettings').hidden=!$('watchApps').checked;checkApp()};
$('workApps').oninput=$('restApps').oninput=resetCategory;
setInterval(checkApp,10000);
function runClock(){
 if(sleep)return;
 const now=Date.now(),event=cycle.tick(now);
 if(event)cue(event,cycle.phase==='focus'?'Calm':'Proud');
 if(cycle.running||event)paintTimer();
}
setInterval(runClock,500);
on('timerLabel',()=>{tab('feel');$('workMin').scrollIntoView({block:'center'})});
on('runCycle',()=>changeCycle(cycle.running?'pause':'start'));
on('focus',()=>changeCycle('start'));on('pauseCycle',()=>changeCycle('pause'));
for(const id of ['stopCycle','resetCycle'])on(id,()=>changeCycle('end'));
function personalCommand(t){
 const k=Routine.intent(t);
 if(k==='clock')return 'Local time · '+new Date().toLocaleTimeString();
 if(k==='pep'){lastPep=Date.now();return coach()}
 if(['start','pause','end','resume','status'].includes(k))return changeCycle(k);
 if($('textActions').checked&&k==='working'){
  if(cycle.phase!=='idle'&&cycle.phase!=='focus')return 'A break is scheduled. '+cycle.label()+'. You can end the cycle to start fresh.';
  return changeCycle('start','text')
 }
 if($('textActions').checked&&k==='resting'){
  if(cycle.phase==='focus'&&cycle.running)return changeCycle('pause','text')+' Take your time.';
  return 'Enjoy the pause. I’ll keep things quiet.'
 }
 return ''
}
// All inputs stay on loopback. Never copy this evidence into a cloud prompt.
async function checkLocal(text,rows,signal,last,options){
 if(text.length>2000)return null;
 const previous=last&&rows.find(r=>r.id===last.id&&r.text===last.content);
 const eligible=rows.filter(r=>['You','Preference','Plan','Person','Moment','Other'].includes(r.type)&&r.text.length<=2000);
 // Include mixed statement/question turns that exact search normally excludes.
 const relevant=Actions.memoryCandidates(text,previous,eligible)
  .sort((a,b)=>Date.parse(b.date)-Date.parse(a.date));
 // Avoid choosing one side of an unseen conflict when too many notes match.
 const records=relevant.length<=100?relevant.map(r=>r.text):[];
 const names=new Set(eligible.map(r=>Dialogue.fact(r.text)).filter(f=>f?.key==='name').map(f=>f.value));
 const name=$('adaptReplies').checked&&names.size===1?[...names][0]:'';
 // Keep gaps so a disabled turn cannot silently reconnect two calculations.
 const allowed=new Map(rows.map(r=>[r.id,r.text]));
 const reasoningTurns=$('recent').checked?historyTurns.filter(h=>h.role==='user').slice(-8)
  .map(h=>({role:'user',content:allowed.get(h.id)===h.content&&h.content.length<=1200?h.content:''})):[];
 const result=await api('ground',{...options,name,text,previous:previous?.text||'',records,reasoningTurns},signal);
 if(!result.answer)return null;
 const proof=result.sources.map(t=>t===text?'This message\n'+t:source(relevant.find(r=>r.text===t)));
 if(name&&result.kind==='Companion'&&result.answer.startsWith(name+',')){
  proof.push(source(eligible.find(r=>Dialogue.fact(r.text)?.key==='name')))
 }
 return {...result,proof}
}
function sourceRows(){
 const rows=cards.filter(r=>r.enabled&&!['Miri','Feedback'].includes(r.type)&&($('auto').checked||selected.has(r.id)));
 // An archived message can be disabled while its original is still in this tab.
 const seen=new Set(rows.map(r=>r.id));
 for(const r of cards)if(!r.enabled)seen.add(r.id);
 if($('recent').checked)for(const h of historyTurns)if(h.role==='user'&&!seen.has(h.id))rows.push({id:h.id,type:'You',date:h.date,enabled:true,text:h.content});
 return rows
}
function daily(rows){
 const day=new Date().toDateString();
 const found=rows.filter(r=>r.type==='You'&&new Date(r.date).toDateString()===day).sort((a,b)=>new Date(a.date)-new Date(b.date));
 if(!found.length){bubble('No messages from today are available in the current session or enabled archive.');return}
 const group=node('div','','bubble quote');group.append(node('strong','Today · Your words in order'));
 Round.show(found.map(source).join('\n\n'));
 for(const r of found)group.append(node('p',new Date(r.date).toLocaleTimeString()+'\n'+r.text));
 $('feed').append(group);group.scrollIntoView({block:'start'})
}
on('replay',()=>daily(sourceRows()));
on('boost',()=>{if(sleep)wake();lastPep=Date.now();bubble(coach());react('Reassuring','One step at a time.',6000);say(coach())});
on('dayPrompt',()=>{
 if(sleep)wake();
 if($('mode').value!=='strict')$('mode').value='day';
 const q=['What’s one moment from today you’d like to tell me about, even if it seems small?','Was there a part of today that took more out of you than anyone noticed?','What would you like to bring into tomorrow, and what can stay here?'][dayIndex++%3];
 bubble(Routine.reflection[language()]?.[1]||q);$('message').focus()
});
$('mode').onchange=()=>{stop();tell($('mode').value==='strict'?'Records only · No generated chat.':'Generated conversation can make mistakes. Use Records only to check facts.')};
function needsRecord(t){
 if(/^(?:how (?:can|do|should) i|can you (?:help|explain|write)|why (?:does|is) my|help me|explain|debug|write|plan my)\b/i.test(t))return false;
 if(Routine.requestAdvice(t))return false;
 if(Mind.asks(t))return true;
 return /(?:याद है|मैंने क्या|मेरा नाम क्या|मेरी पसंद|என் பெயர்|என்ன சொன்னேன்|എന്റെ പേര്|ഞാൻ പറഞ്ഞ|నా పేరు|ನನ್ನ ಹೆಸರು|আমার নাম|ਮੇਰਾ ਨਾਮ|મારું નામ|माझं नाव|میرا نام|mera naam kya|yaad hai|do you still remember|you remember|where did we|what was that|what happened (?:to me|yesterday)|last (?:night|week) did i)/iu.test(t)
}
function prepare(text,manual){
 const quiet=$('tone').value==='quiet'||$('style').value==='listen';
 const raw=Mind.feel(text,manual,quiet);
 const id=manual||(quiet?'Calm':Routine.signal(text,raw[0]));
 const set=[id,...Mind.moods[id]];
 if(id==='Curious'&&previousCue&&/^(?:yeah|yes|exactly|right|that.s it|and then|it still|still feel)\b/i.test(text))return [previousCue,...Mind.moods[previousCue]];
 previousCue=id;return set
}
function gentleReply(text,id){
 const english=$('replyLang').value==='en'||($('replyLang').value==='auto'&&/^[\x00-\x7F’“”…]+$/.test(text));
 const local=Routine.reflection[language()]||($('replyLang').value==='auto'&&/आज|मैंने|मेरा दिन/.test(text)?Routine.reflection.hi:null);
 if(local&&$('style').value==='listen')return local[0];
 if(($('style').value==='listen'||/just listen|no advice/i.test(text))&&english)return 'I’m listening. You can tell me the messy version, too.';
 const study=Routine.studyPlan(text,$('replyLang').value==='auto'?(/[ऀ-ॿ]/u.test(text)?'hi':english?'en':'auto'):$('replyLang').value);
 if(study)return study;
 if($('mode').value==='advice'||$('style').value==='help'||/\?|advice|suggest|what should|how (?:can|do)|help me/i.test(text))return '';
 if(local&&!Routine.requestAdvice(text)&&($('mode').value==='day'||/आज मेरा दिन|आज मैंने|आज का दिन|मेरे दिन|ഇന്ന് ഞാൻ|இன்று நான்/.test(text))){
  return local[['Gentle','Steady','Reassuring','Overloaded','Drained'].includes(id)?2:['Delighted','Proud','Grateful'].includes(id)||/अच्छा था|अच्छा रहा/.test(text)?3:1]
 }
 if(english&&text.length<400&&['Proud','Delighted'].includes(id)&&$('tone').value!=='quiet'&&/\b(?:finished|finally|won|passed|fixed|managed|did it|got the job|proud)\b/i.test(text)){
  const anchor=text.match(/\b(?:finished|fixed|won|passed|completed|built|made|submitted)\s+([^.!?,;\n]{3,85}?)(?=\s+(?:and I|today|but I)|[.!?,;\n]|$)/i);
  if(anchor)return 'That deserves a tiny parade! You said “'+anchor[0]+'”. What part felt best?';
  return 'Oh, I’m cheering for you! Which part are you proudest of?'
 }
 if(english&&text.length<1600&&id==='Bittersweet'&&$('tone').value!=='quiet'){
  const event=text.match(/\b(?:presenting|presentation|exam|interview|first day|moving|new job|graduation)\b/i)?.[0];
  if(event&&/proud/i.test(text)&&/scared|afraid|nervous|worried/i.test(text))return 'You can be proud and still feel nervous. What’s the part about '+event.toLowerCase()+' that’s weighing on you?';
  return 'I hear both sides of that. Which feeling would you like to spend a minute with first?'
 }
 if($('nudges').checked&&['Sleepy','Drained'].includes(id)&&Date.now()-lastPep>=900000&&$('tone').value!=='quiet'){
  lastPep=Date.now();return coach()
 }
 if(text.length<55&&Routine.lines[id]&&['en','auto'].includes($('replyLang').value)&&/^[\x00-\x7F]+$/.test(text))return Routine.lines[id][2];
 return ''
}
function validateReply(answer){
 answer=answer.replace(/\bI (?:can['’]t|cannot|am unable to) (?:set|create|schedule) reminders?\b/gi,'You can set a local reminder by saying “Miri, remind me to stretch in ten minutes”');
 answer=Actions.groundedText(answer);
 if(!answer)return 'I only have your words to go on. How did it feel for you?';
 if(/\b(?:looks? (?:beautiful|amazing|great)|your \w+ is (?:a )?(?:beautiful|gorgeous|stunning)|i saw you|i watched you|the detail i notice|i can see (?:how|that|your))\b/i.test(answer))return 'I can’t see it from here. What detail are you happiest with?';
 const unsupported=/\b(?:i(?:'ve| have)? (?:remember|recalled|saved|deleted|scheduled|set (?:a|the|your)|started (?:a|the|your)|paused (?:a|the|your)|checked your|looked up|sent (?:a|the|your))|you (?:told me|mentioned earlier|said last)|last time we|as we discussed|i can see you)\b/i;
 if(unsupported.test(answer)){
  // Never discard an entire reflection for one unsupported memory claim.
  const safe=answer.split(/\n+/).map(line=>line.split(/(?<=[.!?])\s+/)
   .filter(sentence=>!unsupported.test(sentence)).join(' ')).filter(Boolean).join('\n\n').trim();
  if(safe.length>=30&&!unsupported.test(safe))return safe;
  return 'I can’t verify that claim. Try Exact recall for your own words or ask for timer status.'
 }
 return answer
}
paintTimer();


for(const key of Object.keys(Mind.moods))$('override').add(new Option(key,key));
on('tryMood',()=>{if(sleep)wake();endRitual();const k=$('override').value||'Curious';react(k,Mind.moods[k][0],5000)});
function source(r){return r.date+' · '+r.type+'\n'+r.text}
function quoteMatches(rows){
 if(!rows.length){const msg='I couldn’t find that in the sources you’ve allowed. Try a specific word or enable more memories.';bubble(msg);say(msg);return}
 bubble(rows.length===1?'Here’s the closest passage I found.':'I found '+rows.length+' possible passages. If they disagree, please choose the right one in Memory.');
 say(rows.length>1?'I found several passages. Please check the display.':rows[0].text.length>700?'I found a long passage. I’ve put it on the display.':rows[0].text);
 const b=$('feed').lastChild;b.classList.add('quote');
 Round.show(rows.map(source).join('\n\n'));
 const show=(r)=>b.append(node('p',source(r)));
 rows.slice(0,3).forEach(show);
 if(rows.length>3){
  const more=btn('Show remaining '+(rows.length-3),()=>{more.remove();rows.slice(3).forEach(show)});b.append(more)
 }
 b.scrollIntoView({block:'nearest'})
}
$('message').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('send').requestSubmit()}};
$('send').onsubmit=e=>{e.preventDefault();submitTurn($('message').value,false)};
async function streamReply(body,job,sent){
 const epoch=speechVersion,live=$('earlyVoice').checked;
 body.voiceStream=!!(job.recognized&&live);
 body.answerBudgetMs=Math.max(0,9400-(performance.now()-sent));
 if(body.voiceStream)body.voiceElapsedMs=Math.max(0,Math.round(performance.now()-sent));
 const stamps=new Map();
 if(job.recognized&&!$('cloudPreview').checked)stamps.set('End of speech → recognized',(job.recognized/1000).toFixed(2)+'s');
 const mark=label=>{
  if(stamps.has(label)||epoch!==speechVersion)return;
  stamps.set(label,((performance.now()-sent)/1000).toFixed(2)+'s');
  $('timing').textContent=[...stamps].map(([key,value])=>key+' '+value).join(' · ')
 };
 const queue=label=>({epoch,started:()=>mark(label)});
 let spoken='',draft=null,final=null;
 const cutoff=setTimeout(()=>{
  if(request===job&&!spoken&&!final){job.timedOut=true;job.abort()}
 },Math.max(1,10000-(performance.now()-sent)));
 const calculation=live?Actions.firstCalculation(body.text):null;
 if(calculation){
  bubble(calculation.answer);
  $('feed').lastChild.prepend(node('small','CALCULATOR'));
  say(calculation.answer,true,queue('Calculator voice'))
 }
 function update(part){
  if(request!==job)return;
  const intro=part.spoken.replace(/\s+/g,' ').trim();
  if(!intro)return;
  if(!draft){
   mark('First text');
   if(['Delighted','Gentle'].includes(part.face))react(part.face,'',8000);
   draft=node('div','','bubble');draft.append(node('small','LIVE · PARTIAL'),node('span',''));
   $('feed').append(draft);$('feed').scrollTop=$('feed').scrollHeight
  }
  const shown=[validateReply(intro),part.details&&validateReply(part.details)].filter(Boolean).join('\n\n');
  if(!draft.lastChild.textContent)Round.show(shown);else Round.extend(shown);
  draft.lastChild.textContent=shown;
  if(!live||calculation||!intro.startsWith(spoken))return;
  const opening=!spoken&&Actions.openingClause(intro);
  if(opening&&validateReply(intro)===intro){
   const first=intro.slice(0,opening);
   if(validateReply(first)===first){
    say(first,true,queue('AI voice'));
    spoken=first
   }
  }
  const split=part.introComplete||part.details?intro.length:([...intro.matchAll(/(?<=[.!?])\s+(?=\S)|(?<=[:,;])\s+(?=\S)/g)].filter(m=>m.index>=spoken.length+14||/[.!?]/.test(intro[m.index-1])).at(-1)?.index??-1);
  if(split<1)return;
  const prefix=intro.slice(0,split);
  if(prefix.length<=spoken.length||validateReply(prefix)!==prefix)return;
  if(/\b(?:Dr|Mr|Mrs|Ms|Prof|e\.g|i\.e)\.$/i.test(prefix))return;

  say(prefix.slice(spoken.length).trim(),true,queue('AI voice'));
  spoken=prefix
 }
 $('timing').textContent='Waiting for the first words…';
 try{
  const res=await fetch('/stream',{method:'POST',headers:{'X-Miri':token,...(nimKey&&body.fallback?{'X-Nim':nimKey}:{}),'Content-Type':'application/json'},
    body:JSON.stringify(body),signal:job.signal});
  if(!res.ok)throw Error('Stream unavailable');
  const reader=res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer='';
  while(!final){
   const {done,value}=await reader.read();
   if(done)break;
   buffer+=value;
   let n;
   while((n=buffer.indexOf('\n'))!==-1){
    const packet=JSON.parse(buffer.slice(0,n));buffer=buffer.slice(n+1);
    if(packet.partial)update(packet.partial);
    if(packet.final)final=packet.final
   }
  }
  if(final?.problem||/^(?:groq|gemini|freeai):/.test(final?.model)||final?.model?.startsWith('kilo:')||final?.model?.startsWith('block:')||final?.model?.startsWith('ovh:')||final?.model?.startsWith('nim:')||final?.attempted?.some(m=>m.startsWith('nim:')))refreshLimit();
  if(!final||final.problem)return {...(final||{problem:'Response interrupted. Only part of the answer arrived.'}),partialSent:!!(final?.partialSent||draft||spoken||calculation)};
  mark('Answer ready');
  const intro=validateReply(final.spoken.replace(/\s+/g,' ').trim());
  const details=final.details.trim()?validateReply(final.details.trim()):'';
  if(calculation){
   const continuation=Actions.afterCalculation(calculation,intro);
   if(continuation)say(continuation,true,queue('AI voice'))
  }else if(intro.startsWith(spoken))say(intro.slice(spoken.length).trim(),true,queue('AI voice'));
  if(!$('shortVoice').checked&&details)say(details,true,queue('AI voice'));
  else if(details&&/^(?:yes|no|nope|yeah|correct|incorrect|true|false)[.!]?$/i.test(intro)){
   // A one-word verdict omits the reason. Include its first short paragraph.
   const reason=details.split(/\n\s*\n/)[0].trim();
   if(reason.length<=360)say(reason,true,queue('AI voice'))
  }
  return {...final,extended:!!draft}
 }finally{

  clearTimeout(cutoff);draft?.remove();
  if(!final||final.problem){
   if(!calculation&&epoch===speechVersion)stopSpeech();
   if(draft&&(!request||request===job))Round.show('');
   if(request===job)$('timing').textContent=final?.problem||'Stream interrupted.'
  }
 }
}
let memoryBusy=false;
function dismissMemoryReview(){
 const review=$('memoryReview');
 if(review.open)review.close();
 review.replaceChildren()
}
$('memoryReview').onclose=()=>{if(!$('memoryReview').open)$('memoryReview').replaceChildren()};
function previewForget(topic){
 const last=/^(?:that|the last (?:message|thing i (?:told you|said)))$/i.test(topic);
 const target=last?cards.find(c=>c.type==='You'):null;
 const matches=Memories.deletion(cards,target?.text||topic);
 const dialog=$('memoryReview'),snapshot=cards.slice(),epoch=version;
 const ids=new Set(matches.map(r=>r.id));
 dialog.replaceChildren(node('h2','Review what to forget'),node('p','Only this device’s vault and current chat are affected. Old exports, other open sessions and provider copies are separate.'));
 const choose=btn('Cancel',dismissMemoryReview);
 dialog.append(choose);
 if(!matches.length){
  dialog.append(node('p','No exact match. Try a distinctive name or phrase, or review individual cards in Memory. To erase the entire vault, use Memory settings.'));
  dialog.append(btn('Clear temporary chat only',()=>{dismissMemoryReview();clearChat()}))
 }else{
  dialog.append(node('p','Review all '+matches.length+' records below, including earlier versions and linked replies. Each selected record is deleted in full. Uncheck anything you want to keep.'));
  const apply=btn('Delete selected and clear chat',async()=>{
   if(!ids.size||memoryBusy)return;
   if(epoch!==version||snapshot.length!==cards.length||snapshot.some((r,i)=>cards[i]!==r)){
    dismissMemoryReview();tell('Memory changed. Review the request again.');return
   }
   memoryBusy=true;apply.disabled=true;choose.disabled=true;
   try{
    const count=ids.size;
    if(await commit(cards.filter(c=>!ids.has(c.id)))){
     dismissMemoryReview();$('search').value='';render();
     bubble('Removed '+count+' selected records from this vault and cleared temporary chat.')
    }
   }finally{memoryBusy=false;apply.disabled=false;choose.disabled=false}
  });
  const list=node('div','','forgetRows');
  for(const r of matches){
   const label=node('label',''),box=document.createElement('input');box.type='checkbox';box.checked=true;
   box.onchange=()=>{if(box.checked)ids.add(r.id);else ids.delete(r.id);apply.disabled=!ids.size};
   label.append(box,node('small',r.type+' · '+r.date+(r.enabled?'':' · Excluded')),node('p',r.text));list.append(label)
  }
  dialog.append(list,apply)
 }
 dialog.showModal();choose.focus()
}
async function manageMemory(cmd,text){
 if(request||memoryBusy||$('memoryReview').open)return tell('Finish the current turn first.');
 stopAudio();$('message').value='';
 if(cmd.op==='private'){bubble('I left that message out of chat, the archive and cloud requests. To remove an older entry, say “forget” followed by a name or phrase.');return}
 if(!password){
  if(cmd.op==='forget')clearChat();
  bubble('Memory is locked. Open Memory and unlock it first. No saved records changed.');return
 }
 if(cmd.op==='forget'){previewForget(cmd.topic);return}
 const row={id:crypto.randomUUID(),date:new Date().toISOString(),type:'You',enabled:true,text};
 const {next,count}=cmd.op==='correct'?Memories.correct(cards,row,()=>crypto.randomUUID()):{next:[row,...cards],count:0};
 memoryBusy=true;
 try{
  if(await commit(next,cmd.op==='save')){
   bubble((count?'Updated the record and excluded '+count+' earlier version(s).':'Saved your words in Memory.')+
    ($('auto').checked?'':' Pin the card or turn on automatic recall to use it later.'),false,[source(row)])
  }
 }finally{memoryBusy=false}
}
function relatedNote(container,rows){
 if(!rows.length)return;
 const group=node('details','');
 group.append(node('summary','An earlier moment this brings to mind'));
 for(const row of rows)group.append(node('small',row.date),node('p',row.text));
 container.append(group)
}

async function submitTurn(original,handsFree,ended=null){
 const submittedVersion=version;await memoryReady;if(submittedVersion!==version)return;
 if(writingLesson)return tell('Finishing a feedback update. Try again in a moment.');
 const submitted=ended??performance.now();
 const parsed=Actions.addressed(original)??(handsFree?null:original.trim());
 if(parsed===null)return;
 if(!original.trim())return;
 if(/\b(?:sk-or-|nvapi-)[a-z0-9_-]{12,}/i.test(original))return tell('That looks like a key. Use the private key field in Tools.');
 const text=parsed||'Hello';
 if(!exact&&/^(?:next page|previous page|show face|show answer)[.!?]*$/i.test(text)){
  if(!handsFree)$('message').value='';
  Round.navigate(text.toLowerCase().replace(/[.!?]+$/,''));
  return
 }
 if(memoryBusy||$('memoryReview').open)return;
 const memoryCmd=Memories.command(text);
 if(memoryCmd&&text.length<=65536&&(!exact||['forget','private'].includes(memoryCmd.op))&&(memoryCmd.op!=='correct'||(password&&$('journal').checked))){
  return manageMemory(memoryCmd,text)
 }
 const route=exact?{}:Actions.route(text,pendingTool);
 const action=route.action;
 if(text.length>65536)return tell('Message exceeds 65,536 characters. Nothing was sent.');
 if(request){
  if(!request.generating||!(action||(!exact&&Routine.intent(text)))){
   if(!handsFree)tell('Still replying. Press Stop before sending another chat message.');
   return
  }
  request.abort()
 }
 pendingTool=route.pending||null;
 if(sleep)wake();endRitual();stopAudio();
 const job=new AbortController();request=job;$('go').disabled=true;
 if(ended!==null){job.recognized=performance.now()-ended;$('timing').textContent='End of speech → recognized '+(job.recognized/1000).toFixed(2)+'s'}
 const speakLocal=output=>{
  if(ended===null)return say(output);
  let began=false;
  say(output,false,{epoch:speechVersion,started:()=>{
   if(began)return;began=true;
   $('timing').textContent='End of speech → recognized '+(job.recognized/1000).toFixed(2)+'s · Local voice '+((performance.now()-ended)/1000).toFixed(2)+'s'
  }})
 };
 const pinned=cards.filter(c=>c.enabled&&c.type!=='Miri'&&selected.has(c.id));
 const rows=sourceRows();
 const mode=$('mode').value,kind=Routine.intent(text);
 const command=!exact&&!!kind&&!['working','resting'].includes(kind);
 const declarative=!exact&&$('textActions').checked&&['working','resting'].includes(kind);
 const continuity=$('adaptReplies').checked;
 const known=!exact&&mode!=='strict'&&!action&&!command&&
  (Memories.timeline(text,rows)||Dialogue.lookup(text,rows)||(continuity&&(Mind.learning.continuity(rows).correction(text)||Memories.lookup(text,rows)||Dialogue.grounded(text,rows))));
 const guided=checkIn.active&&!action&&!command&&!declarative&&!exact&&mode!=='strict'&&!known;
 const online=canChat()&&$('cloudOn').checked;
 const explicitRecall=/^(?:\/recall\b|recall\b|quote my\b|search (?:my )?(?:memory|memories|archive)\b|what(?:'s| is) my name[?.! ]*$)/i.test(text);
 const recall=exact||(!action&&!command&&!declarative&&!guided&&(mode==='strict'||known||explicitRecall||(!online&&needsRecord(text))));
 const ranked=Mind.search(text,rows,recall);
 const manualFace=$('override').value;
 const feeling=prepare(text,manualFace);
 $('signal').textContent=($('override').value?'Your choice · ':'Text cue · ')+feeling[2]+' → '+feeling[0];
 $('override').value='';react(feeling[0],feeling[1],3000);
 const policy=cloudVersion;
 const prior=lastReply&&Date.now()-lastReply.at<900000&&lastReply.policy===policy?lastReply:null;
 lastReply=null;
 const cloud=online&&!guided&&!recall&&!action&&!command&&!declarative;
 const generated=cloud&&routeModel==='adil/auto'&&$('freeFallback').checked&&($('extraRoutes').checked||$('blockRoute').checked||$('horde').checked);
 const context=cloud&&(ready||!!nimKey||nimAvailable||$('blockHistory').checked||generated&&$('extraHistory').checked)&&$('shareHistory').checked&&$('recent').checked;
 const memory=cloud&&(ready||!!nimKey||nimAvailable)&&$('shareMemory').checked;
 const vaultRows=memory?cards.filter(r=>r.enabled&&!['Miri','Feedback'].includes(r.type)&&($('auto').checked||selected.has(r.id))):[];
 const preferences=Mind.preferences(vaultRows);
 const corrected=new Set(preferences.filter(r=>/^(?:actually|correction|no[ ,])/i.test(r.text)).map(r=>Dialogue.fact(r.text)?.key).filter(Boolean));
 const eligible=vaultRows.filter(r=>preferences.includes(r)||!corrected.has(Dialogue.fact(r.text)?.key));
 const cardsById=new Set(cards.map(r=>r.id));
 const moments=continuity&&!declarative&&!recall&&!action&&!command&&!guided?Memories.related(text,rows.filter(r=>cardsById.has(r.id))):[];
 const hits=[...new Set([...moments.filter(r=>eligible.includes(r)),...Mind.search(text,eligible)])];
 const relevant=continuity&&memory?Mind.learning.continuity(eligible).related(hits):hits;
 const plan=Mind.prompt(text,context?historyTurns.filter(h=>h.shared):[],relevant,
  memory?[...pinned,...preferences]:[],$('tone').value,$('style').value,feeling[0],48000);
 if(plan){
  const menu=$('replyLang');
  Object.assign(plan.body,{language:menu.value==='auto'?'auto':menu.selectedOptions[0].textContent,mode:Routine.requestAdvice(text)?'advice':mode,late:Routine.night(hour())});
  const learned=$('adaptReplies').checked&&preferences.find(r=>/^i prefer (brief|deep|adaptive) replies\b/i.test(r.text));
  plan.body.depth=$('depth').value==='adaptive'&&learned?learned.text.split(' ')[2].toLowerCase():$('depth').value;
  if(cloud&&$('adaptReplies').checked){
   const pair=crypto.randomUUID();
   job.lm={pair,You:'lm:'+pair+':q:'+(prior?.pair||''),Miri:'lm:'+pair+':a:'};
   const evidence=[...temporaryLessons,...vaultRows];
   if($('persistLearning').checked&&password)evidence.push(...cards.filter(c=>c.type==='Feedback'));
   if(context)for(const h of historyTurns)if(h.shared&&h.role==='user')evidence.push({id:h.id,enabled:true,type:'You',text:h.content});
   plan.keep=!!password&&$('persistLearning').checked;
   plan.changes=Mind.learning.reaction(text,prior).map(text=>({id:crypto.randomUUID(),type:'Feedback',enabled:true,date:new Date().toISOString(),text}));
   plan.area=plan.changes.length&&prior?prior.area:Mind.learning.situation(text);
   plan.cue=plan.changes.length&&prior?prior.cue:Mind.learning.cue(text);
   if(prior&&context&&!plan.changes.length&&plan.body.history.at(-1)?.role==='assistant')plan.body.adapt=true;
   const tuning=Mind.learning.profile(Mind.learning.merge(evidence,plan.changes),{depth:plan.body.depth,style:plan.body.style,tone:plan.body.tone},text,plan.area,plan.cue);
   Object.assign(plan.body,tuning.context);
   plan.applied=tuning.signals;
  }
  plan.body.continuity=context&&$('continuity').checked;
  plan.body.horde=$('horde').checked;plan.body.block=$('blockRoute').checked;plan.body.blockHistory=$('blockHistory').checked;
  plan.body.extraRoutes=generated&&$('extraRoutes').checked;plan.body.extraHistory=plan.body.extraRoutes&&context&&$('extraHistory').checked;
  plan.body.reference=$('reference').checked;plan.body.public=$('publicRoute').checked;plan.body.model=routeModel;plan.body.fallback=$('freeFallback').checked;
  Object.assign(plan.body,{cloud,context,memory});
  plan.body.facts=plan.used.map(source);
 }
 const canned=guided||cloud||action||recall||command||declarative?'':gentleReply(text,feeling[0]);
 const refs=action||recall||command||declarative||canned?[]:plan?[...plan.used.map(source),...plan.body.history.map(h=>h.role+' · '+h.content)]:[];
 const remember=(role,content,id)=>{if($('recent').checked){historyTurns.push({role,content,id,date:new Date().toISOString()});reviewContext()}};
 const timer=setTimeout(()=>{if(request===job)react('Thinking','Just a moment…',120000)},3200);
 let started=false;
 try{
  $('pending').textContent='Checking local memories…';
  const priorTurn=$('recent').checked?historyTurns.findLast(h=>h.role==='user'):null;
  const check=backup=>checkLocal(text,rows,job.signal,priorTurn,{backup,depth:plan?.body.depth||$('depth').value,style:plan?.body.style||$('style').value,tone:plan?.body.tone||$('tone').value}).catch(()=>null);
  // Both operations use the pre-turn snapshot. Never start cloud delivery
  // until the local answer and the archive policy are resolved.
  const pendingLocal=exact||explicitRecall||mode==='strict'||known||guided||action||command||declarative?null:
   check(!generated&&(!cloud||(!(nimAvailable||nimKey||$('blockRoute').checked&&$('freeFallback').checked)&&(!ready||limitState.reset*1000>Date.now()))));
  let [saved,local]=await Promise.all([archive(text,'You',job),pendingLocal]);
  if(generated&&local?.kind==='Listening'&&!local.proof.length)local=null;
  if(request!==job)return;
  started=true;bubble(text,true,local?[]:refs);if(!handsFree&&$('message').value===original)$('message').value='';remember('user',text,saved||job.lm?.You||crypto.randomUUID());
  if(action){
   let output;
   try{output=await perform(action)}catch{output='I couldn’t confirm that action. Check Tools before trying again.'}
   if(request!==job)return;
   bubble(output);
   speakLocal(output);
   remember('assistant',output,crypto.randomUUID());
   try{await archive(output,'Miri',job)}catch{tell('Action result was not archived.')}
   return
  }
  if(command&&kind==='day'){daily(rows);say('I’ve checked today’s available entries. See the display.');return}
  if(known){
   if(known.timeline){
    bubble(known.answer);
    const target=$('feed').lastChild;
    const add=offset=>{
     for(const row of known.matches.slice(offset,offset+12))target.append(node('p',source(row)));
     if(offset+12<known.matches.length){
      const more=btn('Load more entries',()=>{more.remove();add(offset+12)});
      target.append(more)
     }
    };
    add(0);Round.show(known.matches.map(source).join('\n\n'));speakLocal(known.answer);
    return
   }
   const proof=known.matches.map(source);
   bubble(known.answer,false,proof);Round.show([known.answer,...proof].join('\n\n'));speakLocal(known.answer);
   return
  }
  async function deliverLocal(local){
   const answer=[local.answer,local.details].filter(Boolean).join('\n\n');
   bubble(answer,false,local.proof);
   if(local.source?.startsWith('https://science.nasa.gov/')||local.source?.startsWith('https://api.worldbank.org/v2/country/')){
    const link=node('a',local.source.includes('worldbank.org')?'World Bank · Country data':'NASA Science · Read the source');
    link.href=local.source;link.target='_blank';link.rel='noopener noreferrer';
    $('feed').lastChild.append(link)
   }
   relatedNote($('feed').lastChild,moments);
   $('feed').lastChild.prepend(node('small','LOCAL / '+local.kind.toUpperCase()));
   // Only self-contained conversational turns can be shared later. Never
   // forward a vault lookup, derived follow-up, or its evidence.
   const share=!local.sessionReasoning&&context&&$('shareLocal').checked&&policy===cloudVersion&&['Calculation','Listening'].includes(local.kind)&&!local.proof.length;
   if(share&&historyTurns.length)historyTurns.at(-1).shared=true;
   remember('assistant',answer,crypto.randomUUID());
   if(share&&historyTurns.length)historyTurns.at(-1).shared=true;
   speakLocal(local.until||['Listening','Companion'].includes(local.kind)?answer:local.answer);
   try{await archive(answer,'Miri',job)}catch{tell('Local answer shown but not archived.')}
   return
  }
  if(local){await deliverLocal(local);return}
  if(recall){quoteMatches(ranked);return}
  const direct=guided?checkIn.next(text):(command||declarative)?personalCommand(text):canned;
  checkLabel();
  if(direct){
   bubble(direct);relatedNote($('feed').lastChild,moments);remember('assistant',direct,crypto.randomUUID());speakLocal(direct);
   if(guided&&direct.includes('\n\nIn your words\n')){
    const save=btn('Review journal entry',()=>{
     tab('vault');if(!password)return tell('Unlock Memory, then return to Talk and review the entry.');
     resetEditor();$('kind').value='Moment';$('note').value=direct.slice(direct.indexOf('In your words'));$('note').focus()
    });save.className='mini';$('feed').lastChild.append(save)
   }
   try{await archive(direct,'Miri',job)}catch{tell('Reply shown but not archived.')}
   return
  }
  if(mode==='strict'){quoteMatches(ranked);return}
  if(!plan){
   bubble('I kept the full text in this chat. It’s too long for one generated response. Ask about a specific passage using Exact recall.');return
  }
  if(!cloud){
   if(moments.length){
    const excerpt=moments[0].text.replace(/^remember that /i,'');
    const quote=excerpt.length>320?excerpt.slice(0,317)+'…':excerpt;
    const answer='This reminds me of something you shared earlier. You wrote “'+quote+'”';
    bubble(answer);relatedNote($('feed').lastChild,moments);
    $('feed').lastChild.prepend(node('small','LOCAL · FROM MEMORY'));
    return
   }
   const msg=/[?？]|^(what|why|explain|how|when|where|who|write|tell|give|suggest|can|could|generate|build|make)\b/i.test(text)?
    'For open-ended questions, enable cloud conversation in Tools. Local commands and exact recall are available.':reflex(text,[],feeling[0]);
   bubble(msg);say(msg);$('feed').lastChild.prepend(node('small','LOCAL · SCRIPTED'));return
  }
  if(policy!==cloudVersion)return;
  const cacheKey=factKey(plan.body);
  const hit=cachedFact(cacheKey);
  if(hit){await deliverLocal(hit);return}
  if($('cloudPreview').checked&&!await approveText(plan.body)){tell('Cloud request cancelled.');return}
  if(request!==job||policy!==cloudVersion||!$('cloudOn').checked)return;
  const sent=$('cloudPreview').checked?performance.now():submitted;
  const progress=()=>{
   if(request!==job)return;
   const seconds=Math.floor((performance.now()-sent)/1000);
   $('pending').textContent='Adil API'+' · '+seconds+'s'+(seconds>=10?' · Stop to cancel display or send a local command':' · Thinking…')
  };
  progress();job.clock=setInterval(progress,1000);
  job.generating=true;$('go').disabled=false;
  const result=await streamReply(plan.body,job,sent);
  job.generating=false;
  if(request!==job)return;
  if(result.problem){
   // An approved correction is still evidence when the provider timed out.
   // Never fabricate an assistant turn or revive a cleared conversation.
   const pending=historyTurns.at(-1);
   if(context&&policy===cloudVersion&&result.attempted?.length&&pending?.role==='user'&&pending.content===text&&
      /^(?:correction|actually|update|i meant|sorry,? i meant)\b/i.test(text))pending.shared=true;
   if(policy===cloudVersion&&plan.changes?.length)await learnReaction(plan,job);
   if(request!==job)return;
   if(!generated&&!result.partialSent&&policy===cloudVersion){
    const backup=await check(true);
    if(request!==job)return;
    if(backup){await deliverLocal(backup);return}
   }
   bubble(result.problem);
   $('feed').lastChild.append(btn('Restore draft',()=>{$('message').value='Miri, '+text;$('message').focus()}));
   return
  }
  const intro=validateReply(result.spoken.replace(/\s+/g,' ').trim());
  const details=result.details.trim()?validateReply(result.details.trim()):'';
  const answer=[intro,details].filter(Boolean).join('\n\n');
  if(cacheKey&&$('factCache').checked&&!result.source&&!result.drafts&&answer.length<=9000&&policy===cloudVersion){
   if(factAnswers.size>=32)factAnswers.delete(factAnswers.keys().next().value);
   factAnswers.set(cacheKey,{answer:intro,details,kind:'Cached AI · '+result.model+' · may be wrong',proof:[],until:performance.now()+1800000})
  }
  bubble(answer,false,[],result.extended);relatedNote($('feed').lastChild,moments);
  const controls=node('div','','refine');
  if(result.source?.startsWith('https://en.wikipedia.org/wiki/')){
   const link=node('a','Wikipedia contributors · CC BY-SA');
   link.href=result.source;link.target='_blank';link.rel='noopener noreferrer';controls.append(link);
   Round.show(answer+'\n\nWikipedia · CC BY-SA')
  }
  for(const [label,depth,prompt] of [['Shorter','brief','Please shorten that answer.'],['Explain more','deep','Explain that with a concrete example.'],['Correction','adaptive','Correction: ']]){
   controls.append(btn(label,()=>{
    $('depth').value=depth;
    const last=historyTurns.at(-1);
    $('message').value='Miri, '+prompt+(!(last?.shared&&last.content===answer)&&depth!=='adaptive'?'\n\n'+answer:'');
    $('message').focus()
   }))
  }
  controls.append(btn('Save reply style',()=>{
   tab('vault');
   if(!password)return tell('Unlock Memory first, then return to Talk to save your preferred style.');
   resetEditor();$('kind').value='Preference';
   $('note').value='I prefer '+plan.body.depth+' replies with a '+plan.body.tone+' tone.';
   $('note').focus()
  }));
  if(result.drafts){
   const review=node('details','');
   review.append(node('summary','Compare original drafts'));
   for(const draft of result.drafts)review.append(node('strong',draft.model),node('p',draft.spoken+'\n'+draft.details));
   $('feed').lastChild.append(review)
  }
  $('feed').lastChild.append(controls);
  $('feed').lastChild.append(teachControls(text,plan.applied||[],undefined,{style:plan.body.style,details:!!details}));
  $('feed').lastChild.prepend(node('small',(result.shortened?'SHORTENED AFTER TIMEOUT / ':'')+(result.compared?'REVIEWED / ':result.compared===false?'SINGLE ANSWER / ':'')+(result.task?result.task+' / ':'')+(result.model||plan.body.model)+' · '+((performance.now()-sent)/1000).toFixed(1)+'s · MAY BE WRONG'));
  $('feed').lastChild.scrollIntoView({block:'start'});
  if(context&&!result.source&&historyTurns.length)historyTurns.at(-1).shared=true;
  remember('assistant',answer,job.lm?.Miri||crypto.randomUUID());
  if(context&&!result.source&&historyTurns.length)historyTurns.at(-1).shared=true;
  const face=Mind.moods[result.face]&&!manualFace?result.face:feeling[0];
  react(face,Mind.moods[face][0],6000);
  if(plan.area&&$('adaptReplies').checked){
   const inferred=plan.body.adapt&&Mind.learning.interpret(result.reaction,prior);
   if(inferred){
    plan.changes.push({id:crypto.randomUUID(),type:'Feedback',enabled:true,date:new Date().toISOString(),text:inferred});
    plan.area=prior.area;plan.cue=prior.cue
   }
   lastReply={pair:job.lm?.pair,area:plan.area,cue:plan.cue,style:plan.body.style,long:answer.length>400,at:Date.now(),policy}
  }
  try{await archive(answer,'Miri',job)}catch{tell('Reply shown but not archived. Check the vault.')}
  await learnReaction(plan,job);
 }catch{if(request===job&&job.timedOut){
  bubble('No answer was ready within ten seconds. Please try again.');
  $('timing').textContent='Timed out · no completed answer'
 }else if(request===job)tell(started?'No answer received. Check Tools and the connection.':'Could not archive. Message left unsent. Check vault capacity or reopen it.')}
 finally{clearInterval(job.clock);clearTimeout(timer);if(request===job){request=null;$('pending').textContent='';$('go').disabled=false}}
};

let audioMeter=null,ambient=null,ambientEpoch=0,lastAlert=0,notes=[],missed=0;
function quietRoom(clear=false){
 ambientEpoch++;roomAbort?.abort();roomNode?.port.close();roomNode=null;lowerVoice(false);audioMeter?.close().catch(()=>{});audioMeter=null;
 if(ambient){ambient.getTracks().forEach(t=>t.stop());ambient=null}
 $('roomStart').textContent='Start listening';$('roomStart').disabled=false;$('live').hidden=true;
 roomStatus('Microphone off');
 $('mic').disabled=false;
 if(clear){notes=[];showNotes();$('watch').value='';$('important').hidden=true;lastAlert=0;missed=0}
}
function showNotes(){
 $('notes').replaceChildren();
 for(const n of notes){
  const wrap=node('div','','card');
  wrap.append(node('small',(n.flag?'★  ':'')+n.date+' · '+(n.language||'sound')),node('p',n.text));
  const row=node('div','','row');
  row.append(btn('Review for memory',()=>{
   tab('vault');if(!password)return tell('Unlock the vault, then return to Room.');
   resetEditor();$('kind').value='Moment';$('note').value='Ambient observation · '+n.date+'\n'+n.text;$('note').focus()
  }),btn('Dismiss',()=>{notes=notes.filter(i=>i!==n);showNotes()}));
  wrap.append(row);$('notes').append(wrap)
 }
 if(!notes.length)$('important').hidden=true
}
function roomNote(r){
 const sounds=r.sounds.length?'Possible sounds · '+r.sounds.map(s=>s.label).join(' / '):'';
 const content=[r.text,r.translation&&r.translation!==r.text?'Rough translation · '+r.translation:'',sounds].filter(Boolean).join('\n');if(!content)return;
 const norm=t=>t.toLowerCase().normalize('NFKC');
 const keys=$('watch').value.split(/[,，\n]/).map(t=>norm(t.trim())).filter(Boolean);
 const reason=keys.some(k=>norm(content).includes(k))?'Watch word':($('smart').checked?Mind.important(content):'')||
 (r.sounds.some(s=>s.score>=.58&&/doorbell|knock|telephone|alarm|ringtone|buzzer/i.test(s.label))?'Possible ringing or knock':'');
 const flag=!!reason;
 if(notes[0]?.text===content)return;
 notes.unshift({text:content,flag,language:[r.language,reason].filter(Boolean).join(' · '),date:new Date().toLocaleString()});notes=notes.slice(0,60);showNotes();
 // All ambient flags stay inside the notes. No attention prompt or speech.
}
let discardHearing=0,roomNode=null,roomAbort=null,duckGain=null,lastPlayed='',lastPlayedAt=0;
function lowerVoice(active){
 if(duckGain)duckGain.gain.setTargetAtTime(active ? .09 : 1,audioContext.currentTime,.022)
}
function roomStatus(text){
 $('roomState').textContent=text;
 $('handsFree').textContent=ambient?text:'Hands-free'
}
function echoOfVoice(text){
 const clean=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
 const value=clean(text);
 return value&&(speaking||performance.now()-lastPlayedAt<1800)&&clean(lastPlayed).includes(value)
}
async function routeAmbient(r,ended){
 const addressed=Actions.addressed(r.text);
 if(!addressed||sleep||echoOfVoice(r.text))return false;
 inactive=Date.now();
 if(/^(?:please )?(?:stop(?: talking| speaking)?|quiet|cancel (?:that|answer)|never mind)[.!?]*$/i.test(addressed)){
  stop();$('timing').textContent='Stopped · microphone still on';return true
 }
 if(/^(?:stop listening|microphone off|turn off (?:the )?mic(?:rophone)?)[.!?]*$/i.test(addressed)){
  stop();quietRoom();return true
 }
 if(request&&!request.generating){tell('Finish the open confirmation first.');return true}
 if(request||speaking)stop();
 lowerVoice(false);
 tab('chat');
 if(r.translated&&(Actions.route(addressed,pendingTool).action||['working','resting'].includes(Routine.intent(addressed)))){
  $('message').value=r.text;tell('Check the translated command before sending.');return true
 }
 void submitTurn(r.text,true,ended);
 return true
}
on('forgetRoom',()=>{quietRoom();notes=[];showNotes()});
on('live',()=>quietRoom());on('important',()=>{tab('room');$('important').hidden=true});
$('pauseMs').onchange=()=>roomNode?.port.postMessage({pause:+$('pauseMs').value});
on('roomStart',async()=>{
 if(ambient)return quietRoom();
 if(!$('consent').checked)return tell('Confirm that people nearby know and agree first.');
 if(sleep)wake();stop();brake();const epoch=++ambientEpoch;
 $('roomStart').disabled=true;
 const current=()=>epoch===ambientEpoch;
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1},video:false});
  if(!current()){stream.getTracks().forEach(t=>t.stop());return}
  ambient=stream;$('live').hidden=false;$('roomStart').disabled=false;$('roomStart').textContent='Stop listening';
  roomStatus('Starting local recognition…');
  stream.getAudioTracks()[0].onended=()=>{if(current())quietRoom()};
  const ctx=audioMeter=new AudioContext({sampleRate:16000});
  const signal=(roomAbort=new AbortController()).signal;
  await Promise.all([ctx.resume(),ctx.audioWorklet.addModule('/room-capture.js'),api('warm-ear',{},signal)]);
  if(!current())return;
  const capture=roomNode=new AudioWorkletNode(ctx,'room-capture',{numberOfOutputs:0});
  let latest=0,pending=0,draft=null,decoding=false;
  const readyState=()=>roomStatus('Listening · say “Miri”');
  capture.port.onmessage=async({data})=>{
   if(!current())return;
   if(data.kind==='start'){
    latest=data.id;
    if($('barge').checked)lowerVoice(true);
    roomStatus('Hearing speech…');return
   }
   if(data.kind==='draft'){
    // Keep stale previews from queuing behind the local recognizer.
    if(decoding||pending||((speaking||request)&&!$('barge').checked))return;
    decoding=true;
    const value=api('room-pcm',new Blob([data.audio]),signal).catch(()=>null).finally(()=>{decoding=false});
    value.then(r=>{
     if(!current()||data.id!==latest||!r?.text||Actions.addressed(r.text)===null)return;
     prepareChat();
     if(/\b(?:just listen|hear me out|no advice|bas suno|keep it (?:short|practical|brief)|no suggestions|give me (?:just )?(?:one|a single) sentence)[.!? ]*$/i.test(r.text)){
      capture.port.postMessage({complete:data.id,serial:data.serial})
     }
    });
    draft={id:data.id,serial:data.serial,value};return
   }
   const version=discardHearing;
   const match=draft?.id===data.id&&data.serial===draft.serial?draft.value:null;
   draft=null;
   const ended=performance.now()-data.tail;
   try{
    if(data.limit){tell('Speech exceeded 30 seconds. Please repeat a shorter question.');return}
    if((speaking||request)&&!$('barge').checked)return;
    if(pending>=2){tell('Recognition busy. Please repeat that.');return}
    pending++;
    roomStatus('Recognizing locally…');
    const audio=new Blob([data.audio]);
    let result;
    try{result=(await match)||await api('room-pcm',audio,signal)}
    finally{pending--}
    if(!current())return;
    if(version!==discardHearing||data.id<latest)return;
    if((speaking||request)&&!$('barge').checked)return;
    if(await routeAmbient(result,ended))return;
    if(current()&&$('keepRoom').checked&&!speaking&&!request&&Actions.addressed(result.text)===null){
     const note=await api('notes-pcm',audio,signal);
     if(current()&&$('keepRoom').checked&&Actions.addressed(note.text)===null)roomNote(note)
    }
   }catch{if(current()){quietRoom();tell('Local recognition stopped after an audio error.')}}
   finally{if(current()&&data.id===latest){lowerVoice(false);readyState()}}
  };
  capture.onprocessorerror=()=>{if(current()){quietRoom();tell('Audio capture interrupted.')}};
  $('pauseMs').onchange();
  ctx.createMediaStreamSource(stream).connect(capture);
  readyState()
 }catch{if(current()){quietRoom();tell('Check microphone permission and local speech model availability.')}}
});

$('consent').onchange=()=>{if(!$('consent').checked)quietRoom()};
on('closeApp',async()=>{lock();brake();try{await api('quit')}finally{document.body.replaceChildren(node('h2','Miri has gone to sleep. You can close this tab.'))}});
function tick(){$('clock').textContent=new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})}
tick();setInterval(tick,10000);clearChat();react('Curious','Type freely or say “Miri” to wake me.',10000);requestAnimationFrame(frame);
function canChat(){
 return ready||$('freeFallback').checked&&!!(nimAvailable||nimKey||$('blockRoute').checked||$('reference').checked||$('publicRoute').checked||$('extraRoutes').checked||$('horde').checked)
}
let lastPrepare=-Infinity;
function prepareChat(){
 if(!$('cloudOn').checked||$('cloudPreview').checked||!canChat()||$('mode').value==='strict'||sleep)return;
 const now=performance.now();
 if(now-lastPrepare<8500)return;
 lastPrepare=now;
 // No text or audio leaves the browser through this hook.
 api('prepare-chat',{cloud:true,fallback:$('freeFallback').checked,nim:!!nimKey,
  block:$('blockRoute').checked,public:$('publicRoute').checked,extraRoutes:$('extraRoutes').checked}).catch(()=>{})
}
$('message').addEventListener('input',()=>{if($('message').value.trim().length>=3)prepareChat()});
let chatDefaults=null,chatSaved=Promise.resolve(),resumeChat=false,resumeVoice='';
function restoreChat(){
 if(!chatDefaults)return;
 if(resumeChat)$('voice').value=resumeVoice;
 for(const [id,value] of Object.entries(chatDefaults))$(id).checked=value;
 $('cloudOn').disabled=!canChat();
 if(!canChat())$('cloudOn').checked=false;
 syncCloud();showLimit(limitState);
 $('chatSave').hidden=false;$('chatSave').textContent='Conversation settings are remembered on this PC.';
 resumeChat=false
}
function rememberChat(event){
 const id=event.target.id;
 if(!chatDefaults||!Object.hasOwn(chatDefaults,id))return;
 chatDefaults[id]=$(id).checked;
 // Remember the individual choice. Dependent boxes can be temporarily
 // disabled without wiping the user's choices for future sessions.
 const next={...chatDefaults};
 chatSaved=chatSaved.then(()=>api('chat-settings',next)).then(()=>{
  $('chatSave').textContent='Conversation settings saved on this PC.'
 }).catch(()=>{$('chatSave').textContent='Could not save. This change applies to this tab only.'})
}
document.addEventListener('change',rememberChat);
function startChat(keyless=false,shared=false){
 if(chatDefaults)return restoreChat();
 $('cloudOn').disabled=!canChat();
 if(!canChat()||(!ready&&!keyless))return disableCloud();
 $('cloudOn').checked=true;$('shareHistory').checked=!!ready||shared;
 if(shared)$('continuity').checked=$('blockHistory').checked=$('extraHistory').checked=true;
 $('cloudPreview').checked=false;$('shareMemory').checked=false;
 syncCloud()
}
function showLimit(info){
 limitState=info||{};
 const left=limitState.reset*1000-Date.now();
 const el=$('quotaState');
 if(left>0){
  const when=new Date(limitState.reset*1000).toLocaleString();
  el.textContent='OpenRouter · '+(limitState.daily?'0 of '+limitState.daily+' left':'Rate limited')+' · Reset '+when+' · '+Math.ceil(left/60000)+' min left.'+($('extraRoutes').checked&&$('freeFallback').checked?' Automatic free backups enabled.':$('blockRoute').checked&&$('freeFallback').checked?' BlockRun backup enabled.':$('publicRoute').checked&&$('freeFallback').checked?' Anonymous backup enabled.':(nimKey||nimAvailable)&&$('freeFallback').checked?' Direct NVIDIA enabled.':$('reference').checked&&$('freeFallback').checked?' Wikipedia and local tools available.':' Local tools remain available.')
 }else el.textContent=limitState.reset?'Reset time passed. Your next message will check availability.':(limitState.problem||'No active account limit reported. No quota spent checking.')
}
function factKey(body){
 if(!body||!$('factCache').checked||body.memory||body.facts?.length||body.history?.length||body.adapt||body.review)return '';
 const q=body.text.trim().replace(/[?.!]+$/,'').replace(/\s+/g,' ');
 if(!/^(what (is|are)|define|explain) [a-zA-Z -]{2,72}$/i.test(q)||
    /\b(my|me|i|we|us|our|your|his|her|their|this|that|it|again|currently|current|today|latest|now|price|rate|weather|password|key|secret|news|stock|president|minister|score|time|date|forecast|dose|medicine|symptoms|address|email)\b/i.test(q))return '';
 return JSON.stringify([q,body.language,body.style,body.tone,body.depth,body.mode])
}
function cachedFact(key){
 const entry=factAnswers.get(key);
 if(!entry)return null;
 if(entry.until<=performance.now()){factAnswers.delete(key);return null}
 return entry
}
on('forgetFacts',()=>{factAnswers.clear();tell('Cached answers cleared.')});
$('factCache').onchange=()=>factAnswers.clear();
async function refreshHealth(){
 if(!$('routeHealth').open||document.hidden)return;
 try{
  const {rows}=await api('health');
  const box=$('healthRows');box.replaceChildren();
  if(!rows.length)box.append(node('p','No requests observed yet.'));
  for(const r of rows){
   const line=node('p','');
   line.append(node('strong',r.provider+' · '+r.state),node('br',''),
    document.createTextNode([r.route,r.served&&r.served!==r.route?'served '+r.served:'',r.ok+' answered',r.failed+' failed',r.first?r.first+'s to first text':'',r.retry?'retry in '+r.retry+'s':r.duration===undefined?'':r.duration+'s total'].filter(Boolean).join(' · ')));
   box.append(line)
  }
 }catch{$('healthRows').textContent='Status unavailable.'}
}
$('routeHealth').ontoggle=refreshHealth;
setInterval(refreshHealth,3000);
function refreshLimit(){api('quota').then(showLimit).catch(()=>{})}
setInterval(()=>{if(limitState.reset)showLimit(limitState)},30000);
function clearNim(){
 nimKey='';$('nimKey').value='';$('nimHint').textContent='Optional. Cleared on lock or refresh.';showLimit(limitState)
}
on('useNim',()=>{
 const value=$('nimKey').value.trim();$('nimKey').value='';
 if(!/^nvapi-[A-Za-z0-9_-]{16,250}$/.test(value))return tell('Expected an NVIDIA developer key starting with nvapi-.');
 nimKey=value;$('freeFallback').checked=true;routeChanged();
 $('nimHint').textContent='Enabled in this tab. Key checked on first use.';showLimit(limitState)
});
on('forgetNim',()=>{clearNim();routeChanged()});
function routeChanged(){
 $('blockHistory').disabled=!$('blockRoute').checked||!$('freeFallback').checked;
 if($('blockHistory').disabled)$('blockHistory').checked=false;
 const active=canChat();
 $('cloudOn').disabled=!ready&&!active;
 if(!ready&&!chatDefaults){$('cloudOn').checked=active;$('shareHistory').checked=false;$('shareMemory').checked=false}
 syncCloud();showLimit(limitState)
};
for(const id of ['publicRoute','reference','freeFallback','blockRoute','extraRoutes','horde'])$(id).onchange=routeChanged;
const startupVersion=version;
const memoryReady=api('status').then(async data=>{
 if(location.hash!=='#setup')chatDefaults=data.chatSettings||null;
 nimAvailable=!!data.nim;showLimit(data.quota);
 if(data.fastVoice)presets.unshift(['lessac','Lessac · real time']);
 neural=!!data.neural;listVoices();
 ready=data.ready;exists=data.exists;
 windowsAvailable=!!data.windowsAvailable;windowsEnabled=!!data.windowsEnabled;
 $('keyHint').textContent=ready?(data.saved?'Saved key loaded.':'Key loaded for this run.'):'Paste your free OpenRouter key below. No payment required.';
 $('rememberKey').disabled=!data.streaming;
 routeModel=data.adil?'adil/auto':'z-ai/glm-5.3:free';
 if(location.hash==='#setup'&&!ready){
  tab('tools');$('rememberKey').checked=!!data.streaming;
  $('freeKey').focus();$('tools').scrollTop=0
 }
 if(data.freeDefaults&&location.hash!=='#setup'){
  for(const id of ['freeFallback','publicRoute','extraRoutes','blockRoute','earlyVoice'])$(id).checked=true;
  $('blockHistory').disabled=false;
  $('extraHistory').checked=$('blockHistory').checked=false;
  showLimit(data.quota)
 }
 startChat(data.freeDefaults&&location.hash!=='#setup',data.sharedDefaults&&location.hash!=='#setup');status();
 if(windowsEnabled&&exists&&!data.windowsPaused&&location.hash!=='#setup'&&version===startupVersion&&!password)await openWindows(false)
}).catch(()=>tell('Reopen Miri with the launcher.'));
function approveText(body){
 const dialog=$('outbound');
 $('outText').textContent=body.public&&!body.extraRoutes&&!body.block&&!ready&&!nimKey&&!nimAvailable&&!body.reference?JSON.stringify({provider:'OVHcloud',text:body.text},null,2):JSON.stringify(body,null,2);
 dialog.returnValue='cancel';dialog.showModal();
 return new Promise(resolve=>dialog.onclose=()=>{$('outText').textContent='';resolve(dialog.returnValue==='send')})
}
function disableCloud(){
 $('cloudOn').checked=false;$('cloudPreview').checked=true;syncCloud()
}
function syncCloud(){
 stopTrial();
 cloudVersion++;
 if($('outbound').open)$('outbound').close('cancel');
 if(request?.generating)stop();
 const enabled=canChat()&&$('cloudOn').checked;
 for(const id of ['shareHistory','shareMemory']){
  $(id).disabled=!enabled;if(!enabled)$(id).checked=false
 }
 $('blockHistory').disabled=!enabled||!$('blockRoute').checked||!$('freeFallback').checked||!$('shareHistory').checked;
 if($('blockHistory').disabled)$('blockHistory').checked=false;
 $('extraHistory').disabled=!enabled||!$('extraRoutes').checked||!$('freeFallback').checked||!$('shareHistory').checked;
 if($('extraHistory').disabled)$('extraHistory').checked=false;
 $('continuity').disabled=!enabled||!$('shareHistory').checked||!($('blockHistory').checked||$('extraHistory').checked);
 if($('continuity').disabled)$('continuity').checked=false;
 $('shareLocal').disabled=!enabled||!$('shareHistory').checked;
 if($('shareLocal').disabled)$('shareLocal').checked=false;
 for(const h of historyTurns)delete h.shared;
 $('engine').textContent=enabled?'● '+'Adil API':ready?'Enable free AI':'Connect free AI'
}
for(const id of ['cloudOn','shareHistory','shareMemory','shareLocal','blockHistory','extraHistory','continuity'])$(id).onchange=syncCloud;
on('engine',()=>{tab('tools');$('tools').scrollTop=0});
async function connect(key){
 disableCloud();$('freeKey').value='';
 try{
  const remember=$('rememberKey').checked;
  const state=await api('connect',{key,remember});
  ready=state.ready;refreshLimit();
  $('cloudOn').disabled=!canChat();
  $('keyHint').textContent=ready?(state.saved&&remember?'Saved for this Windows account.':'Using a session key.'+(state.saved?' The saved key returns on restart.':'')):'Key removed from this server and PC storage.';
  startChat();
  if(ready){tab('chat');$('message').focus()}
 }catch{tell('Expected an OpenRouter key beginning with sk-or-.')}
}
on('connectKey',()=>{if($('freeKey').value.trim())connect($('freeKey').value.trim())});
on('dropKey',()=>connect(''));
const questions=[
 'I finished my first wooden boat, named Kite. I’m proud but also afraid to show it. Just listen.',
 'Actually I renamed the boat to Tamarind. Please use the new name for this conversation.',
 'Ab meri boat ka naam kya hai? And do you know what day my next interview is?'
];
for(const q of questions)$('labQuestions').append(node('li',q));
let trialJob=null;
function stopTrial(){
 trialJob?.abort();trialJob=null;$('trial').disabled=false;$('cancelTrial').disabled=true
}
on('cancelTrial',stopTrial);
on('trial',async()=>{
 const out=$('results');out.replaceChildren();
 if(!ready||!$('cloudOn').checked)return out.append(node('p','Connect a key and enable cloud conversation first.'));
 const job=new AbortController();trialJob=job;
 $('trial').disabled=true;$('cancelTrial').disabled=false;
 const history=[];
 try{
  for(const [i,text] of questions.entries()){
   const status=node('p','Waiting for reply '+(i+1)+'…');out.append(status);
   const start=performance.now();
   const r=await api('chat',{model:routeModel,cloud:true,context:true,history,text,
    language:'English',style:i?'auto':'listen',depth:'brief'},job.signal);
   if(job!==trialJob)return;
   if(r.problem){status.textContent=r.problem;break}
   const answer=[r.spoken,r.details].filter(Boolean).join('\n');
   const check=[/proud|pride|achievement/i.test(answer)&&/fear|scared|afraid|nervous|vulnerab|anxi|worr/i.test(answer),
    /Tamarind/i.test(answer),/Tamarind/i.test(answer)&&/don.t know|haven.t|not sure|no date|not have|don.t have|unknown|wasn.t|didn.t|not been/i.test(answer)][i];
   status.textContent='Turn '+(i+1)+' · '+(check?'Keyword check passed':'Review manually')+' · '+((performance.now()-start)/1000).toFixed(1)+' s';
   out.append(node('div',answer,'bubble'));
   history.push({role:'user',content:text},{role:'assistant',content:answer})
  }
 }catch{if(job===trialJob)out.append(node('p','Connection interrupted.'))}
 finally{if(job===trialJob)stopTrial()}
});


$('board').ontoggle=async()=>{
 if(!$('board').open)return;
 const box=$('scores');box.replaceChildren();
 try{
  const {rows}=await api('adil/v1/scores');
  for(const task of ['planning','language','support']){
   box.append(node('h3',task));
   for(const r of rows.filter(r=>r.task===task).sort((a,b)=>(b.score??-1)-(a.score??-1)||a.seconds-b.seconds)){
    const detail=node('details','');
    detail.append(node('summary',r.model.split('/').pop().replace(':free','')+' / '+(r.error?'Unavailable':r.score+'/2 in '+r.seconds+' s')),node('p',r.error||r.answer));
    box.append(detail)
   }
  }
 }catch{box.textContent='Reopen with Start Miri Plus to load Adil API.'}
};
$('directory').ontoggle=async()=>{
 if(!$('directory').open)return;
 try{
  const {rows,nim}=await api('adil/v1/models');
  const count=k=>rows.filter(r=>r.route===k).length;
  $('coverage').textContent=rows.length+' listings · '+count('free')+' free routes · '+count('developer')+' NVIDIA developer entries ('+(nim?'key loaded':'no direct key')+') · '+count('reference')+' reference only. Availability varies.';
  const renderList=()=>{
   const term=$('findModel').value.toLowerCase().trim();
   const matched=rows.filter(r=>(r.id+' '+r.name).toLowerCase().includes(term));
   const root=$('modelRows');root.replaceChildren(node('small',matched.length+' matches'));
   for(const r of matched.sort((a,b)=>Number(b.route==='free')-Number(a.route==='free'))){
    const item=node('div','','task');
    item.append(node('strong',r.name),node('p',r.id+' · '+({pool:'Free fallback router',free:'Free candidate',reference:'Excluded',developer:nim?'NVIDIA developer':'Developer key needed'})[r.route]));
    root.append(item)
   }
  };
  $('findModel').oninput=renderList;renderList()
 }catch{$('coverage').textContent='Restart Miri to update this server.'}
};
