const a=require('node:assert/strict'),x=require('./skills.js');
a.equal(x.groundedText("That's such a beautiful achievement, sweetheart. I can see the excitement in your eyes. You did something special by putting your heart into it."),"That's such a beautiful achievement, sweetheart. You did something special by putting your heart into it.");
a.equal(x.groundedText('I heard the sadness in your voice.'),'');
a.equal(x.groundedText('You said sharing it feels scary.'),'You said sharing it feels scary.');
const base=new Date(2026,11,17,18,30).valueOf();
for(const q of ['Marry what time is it','We were talking about Miri, remind me','Hi there!','Mirian, tell me','ask Miri now','Hey Miri, let’s go']) a.equal(x.addressed(q),null);
for(const q of ['Miri, time','MIRI! time','मिरी time','മിരി, time','miri time'])a.equal(x.addressed(q),'time');
for(const [q,task,mins] of [
 ['remind me in 20 minutes to call home','call home',20],
 ['remind me to call Amma tomorrow at 7 pm','call Amma',1470],
 ['remind me at 7:30 PM to leave','leave',60],
 ['remind me to cook at 19:00','cook',30],
 ['remind me to stretch in ten minutes','stretch',10],
 ['set a reminder for tomorrow at 9 am to read','read',870],
 ['remind me at 7 p.m. to eat','eat',30],
 ['remind me at 18:00 to write','write',1410]
]){const r=x.parse(q,base);a.equal(r.name,task,q);a.equal((r.due-base)/60000,mins,q)}
for(const t of ['at 7','at 43:00','in 0 minutes','next Monday at 3 pm','at 09:00 today','later'])a.equal(x.parse('remind me to pack '+t,base).op,'clarify',t);
a.equal(x.parse('add milk to my shopping list').name,'milk');
a.equal(x.parse('what is on my shopping list').group,'shopping');
a.equal(x.parse('volume up on my phone').action,'louder');
a.equal(x.parse('open calculator on laptop').action,'calculator');
a.equal(x.parse('on my tablet, go home').action,'home');
a.equal(x.parse('set your volume to 40 percent').value,40);
a.equal(x.parse('calculate (5 - 2) * 4').reply,'(5 - 2) * 4 = 12');
a.throws(()=>x.calculate('4/0'));
a.throws(()=>x.calculate('process.exit()'));
const follow=x.route('remind me to water my plants later',null,base);
a.equal(follow.pending.name,'water my plants');
a.equal(x.route('in ten minutes',follow.pending,base+1000).action.due,base+601000);
a.equal(x.route('remind me about it tomorrow at 6 pm',{time:base,listId:'abc'},base).action.id,'abc');
a.equal(x.route('remind me about it tomorrow at 6 pm',{time:base,listId:'abc'},base+180000).action.id,undefined);
a.equal(x.parse('मुझे २० मिनट बाद पानी पीने की याद दिलाना',base).due,base+1200000);
a.equal(x.parse('mirror my tablet').action,'mirror');
console.log('PASS · wake boundaries, local reminders, lists, tools, calculator, device requests');
a.equal(x.parse('What is 7.5% of 240?').reply,'7.5 percent of 240 is 18.');
a.equal(x.firstCalculation('Explain why 0.1 percent of 0.3 is tiny.').value,'0.0003');
for(const t of ['10% of 1,000','7% of 12 + 4','10% of 99kg'])a.equal(x.firstCalculation(t),null);
const calc=x.firstCalculation('7.5% of 240');
const total='After discount and tax, the total is 233.1.';
a.equal(x.afterCalculation(calc,calc.answer+' '+total),total);
a.equal(x.afterCalculation(calc,'18 is 7.5% of 240.'),'');
a.equal(x.afterCalculation(calc,'18.5 is different.'),'18.5 is different.');
const bill=x.parse('What is 7.5% of 240? Then calculate 5% tax on the discounted price.');
a.ok(bill.reply.startsWith('The total after discount and tax is 233.10.'));
a.ok(bill.reply.includes('Tax at 5% = 11.10'));
a.equal(x.parse('What is 25% of 10, then add 5% tax on the discounted price?').reply.split('\n')[0],'The total after discount and tax is 7.88.');
a.equal(x.parse('What is 25% of 10, then add 5% tax on the original price?'),null);
a.equal(x.parse('What is 7.5% of 240? Then calculate to 5% tax on the discounted price.').reply,bill.reply);

for(const [text,first] of [
 ['40 km per hour because travel time differs.', '40 km per hour'],
 ['45 kmph, since time now drives the average.', '45 kmph,'],
 ['It moves hot air around but cannot remove heat.', 'It moves hot air around'],
 ['Only open it if safe because conditions change.', ''],
 ['I am not only happy but proud.', ''],
 ['The result is 3.14', ''],
 ['Take the first step becau', '']
]){
 const at=x.openingClause(text);
 a.equal(text.slice(0,at),first);
 a.equal(first+text.slice(at),text)
}
