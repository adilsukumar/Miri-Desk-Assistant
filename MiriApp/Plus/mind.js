'use strict';
const Dialogue=(()=>{
 const name=/^(?:actually[,\s]+|correction[,: ]+|no[,\s]+)?(?:my name is|call me|mera naam|मेरा नाम|എന്റെ പേര്|என் பெயர்|నా పేరు|ನನ್ನ ಹೆಸರು|আমার নাম)\s+([^,.!?\n।]{1,55})[.!।]?$/iu;
 const favorite=/^(?:actually[,\s]+|correction[,: ]+|no[,\s]+)?my (?:favorite|favourite|preferred) ([a-z ]{1,35}?) is (.{1,90})$/i;
 function fact(text){
  if(/[?？]/.test(text))return null;
  const n=text.trim().match(name),f=text.trim().match(favorite);
  if(n)return {key:'name',value:n[1].replace(/\s+(?:hai|है)$/iu,'')};
  if(f)return {key:f[1].toLowerCase().replace('colour','color'),value:f[2].replace(/[.!]$/,'')};
  return null
 }
 function lookup(text,rows){
  const q=text.trim().replace(/[?!.।]+$/,'');
  const kind=/^(?:what(?:'s| is) my name|who am i|mera naam kya(?: hai)?|मेरा नाम क्या(?: है)?|എന്റെ പേര്(?: എന്താണ്)?|என் பெயர் என்ன|నా పేరు ఏమిటి|ನನ್ನ ಹೆಸರು ಏನು|আমার নাম কি)$/iu.test(q)?'name':
    q.match(/^what(?:'s| is) my (?:favorite|favourite|preferred) ([a-z ]+)$/i)?.[1].toLowerCase().replace('colour','color');
  if(!kind)return null;
  const matches=rows.filter(r=>r.enabled&&r.type!=='Miri'&&fact(r.text)?.key===kind)
   .sort((a,b)=>Date.parse(b.date)-Date.parse(a.date));
  if(!matches.length)return null;
  const current=matches[0],value=fact(current.text).value;
  const conflict=matches.some(r=>fact(r.text).value.toLowerCase()!==value.toLowerCase());
  const explicit=/^(?:actually|correction|no[ ,])/i.test(current.text);
  const answer=conflict&&!explicit?'I found different answers. Which one should I use?':
   (kind==='name'?'I have your name as ':'Your '+kind+' preference is ')+value+'.'+(conflict?' I used your latest correction.':'');
  return {answer,matches}
 }
 // Extract from enabled user evidence only, including records older than
 // the provider window. Recompute on each lookup so forgetting is immediate.
 const eventWords=[
  /\b(?:demo|demonstration|presentation|pitch)\b/i,
  /\b(?:show|exhibition|gallery|photo series|series)\b|ഫോട്ടോ ഷോ/iu,
  /\b(?:reading|poem|poetry|recital)\b|കഥ|വായന|വായിക്ക/iu,
  /\b(?:exam|test|pariksha)\b|പരീക്ഷ|परीक्षा/iu,
  /\b(?:interview|sakshatkar)\b|ഇന്റർവ്യൂ|इंटरव्यू/iu,
  /\b(?:appointment|consultation)\b|അപ്പോയിന്റ്/iu,
  /\b(?:meeting|meetup)\b|മീറ്റിംഗ്|मीटिंग/iu,
  /\b(?:flight|plane)\b|വിമാന/iu,
  /\b(?:rehearsal|practice)\b|റിഹേഴ്സൽ/iu
 ];
 const revision=/\b(?:actually|correction|rescheduled|postponed|moved to|changed to|now set for|badal gaya)\b|തിരുത്ത|മാറ്റി|सुधार/iu;
 const uncertain=/\b(?:if|maybe|suppose|imagine|might|probably|tentative|hypothetically|example|pretend|perhaps|could|agar|shayad|not|cancelled|canceled|nahi|instead of)\b|[?？]|ഒരുപക്ഷേ|റദ്ദാ|അല്ല|शायद/iu;
 const day=/\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|somvaar|mangalvaar|budhvaar|guruvaar|shukravaar|shanivaar|ravivaar)\b|(?:തിങ്കള|ചൊവ്വ|ബുധന|വ്യാഴ|വെള്ളിയ|ശനിയ|ഞായറ)ാഴ്ച|सोमवार|मंगलवार|बुधवार|गुरुवार|शुक्रवार|शनिवार|रविवार/giu;
 function grounded(text,rows){
  const q=text.trim().normalize('NFC');
  if(q.length>400)return null;
  const named=q.replace(/^what(?:'s| is| was) the name of my (.+?)[?.! ]*$/iu,"What is my $1 called?").match(/^(?:what(?:'s| is| was) (?:the name of )?my ([\p{L} -]{1,38}?)(?:['’]s name| called| named)|what (?:did i|do i) call my ([\p{L} -]{1,38})|mer[aei] ([\p{L} -]{1,38}) ka naam kya (?:hai|tha)|എന്റെ ([\p{L}\p{M} -]{1,38}?)യുടെ പേര് എന്താണ്)[?.! ]*$/iu);
  const groups=eventWords.filter(rx=>rx.test(q));
  const schedule=groups.length===1&&
   (/\b(?:my|our|mer[ai]|ab|updated|corrected|now|remember)\b|എന്റെ|ഇപ്പോൾ|ഓർമ്മ|मेरा/iu.test(q)||rows.some(r=>r.enabled&&r.type==='You'&&groups[0].test(r.text)))&&/(?:\b(?:when|where (?:is|was|will)|what (?:day|time)|day and time|kab|din|time kya|kitne baje)\b|ദിവസ|മണിക്ക്|സമയ|कब)/iu.test(q)&&
   /[?？]|\b(?:when is|what day|what time|remind me when|tell me when)\b|ഓർമ്മയുണ്ടോ/iu.test(q)&&
   !/\b(?:should|would|could|if|plan|prepare|explain|why|how|suggest|hypothetical|recommend)\b/i.test(q);
  const fee=/^(?:how much did i pay (?:to enter|for (?:entry|registration|the tickets?))|entry ke liye maine kitne paise diye|പങ്കെടുക്കാൻ ഞാൻ എത്ര രൂപ കൊടുത്തു)/iu.test(q);
  const topic=q.replace(/[?.! ]+$/u,'').match(/^(?:(?:what (?:did i (?:say|tell you|mention|share)|do you remember) about|do you remember what i (?:said|told you) about) (.{2,120})|maine (.{2,120}) ke baare mein kya (?:kaha|bataya)(?: tha)?|(.{2,120}) കുറിച്ച് ഞാൻ എന്താണ് പറഞ്ഞത്)$/iu);
  const recipient=/^(?:who (?:was (?:the|my) (?:invitation|message|draft) for|did i want to (?:invite|message|text))|kiske liye (?:message|invitation) tha|ആർക്കാണ് സന്ദേശം എഴുതിയത്)/iu.test(q);
  const past=/^(?:who|where|what|which|why)\b/i.test(q)&&
   /\b(?:did i|was i|did we|were we|my|making me|made me|was bringing|was supposed|was meant|promised|agreed)\b/i.test(q)&&
   !/\b(?:should|could|would|might|if|recommend|suggest|pretend|can i|why does|how to)\b/i.test(q);
  if(!named&&!schedule&&!fee&&!topic&&!recipient&&!past)return null;
  const evidence=rows.filter(r=>r.enabled&&['You','Plan','Person','Other','Moment','Preference'].includes(r.type)&&r.text)
   .sort((a,b)=>Date.parse(b.date)-Date.parse(a.date));
  const missing={answer:'I can’t verify that from the available notes.',matches:[]};
  const conflict=matches=>({answer:'I found different possibilities. Which one should I use?',matches:matches.slice(0,4)});
  if(recipient){
   const draft=evidence.find(r=>r.type==='You'&&/(?:\b(?:write|draft|compose)\b.*\b(?:invitation|message|text|note)\b|message likh|സന്ദേശം എഴുതൂ)/iu.test(r.text)&&!/[?？]/.test(r.text));
   if(!draft||draft.text.length>400)return missing;
   // Quote the request itself, including the user's spelling and direction.
   return {answer:'You asked me to draft this — “'+draft.text+'”',matches:[draft]}
  }
  if(topic&&!schedule){
   const key=topic.slice(1).find(Boolean).replace(/^(?:my|the|our|എന്റെ)\s+/iu,'');
   const matches=Mind.topicMatches(key,evidence.filter(r=>r.text.length<=400&&!/[?？]/.test(r.text))).slice(0,4);
   if(!matches.length)return missing;
   return {answer:'You wrote “'+matches[0].text+'”',matches}
  }
  if(fee){
   const matches=evidence.filter(r=>r.text.length<=240&&/(?:\b(?:entry|enter|ticket|registration|admission)\b|പങ്കെടുക്ക|പ്രവേശന)/iu.test(r.text)&&
    /\b(?:paid|cost|fee|paise|rupaye|free)\b|രൂപ|കൊടുത്തു|₹/iu.test(r.text)&&
    /[0-9₹$]|\b(?:free|nothing|zero)\b/i.test(r.text)&&!uncertain.test(r.text));
   return !matches.length?missing:matches.length>1?conflict(matches):{answer:'Your note says “'+matches[0].text+'”',matches}
  }
  if(named){
   const key=named.slice(1).find(Boolean).toLowerCase().trim();
   const facts=[];
   for(const r of evidence){
    const t=r.text.trim().replace(/^(?:actually|correction|തിരുത്തൽ)[,:. ]+/iu,'');
    const m=t.match(/^(?:my ([\p{L} -]{1,38}?)(?:['’]s name is| is (?:called|named))|mer[aei] ([\p{L} -]{1,38}) ka naam|എന്റെ ([\p{L}\p{M} -]{1,38}?)യുടെ പേര്) ([\p{L}\p{M}\d'’ -]{1,70})[.!।]?$/iu);
    if(!m||m.slice(1,4).find(Boolean).toLowerCase().trim()!==key||uncertain.test(t))continue;
    facts.push({r,value:m[4].replace(/ hai$/i,'')})
   }
   if(!facts.length)return missing;
   const matches=facts.map(f=>f.r),first=facts[0];
   if(facts.some(f=>f.value!==first.value)&&!revision.test(first.r.text))return conflict(matches);
   return {answer:first.value+'.',matches:matches.slice(0,3)}
  }
  if(!schedule){
   const found=Mind.recallPassages(q,evidence);
   if(found===null)return null;
   if(!found.length)return missing;
   if(found.length>1&&!revision.test(found[0].text))return conflict(found);
   return {answer:'You said “'+found[0].text+'”',matches:found.slice(0,4)}
  }
  const matches=[];
  for(const r of evidence){
   if(!groups[0].test(r.text)||r.text.length>2000||/[?？]/.test(r.text))continue;
   const lines=r.text.split(/(?<=[.!।])\s+|\n/u);
   const dates=lines.filter(l=>Array.from(l.matchAll(day)).length);
   if(!dates.length){
    if(!matches.length&&/(?:cancelled|canceled|postponed|rescheduled|moved to|changed to|റദ്ദാ)/iu.test(r.text))return {answer:'The last update I can verify is “'+r.text.slice(0,220)+'”',matches:[r]};
    continue
   }
   if(dates.length!==1||Array.from(dates[0].matchAll(day)).length!==1||uncertain.test(dates[0])||dates[0].length>220||eventWords.filter(rx=>rx.test(r.text)).length>1){
    if(!matches.length)return missing;
    continue
   }
   matches.push({r,quote:dates[0].trim()})
  }
  if(!matches.length)return missing;
  const latest=matches[0],sources=matches.map(m=>m.r);
  if(matches.some(m=>m.quote!==latest.quote)&&!revision.test(latest.r.text))return conflict(sources);
  // Include the original title/venue only for a single identifiable event.
  // Stop before the superseded weekday, even if it shares a sentence.
  let detail='';
  if(/\b(?:venue|title|naam|location)\b|പേരും|സ്ഥല/iu.test(q)){
   const originals=matches.filter(m=>!revision.test(m.r.text));
   if(originals.length===1){
    const earlier=originals[0].r.text.split(day)[0].trim();
    if(earlier&&earlier.length<=240&&!uncertain.test(earlier)&&!latest.quote.includes(earlier))
     detail=' You also wrote “'+earlier+'”';
   }
  }
  // A date-only correction can explicitly keep the original venue.
  if(/\b(?:where|location|venue)\b/i.test(q)&&/\bsame (?:location|hall|room|venue|place)\b/i.test(latest.r.text)){
   const prior=matches.slice(1).map(m=>m.quote.match(/\b(?:at|in|inside)\s+([A-Z][\w'-]*(?: [A-Z\d][\w'-]*){0,5})[.! ]*$/)?.[1])
    .filter(x=>x&&!/^(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b/.test(x));
   if(prior.length&&new Set(prior).size===1)detail+=' The earlier location was “'+prior[0]+'”.'
  }
  return {answer:'Your latest note says “'+latest.quote+'”'+detail,matches:sources.slice(0,4)}

 }
 function support(){
  let stage=0,topic='',burden='';
  return {
   get active(){return !!stage},
   reset(){stage=0;topic=burden=''},
   start(){this.reset();stage=1;return 'What’s on your mind? I’ll keep this check-in local. You can say “Miri, end check-in” anytime.'},
   next(text){
    if(/^(?:cancel|end check-in|stop check-in|never mind)[.!]?$/i.test(text)){this.reset();return 'We can leave it there.'}
    if(stage===1){
     topic=text;stage=2;
     const good=/proud|happy|finally|won|passed|excited|खुश|സന്തോഷം/i.test(text);
     const hard=/worried|nervous|afraid|scared|anxious|stress|डर|പേടി/i.test(text);
     return (good&&hard?'It sounds like there’s excitement and some worry here. Both can be true.':good?'I’m glad you shared that little win with me.':hard?'That sounds unsettling. We can take it slowly.':'I’m listening.')+' '+(good&&!hard?'Which moment would you want to hold onto?':'Which part keeps coming back to you?')
    }
    if(stage===2){
     burden=text;stage=3;
     return 'Would you like me to listen, help with one small step, or put this into a journal entry?'
    }
    const short=burden.slice(0,95)+(burden.length>95?'…':'');
    const recap='\n\nIn your words\n'+topic+'\n\nWhat stayed with you\n'+burden;
    if(/journal|entry|recap|summar/i.test(text)){this.reset();return 'Here’s your check-in. You can save it to Memory if you like.'+recap}
    if(/help|step|plan|advice/i.test(text)){
     const both=topic+' '+burden;
     const tip=/present|interview|demo|stage/i.test(both)?'Record just the first 30 seconds privately. Listen once and choose one sentence to make clearer.':
      /exam|study|studying|syllabus/i.test(both)?'Close your notes and try one practice question. Circle only the first place you get stuck and review that bit.':
      /friend|fight|argument/i.test(both)?'Draft one sentence about what happened and one about what you need. Read it back before deciding whether to send it.':
      'Write down one action you control that would take under five minutes. You can stop after that.';
     this.reset();return tip+recap
    }
    if(/listen|vent|quiet|company/i.test(text)){this.reset();return 'I’m here with you. We can let “'+short+'” sit for a bit without trying to fix it.'}
    return 'I can listen, suggest a step, or show a journal entry. Which would feel right?'
   }
  }
 }
 return {support,lookup,fact,grounded}
})();
'use strict';
// Exact recall never asks a generator to reconstruct a memory.
const Mind=(()=>{
 const stop=new Set(("a an the am are is was were be been and or of for from to into in on at with about by do did does have has had how what which where when who why whose can could would will please tell show say said remind me my mine we our us i you your earlier did previously before last first ever again gave give recall remember mention mentioned told asked ask know called call name named exact exactly detail details original words that this it all got much many any anything something everything really there here some as like want should look up search find memory memories").split(' '));
 const alias={bicycle:'bike',bicycles:'bike',bikes:'bike',favourite:'favorite',fav:'favorite',colour:'color',colours:'color',colors:'color',petrol:'gas',automobile:'car',cat:'cat',kitty:'cat',puppy:'dog',doggy:'dog',mom:'mother',mum:'mother',dad:'father',bday:'birthday',nicknamed:'nickname',cost:'price',paid:'price',bought:'buy',purchased:'buy',trip:'travel',travelled:'travel',travelling:'travel'};
 const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[’']/g,"'").replace(/\b([\p{L}]+)'s\b/gu,'$1');
 for(const [term,variants] of Object.entries({
  mother:'maa mummy amma माँ मां അമ്മ அம்மா అమ్మ ಅಮ್ಮ মা',
  father:'papa appa पापा पिता അച്ഛൻ அப்பா నాన్న ಅಪ್ಪ বাবা',
  birthday:'janamdin janmadin जन्मदिन പിറന്നാൾ பிறந்தநாள் పుట్టినరోజు ಹುಟ್ಟುಹಬ್ಬ জন্মদিন',
  exam:'exams परीक्षा പരീക്ഷ தேர்வு పరీక్ష ಪರೀಕ್ಷೆ পরীক্ষা',
  favorite:'pasand पसंद ഇഷ്ടം பிடித்த ಇಷ್ಟ প্রিয়',
  color:'rang रंग നിറം நிறம் రంగు ಬಣ್ಣ রং',
  tomorrow:'നാളെ நாளை రేపు ನಾಳೆ আগামীকাল'
 }))for(const variant of variants.split(' '))alias[variant]=term;
 const terms=s=>[...new Set((norm(s).match(/[\p{L}\p{N}\p{M}]+/gu)||[]).filter(t=>!stop.has(t)).map(t=>Object.hasOwn(alias,t)?alias[t]:t))];
 // Require subject and relation together in a permitted user passage.
 function recallPassages(question,rows){
  const q=norm(question);
  const placed=/^where did (?:i|we) (?:leave|put|store|hide|keep|park|place|stash)\b/.test(q);
  const created=/^what (?:was i|were we|did i|did we) (?:build|make|creat|design|sew|paint|invent|work|mak)(?:e|ing|ed)?\b/.test(q);
  const assigned=/\b(?:bring|bringing|brought|pick up|collect|buy|carry|carrying|provide)\b/.test(q)&&
   /^(?:who (?:was|agreed|promised|said)|what (?:was i|did i|did my))\b/.test(q);
  const plays=/\b(?:instrument|sport|game|team)\b.*\bplay\b/.test(q)&&/\bmy\b/.test(q);
  const feeling=q.match(/\b(?:making me|made me|was i|i feel|i feeling|i felt) (?:so |really )?(sad|angry|upset|nervous|worried|excited|anxious|happy|scared|proud|lonely|frustrated)\b/);
  if(!(placed||created||assigned||plays||feeling))return null;
  const ignore=new Set(('leave put store hide keep park place stash bring bringing brought supposed meant responsible promised agreed pick collect carry carrying buy provide instrument sport game team play was actually back then later up now going make making building build creating create designing design working work painting paint sewing sew invent inventing made').split(' '));
  const required=feeling?[]:terms(q).filter(t=>!ignore.has(t));
  const relation=placed?/\b(?:i|we) (?:left|put|stored|hid|kept|parked|placed|stashed)\b/:
   created?/\b(?:i|we) (?:made|built|created|designed|sewed|painted|invented|(?:am|was|were) (?:building|making|designing|working on))\b/:
   plays?/\bplay(?:s|ed|ing)?\b/:
   assigned?/\b(?:bring|bringing|brought|pick up|collect|buy|carry|carrying|provide)\b/:null;
  if(!required.length&&(placed||plays))return [];
  const results=[],seen=new Set();
  for(const row of rows){
   if(row.text.length>600||/[?？]|\b(?:if|maybe|might|imagine|pretend|hypothetically|would|not sure)\b/i.test(row.text))continue;
   const t=norm(row.text);
   if(feeling){
    if(!new RegExp("\\b(?:i(?:'m| am| was| feel| felt| got)|made me) (?:so |really )?"+feeling[1]+"\\b").test(t))continue;
   }else if(!relation.test(t))continue;
   if(assigned&&!required.length&&!/\bi (?:promised|agreed|am bringing|will bring|was supposed)|\bi'm bringing\b/.test(t))continue;
   const tokens=new Set(terms(t));
   if(required.some(term=>!tokens.has(term))||seen.has(t))continue;

   results.push(row);seen.add(t)
  }
  return results
 }
 function topicMatches(query,rows){
  const required=terms(query);
  if(!required.length)return [];
  return rows.filter(row=>{
   const tokens=new Set(terms(row.text));
   return required.every(word=>tokens.has(word))
  })
 }
 function preferences(rows){
  const found=new Map();
  for(const row of rows){
   if(!row.enabled||row.type==='Miri'||row.text.length>450||isQuestion(row.text))continue;
   const fixed=Dialogue.fact(row.text);
   const match=row.text.trim().match(/^(?:please |actually,? |correction:\s*)?(call me|my name is|i prefer|i (?:don't|don’t) like|i like|i love|i hate|my favou?rite [\p{L}]+ is|मुझे|എനിക്ക്|எனக்கு|నాకు|ನನಗೆ|আমার|mujhe)\s+(.+)/iu);
   if(fixed){
    const slot='fact:'+fixed.key;
    if(!found.has(slot))found.set(slot,row);
    if(found.size>=6)break;
    continue
   }
   if(!match)continue;
   const slot=/^i prefer (?:brief|deep|adaptive) replies\b/i.test(row.text)?'reply style':norm(match[1])+' '+norm(match[2]).split(/\s/)[0];
   if(!found.has(slot))found.set(slot,row);
   if(found.size>=6)break
  }
  return [...found.values()]
 }
 const isQuestion=t=>/^(?:what|when|where|who|which|how|did|do|can|could|would|have|why|was|is|are|tell me|remind me|recall|show me|find)\b/i.test(t.trim())||t.trim().endsWith('?');
 function asks(t){
  const q=norm(t.trim());
  return /^(?:\/recall\b|remind me\b|recall\b|what do you know about me|do you remember\b|tell me what i\b)/.test(q)||
    (isQuestion(q)&&/\b(my|mine|our|we|remember|recall|i (?:say|said|tell|share|told|mention|name|call|buy|get|give|put|leave|live|work|meet|like|love|prefer|hate|go|use|choose|order|have|pay|pick|plan|ask|promise|wear|was)|did i|have i|you know about me|last time)\b/.test(q));
 }
 function search(text,rows,exact=false){
  if(exact&&/^(?:what(?:'s| is| was) my name|who am i|mera naam kya(?: hai)?|मेरा नाम क्या(?: है)?|എന്റെ പേര്(?: എന്താണ്)?|என் பெயர் என்ன|నా పేరు ఏమిటి|ನನ್ನ ಹೆಸರು ಏನು|আমার নাম কি)[?।! ]*$/iu.test(text.trim()))
   return rows.filter(r=>r.enabled&&r.type!=='Miri'&&!isQuestion(r.text)&&/^(?:my name is|call me|mera naam|मेरा नाम|എന്റെ പേര്|என் பெயர்|నా పేరు|ನನ್ನ ಹೆಸರು|আমার নাম)\s+/iu.test(r.text.trim()));
  const query=terms(text.replace(/^\/recall\b/i,''));
  const phrases=[...text.matchAll(/"([^"]+)"/g)].map(m=>norm(m[1]));
  const all=!query.length&&/\b(everything|all|history|about me)\b/i.test(text);
  const docs=[],df=new Map();
  for(const row of rows){
   if(!row.enabled||row.type==='Miri'||(!phrases.length&&row.type==='You'&&isQuestion(row.text)))continue;
   const v=norm(row.text);
   if(phrases.some(p=>!v.includes(p)))continue;
   const tokens=new Set(terms(row.text)),hits=query.filter(q=>tokens.has(q));
   if(!hits.length&&!phrases.length&&!all)continue;
   for(const q of hits)df.set(q,(df.get(q)||0)+1);
   docs.push({row,hits})
  }
  for(const d of docs){
   d.score=d.hits.reduce((s,q)=>s+1+Math.log((rows.length+1)/(df.get(q)+1)),0);
   if(d.row.type!=='You')d.score+=.15;
  }
  docs.sort((a,b)=>b.score-a.score);
  const best=docs[0]?.hits.length||0;
  return docs.filter(d=>!exact||d.hits.length===best).map(d=>d.row)
 }
 const moods={
  Delighted:['Tiny parade time!','joy, celebration'], Proud:['Look at you go.','pride in effort'],
  Gentle:['I’m here. Take your time.','sadness or hurt'], Reassuring:['One small step at a time.','uncertainty or worry'],
  Steady:['That sounds frustrating.','frustration'], Bittersweet:['Both things can be true.','mixed excitement and worry'],
  Sleepy:['Let’s take it slow.','low energy'], Loved:['Aww. Come here. ♡','affection'],
  Relieved:['A little sigh of relief.','relief'], Amazed:['Wait, really?','surprise'],
  Playful:['I see that little grin.','humor'], Calm:['I can sit here with you.','quiet company'],
  Curious:['You have my attention.','no clear signal']
 };
 function feel(line,manual='',quiet=false){
  const t=norm(line).replace(/\b(?:not|no longer|never|isn't|wasn't|don't feel|don't feel so|didn't|was not) (?:really |very |so )?(happy|sad|scared|excited|tired|angry|anxious|worried|win|pass|won|proud)\b/g,(_,m)=>/happy|excited|win|pass|won|proud/.test(m)?'disappointed':'');
  const joy=/\b(won|fixed|got it|did it|passed|excited|happy|amazing|yay|good news|got the job|worked|succeeded|proud|finished|managed|made it|promoted|accepted|finally works)\b/.test(t);
  const sad=/\b(sad|hurt|crying|heartbroken|lost|miss|lonely|disappointed|failed|bad day|awful|down today|upset|rejected|grieving)\b/.test(t);
  const worry=/\b(scared|anxious|afraid|nervous|worried|overwhelmed|terrified|panic|stressed)\b/.test(t);
  const angry=/\b(angry|mad|annoyed|frustrated|furious|broke again|broken|hate this|fed up)\b/.test(t);
  const id=manual||(quiet||/just listen|stay quiet|no advice|quiet company/.test(t)?'Calm':
   joy&&(worry||sad)?'Bittersweet':angry?'Steady':sad?'Gentle':worry?'Reassuring':
   /relieved|what a relief|finally over/.test(t)?'Relieved':/tired|sleepy|exhausted|worn out/.test(t)?'Sleepy':
   joy?(/proud|managed|finished/.test(t)?'Proud':'Delighted'):
   /\b(love you|hug|missed you|cuddle|cute|kiss|adore)\b/.test(t)?'Loved':
   /\b(lol|haha|lmao|joke|funny)\b/.test(t)?'Playful':
   /guess what|unexpected|surprise|unbelievable/.test(t)?'Amazed':'Curious');
  return [id,moods[id][0],moods[id][1]]
 }
 // Keep the vault verbatim. Select a contiguous passage only when a record cannot fit.
 function passage(row,query){
  const words=terms(query).filter(q=>q.length>=2);
  if(!words.length)return null;
  const text=row.text;
  let best=null,score=0;
  for(let i=0;i<text.length;i+=260){
   const chunk=text.slice(i,i+500),tags=new Set(terms(chunk));
   const value=words.reduce((sum,q)=>sum+(tags.has(q)?1+Math.min(12,q.length)/12:0),0);
   if(value>score){score=value;best=i}
  }
  if(best===null)return null;
  let left=text.lastIndexOf(' ',best);
  left=left<0||best-left>80?best:left+1;
  let end=text.indexOf(' ',best+500);
  if(end<0||end>best+580)end=Math.min(text.length,best+500);
  if(/[\uDC00-\uDFFF]/.test(text.charAt(left)))left--;
  if(/[\uDC00-\uDFFF]/.test(text.charAt(end)))end++;
  return {...row,type:row.type+' · excerpt '+(left+1)+'–'+end,text:text.slice(left,end)}
 }
 function focusedHistory(text,history){
  // Keep an unrelated pet's name out of a new first-person announcement.
  // Never delete the original, and retain it when mentioned or referred to.
  const pet=/^(?:my (?:pet|cat|dog|kitten|puppy) (?:is (?:called|named)|name is)|mer[ia] (?:billi|kutta) ka naam|എന്റെ (?:പൂച്ചയുടെ|നായയുടെ) പേര്) ([\p{L}\p{M}'-]+)(?: hai)?[.!। ]*$/iu;
  if(!/\b(?:my|our|mer[ai]|i got)\b|എന്റെ/iu.test(text)||/\b(?:cat|dog|kitten|puppy|pet|billi|kutta|she|he|her|his|uska|uski)\b|പൂച്ച|നായ|അവളുടെ|അവന്റെ/iu.test(text))return history;
  const filtered=[];
  let skip=false;
  for(const h of history){
   if(h.role==='user'){
    const name=pet.exec(h.content.trim())?.[1];
    skip=!!name&&!norm(text).includes(norm(name))
   }
   if(!skip)filtered.push(h)
  }
  return filtered
 }
 function prompt(text,history,ranked,pinned,tone,style,feeling,budget=6500){
  history=focusedHistory(text,history);
  const body={text,history:[],facts:[],tone,style,feeling},used=[];
  const size=()=>new TextEncoder().encode(JSON.stringify(body)).length;
  if(size()>budget)return null;
  const considered=new Set();
  const fact=r=>{
   if(considered.has(r)||r.type==='Miri'||!r.enabled||used.length>=24)return;
   considered.add(r);
   body.facts.push(r.text);
   if(size()<=budget){used.push(r);return}
   body.facts.pop();
   if(r.text.length<600)return;
   const cut=passage(r,text);if(!cut)return;
   body.facts.push('[Exact excerpt, longer original available] '+cut.text);
   if(size()<=budget)used.push(cut);else body.facts.pop()
  };
  pinned.forEach(fact);
  const recent=history.slice(-2);
  function turn(m){body.history.unshift({role:m.role,content:m.content});if(size()>budget||body.history.length>(budget>6500?48:32)){body.history.shift();return false}return true}
  for(const m of [...recent].reverse())if(!turn(m))break;
  ranked.slice(0,12).forEach(fact);
  if(body.history.length===recent.length)for(let i=history.length-3;i>=0;i--)if(!turn(history[i]))break;
  return {body,used}
 }
 function important(text){
  const categories=[
   ['Possible schedule change',/\b(?:rescheduled|postponed|cancelled|canceled|moved to|moved up|delayed|deadline|appointment|meeting at|due (?:by|today|tomorrow))\b|Termin|verschoben|रद्द|मीटिंग|बैठक|समय बदल|cita|reuni[oó]n|rendez-vous|会议|予約/iu],
   ['Possible request',/\b(?:please (?:call|pick|bring|come|remind)|call me|call back|don['’]t forget|remember to|need your help|urgent|delivery|at the door|ruf mich|ll[aá]mame)\b|फ़ोन करना|फोन करना|याद रखना|ज़रूरी|दरवाज़|जरूरी|ഡെലിവറി|അടിയന്തിര|快递/iu],
   ['Possible time cue',/(?:\b(?:at|by|before|um|a las)\s+\d{1,2}\b|\b\d{1,2}[:.]\d\d\b|\d+\s*(?:[ap]\.?m\.?\b|o.clock|uhr|बजे|മണി|時))/iu]
  ];
  return categories.find(([,pattern])=>pattern.test(text))?.[0]||''
 }
 // Rebuild from enabled evidence so deletion and correction need no second index.
 const learning=(()=>{
  const options={
   'Keep it short':['depth','brief'],'More detail':['depth','deep'],
   'Just listen':['style','listen'],'Give practical steps':['style','help'],
   'Keep it playful':['style','play'],'Gentler tone':['tone','quiet'],
   'Celebrate with me':['tone','cheer'],'Warm tone':['tone','warm']
  };
  const cues=[
   ['Feeling low',/\b(?:i(?:'m| am| feel) (?:so |really )?(?:sad|down|lonely|anxious|worried|overwhelmed|nervous)|i had a rough day|mood off|udaas)\b|उदास|വിഷമം/i],
   ['Low energy',/\b(?:i(?:'m| am| feel) (?:so |really )?(?:tired|sleepy|exhausted|drained)|thak gaya|thak gayi)\b|थक गया|ക്ഷീണം/i],
   ['Small wins',/\b(?:i (?:finally |just )?(?:finished|won|passed|completed|managed|fixed)|i(?:'m| am| feel) (?:so )?(?:proud|happy|excited))\b|खुश हूँ|സന്തോഷം/i],
   ['Focus',/\bi(?:'m| am| started| was) (?:now )?(?:studying|working|coding|focusing|revising)\b|पढ़ रहा|പഠിക്കുന്നു/i]
  ];
  function situation(text){
   const t=text.replace(/’/g,"'");
   if(/\b(?:bas suno|bura lag|darr|dar lag|ghabrahat|udaas|akela|i miss|grieving|lonely|ashamed)\b|പേടി|സങ്കട|വിഷമം|കേൾക്കൂ|डर लग|बस सुनो/iu.test(t))return 'Support';
   if(cues.slice(0,2).some(([,rx])=>rx.test(t))||/\b(vent|just listen|scared|frustrated|i(?:'m| am| feel) (?:so |really )?(?:stressed|left out|burnt out|running on fumes|fed up|heartbroken|furious|disappointed))\b/i.test(t))return 'Support';
   if(cues[2][1].test(t))return 'Celebration';
   if(/\b(study|studying|teach|explain|exam|homework|learn|samjhao)\b|परीक्षा|പഠനം/i.test(t))return 'Learning';
   if(/\b(plan|schedule|routine|minutes|practice|focus)\b/i.test(t))return 'Planning';
   return 'Conversation'
  }
  function explicit(t){
   const s=t.trim().toLowerCase().replace(/[.!]+$/,'');
   if(/^(?:i prefer |please (?:keep it |be )?|i like )(?:brief|short|concise)(?: replies| answers| responses)?$/.test(s))return 'Keep it short';
   if(/^(?:i prefer |i like )(?:long|detailed|in-depth) (?:answers|replies|explanations)$/.test(s))return 'More detail';
   if(/^(?:i prefer |please )(?:practical steps|actionable advice)$/.test(s))return 'Give practical steps';
   if(/^(?:when i(?:'m| am) (?:sad|upset|tired|venting),? )?(?:please )?just listen(?: to me)?$/.test(s))return 'Just listen';
   return null
  }
  // Only this small vocabulary is retained. These cues are tentative, never diagnoses.
  const moods={
   pressure:/\b(?:anxious|worried|nervous|scared|overwhelmed|panic|stressed|under pressure|ghabrahat|darr|dar lag|tension ho rahi)\b|घबराहट|പേടി/i,
   depleted:/\b(?:tired|sleepy|exhausted|drained|burnt out|running on fumes|thak gaya|thak gayi)\b|थक गया|ക്ഷീണം/i,
   hurt:/\b(?:sad|lonely|left out|let down|disappointed|heartbroken|udaas|bura lag|mood off)\b|उदास|സങ്കട|വിഷമം/i,
   frustration:/\b(?:frustrated|furious|annoyed|fed up|gussa)\b/i,
   joy:/\b(?:excited|happy|thrilled|won|passed|proud|khushi)\b|खुश हूँ|സന്തോഷ/i
  };
  function cue(text){
   text=text.replace(/\b(?:darr?|ghabrahat) nahi(?: hai)?\b|പേടിയല്ല/giu,'');
   const tags=Object.keys(moods).filter(k=>moods[k].test(text));
   if(/\b(?:not|never|isn't|wasn't|no longer)\s+(?:really |that )?(?:nervous|sad|tired|happy|scared|worried|anxious|angry|stressed)\b/i.test(text))return 'general';
   return tags.length>1?'mixed':tags[0]||'general'
  }
  function example(scope,label,tag){
   return [scope,label,tag&&tag!=='general'?tag:null,'automatic'].filter(Boolean).join(' · ')
  }
  function interpret(value,last){
   const label=Object.keys(options).find(k=>options[k][1]===value);
   return last&&label?example(last.area,label,last.cue):null
  }
  // Fit a regularized softmax classifier per setting from the currently enabled
  // examples. Rebuilding rather than caching makes forgetting exact on the next turn.
  function train(samples,tag){
   const predictions=[];
   for(const field of ['style','depth','tone']){
    const labels=Object.keys(options).filter(k=>options[k][0]===field);
    const rows=samples.filter(r=>labels.includes(r.label));
    if(!rows.length)continue;
    const features=['general',...Object.keys(moods),'mixed'];
    const weights=labels.map(()=>new Float64Array(features.length+1));
    const predict=x=>{
     const scores=weights.map(w=>Math.exp(w[0]+w[x]));
     const total=scores.reduce((a,b)=>a+b,0);
     return scores.map(s=>s/total)
    };
    for(let epoch=0;epoch<32;epoch++){
     for(const r of rows){
      const x=1+features.indexOf(r.tag),p=predict(x);
      weights.forEach((w,i)=>{
       const step=.22*((labels[i]===r.label?1:0)-p[i]);
       w[0]=.995*w[0]+.85*step;
       w[x]=.99*w[x]+step
      })
     }
    }
    const target=rows.some(r=>r.tag===tag)?tag:'general';
    // Only transfer a shared preference to an unseen cue after agreement across cues.
    if(!rows.some(r=>r.tag===target)&&(rows.length<2||new Set(rows.map(r=>r.label)).size>1))continue;
    const p=predict(1+features.indexOf(target)),score=Math.max(...p);
    if(score>.6)predictions.push({label:labels[p.indexOf(score)],score})
   }
   return predictions
  }
  function reaction(text,last){
   const t=text.trim().toLowerCase().replace(/’/g,"'").replace(/^(?:actually|hey|thanks|no|miri|yaar)[, ]+/,'');
   const direct=explicit(t);
   const labels=new Map();
   const add=label=>labels.set(options[label][0],label);
   const area=direct&&/^i (prefer|like) /.test(t)?'All':last?.area||situation(t);
   if(direct)add(direct);
   // A request inside a new story belongs to this turn. A standalone
   // reaction can teach the previous situation.
   if(!direct&&(/(?:^|\s)(?:correction|rescheduled|moved to)\b|തിരുത്തൽ/u.test(t)||t.split(/\s+/).length>12)&&!/^(?:that|your|this|it|i (?:wanted|needed))\b/.test(t))return [];
   if(!/["“”]|\b(?:said|quoted|translate|kidding|sarcasm)\b/.test(t)){
    if(/^(?:jab main udaas hoon,? bas suno|when i(?:'m| am) overwhelmed,? just listen|എനിക്ക് വിഷമമുള്ളപ്പോൾ കേട്ടാൽ മതി)[.! ]*$/u.test(t))
     return [example('Support','Just listen','general')];
    if(/^(?:mujhe short (?:answers|replies) pasand hai[n]?|എനിക്ക് ചെറിയ മറുപടികളാണ് ഇഷ്ടം)[.! ]*$/u.test(t))
     return [example('All','Keep it short',null)];
   }
   if(last&&t.length<=350&&!/\b(?:sarcasm|just kidding|kidding|said|quoted|translate)\b|\/s\s*$/.test(t)){
    for(const part of t.split(/[.!;\n]+|\s+but\s+/).map(x=>x.trim())){
     const x=part.replace(/^(?:that|this|it|your (?:answer|reply|response|explanation)) (?:was|is|felt) (?:way |a bit |really )?/,'');
     if(/^(?:too long|too much info|too wordy|too much detail|too verbose|shorter|keep it short|short mein batao|bahut lamba)(?: please| for me)?[, ]*$/.test(x))add('Keep it short');
     if(/^(?:too short|too vague|not enough detail|too brief|more detail|can you (?:explain in more detail|go deeper)|aur detail mein batao)(?: please)?[?, ]*$/.test(x))add('More detail');
     if(/^(?:too much advice|(?:i )?just (?:wanted|want|needed|need) to vent|just listen|stop giving me advice|i (?:didn't|don't) (?:need|want|ask for) advice|bas suno|advice mat do)\b/.test(x))add('Just listen');
     if(/^(?:i (?:need|wanted|want|prefer) (?:actual |more )?(?:practical steps|solutions|actionable advice)|give me practical steps|the steps helped)\b/.test(x))add('Give practical steps');
     if(/^(?:mujhe bas sunna tha|sirf suno|advice nahi chahiye|ഉപദേശം വേണ്ട|ഒന്ന് കേൾക്കൂ|बस सुनो)$/u.test(x))add('Just listen');
     if(/^(?:thoda pyaar se bolo|thoda gently bolo|കുറച്ച് മൃദുവായി പറയൂ|be softer)$/u.test(x))add('Gentler tone');
     if(/^(?:ചുരുക്കി പറയൂ|बहुत लंबा|short mein bolo|kaafi lamba tha)$/u.test(x))add('Keep it short');
     if(/^(?:too harsh|too intense|too blunt|too loud|please be gentler|be a little gentler)$/.test(x))add('Gentler tone');
     if(/^(?:too formal|too cold|too robotic|too impersonal)$/.test(x))add('Warm tone');
     if(/^(?:i loved the jokes|i like the playful tone|keep it playful)$/.test(x))add('Keep it playful');
    }
    if(!labels.size&&/^(?:(?:that|this|you) (?:really )?helped|that was (?:perfect|really helpful)|that'?s exactly what i needed|much better)(?:,? thanks)?[.! ]*$/.test(t)){
     add(({listen:'Just listen',play:'Keep it playful',help:'Give practical steps'})[last.style]|| (last.long?'More detail':'Keep it short'))
    }
   }
   return [...labels.values()].map(label=>example(area,label,area==='All'?null:last?.cue))
  }
  function merge(rows,changes){
   const key=text=>{const [scope,label,tag]=text.split(' · ');return scope+' '+options[label]?.[0]+' '+tag};
   const keys=new Set(changes.map(r=>key(r.text)));
   return [...changes,...rows.filter(r=>!(r.type==='Feedback'&&r.text.endsWith(' · automatic')&&keys.has(key(r.text))))]
  }
  // Learn topic-specific depth from repeated requests, without scoring silence as approval.
  function requestedDepth(s){
   if(/\b(?:do not|don't|not|never|avoid|without)\b/i.test(s))return null;
   const brief=/\b(?:briefly|one sentence|short answer|short mein|short me)\b|संक्षेप में|ചുരുക്കത്തിൽ/i.test(s);
   const deep=/\b(?:in detail|in depth|detailed explanation|detail mein|detail me)\b|विस्तार से|വിശദമായി/i.test(s);
   return brief===deep?null:brief?'brief':'deep'
  }
  function topicDepth(rows,text,area){
   const ignore=new Set('explain teach learn study help make write plan samjhao briefly short answer sentence one detail deep depth detailed explanation mein give please'.split(' '));
   const topic=terms(text).filter(t=>t.length>=4&&!ignore.has(t));
   if(!topic.length)return null;
   const votes=new Map();
   for(const r of rows){
    if(!r.enabled||r.type!=='You'||r.text.length>2000||situation(r.text)!==area)continue;
    const depth=requestedDepth(r.text);
    if(!depth)continue;
    const tokens=terms(r.text);
    for(const t of topic)if(tokens.includes(t)){
     if(!votes.has(t))votes.set(t,new Map());
     votes.get(t).set(norm(r.text).trim(),depth)
    }
   }
   const results=new Set();
   for(const examples of votes.values()){
    if(examples.size<2)continue;
    for(const d of examples.values())results.add(d)
   }
   return results.size===1?[...results][0]:null
  }
  function profile(rows,context,text,area=situation(text),tag=cue(text)){
   const samples=new Map();
   const scores={},signals=[];
   const vote=(label,weight)=>{
    if(!Object.hasOwn(options,label))return;
    const [field,value]=options[label];
    const group=scores[field]??={};
    group[value]=(group[value]||0)+weight
   };
   const seen=new Set();
   for(const row of rows){
    if(!row.enabled||seen.has(row.id))continue;
    seen.add(row.id);
    if(row.type==='Feedback'){
     const [scope,label,bucket]=row.text.split(' · ');
     if(scope===area&&row.text.endsWith(' · automatic')&&Object.hasOwn(options,label)){
      const feature=bucket==='automatic'?'general':bucket;
      const key=feature+' '+options[label][0];
      if((feature==='general'||feature==='mixed'||Object.hasOwn(moods,feature))&&!samples.has(key))
       samples.set(key,{tag:feature,label})
     }else if(scope===area||scope==='All')vote(label,row.text.endsWith(' · automatic')?1:scope===area?4:2)
    }else if(['You','Preference'].includes(row.type)){
     const label=explicit(row.text);
     if(label==='Just listen'&&area!=='Support')continue;
     if(label)vote(label,1);
    }
   }
   const predictions=train([...samples.values()],tag);
   for(const prediction of predictions)vote(prediction.label,1+prediction.score/2);
   if(!scores.depth){
    const depth=topicDepth(rows,text,area);
    if(depth)vote(depth==='brief'?'Keep it short':'More detail',1)
   }
   const settings={};
   for(const [field,group] of Object.entries(scores)){
    const sorted=Object.entries(group).sort((a,b)=>b[1]-a[1]);
    if(sorted[0][1]!==sorted[1]?.[1])settings[field]=sorted[0][0]
   }
   // Explicit requests in this turn and manual controls outrank learned defaults.
   const override=explicit(text);
   if(override){const [field,value]=options[override];settings[field]=value}
   const depth=requestedDepth(text);
   if(depth)settings.depth=depth;
   if(/\b(?:bas suno|sirf suno|advice nahi chahiye|advice mat do|bina solution diye|without fixing it|just listen|no advice|too much advice|wanted to vent|stop giving me advice|(?:don't|didn't) (?:need|want|ask for) advice)\b|ഉപദേശം വേണ്ട|കേൾക്കൂ|बस सुनो/iu.test(text.replace(/’/g,"'")))settings.style='listen';
   else if(/\b(?:advice|what should i|give me (?:one |a |some )?(?:practical |concrete |small )?steps?|practical steps?|help me plan|ab kya karu[nm]?|kya karna chahiye|advice do)\b|എന്ത് ചെയ്യണം|ഉപദേശം തരൂ/iu.test(text.replace(/’/g,"'")))settings.style='help';
   if(/\b(?:write|draft|compose|likho|likh do|explain|translate)\b|സന്ദേശം എഴുതൂ|വിശദീകരിക്കൂ/iu.test(text)&&settings.style==='listen')delete settings.style;
   for(const [field,value] of Object.entries(settings)){
    if(context[field]===({style:'auto',depth:'adaptive',tone:'warm'})[field]){
     context[field]=value;signals.push(value)
    }
   }
   return {area,signals,context,predictions}
  }
  function trends(rows){
   const groups=new Map();
   for(const row of rows){
    if(!row.enabled||row.type!=='You'||!row.date||row.text.length>2000)continue;
    const date=new Date(row.date);
    if(!Number.isFinite(+date))continue;
    const hour=date.getHours(),period=hour<5||hour>=22?'late night':hour<12?'morning':hour<17?'afternoon':'evening';
    for(const [label,rx] of cues){
     if(!rx.test(row.text.replace(/’/g,"'")))continue;
     const key=label+' · '+period;
     if(!groups.has(key))groups.set(key,new Map());
     const days=groups.get(key),day=date.toDateString();
     if(!days.has(day))days.set(day,row)
    }
   }
   return [...groups].map(([key,days])=>({key,examples:[...days.values()]})).sort((a,b)=>b.examples.length-a.examples.length)
  }
  // Match by turn IDs only. Missing or deleted messages must never shift pairings.
  function candidates(rows){
   const pairs=new Map(),follow=new Map();
   for(const r of rows){
    const [,id,role,prev]=/^lm:([\da-f-]{36}):(q|a):([\da-f-]{36})?$/.exec(r.id)||[];
    if(!id||!r.text||role==='q'&&!r.enabled)continue;
    if(r.type!==(role==='q'?'You':'Miri'))continue;
    if(!pairs.has(id))pairs.set(id,{});
    pairs.get(id)[role]=r.text.trim();
    if(role==='q'&&prev)follow.set(prev,r.text.trim())
   }
   const result=[],seen=new Set();
   for(const [id,{q,a}] of pairs){
    const next=follow.get(id)||'';
    const correction=/^(?:correction|the correct answer is|what i meant was)[: ,]+(.+)$/i.exec(next);
    const target=correction?.[1]||a;
    if(!q||!a||!target||seen.has(q)||Math.max(q.length,target.length)>4000)continue;
    if(/<\||https?:\/\/|\S+@\S+|\d(?:[ -]?\d){8}|\b(?:password|passcode|otp|api[ _-]?key|token|secret|address|aadhaar|pan card|iban|cvv|sk-|hf_)/i.test(q+'\n'+target))continue;
    if(/^(?:correction|the correct answer is|what i meant was)[: ,]|^(?:thanks|thank you|that helped|that worked|too long|perfect)[.! ]*$/i.test(q))continue;
    seen.add(q);
    result.push({question:q,answer:target,signal:correction?'Correction':/^(?:that worked|that helped|perfect|exactly)[.! ]*$/i.test(next)?'Positive reaction':'Unverified'})
   }
   return result
  }
  // Rebuild from permitted user turns so edits and deletions take effect immediately.
  // A link is evidence of conversational adjacency, never proof of a fact.
  function continuity(rows){
   const turns=new Map(),links=new Map(),fixes=new Map();
   const key=s=>norm(s).trim().replace(/[?!.।？]+$/u,'').replace(/\s+/g,' ');
   for(const r of rows){
    if(!r.enabled||r.type!=='You'||!r.text)continue;
    const m=/^lm:([\da-f-]{36}):q:([\da-f-]{36})?$/.exec(r.id);
    if(m)turns.set(m[1],{row:r,prev:m[2]})
   }
   for(const {row,prev} of turns.values()){
    const parent=turns.get(prev)?.row;
    if(!parent||parent===row)continue;
    const link=(a,b)=>{if(!links.has(a))links.set(a,[]);links.get(a).push(b)};
    if(/^(?:correction:|the correct answer is |सही जवाब है |ശരിയായ ഉത്തരം )/iu.test(row.text.trim())){
     if(!isQuestion(parent.text)||isQuestion(row.text))continue;
     const q=key(parent.text);
     if(!fixes.has(q))fixes.set(q,[]);
     fixes.get(q).push(row);
     continue
    }
    if(/^(?:it|its|that|this|they|their|he|she|we|also|and|actually|uska|uski|woh|वह|उसका|उसकी|അത്|അതിന്റേ)(?:\s|[’',.])/iu.test(row.text.trim())
       &&!isQuestion(row.text)&&!isQuestion(parent.text)){
     link(parent,row);link(row,parent)
    }
   }
   return {
    count:turns.size,
    correction(text){
     const matches=fixes.get(key(text));
     if(!matches||!isQuestion(text))return null;
     const unique=new Set(matches.map(r=>key(r.text)));
     return {matches,answer:unique.size>1?'I found conflicting corrections. Which should I use?':
      'Your earlier correction was “'+matches[0].text+'”'}
    },
    related(ranked){
     const extra=new Set();
     for(const row of ranked.slice(0,3))for(const r of links.get(row)||[]){
      if(!ranked.includes(r)&&extra.size<2)extra.add(r)
     }
     return [...ranked.slice(0,3),...extra,...ranked.slice(3)]
    }
   }
  }
  return {options,situation,profile,trends,reaction,merge,cue,interpret,train,candidates,continuity}
 })();
 return {Dialogue,search,recallPassages,topicMatches,asks,moods,feel,prompt,important,preferences,learning}
})();
if(typeof module!=='undefined')module.exports=Mind;
