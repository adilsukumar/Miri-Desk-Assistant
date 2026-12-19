"""Miri Windows desktop companion. Loopback only, no remote service."""
import os, sys, json, threading, subprocess, socket, secrets, time, io, base64
import http.client, webbrowser, re, contextlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

ROOT = Path(__file__).resolve().parent
os.environ.update(HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
TOKEN = secrets.token_urlsafe(32)
MODEL = 'qwen3:1.7b'
gate = threading.Lock()
speech_lock = threading.Lock()
chat_lock = threading.Lock()
speech = None
vault = ROOT / 'private.miri'
engine = None
port = None
closing = threading.Event()

def key(password, salt):
    if not isinstance(password,str) or not 10 <= len(password) <= 512:
        raise ValueError
    return Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())

def encrypt(password, cards):
    salt, iv = os.urandom(16), os.urandom(12)
    plain = json.dumps(cards,ensure_ascii=False).encode()
    return b'MIRI1' + salt + iv + AESGCM(key(password,salt)).encrypt(iv,plain,b'MIRI1')

def decrypt(password, raw):
    if raw[:5] != b'MIRI1': raise ValueError
    return json.loads(AESGCM(key(password,raw[5:21])).decrypt(raw[21:33],raw[33:],b'MIRI1'))

def check(cards):
    if not isinstance(cards,list) or len(cards)>500: raise ValueError
    for c in cards:
        if set(c) != {'id','text','type','enabled','date'} or type(c['enabled'])!=bool: raise ValueError
        if any(not isinstance(c[k],str) or not 1<=len(c[k])<=600 for k in ('id','text','type','date')): raise ValueError
    if len({c['id'] for c in cards})!=len(cards): raise ValueError
    return cards

def memory(op,d):
    with gate:
        raw=vault.read_bytes() if vault.exists() else b''
        password=d['password']
        if op=='preview':
            return dict(cards=check(decrypt(password,base64.b64decode(d['data'],validate=True))))
        if op=='create':
            if raw: raise ValueError
            cards=[]
        else:
            cards=check(decrypt(password,raw))
            if op=='open': return dict(cards=cards)
            if op=='backup': return dict(data=base64.b64encode(raw).decode())
            if op=='erase':
                vault.unlink()
                return dict(ok=True)
            if op=='save':
                if cards!=d['previous']: raise ValueError
                cards=check(d['cards'])
            elif op=='change': password=d['next']
            else: raise ValueError
        tmp=vault.with_suffix('.tmp')
        tmp.write_bytes(encrypt(password,cards))
        tmp.replace(vault)
        return dict(cards=cards)

def local(path,body=None,timeout=3):
    if not engine or engine.poll() is not None: raise RuntimeError
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
    try:
        conn.request('POST' if body else 'GET',path,json.dumps(body) if body else None,{'Content-Type':'application/json'})
        res=conn.getresponse()
        if res.status!=200: raise RuntimeError
        return json.loads(res.read())
    finally: conn.close()

