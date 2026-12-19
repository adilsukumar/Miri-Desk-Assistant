const assert=require('node:assert/strict'),R=require('./routines');
const cfg={focus:25,break:5,long:15,repeat:true},c=new R.Cycle();
let now=100;c.start(cfg,now);
for(let round=1;round<=4;round++){
 now+=60000;c.tick(now);c.pause(now);assert.equal(c.left,24*60000);
 now+=180000;c.tick(now);assert.equal(c.left,24*60000);c.start(cfg,now);
 now+=24*60000;c.tick(now);assert.equal(c.rounds,round);assert.equal(c.phase,round===4?'long':'break');
 assert.equal(c.left,(round===4?15:5)*60000);
 now+=c.left;c.tick(now);assert.equal(c.phase,'focus');assert.ok(c.running)
}
c.reset();c.start({...cfg,repeat:false},0);c.tick(25*60000);c.tick(30*60000);assert.ok(!c.running);assert.equal(c.rounds,1);
for(const line of ["I'm not studying","I was studying yesterday","I am relaxing tomorrow","should I start focus?","he said I'm working","I'm studying?","don't pause","I want to take a break"])assert.equal(R.intent(line),'',line);
for(const [line,i] of [["I'm studying","working"],["I'm relaxing","resting"],["I’m coding","working"],["pause","pause"],["resume","resume"],["start a pomodoro","start"],["मैं पढ़ रही हूँ","working"],["ഞാൻ പഠിക്കുകയാണ്","working"],["motivAte me","pep"]])assert.equal(R.intent(line),i,line);
assert.equal(R.signal("I feel proud but scared",""),"Bittersweet");
assert.equal(R.signal('बहुत थक गया हूँ',''),'Drained');
assert.ok(R.night(23)&&R.night(4)&&!R.night(5)&&!R.night(21));
assert.ok(R.requestAdvice('I have my exam and only an hour. How should I use it?'));
assert.ok(!R.requestAdvice('Do you remember what I said about my exam?'));
console.log('PASS · 4 rounds, pause/resume, long break, intent negatives, mixed feelings and late hours')
