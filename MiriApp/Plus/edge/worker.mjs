// Optional text-only companion endpoint. Use a Workers Free account only.
const headers={'Cache-Control':'no-store'};
const fail=status=>new Response(null,{status,headers});
export default {
 async fetch(req,env){
  if(req.method!=='POST'||new URL(req.url).pathname!=='/adil/v1/chat')return fail(404);
  if(!env.MIRI_DEVICE_TOKEN||env.MIRI_DEVICE_TOKEN.length<32||
     req.headers.get('authorization')!=='Bearer '+env.MIRI_DEVICE_TOKEN)return fail(401);
  const len=Number(req.headers.get('content-length'));
  if(!len||len>10000)return fail(413);
  let data;
  try{data=await req.json()}catch{return fail(400)}
  if(!data||typeof data.text!=='string'||!data.text.trim()||data.text.length>1800)return fail(400);
  const messages=[
   {role:'system',content:'You are Miri, a warm desk companion. Understand mixed Indian languages. Start with one short English sentence for speech. Put further explanation after a newline. Never invent shared memories, imply you performed tasks, or claim to observe the room. Admit uncertainty.'},
   {role:'user',content:data.text}
  ];
  try{
   const answer=await env.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast',{messages,max_tokens:450});
   if(typeof answer.response!=='string'||!answer.response.trim())return fail(502);
   const [spoken,...extra]=answer.response.trim().split(/\n+/);
   return Response.json({spoken,details:extra.join('\n'),face:'Curious'},{headers})
  }catch{return fail(503)}
 }
};
