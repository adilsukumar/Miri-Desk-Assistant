import worker from './worker.mjs';
import assert from 'node:assert/strict';
const key='a'.repeat(40);
const env={MIRI_DEVICE_TOKEN:key,AI:{run:async (_,d)=>{
 assert.equal(d.messages[1].content,'Hi');
 return {response:'Hi there.\nMore here.'}
}}};
const call=(auth,body)=>worker.fetch(new Request('https://localhost/adil/v1/chat',{
 method:'POST',headers:{authorization:'Bearer '+auth,'content-length':String(body.length)},body
}),env);
assert.equal((await call('invalid','{}')).status,401);
assert.equal((await call(key,'{}')).status,400);
assert.equal((await (await call(key,'{"text":"Hi"}')).json()).details,'More here.');
console.log('PASS edge auth, validation and speech split');
