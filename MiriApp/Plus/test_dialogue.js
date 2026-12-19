// Conversation regression tests. Run with node dialogue.js
const {Dialogue:d}=require('./mind.js'),assert=require('node:assert/strict');
const rows=['My favorite colour is green','My favorite color is blue','Actually, my favorite color is purple'].map((text,i)=>({text,date:'2026-12-1'+i,type:'You',enabled:true}));
const q='What is my favorite colour?';
assert.match(d.lookup(q,rows.slice(0,2)).answer,/different answers/);
assert.match(d.lookup(q,rows).answer,/purple/);
rows[2].enabled=false;assert.doesNotMatch(d.lookup(q,rows).answer,/purple/);
const c=d.support();c.start();
assert.match(c.next('I am proud but nervous about my presentation'),/Both/);
c.next('The first slide');assert.match(c.next('one step'),/30 seconds/);
assert.equal(c.active,false);
console.log('PASS conflict resolution and multi-turn check-in');
