'use strict';
const Actions=(()=>{
 const wake=/^(?:miri|मिरी|मीरी|മിരി|மிரி|మిరి|ಮಿರಿ|মিরি|ਮਿਰੀ|મિરી|میری)(?=$|[\s,.!?:;،।\-–—])/iu;
 function addressed(s){
  const text=s.trim().normalize('NFC');
  return wake.test(text)?text.replace(wake,'').replace(/^[\s,.!?:;،।\-–—]+/u,'').trim():null
 }
 const units={second:1000,minute:60000,min:60000,hour:3600000,hr:3600000,day:86400000};
 const words='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(' ');
 const amounts={'a':1,'an':1,'thirty':30,'forty':40,'forty five':45,'sixty':60};
 function timeWords(t){
  return t.replace(/\b(forty five|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|sixty)(?= (?:seconds?|minutes?|hours?|days?|[ap]\.?m\.?\b|o'clock))/gi,w=>String(amounts[w.toLowerCase()]||words.indexOf(w.toLowerCase()))).replace(/(\d)\s*o'clock/gi,'$1')
 }
 function reminder(t,now){
  const bad={op:'clarify',reply:'What should I remind you about, and when? Try “Miri, remind me to call Amma tomorrow at 7 pm” or “Miri, remind me in 20 minutes to stretch”.'};
  let body=timeWords(t.replace(/^remind me\b/i,'').replace(/^set (?:a |an )?reminder(?: for me)?\b/i,'').trim());
  let due;
  const delta=body.match(/\bin\s+(\d+)\s*(second|minute|min|hour|hr|day)s?\b/i);
  const abs=body.match(/\b(?:at|for)\s+(\d{1,2})(?:[:.](\d{2}))?\s*([ap]\.?m\.?)?(?=\s|[,!?.]|$)/i);
  if(delta&&abs)return bad;
  if(delta){
   const span=Number(delta[1])*units[delta[2].toLowerCase()];if(span<=0||span>365*86400000)return bad;
   due=now+span;body=body.replace(delta[0],' ')
  }else if(abs){
   let hour=+abs[1],minute=+(abs[2]||0),half=abs[3]?.[0].toLowerCase();
   if(minute>59||hour>23||half&&(!hour||hour>12))return bad;
   if(!half&&hour>=1&&hour<=12&&!abs[2])return {op:'clarify',reply:'Please repeat the reminder with AM or PM so I can set the right time.'};
   if(half)hour=hour%12+(half==='p'?12:0);
   body=body.replace(abs[0],' ');
   const date=new Date(now),day=body.match(/\b(today|tomorrow|\d{4}-\d\d-\d\d)\b/i)?.[0]?.toLowerCase();
   if(day==='tomorrow')date.setDate(date.getDate()+1);
   else if(day&&day!=='today'){
    const [y,m,d]=day.split('-').map(Number);date.setFullYear(y,m-1,d);
    if(date.getMonth()!==m-1||date.getDate()!==d)return bad
   }
   date.setHours(hour,minute,0,0);
   if(date.getHours()!==hour)return bad;
   if(+date<=now&&!day)date.setDate(date.getDate()+1);
   if(+date<=now)return {op:'clarify',reply:'That time has passed. Please choose a future time.'};
   due=+date;body=body.replace(/\b(?:on\s+)?(?:today|tomorrow|\d{4}-\d\d-\d\d)\b/i,' ')
  }else return bad;
  const name=body.replace(/\s+/g,' ').trim().replace(/^(?:[, ]+|to |for |about )+/i,'').replace(/[,. ]+$/,'');
  if(!name||/\b(?:at \d|in \d|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|every|daily|weekly|next week)\b/i.test(name))return bad;
  return {op:'add',due,name,group:'Reminders'}
 }
 function calculate(raw){
  const v=raw.replace(/\s+/g,'').replace(/×/g,'*').replace(/÷/g,'/');
  if(!v||v.length>140||!/^[\d()+*/.\-]+$/.test(v))throw Error();
  let i=0;
  function atom(){
   if(v[i]==='-'){i++;return -atom()}
   if(v[i]==='('){i++;const val=sum();if(v[i++]!==')')throw Error();return val}
   const x=v.slice(i).match(/^(?:\d+(?:\.\d+)?|\.\d+)/);if(!x)throw Error();i+=x[0].length;return +x[0]
  }
  function product(){let a=atom();while(v[i]==='*'||v[i]==='/'){const op=v[i++],b=atom();a=op==='*'?a*b:a/b}return a}
  function sum(){let a=product();while(v[i]==='+'||v[i]==='-'){const op=v[i++],b=product();a=op==='+'?a+b:a-b}return a}
  const result=sum();if(i!==v.length||!Number.isFinite(result)||Math.abs(result)>Number.MAX_SAFE_INTEGER)throw Error();
  return Number(result.toPrecision(14))
 }
 const labels={louder:'Volume up',quieter:'Volume down',mute:'Toggle mute',play:'Play / pause',next:'Next track',previous:'Previous track',back:'Back',home:'Home',wake:'Wake display',mirror:'Mirror & control screen',calculator:'Open Calculator',notepad:'Open Notepad'};
 const actionWords={'volume up':'louder','turn up the volume':'louder','increase volume':'louder','volume down':'quieter','turn down the volume':'quieter','decrease volume':'quieter','toggle mute':'mute','play pause':'play','toggle playback':'play','pause music':'play','next track':'next','previous track':'previous','go home':'home','go back':'back','wake display':'wake','open calculator':'calculator','open notepad':'notepad'};
 // Only compute a self-contained expression, never estimate from isolated numbers.
 function afterCalculation(calculation,intro){
  const normalize=t=>t.toLowerCase().replace(/percent/g,'%').replace(/\s/g,'').replace(/[.!]$/,'');
  const [expr,result]=calculation.answer.slice(0,-1).split(' is ');
  const first=intro.split(/(?<=[.!])\s+/,1)[0];
  return [calculation.answer,result+' is '+expr,result].some(t=>normalize(t)===normalize(first))
    ?intro.slice(first.length).trim():intro
 }
 function firstCalculation(line){
  const text=line.trim().replace(/^(?:please |can you |could you )?(?:what(?:'s| is)|calculate|evaluate|find|how much is|explain (?:why|how))\s+/i,'');
  const percent=text.match(/^(\d{1,7}(?:\.\d{1,6})?)\s*(?:%|percent)\s+of\s+(\d{1,11}(?:\.\d{1,6})?)(?=\s*(?:[?!.](?:\s|$)|$|,\s+(?:then|and|explain)\b|\s+(?:is|and then|and explain)\b))/i);
  if(percent){
   const [,a,b]=percent;
   const places=2+(a.split('.')[1]?.length||0)+(b.split('.')[1]?.length||0);
   const digits=String(BigInt(a.replace('.',''))*BigInt(b.replace('.',''))).padStart(places+1,'0');
   const value=(digits.slice(0,-places)+'.'+digits.slice(-places)).replace(/0+$/,'').replace(/\.$/,'');
   return {answer:a+' percent of '+b+' is '+value+'.',value,end:text.slice(percent[0].length).trim()}
  }
  return null
 }
 function parse(line,now=Date.now()){
  let t=line.trim().replace(/[.?!।]+$/,'').replace(/^(?:please |can you |could you )/i,'').trim();
  const price=t.match(/^(?:what(?:'s| is)|calculate|find)\s+(\d{1,3}(?:\.\d{1,4})?)\s*(?:percent|%)\s+of\s+(\d{1,9}(?:\.\d{1,2})?)[.,?]?\s+(?:and )?then (?:calculate(?: to)?|add|apply) (?:a )?(\d{1,3}(?:\.\d{1,4})?)\s*(?:percent|%) tax on the discounted price$/i);
  if(price&&+price[1]<=100){
   // Fixed-point decimal math, rounding only the final total to cents.
   const fixed=(n,places)=>BigInt(n.split('.')[0]+(n.split('.')[1]||'').padEnd(places,'0'));
   const scale=1000000n,base=fixed(price[2],2);
   const discounted=base*(scale-fixed(price[1],4));
   const tax=discounted*fixed(price[3],4);
   const total=(discounted*scale+tax+scale*scale/2n)/(scale*scale);
   const decimal=(v,n)=>{const digits=v.toString().padStart(n+1,'0');return digits.slice(0,-n)+'.'+digits.slice(-n)};
   const format=(v,n)=>decimal(v,n).replace(/(\.\d\d\d*?)0+$/,'$1');
   return {op:'reply',reply:'The total after discount and tax is '+decimal(total,2)+'.\n\nDiscount '+price[1]+'% of '+price[2]+' = '+format(base*scale-discounted,8)+'\nDiscounted price = '+format(discounted,8)+'\nTax at '+price[3]+'% = '+format(tax,14)+'\nRounded once at the end.'}
  }
  const percent=firstCalculation(t);
  if(percent&&!percent.end&&!/^explain\b/i.test(t))return {op:'reply',reply:percent.answer};
  const indian=t.replace(/[०-९]/g,n=>String(n.charCodeAt(0)-2406));
  const hindi=indian.match(/^(?:मुझे )?(\d+) (मिनट|घंटे) (?:के )?बाद (.+?) (?:की )?याद दिला(?:ना|ओ)$/u);
  if(hindi)t='remind me in '+hindi[1]+(hindi[2]==='मिनट'?' minutes':' hours')+' to '+hindi[3];
  const mal=indian.match(/^(\d+) മിനി(?:റ്റ്|ട്ട്) കഴിഞ്ഞ് (.+?) ഓർമ്മിപ്പിക്കൂ$/u);
  if(mal)t='remind me in '+mal[1]+' minutes to '+mal[2];
  if(/^(?:what.s on my plate|daily briefing|morning briefing|what do i have today|what.s left today)$/i.test(t))return {op:'brief'};
  if(/^(?:what.s on my list|show my list|read my list)$/i.test(t))return {op:'read',group:'Tasks'};
  if(/^(?:my reminders|what.s due|when is my next reminder)$/i.test(t))return {op:'read',group:'Reminders'};
  if(/^(?:what can you do|help|commands)$/i.test(t))return {op:'reply',reply:'I can talk things through, find shared memories, calculate, run a focus timer, keep lists and set reminders. Tools has device controls. Try “Miri, give me a daily briefing”.'};
  if(/^(?:remind me\b|set (?:a |an )?reminder\b)/i.test(t))return reminder(t,now);
  let m=t.match(/^add (.+?) to (?:my |the )?(.{1,55}?) list$/i);
  if(m)return {op:'add',group:m[2],name:m[1],due:null};
  m=t.match(/^add (.+?) to (?:my |the )?(list|groceries|shopping|tasks|todo|to-do|to do)$/i);
  if(m)return {op:'add',group:m[2].toLowerCase()==='list'?'Tasks':m[2],name:m[1],due:null};
  if(/^(?:(?:show|read|list)(?: me)? (?:my )?|what are my )(?:reminders|upcoming reminders)$/i.test(t))return {op:'read',group:'Reminders'};
  if(/^(?:show|read|list)(?: me)? (?:my )?lists$/i.test(t))return {op:'groups'};
  m=t.match(/^(?:show(?: me)?|read|what(?:'s| is) on) (?:my |the )?(.+?) list$/i);
  if(m)return {op:'read',group:m[1]};
  if(/^(?:what(?:'s| is) (?:the )?(?:date|day)(?: today)?|what day is it|today's date)$/i.test(t))return {op:'reply',reply:new Date(now).toLocaleDateString(undefined,{dateStyle:'full'})};
  m=t.match(/^(?:calculate|what is|what's|solve)\s+([0-9().\s+*\-/×÷]+)$/i);
  if(m){try{return {op:'reply',reply:m[1]+' = '+calculate(m[1])}}catch{return {op:'reply',reply:'I can’t evaluate that expression safely.'}}}
  m=t.match(/^(?:set |change )?(?:your |miri.s |voice )?volume(?: to)? (\d{1,3})\s*(?:%|percent)?$/i);
  if(m&&+m[1]<=100)return {op:'volume',value:+m[1]};
  if(/^(?:mute yourself|mute voice|stop speaking)$/i.test(t))return {op:'volume',value:0};
  if(/^(?:speak louder|speak softer|speak quieter)$/i.test(t))return {op:'volume',step:/louder/i.test(t)?10:-10};
  const to=t.toLowerCase().replace(/\b(?:motobook 60|pc|computer)\b/g,'laptop').replace(/\b(?:infinix note 50s|infinix)\b/g,'phone').replace(/\b(?:motopad 60 neo|tab)\b/g,'tablet');
  const mirror=to.match(/^(?:mirror|show|control) (?:my )?(phone|tablet)(?: screen)?$/);
  if(mirror)return {op:'device',target:mirror[1],action:'mirror'};
  const device=to.match(/^(?:on (?:my )?)?(laptop|phone|tablet)[,:]? (.+)$/);
  if(device){
   const target=device[1],action=actionWords[device[2]];
   if(action&&typeof action==='string')return {op:'device',target,action}
  }
  m=to.match(/^(.+?) on (?:my )?(laptop|phone|tablet)$/);
  if(m&&Object.hasOwn(actionWords,m[1]))return {op:'device',target:m[2],action:actionWords[m[1]]};
  if(/^(?:send|delete|install|uninstall|buy|order|call|text|open|run|execute|shut down|restart|schedule|set an alarm|turn on|turn off|add .+ to |remove .+ from )\b/i.test(t)||device||m)return {op:'reply',reply:'I haven’t done that. You can check the supported actions under Tools.'};
  return null
 }
 function route(text,pending,now=Date.now()){
  const fresh=pending&&now-pending.time<120000;
  if(fresh&&/^(?:cancel|never mind|forget it)[.!]?$/i.test(text))return {action:{op:'reply',reply:'Cancelled. Nothing was scheduled.'}};
  if(fresh&&pending.name&&/^(?:(?:today|tomorrow|at|in|on)\b|\d)/i.test(text)){
   const time=/^\d/.test(text)?'at '+text:text;
   const planned=reminder('remind me to '+pending.name+' '+time,now);
   return {action:planned,pending:planned.op==='clarify'?pending:null}
  }
  let action=parse(text,now);
  if(action?.op==='clarify'){
   const name=text.replace(/^(?:please )?remind me(?: to| about)?\s+/i,'').replace(/\b(?:later|at \d+|tomorrow|today)\b[?.! ]*$/i,'').trim();
   if(name&&name!==text&&!/\b(?:in|at|every|daily|next)\s+(?:\d|week|month)/i.test(name))return {action,pending:{name,time:now}};
  }
  if(action?.op==='add'&&action.due&&fresh&&pending.listId&&/^(?:it|that|this|this item)$/i.test(action.name)){
   action={op:'reschedule',id:pending.listId,due:action.due}
  }
  return {action}
 }
 function groundedText(answer){
  // Conversation receives text, never a camera feed or the speaker's vocal tone.
  const unsupported=/\b(?:i (?:can |could )?(?:see|saw|hear|heard|notice|noticed|watch|watched)\b[^.!?\n]{0,90}\b(?:your (?:eyes|face|voice|smile|expression|posture)|you (?:smiling|crying|laughing|blushing))|(?:in your eyes|on your face|from your (?:voice|expression))|your eyes (?:lit|light|sparkle)|you look (?:so |really )?(?:happy|sad|tired|exhausted|excited))\b/i;
  return answer.split('\n').map(line=>line.split(/(?<=[.!?।]) (?=\S)/).filter(sentence=>!unsupported.test(sentence)).join(' ')).join('\n').trim()
 }
 // Match only records already allowed by sourceRows. Keep the original row and
 // text for citations. Compound possessive endings are common in Indic scripts.
 const objects=[
  'bicycle cycle साइकिल साइकल സൈക്കിൾ സൈക്കിള சைக்கிள் சைக்கிள సైకిల్ ಸೈಕಲ್ সাইকেল',
  'bag बैग ബാഗ பை బ్యాగ్ ಬ್ಯಾಗ್ ব্যাগ',
  'phone फोन फ़ोन ഫോൺ ഫോണ போன் ఫోన్ ಫೋನ್ ফোন',
  'camera कैमरा कैमरे ക്യാമറ கேமரா కెమెరా ಕ್ಯಾಮೆರಾ ক্যামেরা',
  'laptop लैपटॉप ലാപ്ടോപ്പ് ലാപ്ടോപ്പ லാപ്‌ടോപ്പ് லேப்டாப் ల్యాప్‌టాప్ ಲ್ಯಾಪ್‌ಟಾಪ್ ল্যাপটপ',
  'guitar गिटार ഗിറ്റാർ கிதார் గిటార్ ಗಿಟಾರ್ গিটার',
  'ukulele उकुलेले യുകുലേലെ'
 ].map(s=>s.normalize('NFC').split(' '));
 const aliases=new Map(objects.flatMap(group=>group.map(t=>[t,group[0]])));
 const stems=[...aliases].filter(([t])=>/[^\x00-\x7f]/.test(t));
 const common=new Set('what which where when who the and was did with you call colour color name buy मेरा मेरी मेरे का क्या है रंग नाम എന്റെ നിറം എന്താണ് என் என்ன நிறம் నా రంగు ఏమిటి ನನ್ನ ಬಣ್ಣ ಯಾವುದು আমার রং কী'.normalize('NFC').split(' '));
 function memoryCandidates(text,previous,eligible){
  const tokens=s=>s.toLowerCase().normalize('NFC').match(/[\p{L}\p{M}\p{N}\u200c\u200d]+/gu)||[];
  const keys=s=>{
   const result=new Set();
   for(const token of tokens(s)){
    if(common.has(token))continue;
    if(token.length>=3||/[^\x00-\x7f]/.test(token))result.add(token);
    if(aliases.has(token))result.add(aliases.get(token));
    else if(/[^\x00-\x7f]/.test(token))for(const [stem,key] of stems)if(token.startsWith(stem))result.add(key);
   }
   return result
  };
  const wanted=keys(text+' '+(previous?.text||''));
  return eligible.filter(r=>r.enabled!==false&&!['Miri','Feedback'].includes(r.type)&&
   (r===previous||[...keys(r.text)].some(k=>wanted.has(k))))
 }
 // Start a short result before its justification. Only split at an explicit
 // boundary, and retain the exact character offset for subsequent speech.
 function openingClause(text){
  const match=/^(.{6,64}?)\s+(?=(?:because|but|since|so that)\s+\S)/i.exec(text);
  if(!match)return 0;
  const prefix=match[1];
  if(/[\n"“”{}]|(?:^|\s)(?:if|unless|not only|only|except|neither|either)\b/i.test(prefix))return 0;
  if(/^(?:[\d.,]+)\s+(?:kmph|km\/h|mph|km per hour|hours?|minutes?|seconds?|percent),?$/i.test(prefix))return prefix.length;
  return prefix.split(/\s+/).length>=4&&/^[\p{L}\p{N}][^.!?]*[\p{L}\p{N}],?$/u.test(prefix)?prefix.length:0
 }
 // Only explicit closing directions or a complete addressed question.
 // The audio worklet invalidates this signal if speech resumes.
 function finishedTurn(text){
  const body=addressed(text);
  if(!body)return false;
  if(/\b(?:just listen|hear me out|no advice|bas suno|keep it (?:short|practical|brief)|no suggestions|give me (?:just )?(?:one|a single) sentence|explain (?:why|your reasoning)|no spoilers|that's all)[.!? ]*$/i.test(body))return true;
  const last=body.trim().split(/[.!?]\s+/).at(-1);
  return /^(?:who|what|which|how|does|do|is|are|can|why|where|when|would|should)\b[^?]{14,}\?$/i.test(last)
    && !/\b(?:and|but|or|if|when|about|for|to|the|a|of|with|because|that|than|between|from|my|your|on)\?$/i.test(last)
    && !/\b(?:send|delete|remind|forget|remove|erase|schedule|transfer|call|cancel|turn off|turn on|buy|order|set|open|close|start|stop)\b/i.test(body)
 }
 return {finishedTurn,openingClause,parse,addressed,labels,calculate,route,groundedText,firstCalculation,afterCalculation,memoryCandidates}
})();
if(typeof module!=='undefined')module.exports=Actions;
