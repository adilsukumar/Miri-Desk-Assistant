'use strict';
const Round=(()=>{
 let answer='',pages=[],page=0,visible=false,popup=null,face='Curious',listening=false;
 const board=document.createElement('canvas').getContext('2d');
 const font='500 27px "Segoe UI", sans-serif';
 board.font=font;
 const segmenter=typeof Intl.Segmenter==='function'&&new Intl.Segmenter(undefined,{granularity:'grapheme'});
 function* clusters(word){
  if(segmenter){for(const {segment} of segmenter.segment(word))yield segment;return}
  // Older webviews lack Intl.Segmenter. Keep marks, Indic conjuncts and joined emoji together.
  let chunk='';
  for(const ch of word){
   if(chunk&&!/[\p{Mark}\p{Emoji_Modifier}\u200d]/u.test(ch)&&
      !/[\u094d\u09cd\u0a4d\u0acd\u0b4d\u0bcd\u0c4d\u0ccd\u0d4d\u200d]$/u.test(chunk)&&
      !(/^\p{Regional_Indicator}$/u.test(chunk)&&/\p{Regional_Indicator}/u.test(ch))){
    yield chunk;chunk=''
   }
   chunk+=ch
  }
  if(chunk)yield chunk
 }
 function wrap(text){
  const lines=[];
  for(const row of text.split(/\r\n?|\n/)){
   let line='';
   const start=lines.length;
   for(const word of row.match(/\s+|\S+/gu)||[]){
    if(board.measureText(line+word).width<=476){line+=word;continue}
    if(!line.trim()&&line&&lines.length>start&&word.trim()){
     lines[lines.length-1]+=line;line=''
    }
    if(line&&word.trim()){
     lines.push(line);line='';
     if(board.measureText(word).width<=476){line=word;continue}
    }
    for(const segment of clusters(word)){
     if(line&&board.measureText(line+segment).width>476){lines.push(line);line=''}
     line+=segment
    }
   }
   lines.push(line)
  }
  const all=[];
  for(let i=0;i<lines.length;i+=11)all.push(lines.slice(i,i+11));
  return all
 }
 function paint(c){
  if(!visible||!pages.length)return false;
  c.save();c.fillStyle='#071e26';c.fillRect(0,0,720,720);
  c.textAlign='center';c.fillStyle=listening?'#ffb794':'#89e4cc';c.font='600 21px Segoe UI';
  c.fillText('M I R I   /   '+face+(listening?'   • MIC':''),360,110,390);
  c.fillStyle='#fff6de';c.textAlign='left';c.font=font;
  const lines=pages[page];
  lines.forEach((line,i)=>{
   const first=line.match(/\p{Letter}/u)?.[0]||'';
   const rtl=/[\p{Script=Arabic}\p{Script=Hebrew}]/u.test(first);
   c.direction=rtl?'rtl':'ltr';c.textAlign=rtl?'right':'left';
   c.fillText(line.trimEnd(),rtl?598:122,360+(i-(lines.length-1)/2)*36,476)
  });
  c.direction='ltr';
  c.textAlign='center';c.fillStyle='#89e4cc';c.font='600 25px Segoe UI';
  c.fillText((page?'‹':' ')+'       '+(page+1)+'  /  '+pages.length+'       '+(page+1<pages.length?'›':' '),360,600);
  c.fillStyle='#24434a';c.fillRect(248,621,224,4);
  c.fillStyle='#89e4cc';c.fillRect(248,621,224*(page+1)/pages.length,4);
  c.restore();return true
 }
 function connected(){
  try{return !!popup&&!popup.closed&&popup.location.origin===location.origin&&popup.location.pathname==='/robot.html'}catch{return false}
 }
 function sync(){
  if(connected()&&popup.Round)popup.Round.receive(answer,page,visible,face,listening)
 }
 function receive(text,n,show,m,mic){
  if(text!==answer){answer=text;pages=text?wrap(text):[]}
  page=Math.min(Math.max(Number.isInteger(n)?n:0,0),Math.max(0,pages.length-1));visible=!!(show&&answer);face=m;listening=mic
 }
 function show(text){receive(text,0,!!text,face,listening);sync()}
 function extend(text){receive(text,page,visible,face,listening);sync()}
 function turn(step){
  if(!Number.isSafeInteger(step))return;
  if(canvas&&window.opener?.Round){window.opener.Round.turn(step);return}
  if(!answer)return;
  if(step===0)visible=!visible;
  else{page=Math.min(Math.max(0,page+step),pages.length-1);visible=true}
  sync()
 }
 function navigate(command){
  if(command==='next page'||command==='previous page')turn(command==='next page'?1:-1);
  else{visible=!!answer&&command==='show answer';sync()}
 }
 function open(){
  if(connected()){popup.focus();sync();return true}
  popup=window.open('/robot.html','_blank','popup,width=720,height=720');
  if(popup)popup.addEventListener('load',sync);
  return !!popup
 }
 function state(m,mic){if(m!==face||mic!==listening){face=m;listening=mic;sync()}}
 function bind(canvas,active){
  canvas.addEventListener('click',e=>{
   if(!active())return;
   const b=canvas.getBoundingClientRect(),side=Math.min(b.width,b.height);
   const x=.5+(e.clientX-b.left-b.width/2)/side,y=.5+(e.clientY-b.top-b.height/2)/side;
   if(!side||x<0||x>1||y<.22||y>1)return;
   turn(x<.38?-1:x>.62?1:0)
  });
  window.addEventListener('keydown',e=>{
   if(!active()||!answer||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.isComposing||
      e.target?.isContentEditable||e.target?.matches?.('input,textarea,select,button'))return;
   const k={ArrowLeft:-1,ArrowRight:1,PageUp:-1,PageDown:1,Home:-pages.length,End:pages.length,' ':0}[e.key];
   if(typeof k==='number'){e.preventDefault();turn(k)}
  })
 }
 const canvas=document.getElementById('round');
 if(canvas){
  bind(canvas,()=>true);
  canvas.ondblclick=()=>document.fullscreenElement?document.exitFullscreen():canvas.requestFullscreen();
  const ctx=canvas.getContext('2d');
  window.addEventListener('load',()=>window.opener?.Round?.sync());
  setInterval(()=>{
   if(!window.opener||window.opener.closed){show('');window.close();return}
   if(paint(ctx))return;
   ctx.fillStyle='#071e26';ctx.fillRect(0,0,720,720);ctx.fillStyle='#9aefdc';
   const blink=Date.now()%4100<145;
   for(const x of [235,485]){ctx.beginPath();ctx.ellipse(x,315,42,blink?5:68,0,0,Math.PI*2);ctx.fill()}
   ctx.strokeStyle='#ffcbab';ctx.lineWidth=14;ctx.lineCap='round';ctx.beginPath();
   ctx.arc(360,396,64,.16*Math.PI,.84*Math.PI);ctx.stroke();
   ctx.textAlign='center';ctx.font='24px Segoe UI';ctx.fillText(face+(listening?' • MIC':''),360,570)
  },80)
 }
 return {show,extend,state,paint,turn,open,sync,receive,bind,wrap,navigate,connected,reading:()=>visible}
})();
window.Round=Round;
