'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
function setup(fallback=false){
 const events={},draw=[],board={measureText:text=>({width:[...text].length*40})};
 const window={addEventListener:(type,cb)=>events[type]=cb};
 const document={createElement:()=>({getContext:()=>board}),getElementById:()=>null};
 vm.runInNewContext(fs.readFileSync(__dirname+'/screen.js','utf8'),{window,document,Intl:fallback?{}:Intl});
 const round=window.Round;
 round.bind({addEventListener:window.addEventListener,getBoundingClientRect:()=>({left:0,top:0,width:1200,height:720})},()=>true);
 const ctx={save(){},restore(){},fillRect(){},fillText(text,x){draw.push({text,x,dir:this.direction})}};
 return {round,draw,events,paint(){draw.length=0;return round.paint(ctx)}}
}
for(const fallback of [false,true]){
 const {round,draw,events,paint}=setup(fallback);
 for(const cluster of ['👩🏽‍💻','🇮🇳','कि','ക്ക','é','நி','👨‍👩‍👧‍👦']){
  const word=cluster.repeat(200);
  const pages=round.wrap(word);
  assert.equal(pages.flat().join(''),word);
  for(const page of pages){
   assert.ok(page.length<=11);
   for(const line of page)assert.ok(line&&line.split(cluster).every(s=>!s))
  }
 }
 assert.equal(round.wrap('a\r\nb').flat().join('|'),'a|b');
 const long=Array.from({length:32},(_,i)=>'line '+i).join('\n');
 round.show(long);
 function page(n,total=3){assert.ok(paint());assert.ok(draw.at(-1).text.includes(n+'  /  '+total),draw.at(-1).text)}
 function key(key,extra={}){let handled=false;events.keydown({key,...extra,preventDefault(){handled=true}});return handled}
 page(1);assert.equal(key('End'),true);page(3);
 round.extend(long+'\nextra\nmore');page(3,4);
 assert.equal(key('PageDown'),true);page(4,4);
 key('Home');page(1,4);key('ArrowRight');page(2,4);
 assert.equal(key('Home',{target:{matches:()=>true}}),false);page(2,4);
 assert.equal(key('ArrowLeft',{altKey:true}),false);
 events.click({clientX:1190,clientY:360});page(2,4);
 events.click({clientX:690,clientY:360});page(3,4);
 events.click({clientX:600,clientY:360});assert.equal(paint(),false);
 round.navigate('show answer');page(3,4);
 round.show('سلام\nEnglish');page(1,1);
 assert.deepEqual(draw[1],{text:'سلام',x:598,dir:'rtl'});
 assert.deepEqual(draw[2],{text:'English',x:122,dir:'ltr'});
 round.show('');assert.equal(paint(),false);assert.equal(key(' '),false)
}
console.log('PASS round display paging, streaming, navigation, bidi and graphemes');