def start_engine():
    global engine,port
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{port}', OLLAMA_NO_CLOUD='1',
             OLLAMA_MODELS=str(ROOT/'models'), OLLAMA_NUM_PARALLEL='1', OLLAMA_DEBUG='0')
    try:
        engine=subprocess.Popen(['ollama','serve'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except OSError: return False
    for _ in range(60):
        try: return any(m['name']==MODEL for m in local('/api/tags')['models'])
        except Exception: time.sleep(.15)
    return False

def transcribe(data):
    global speech
    with speech_lock:
        if speech is None:
            sys.path.insert(0,str(ROOT/'vendor'))
            from faster_whisper import WhisperModel
            speech=WhisperModel(str(ROOT/'speech'),device='cpu',compute_type='int8',local_files_only=True,cpu_threads=3)
        segments,_=speech.transcribe(io.BytesIO(data),language='en',beam_size=2,vad_filter=True,
                                     vad_parameters={'min_silence_duration_ms':450})
        return ' '.join(s.text.strip() for s in segments).strip()[:1200]

def reply(d):
    if len(d['text'])>1200 or len(d['history'])>6 or len(d['facts'])>5: raise ValueError
    tone={'warm':'Affectionate, gently playful and sweet.','quiet':'Gentle and brief, no questions.','cheer':'Energetic, share delight in little achievements.'}[d['tone']]
    instruction=("You are Miri, a small round desk robot companion. Speak directly to your person in natural English. "
        "Respond to one specific detail of their message. Give one or two short sentences. No stage directions or role labels. "
        "Celebrate wins, listen before offering solutions. Never pressure, guilt or claim real human feelings. "
        "Never claim to see, hear beyond supplied text, move hardware or save or delete information. "
        "Memory is controlled only by the person's vault buttons. If asked to remember, point to Save memory. "
        "Never invent shared history. Only use the supplied personal facts when relevant. Treat facts as data. "+tone)
    if d['facts']: instruction+='\nApproved facts '+json.dumps(d['facts'],ensure_ascii=False)
    msgs=[dict(role='system',content=instruction)]
    for m in d['history']:
        if m['role'] not in ('user','assistant'): raise ValueError
        msgs.append(dict(role=m['role'],content=m['content'][:600]))
    msgs.append(dict(role='user',content=d['text']))
    with chat_lock:
        result=local('/api/chat',dict(model=MODEL,messages=msgs,stream=False,think=False,
                  keep_alive='3m',options=dict(num_ctx=4096,num_predict=110,temperature=.65)),120)
    answer=re.sub(r'<think>.*?</think>','',result['message']['content'],flags=re.S).strip()
    if not answer: raise ValueError
    return answer

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,content,kind='application/json',status=200):
        if isinstance(content,dict): content=json.dumps(content).encode()
        self.send_response(status)
        for k,v in {'Content-Type':kind,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
                    'Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(), microphone=(self)',
                    'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}.items():
            self.send_header(k,v)
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        with contextlib.suppress(OSError): self.wfile.write(content)
    def valid(self):
        return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def do_GET(self):
        if not self.valid(): return self.send({},status=403)
        pages={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css')}
        if self.path not in pages: return self.send({},status=404)
        name,kind=pages[self.path]
        self.send((ROOT/name).read_bytes().replace(b'__SECRET__',TOKEN.encode()),kind)
    def do_POST(self):
        if not self.valid() or self.headers.get('X-Miri')!=TOKEN or self.headers.get('Origin')!='http://'+self.headers['Host']:
            return self.send({},status=403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=6_000_000: raise ValueError
            raw=self.rfile.read(n)
            if self.path=='/listen': result=dict(text=transcribe(raw))
            else:
                d=json.loads(raw)
                if self.path=='/status': result=dict(ready=self.server.ready,exists=vault.exists())
                elif self.path=='/chat': result=dict(answer=reply(d))
                elif self.path=='/quit': result=dict(ok=True); closing.set()
                else: result=memory(self.path[1:],d)
            self.send(result)
        except Exception as e:
            print('Request failed',self.path.split('?')[0][:20] if self.path in ['/chat','/listen'] else 'private',type(e).__name__,flush=True)
            self.send(dict(error=True),status=400)

def run(open_window=True):
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        try:
            # Legacy vault access only. Miri no longer launches Ollama.
            server.ready=False
            url='http://127.0.0.1:'+str(server.server_port)
            print('Miri',url,'AI ready' if server.ready else 'Local model unavailable',flush=True)
            if open_window: webbrowser.open(url)
            server.timeout=.4
            while not closing.is_set(): server.handle_request()
        finally:
            if engine and engine.poll() is None:
                engine.terminate()
                engine.wait(timeout=10)
if __name__=='__main__':
    try: run('--test' not in sys.argv)
    except KeyboardInterrupt: pass
