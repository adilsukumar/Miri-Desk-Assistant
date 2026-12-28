'use strict';
// No persistent index. Every view is rebuilt from the entries allowed for this turn.
const Memories=(()=>{
 const norm=t=>t.normalize('NFKC').toLowerCase().replace(/’/g,"'").replace(/\s+/g,' ').trim();
 const words=t=>norm(t).match(/[\p{L}\p{M}\p{N}]+/gu)||[];
 const stop=new Set(words('i me my the a an at in of to for from and or we us our their with that this so but about was is am be are have had has it he she they him her you your on do did when what where how who why would can could please today yesterday tomorrow again here there feel feeling very really still just listen sad miss scared happy remember earlier told said something everything anything finally now never more want got been back first last not will going need proud nervous much like'));
 const tokens=t=>new Set(words(t).filter(w=>w.length>=3&&!stop.has(w)));
 const personal=r=>r.enabled&&['You','Moment','Preference','Plan','Person','Other'].includes(r.type);
 const correction=/^(?:correction|actually|no)[,:.\s]+/i;
 const strip=t=>t.trim().replace(/^(?:please )?remember (?:that )?/i,'').replace(correction,'').replace(/[.!।]+$/u,'').trim();
 const uncertain=/[?？]|\b(?:maybe|might|possibly|perhaps|suppose|pretend|hypothetically|if|probably|not sure|example|imagine)\b/i;
 function fact(text){
  const t=strip(text);
  if(uncertain.test(t)||/[.!]\s|\n/.test(t))return null;
  const m=/^((?:my|our) [\p{L}\p{M}\d '’-]{1,52}?) (?:is|are|was|were) (.{1,150})$/iu.exec(t);
  if(!m||/^(?:not|no longer|maybe|probably|going to)\b/i.test(m[2]))return null;
  const key=norm(m[1]).replace(/\b(?:favourite|preferred)\b/g,'favorite').replace(/\bcolour\b/g,'color').replace(/'s name$/,'');
  return {key,value:m[2].replace(/^(?:called|named) /i,'')}
 }
 function command(text){
  const t=text.trim().replace(/^(?:please|can you|could you|would you)[, ]+/i,'');
  const del=/^(?:\/forget|forget|erase (?:my )?(?:memory|memories) (?:of|about)|delete (?:my )?(?:memory|memories) (?:of|about))(?=$|[\s,:])[\s,:]*(.*)$/is.exec(t);
  if(del&&!/^to\b/i.test(del[1])){
   const topic=del[1].replace(/^(?:(?:everything|anything|what i (?:told|said to) you|all (?:memories|details)) )?(?:about|regarding) /i,'').replace(/[?.!]+$/,'').trim();
   return {op:'forget',topic}
  }
  if(/^(?:don't|don’t|do not) (?:remember|save|store|archive)\b/i.test(t))return {op:'private'};
  if(/^remember that\s+/i.test(t)&&!/[?？]$/.test(t))return {op:'save'};
  if(/^(?:correction|actually|no)[,:.\s]+(?:my|our) /i.test(text.trim())&&fact(text))return {op:'correct'};
  return null
 }
 // Preserve the original verbatim but exclude it from retrieval. Only
 // split at explicit sentence boundaries, never at commas or inside a name.
 const sentences=t=>t.split(/(?<=[.!?।])\s+|\n+/u).filter(Boolean);
 function replacements(rows,text){
  const current=fact(text),changed=[];
  if(!current)return changed;
  for(const r of rows){
   if(!personal(r))continue;
   const parts=sentences(r.text);
   const rest=parts.filter(t=>fact(t)?.key!==current.key);
   if(rest.length<parts.length)changed.push({row:r,remaining:rest.join(' ')})
  }
  return changed
 }
 function correct(rows,entry,uuid){
  const edits=new Map(replacements(rows,entry.text).map(x=>[x.row.id,x.remaining]));
  const next=[entry];
  for(const r of rows){
   if(!edits.has(r.id)){next.push(r);continue}
   next.push({...r,enabled:false});
   const remaining=edits.get(r.id);
   if(remaining)next.push({...r,id:uuid(),text:remaining})
  }
  return {next,count:edits.size}
 }
 function lookup(text,rows){
  const q=norm(text).replace(/[?!.]+$/,'');
  const m=/^(?:what|who)(?:'s| is| are| was| were) ((?:my|our) .+)$/.exec(q);
  if(!m)return null;
  const key=fact(m[1]+' is value')?.key;
  if(!key)return null;
  const hits=[];
  for(const row of rows){
   if(!personal(row))continue;
   for(const line of sentences(row.text)){
    const f=fact(line);
    if(f?.key===key)hits.push({row,line,value:norm(f.value)})
   }
  }
  hits.sort((a,b)=>Date.parse(b.row.date)-Date.parse(a.row.date));
  const matches=[...new Set(hits.map(h=>h.row))];
  if(!matches.length)return /^(?:what(?:'s| is| was) (?:my|our) (?:[\p{L}-]+ ){0,3}(?:number|code|address|nickname|password|birthday|email|id|size|pin)|who(?:'s| is| was) (?:my|our) (?:[\p{L}-]+ ){0,2}(?:tutor|teacher|coach|friend|mentor|partner|doctor|roommate|manager|supervisor)|what(?:'s| is| was) (?:my|our) (?:favorite|favourite|preferred) [\p{L} -]+)$/u.test(q)?
   {answer:'I can’t verify that from the available notes.',matches:[]}:null;
  const latest=hits[0],values=new Set(hits.map(h=>h.value));
  if(values.size>1&&!correction.test(latest.line))return {answer:'I have different versions of that. Which one is current?',matches};
  return {answer:'You told me “'+strip(latest.line)+'.”',matches:[latest.row]}
 }
 function timeline(text,rows){
  const q=norm(text).replace(/[?!.]+$/,'');
  const topic=q.match(/^(?:what (?:do you remember|did i (?:tell you|say|share)) about|(?:show|tell|give) me (?:everything|all (?:the )?details) (?:you remember )?about|(?:show me )?(?:the )?timeline (?:of|for)|\/timeline) (.+)$/u)?.[1];
  if(!topic)return null;
  const key=words(topic.replace(/^(?:my|the|our) /,'')).join(' ');
  if(!key)return null;
  const hits=rows.filter(r=>personal(r)&&(' '+words(r.text).join(' ')+' ').includes(' '+key+' ')&&!/^(?:\/(?:recall|timeline)|what (?:do you remember|did i)|show me (?:everything|all)|tell me everything)/i.test(r.text.trim()))
   .sort((a,b)=>Date.parse(a.date)-Date.parse(b.date));
  if(!hits.length)return /^(?:\/timeline|(?:show|tell|give) me (?:everything|all)|timeline |what do you remember about)/.test(q)?
   {answer:'I couldn’t find that topic in the entries available to me.',matches:[]}:null;
  return {answer:hits.length===1?'I found one earlier entry.':'I found '+hits.length+' earlier entries, oldest first.',matches:hits,timeline:true}
 }
 const pair=r=>/^lm:([\da-f-]{36}):[qa]:/i.exec(r.id)?.[1];
 function deletion(cards,topic){
  // Include excluded entries and assistant copies. Never delete by semantic similarity.
  const key=norm(topic).replace(/^["“]|["”]$/g,'').replace(/^(?:my|the|our) /,'');
  const literal=words(key).join(' ');
  if(!literal||/^(?:all|everything|me|it|that|this|anything)$/.test(literal))return [];
  const matched=new Set(),keys=new Set(),pairs=new Set();
  for(const r of cards){
   if(r.type==='Feedback')continue;
   if((' '+words(r.text).join(' ')+' ').includes(' '+literal+' ')){
    matched.add(r.id);
    if(r.type!=='Miri')for(const t of sentences(r.text)){
     const f=fact(t);
     if(f&&(' '+words(t).join(' ')+' ').includes(' '+literal+' '))keys.add(f.key)
    }
   }
  }
  for(const r of cards){
   if(keys.size&&r.type!=='Miri'&&sentences(r.text).some(t=>keys.has(fact(t)?.key)))matched.add(r.id);
   if(matched.has(r.id)&&pair(r))pairs.add(pair(r))
  }
  return cards.filter(r=>matched.has(r.id)||pairs.has(pair(r)))
 }
 function related(text,rows){
  if(!/(?:\b(?:miss|scared|nervous|won|excited|made it|finally|proud|afraid|anxious|sad|happy|hurt|lonely|relieved|grateful|worried|again|darr|khushi|udaas)\b|സങ്കട|സന്തോഷ|खुश|डर)/iu.test(text))return [];
  const q=tokens(text);
  if(!q.size)return [];
  const hits=[];
  for(const row of rows){
   if(!personal(row)||uncertain.test(row.text))continue;
   const shared=[...tokens(row.text)].filter(w=>q.has(w));
   if(shared.length<2&&!shared.some(w=>w.length>=4&&text.includes(w[0].toUpperCase()+w.slice(1))&&row.text.includes(w[0].toUpperCase()+w.slice(1))))continue;
   const emotional=/\b(?:fear|scared|miss|proud|nervous|dream|hope|love|anxious|worried|excited|wanted|afraid|meant|promised|darr|khushi)\b|സങ്കട|സന്തോഷ|खुश|डर/iu.test(row.text);
   if(emotional)hits.push({row,score:shared.length})
  }
  return hits.sort((a,b)=>b.score-a.score||Date.parse(b.row.date)-Date.parse(a.row.date)).slice(0,2).map(h=>h.row)
 }
 return {command,correct,lookup,deletion,related,fact,timeline}
})();
if(typeof module!=='undefined')module.exports=Memories;
