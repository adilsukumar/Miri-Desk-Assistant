// Mono PCM at 16 kHz. Detect boundaries on the audio clock even in background tabs.
class RoomCapture extends AudioWorkletProcessor {
 constructor(){
  super();
  this.pre=[];this.active=null;this.noise=.001;this.hits=0;this.id=0;
  this.pause=384;
  this.port.onmessage=({data})=>{
   if(data.reset){this.pre=[];this.active=null;this.hits=0}
   if(data.pause)this.pause=data.pause;
   if(data.complete===this.id&&data.serial===this.serial&&this.preview){
    this.confirmed=data.serial;
    this.closeDelay=data.question?576:400
   }
  };
 }
 process(inputs){
  const x=inputs[0]?.[0];
  if(!x)return true;
  const pcm=new Int16Array(x.length);
  let sum=0;
  for(let i=0;i<x.length;i++){
   sum+=x[i]*x[i];pcm[i]=Math.max(-32768,Math.min(32767,x[i]*32767))
  }
  const rms=Math.sqrt(sum/x.length),ms=x.length*1000/sampleRate;
  const voiced=rms>Math.max(this.active ? .005 : .009,this.noise*3.4);
  if(!this.active){
   this.pre.push(pcm);
   if(this.pre.length*ms>300)this.pre.shift();
   if(!voiced)this.noise=.985*this.noise+.015*Math.min(.012,rms);
   this.hits=Math.max(0,this.hits+(voiced?ms:-2*ms));
   if(this.hits<56)return true;
   this.active=this.pre;this.pre=[];this.hits=0;this.tail=0;this.duration=56;this.preview=false;this.confirmed=0;this.serial=0;this.nextTry=0;
   this.port.postMessage({kind:'start',id:++this.id});
  }else{
   this.active.push(pcm);this.duration+=ms;
   this.tail=voiced?0:this.tail+ms;
  }
  const speech=this.duration-this.tail;
  // Compound questions often have a sentence break longer than half a second.
  // Keep Quick explicit. Balanced can overlap local decoding with that pause.
  const pause=speech<850||(this.pause===512&&speech>1250)?Math.max(752,this.pause):this.pause;
  // A local draft can overlap the end pause. More speech invalidates that draft.
  if(voiced)this.preview=false;
  // Only an addressed, locally decoded closing cue can shorten Balanced.
  const closed=this.pause===512&&this.preview&&this.serial>0&&this.confirmed===this.serial;
  const final=this.tail>=(closed?this.closeDelay:pause)||this.duration>30000;
  if(!final&&!this.preview&&this.tail>=112&&speech>900&&this.duration>=this.nextTry){
   this.preview=true;this.serial++;this.nextTry=this.duration+840;
   const draft=new Int16Array(this.active.length*x.length+3072);
   this.active.forEach((part,i)=>draft.set(part,i*x.length));
   this.port.postMessage({kind:'draft',id:this.id,serial:this.serial,audio:draft},[draft.buffer])
  }
  if(final){
   const audio=new Int16Array(this.active.length*x.length);
   this.active.forEach((part,i)=>audio.set(part,i*x.length));
   this.port.postMessage({kind:'end',id:this.id,serial:this.preview?this.serial:0,audio,tail:this.tail,limit:this.duration>30000},[audio.buffer]);
   this.active=null
  }
  return true;
 }
}
registerProcessor('room-capture',RoomCapture);
