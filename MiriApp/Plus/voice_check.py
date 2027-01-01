"""Run with Edge and Playwright. Synthetic mic only. Optional --live uses free cloud quota and --record writes the mixed audio."""
import os,sys,time,json,threading,base64
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='2'
from pathlib import Path
from playwright.sync_api import sync_playwright
fixtures=Path(__file__).resolve().parent/'voice-test'
live='--live' in sys.argv
fresh='--fresh' in sys.argv
trial=next((f'phase{n}' for n in range(11,3,-1) if f'--phase{n}' in sys.argv),None)
if "--companion" in sys.argv:
 trial="companion_voice"
report_name=(trial or "fresh")+("-capped" if trial=="companion_voice" and "--capped" in sys.argv else "")
companion_cap=trial=="companion_voice" and "--capped" in sys.argv
if companion_cap and "--only" in sys.argv and sys.argv[sys.argv.index("--only")+1]=="6,7,8":
 report_name+="-holdout"
if companion_cap and "--only" in sys.argv and sys.argv[sys.argv.index("--only")+1]=="8":
 report_name+="-draft-check"
if companion_cap and not ("--block" in sys.argv and "--extra" in sys.argv):
 raise ValueError("The capped companion trial requires --block and --extra")
phase4=bool(trial)
wait_for_audio=trial in ('phase7','phase8','phase9','phase10','phase11','companion_voice')
if phase4:
 import tempfile
 from importlib import import_module
 temp=tempfile.TemporaryDirectory()
 fresh=True
 QUESTIONS=import_module(trial+'.probes').QUESTIONS
 probes=[trial+str(n) for n in range(len(QUESTIONS))]
 report=[]
 if '--only' in sys.argv:
  probes=[probes[int(i)] for i in sys.argv[sys.argv.index('--only')+1].split(',')]
elif fresh:
 from voice_probes import QUESTIONS
 probes=['fresh'+str(n) for n in range(len(QUESTIONS))]
 if '--only' in sys.argv:
  probes=[probes[int(i)] for i in sys.argv[sys.argv.index('--only')+1].split(',')]
 report=[]
import miri,neural_voice,cloud
attempts=[]
original=cloud.reply
def debug(d,k,emit):
 turn_attempts=attempts
 start=time.monotonic()
 first=None
 def forward(event):
  nonlocal first
  if first is None:first=round(time.monotonic()-start,3)
  emit(event)
 if '--capped' in sys.argv:
  assert d['model'].startswith(('freeai:','kilo:','block:','ovh:','horde:'))
 result=original(d,k,forward if emit else None)
 turn_attempts.append(dict(first=first,requested=d['model'],model=result.get('model'),seconds=round(time.monotonic()-start,3),problem=result.get('problem'),history=len(d.get('history',[]))))
 print(d['model'],round(time.monotonic()-start,2),result.get('problem','ok'),flush=True)
 return result
cloud.reply=debug
server=miri.ThreadingHTTPServer(('127.0.0.1',0),miri.Handler)
server.api_key=miri.load_secret() if live else ''
if phase4:
 miri.vault=Path(temp.name)/'fiction.miri'
 server.chat_settings=Path(temp.name)/'chat.json'
 server.free_defaults=live or companion_cap
 server.shared_defaults=live or companion_cap
if '--capped' in sys.argv:
 if live or not fresh:raise ValueError('Capped runs use synthetic quota state only')
 import quota
 server.api_key='fictional-capped-account'
 quota.cache[quota.identifier(server.api_key)]=dict(reset=int(time.time())+3600,daily=50,remaining=0)
 assert quota.status(server.api_key)
installed='--installed' in sys.argv
if installed:
 if not (live and fresh and '--pairs' in sys.argv and '--intro' in sys.argv):
  raise ValueError('Installed route check requires --live --fresh --pairs --intro')
 server.free_defaults=(miri.ROOT/'private/free-ai.enabled').is_file()
 server.shared_defaults=(miri.ROOT/'private/shared-turns.enabled').is_file()
 if not server.free_defaults:raise ValueError('This installation has no free AI default permission')
