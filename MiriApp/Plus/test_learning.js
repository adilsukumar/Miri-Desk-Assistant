const m=require('./mind.js'),assert=require('node:assert/strict');
const rows=['My name is Nila','I like coffee','My mother’s birthday is in June','I love painting'].map(
 (text,id)=>({id,text,enabled:true,type:'You'}));
rows[3].enabled=false;
rows.push({text:'I like cats',enabled:true,type:'Miri'});
for(const text of ['What is my name?', 'मेरा नाम क्या है?', 'എന്റെ പേര് എന്താണ്?', 'என் பெயர் என்ன?'])
 assert.deepEqual(m.search(text,rows,true),[rows[0]]);
assert.deepEqual(m.search('അമ്മ birthday',rows,true),[rows[2]]);
assert.deepEqual(m.preferences(rows),rows.slice(0,2));
const history=Array.from({length:77},(_,n)=>({role:'user',content:'previous '+n}));
const p=m.prompt('Tell me more',history,[],[],'warm','auto','Calm',48000);
assert.equal(p.body.history.length,48);
assert.equal(p.body.history.at(-1).content,'previous 76');
console.log('PASS multilingual recall, preferences, exclusions and context window');
