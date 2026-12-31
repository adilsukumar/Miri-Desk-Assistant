const assert=require("node:assert/strict"), vm=require("node:vm"), fs=require("node:fs");
function trial(id,serial,resume=false,question=false){
 const events=[];
 let room;
 class Processor {constructor(){this.port={postMessage:event=>events.push(event)}}}
 vm.runInNewContext(fs.readFileSync(__dirname+"/room-capture.js","utf8"),{
   sampleRate:16000,AudioWorkletProcessor:Processor,registerProcessor:(_,C)=>{room=new C()}
 });
 const send=data=>room.port.onmessage({data});
 const frames=(n,level)=>{for(let k=0;k<n;k++)room.process([[new Float32Array(128).fill(level)]])};
 send({pause:512});
 frames(185,.1);frames(17,0);
 assert.equal(events.at(-1).kind,"draft");
 send({complete:id,serial,question});
 if(resume)frames(25,.1);
 frames(100,0);
 return events.find(e=>e.kind==="end").tail
}
assert.equal(trial(1,1),400);
assert.equal(trial(2,1),752);
assert.equal(trial(1,2),752);
assert.equal(trial(1,1,true),752);
assert.equal(trial(1,1,false,true),576);
assert.equal(trial(1,1,true,true),752);