threading.Thread(target=server.serve_forever,daemon=True).start()
if not fresh:neural_voice.synthesize('Ready.','lessac')
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True,args=['--mute-audio','--autoplay-policy=no-user-gesture-required'])
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 def wait(expr,timeout=30000):
  until=time.monotonic()+timeout/1000
  while not p.evaluate(expr):
   if errors:raise AssertionError(errors)
   if time.monotonic()>until:raise TimeoutError(expr)
   p.wait_for_timeout(40)
 p.goto(f'http://127.0.0.1:{server.server_port}')
 wait("neural")
 if installed:
  assert p.evaluate("['cloudOn','freeFallback','publicRoute','extraRoutes','blockRoute','earlyVoice'].every(id=>$(id).checked)&&!$('shareMemory').checked")
  assert p.evaluate("shared=>['blockHistory','extraHistory','continuity'].every(id=>$(id).checked===shared)",server.shared_defaults)
 if phase4 and (live or companion_cap):
  p.evaluate("""()=>{for(const id of ['cloudOn','freeFallback','extraRoutes','blockRoute','shareHistory','extraHistory','blockHistory','continuity','earlyVoice'])$(id).checked=true;
  $('cloudOn').disabled=false;syncCloud()}""")
  assert p.evaluate("canChat()&&$('cloudOn').checked")
 if phase4:
  p.evaluate("""()=>{$('cloudPreview').checked=false;$('shareMemory').checked=false;$('recent').checked=true}""")
 if '--reference' in sys.argv:
  p.evaluate("""()=>{if(!$('freeFallback').checked)$('freeFallback').click();$('reference').click();$('cloudPreview').checked=false}""")
 if '--intro' in sys.argv:p.evaluate("$('shortVoice').checked=true")
 if '--block' in sys.argv or '--extra' in sys.argv:
  if (live and '--installed' not in sys.argv) or not fresh:raise ValueError('Use synthetic probes without a router key')
  cloud.NVIDIA_KEY=''
  p.evaluate("""([block,extra])=>{
   if(!$('freeFallback').checked)$('freeFallback').click();
   if(block&&!$('blockRoute').checked)$('blockRoute').click();
   if(extra&&!$('extraRoutes').checked)$('extraRoutes').click();
   if(!$('shareHistory').checked)$('shareHistory').click();
   if(block&&!$('blockHistory').checked)$('blockHistory').click();
   if(extra&&!$('extraHistory').checked)$('extraHistory').click();
   $('cloudPreview').checked=false;$('earlyVoice').checked=true
  }""",['--block' in sys.argv,'--extra' in sys.argv])
 if '--long' in sys.argv:
  assert fresh and '--pairs' not in sys.argv and '--capped' in sys.argv
  p.evaluate("()=>{if(!$('continuity').checked)$('continuity').click()}")
  assert p.is_checked('#continuity')
 if '--public' in sys.argv:
  if live or not fresh:raise ValueError('Public test is separate from --live')
  p.evaluate('''()=>{
   $('publicRoute').click();
   $('cloudPreview').checked=false;
   if(!$('freeFallback').checked)$('freeFallback').click()
  }''')
 p.click('[data-tab=room]')
 p.check('#consent')
 p.evaluate("""async()=>{
 const mic=audioContext, dest=mic.createMediaStreamDestination();
 const mix=mic.createMediaStreamDestination();duckGain.connect(mix);
 const recorder=new MediaRecorder(mix.stream),chunks=[];
 recorder.ondataavailable=e=>chunks.push(e.data);
 window.finish=()=>new Promise(resolve=>{
  recorder.onstop=async()=>{
   const data=new Uint8Array(await new Blob(chunks).arrayBuffer());
   let s='';for(let i=0;i<data.length;i+=16384)s+=String.fromCharCode(...data.subarray(i,i+16384));
   resolve(btoa(s))
  };recorder.stop()
 });
 recorder.start();
 await mic.resume();
 navigator.mediaDevices.getUserMedia=async()=>dest.stream;
 const a=audioContext.createAnalyser();a.fftSize=512;duckGain.connect(a);
 const samples=new Float32Array(512);
 window.events=[];
 const show=bubble;
 bubble=(text,mine,...rest)=>{
  if(!mine&&window.t0)events.push(['display',performance.now(),null]);
  return show(text,mine,...rest)
 };
 const orig=window.fetch;
 window.fetch=async(url,init)=>{
   if(url==='/voice')events.push(['tts',performance.now(),JSON.parse(init.body).text]);
   if(url==='/stream')events.push(['cloud',performance.now()]);
   const r=await orig(url,init);
   if(url==='/room-pcm')events.push(['stt',performance.now(),(await r.clone().json()).text]);
   return r
 };
 let loud=false;
 setInterval(()=>{
   a.getFloatTimeDomainData(samples);
   const sound=samples.some(x=>Math.abs(x)>.008);
   if(sound&&!loud&&events.some(e=>e[0]==='tts'&&e[1]>t0)&&!events.some(e=>e[0]==='audio'))events.push(['audio',performance.now()]);
   loud=sound
 },5);
 window.play=async data=>{
  const buf=await mic.decodeAudioData(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer);
  const x=buf.getChannelData(0);let end=x.length;while(end>1&&Math.abs(x[end-1])<.009)end--;
  const src=mic.createBufferSource();src.buffer=buf;src.connect(dest);src.connect(mix);
  window.fixtureEnded=false;
  src.onended=()=>{window.fixtureEnded=true};
  window.events=[];window.t0=performance.now()+end*1000/buf.sampleRate;src.start();
 };
 }""")
 if '--fail-once' in sys.argv:
  p.evaluate('''()=>{
   const normal=window.fetch;
   let failed=false;
   window.fetch=(url,options)=>{
    if(!failed&&url==='/voice'){
     failed=true;events.push(['injected',performance.now()]);
     return Promise.resolve(new Response('',{status:503}))
    }
    return normal(url,options)
   }
  }''')
 p.click('#roomStart')
 wait("roomNode!==null||!$('roomStart').disabled&&!ambient",timeout=150000)
 print('start',p.evaluate("[$('roomState').textContent,$('notice').textContent,!!roomNode]"),errors,flush=True)
 assert p.evaluate('!!roomNode')
 p.wait_for_timeout(550)
 for i in (probes if fresh else ['0','5','1'] if live else ['9','8','!1','!7','6','2']):
  if i.startswith('!'):
   p.evaluate("say('The first thing to remember is that the Moon goes around Earth once every month. Let us look at this a little more carefully. This is a long explanation that should get interrupted.',true)")
   wait("!!soundSource");p.wait_for_timeout(250);i=i[1:]
  if ('--pairs' in sys.argv and len(report)%2==0) or ('--long' in sys.argv and len(report)%6==0):p.evaluate('clearChat()')
  if phase4 and int(i[len(trial):])%3==0:p.evaluate('clearChat()')
  if phase4 and (live or companion_cap):assert p.evaluate("canChat()&&$('cloudOn').checked&&$('recent').checked")
  if companion_cap:
   assert p.evaluate("['cloudOn','freeFallback','blockRoute','extraRoutes','extraHistory','shareHistory','recent','earlyVoice'].every(id=>$(id).checked)&&!$('shareMemory').checked")
  attempts=[]
  if fresh:p.evaluate('window.beforeTurns=historyTurns.length')
  p.evaluate('data=>play(data)',base64.b64encode((fixtures/('in'+i+'.wav')).read_bytes()).decode())
  if fresh:
   try:
    if wait_for_audio:wait("fixtureEnded",timeout=45000)
    wait("performance.now()>t0+500&&events.some(e=>e[0]==='stt'&&e[1]>t0)&&$('roomState').textContent.startsWith('Listening')",timeout=45000 if wait_for_audio else 20000)
    p.wait_for_timeout(250)
    wait("!request&&!speaking",timeout=95000)
   except TimeoutError as ex:
    print("timeout",ex,flush=True)
    p.evaluate("stop()")
   row=p.evaluate("""()=>({events:events.map(([k,t,s])=>[k,Math.round(t-t0),s]),
    reply:historyTurns.slice(beforeTurns).filter(h=>h.role==='assistant').map(h=>h.content),voice:$('voice').value,timing:$('timing').textContent,notice:$('notice').textContent})""")
   row['attempts']=attempts.copy()
   row['local_reasoning']=p.evaluate("""()=>document.querySelector('#feed .bubble:last-child small')?.textContent.includes('Local reasoning')===true""")
   row['calculator']=p.evaluate("""()=>document.querySelector('#feed .bubble:last-child small')?.textContent.includes('Local calculator')===true""")
   row['question']=QUESTIONS[int(i[len(trial):] if phase4 else i[5:])]
   print(i,json.dumps(row['events']),flush=True)
   report.append(row)
   if phase4:
    row['shortened']=p.evaluate("document.querySelector('#feed .bubble:last-child small')?.textContent.includes('SHORTENED AFTER TIMEOUT')===true")
    print('answer',str(row['reply'])[:300],flush=True)
    (fixtures/(report_name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
   if '--fail-once' in sys.argv and len(report)==1:
    assert [e[0] for e in row['events'] if e[0] in ('injected','tts','audio')]==['injected','tts','audio']
   if i in ('fresh0','fresh10','fresh16'):assert not any(e[0] in ('tts','cloud','audio') for e in row['events'])
   p.wait_for_timeout(380)
   continue
  try:
   wait("performance.now()>t0&&events.some(e=>e[0]==='stt'&&e[1]>t0)&&$('roomState').textContent.startsWith('Listening')",timeout=14000)
   p.wait_for_timeout(170)
   if i not in ['6','1'] and p.evaluate("!!request||speaking"):
    wait("events.some(e=>e[0]==='audio')||(!speaking&&!request)",timeout=38000)
   if i not in ['0','5','3']:wait('!speaking&&!request',timeout=14000)
  except Exception as e:print(str(e)[:110],flush=True)
  print(i,json.dumps(p.evaluate("[events.map(([k,t,s])=>[k,Math.round(t-t0),s]),$('timing').textContent,$('notice').textContent,document.querySelector('#feed .bubble:last-child')?.textContent.slice(0,130),!!request,speaking,$('roomState').textContent]")),errors,flush=True)
  if i in ['6','9']:assert p.evaluate("!events.some(e=>['cloud','tts'].includes(e[0]))")
  if i=='1':assert p.evaluate("!speaking&&!request&&$('timing').textContent.startsWith('Stopped')")
  if i in ('2','7','8'):
   assert p.evaluate("events.some(e=>e[0]==='audio')&&!events.some(e=>e[0]==='cloud')")
  if i=='7':assert p.evaluate("events.some(e=>e[0]==='tts'&&e[2].includes('233.10'))")
  p.wait_for_timeout(260)
 if fresh:
  out=fixtures/(report_name+'.json' if phase4 else 'fresh.json')
  out.parent.mkdir(exist_ok=True)
  out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if '--record' in sys.argv:
  (fixtures/(report_name+'.webm') if phase4 else fixtures/'fresh.webm' if fresh else Path('voice-demo.webm')).write_bytes(base64.b64decode(p.evaluate('finish()')))
 p.click('#live')
 assert p.evaluate('!ambient&&!roomNode') and not errors
 b.close()
