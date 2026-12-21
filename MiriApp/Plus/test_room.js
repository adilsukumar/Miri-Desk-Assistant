'use strict';
const a=require('node:assert/strict');
const events=[];
global.sampleRate=16000;
global.AudioWorkletProcessor=class{port={postMessage:e=>events.push(e)}};
let Capture;
global.registerProcessor=(name,c)=>Capture=c;
require('./room-capture.js');
const capture=new Capture();
function play(ms,amplitude){
 for(let i=0;i<ms;i+=8)capture.process([[new Float32Array(128).fill(amplitude)]])
}
play(800,.001);play(24,.1);play(400,0);
a.equal(events.length,0);
play(400,.08);play(512,0); // pause after wake
a.deepEqual(events.map(e=>e.kind),['start']);
play(800,.05);play(216,0);
a.equal(events.at(-1).kind,'draft');
play(256,.08);play(424,0);
a.equal(events.at(-1).kind,'end');
a.equal(events.at(-1).serial,0); // discarded speculative transcript
a.equal(events.at(-1).id,1);
play(1504,.1);play(424,0);
a.equal(events.at(-1).serial,1);
a.equal(events.at(-1).id,2);
play(30500,.1);
a.ok(events.some(e=>e.limit));
console.log('PASS · audio boundaries, wake gap, draft invalidation, fresh turns and time limit');

const balanced=new Capture();
balanced.port.onmessage({data:{pause:512}});
events.length=0;
function segment(ms,level){
 for(let i=0;i<ms;i+=8)balanced.process([[new Float32Array(128).fill(level)]])
}
segment(1600,.08);segment(416,0);
a.deepEqual(events.map(e=>e.kind),['start','draft']);
segment(1500,.09);segment(720,0);
a.equal(events.at(-1).kind,'draft');
segment(32,0);
a.deepEqual(events.map(e=>e.kind),['start','draft','draft','end']);
a.equal(events.at(-1).serial,2);
console.log('PASS 720 ms intra-question pause preserved, stale transcript replaced');
