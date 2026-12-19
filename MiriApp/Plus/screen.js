'use strict';
const Round=(()=>{
 let answer='',pages=[],page=0,visible=false,popup=null,face='Curious',listening=false;
 const board=document.createElement('canvas').getContext('2d');
 const font='500 27px "Segoe UI", sans-serif';
 board.font=font;
 const segmenter=new Intl.Segmenter(undefined,{granularity:'grapheme'});
 function wrap(text){
  const lines=[];
  for(const row of text.split('\n')){
   let line='';
   for(const word of row.match(/\s+|\S+/gu)||[]){
    if(board.measureText(line+word).width<=476){line+=word;continue}
    if(line){lines.push(line);line=''}
    for(const {segment} of segmenter.segment(word)){
     if(board.measureText(line+segment).width>476){lines.push(line);line=''}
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
  lines.forEach((line,i)=>c.fillText(line,122,360+(i-(lines.length-1)/2)*36,476));
  c.textAlign='center';c.fillStyle='#89e4cc';c.font='600 25px Segoe UI';
  c.fillText('‹       '+(page+1)+'  /  '+pages.length+'       ›',360,600);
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
  page=Math.min(Math.max(n,0),Math.max(0,pages.length-1));visible=show;face=m;listening=mic
 }
 function show(text){receive(text,0,!!text,face,listening);sync()}
 function extend(text){receive(text,page,visible,face,listening);sync()}
 function turn(step){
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
   const b=canvas.getBoundingClientRect(),x=(e.clientX-b.left)/b.width;
   if((e.clientY-b.top)/b.height<.22)return;
   turn(x<.38?-1:x>.62?1:0)
  });
  window.addEventListener('keydown',e=>{
   if(!active())return;
   const k={ArrowLeft:-1,ArrowRight:1,' ':0}[e.key];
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
