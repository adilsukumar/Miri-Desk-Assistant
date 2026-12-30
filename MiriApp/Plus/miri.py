"""Local UI and vault with optional cloud conversation."""
import os, sys, json, threading, secrets, base64, webbrowser, contextlib, re, time
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','2')
import cloud
import adil
import chat_settings
import windows_vault
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

ROOT = Path(__file__).resolve().parent
KEYFILE=Path(os.environ.get('LOCALAPPDATA',str(ROOT)))/'MiriPlus'/'openrouter.dpapi'
key_lock=threading.Lock()

def load_secret():
    import win32crypt
    if not KEYFILE.exists():return ''
    return win32crypt.CryptUnprotectData(KEYFILE.read_bytes(),None,None,None,1)[1].decode('ascii')

def save_secret(secret):
    import win32crypt
    if not secret:
        KEYFILE.unlink(missing_ok=True)
        return
    data=win32crypt.CryptProtectData(secret.encode('ascii'),'Miri OpenRouter',None,None,None,1)
    KEYFILE.parent.mkdir(exist_ok=True,parents=True)
    tmp=KEYFILE.with_suffix('.new')
    tmp.write_bytes(data)
    tmp.replace(KEYFILE)
os.environ.update(HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1', DO_NOT_TRACK='1')
TOKEN = secrets.token_urlsafe(32)
gate = threading.Lock()
vault = ROOT / 'private.miri'
closing = threading.Event()

def key(password, salt):
    if not isinstance(password,str) or not 10 <= len(password) <= 512:
        raise ValueError
    return Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())

def encrypt(password, cards):
    salt, iv = os.urandom(16), os.urandom(12)
    plain = json.dumps(cards,ensure_ascii=False).encode()
    if len(plain)>32_000_000: raise ValueError('Archive capacity')
    return b'MIRI1' + salt + iv + AESGCM(key(password,salt)).encrypt(iv,plain,b'MIRI1')

def decrypt(password, raw):
    if raw[:5] != b'MIRI1': raise ValueError
    return json.loads(AESGCM(key(password,raw[5:21])).decrypt(raw[21:33],raw[33:],b'MIRI1'))

def check(cards):
    if not isinstance(cards,list) or len(cards)>100000: raise ValueError
    for c in cards:
        if set(c) != {'id','text','type','enabled','date'} or type(c['enabled'])!=bool: raise ValueError
        if any(not isinstance(c[k],str) or not 1<=len(c[k])<=65536 for k in ('id','text','type','date')): raise ValueError
    if len({c['id'] for c in cards})!=len(cards): raise ValueError
    return cards

# Local consent follows this installation, never a backup or cloud account.
# Only four booleans live outside the vault. Never persist the passphrase.
MEMORY_DEFAULTS = dict(journal=False, auto=False, adaptReplies=True, persistLearning=True)


def memory_settings_file():
    return vault.parent / 'private' / (vault.stem + '-memory-settings.json')


def valid_settings(value):
    return (type(value) is dict and value.keys() == MEMORY_DEFAULTS.keys()
            and all(type(flag) is bool for flag in value.values()))


def memory_settings():
    try:
        value = json.loads(memory_settings_file().read_text(encoding='utf8'))
        if valid_settings(value):
            return value
    except FileNotFoundError:
        return MEMORY_DEFAULTS.copy()
    except (OSError, ValueError):
        pass
    # If a saved choice is unreadable, never silently restart recording.
    return dict.fromkeys(MEMORY_DEFAULTS, False)


def save_memory_settings(settings):
    if not valid_settings(settings):
        raise ValueError('Invalid memory settings')
    path = memory_settings_file()
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(settings), encoding='utf8')
    tmp.replace(path)


def memory(op,d,account=None):
    with gate:
        raw=vault.read_bytes() if vault.exists() else b''
        if account and account.vault != vault.resolve():
            raise ValueError('Wrong vault')
        if op=='windows-open' and account:
            secret=account.unlock(d.get('manual') is True)
            cards=check(decrypt(secret,raw))
            return dict(cards=cards,settings=memory_settings(),handle=account.issue())
        password=d['password']
        windows=isinstance(password,dict)
        if windows:
            if not account or op in ('create','preview','open','windows-enable'):
                raise ValueError
            if op=='windows-release':
                account.handles.discard(password.get('windows'))
                return dict(ok=True)
            if op=='windows-lock':
                if password.get('windows') in account.handles:
                    account.lock()
                return dict(ok=True)
            password=account.resolve(password)
        if op=='preview':
            return dict(cards=check(decrypt(password,base64.b64decode(d['data'],validate=True))))
        if op=='create':
            if raw: raise ValueError
            cards=[]
        else:
            cards=check(decrypt(password,raw))
            if op=='open': return dict(cards=cards,settings=memory_settings())
            if op=='memory-settings':
                save_memory_settings(d['settings'])
                return dict(ok=True)
            if op=='windows-enable' and account:
                account.protect(password)
                return dict(handle=account.issue())
            if op=='backup':
                if windows:
                    raw=encrypt(d['backupPassword'],cards)
                return dict(data=base64.b64encode(raw).decode())
            if op=='erase':
                memory_settings_file().unlink(missing_ok=True)
                vault.unlink()
                if account: account.forget()
                return dict(ok=True)
            if op=='append':
                rows=check(d['rows'])
                if len(rows)!=1 or rows[0]['type'] not in ('You','Miri'): raise ValueError
                if (cards[0]['id'] if cards else None)!=d['head'] or len(cards)!=d['count']: raise ValueError
                cards=check(rows+cards)
            elif op=='save':
                if cards!=d['previous']: raise ValueError
                cards=check(d['cards'])
            elif op=='change': password=d['next']
            else: raise ValueError
        tmp=vault.with_suffix('.tmp')
        tmp.write_bytes(encrypt(password,cards))
        tmp.replace(vault)
        if op=='change' and account: account.forget()
        if op=='create': return dict(cards=cards,settings=memory_settings())
        return dict(ok=True) if op=='append' else dict(cards=cards)

def transcribe(data,ambient=False,hint='auto'):
    from acoustic import recognize
    return recognize(data,ambient,hint)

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
        if self.path=='/instance':
            return self.send({'instance':INSTANCE})
        pages={'/mind.js':('mind.js','text/javascript; charset=utf-8'),'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css')}
        for js in ('memories.js','routines.js','skills.js','screen.js','room-capture.js'):
            pages['/'+js]=(js,'text/javascript; charset=utf-8')
        pages['/robot.html']=('robot.html','text/html; charset=utf-8')
        if self.path not in pages: return self.send({},status=404)
        name,kind=pages[self.path]
        self.send((ROOT/name).read_bytes().replace(b'__SECRET__',TOKEN.encode()),kind)
    def do_POST(self):
        if not self.valid() or self.headers.get('X-Miri')!=TOKEN or self.headers.get('Origin')!='http://'+self.headers['Host']:
            return self.send({},status=403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=128_000_000: raise ValueError
            raw=self.rfile.read(n)
            if self.path in ('/room-pcm','/notes-pcm','/warm-ear'):
                from acoustic import room
                if self.path=='/warm-ear' and (ROOT/'voice/lessac.onnx').is_file():
                    # An optional voice issue must not block the microphone.
                    with contextlib.suppress(Exception):
                        from neural_voice import prime_fast
                        prime_fast()
                result=room(raw,self.headers.get('X-Lang','auto'),self.path)
                if self.path=='/room-pcm' and result.get('text'):
                    from answer_checks import spoken_units
                    from reflection_style import spoken_seating
                    result['text']=spoken_seating(spoken_units(result['text']))
            elif self.path in ('/listen','/ambient'): result=transcribe(raw,self.path=='/ambient',self.headers.get('X-Lang','auto'))
            else:
                d=json.loads(raw)
                if self.path in ('/windows-open','/windows-enable') and not windows_vault.same_windows_user(
                        self.client_address,self.connection.getsockname()):
                    return self.send({},status=403)
                if self.path in ('/stream','/chat','/adil/v1/chat','/adil/v1/stream'):
                    d.pop('_nim',None)
                    d.pop('_firstDeadline',None)
                    d.pop('_hold',None)
                    d.pop('_raceStop',None)
                    d.pop('_reflection',None)
                    d.pop('_motive',None)
                    direct=self.headers.get('X-Nim','')
                    if direct and d.get('fallback'):
                        if not re.fullmatch(r'nvapi-[A-Za-z0-9_-]{16,250}',direct):raise ValueError
                        d['_nim']=direct
                if self.path=='/prepare-chat':
                    import preconnect
                    preconnect.start(d,self.server.api_key)
                    result={}
                elif self.path=='/health':
                    with adil.lock:
                        result=dict(rows=adil.route_health.snapshot(adil.cooldown,adil.quota.status(self.server.api_key)))
                elif self.path=='/quota':result=adil.quota.status(self.server.api_key)
                elif self.path=='/chat-settings':
                    chat_settings.save(getattr(self.server,'chat_settings',None),d)
                    result=dict(saved=True)
                elif self.path=='/status':
                    account=getattr(self.server,'vault_account',None)
                    result=dict(windowsAvailable=bool(account),windowsEnabled=bool(account and account.path.exists()),windowsPaused=bool(account and account.paused),chatSettings=chat_settings.load(getattr(self.server,'chat_settings',None)),sharedDefaults=getattr(self.server,'shared_defaults',False),freeDefaults=getattr(self.server,'free_defaults',False),quota=adil.quota.status(self.server.api_key),ready=bool(self.server.api_key),nim=bool(cloud.NVIDIA_KEY),exists=vault.exists(),saved=KEYFILE.exists(),streaming=True,adil=True,neural=(ROOT/'voice/model_quantized.onnx').is_file(),fastVoice=(ROOT/'voice/lessac.onnx').is_file())
                elif self.path=='/voice':
                    from neural_voice import synthesize
                    self.send(synthesize(d['text'],d['voice'],float(d['rate'])),'audio/wav')
                    return
                elif self.path=='/connect':
                    secret=d['key'].strip()
                    if secret and not re.fullmatch(r'sk-or-[A-Za-z0-9_-]{20,220}',secret):
                        raise ValueError
                    with key_lock:
                        if d.get('remember') is True or not secret:save_secret(secret)
                        self.server.api_key=secret
                        result=dict(ready=bool(secret),saved=KEYFILE.exists())
                elif self.path=='/ground':
                    from mirilm.grounded import resolve
                    from companion import support
                    previous=d.get('previous','')
                    import reasoning
                    result=reasoning.resolve(d['text'],d.get('reasoningTurns',[])) or resolve(d['text'],previous,d.get('records',[]))
                    if d.get('backup') is True or result.get('kind')=='Listening':
                        extra=support(d['text'],previous,d.get('name',''),d.get('depth'),d.get('style'),d.get('tone'))
                        if extra and result.get('kind')=='Listening':
                            result['details']=extra['details']
                        elif extra and not result:
                            result=extra
                        elif (result.get('kind')=='Listening' and not result.get('sources')
                              and d.get('depth') in ('adaptive','deep') and ' and ' in result['answer']
                              and not re.search(r'brief|short|one sentence',d['text'],re.I)):
                            result['details']=("You don't have to sort out which feeling matters more before talking about it. "
                                               "Some days the hardest part is trying to explain how two things can be true at once. "
                                               "You can leave that part unfinished here. I’m listening.")
                elif self.path=='/tasks':
                    from organizer import change
                    result=change(d)
                elif self.path=='/devices':
                    from organizer import control
                    result=control.handle(d)
                elif self.path=='/activity':
                    from activity import sample
                    result=dict(category=sample(d['work'],d['relax']))
                elif self.path=='/adil/v1/scores':result=dict(rows=adil.results())
                elif self.path=='/adil/v1/models':
                    result=dict(rows=adil.catalog.rows,nim=bool(cloud.NVIDIA_KEY))
                elif self.path in ('/stream','/adil/v1/stream'):
                    self.send_response(200)
                    self.send_header('Content-Type','application/x-ndjson')
                    self.send_header('Cache-Control','no-store')
                    self.send_header('Connection','close')
                    self.end_headers()
                    def emit(record):
                        self.wfile.write(json.dumps(record).encode()+b'\n')
                        self.wfile.flush()
                    try:
                        emit({'final':adil.reply(d,self.server.api_key,emit)})
                    except (ValueError,KeyError,TypeError):
                        emit({'final':{'problem':'Invalid request or interrupted stream.'}})
                    except OSError:
                        pass
                    return
                elif self.path in ('/chat','/adil/v1/chat'): result=adil.reply(d,self.server.api_key)
                elif self.path=='/quit': result=dict(ok=True); closing.set()
                else: result=memory(self.path[1:],d,getattr(self.server,'vault_account',None))
            self.send(result)
        except Exception as e:
            print('Request failed',self.path.split('?')[0][:20] if self.path in ['/chat','/listen'] else 'private',type(e).__name__,flush=True)
            self.send(dict(error=True),status=400)

# Reuse an existing launcher for this checkout. Never follow redirects or read
# credentials from the marker. A dead process leaves a harmless stale port.
INSTANCE=secrets.token_hex(16)

def running_url(marker):
    import http.client
    try:
        port,nonce=marker.read_text('ascii').split()
        port=int(port)
        if not 1024<=port<=65535 or not re.fullmatch('[0-9a-f]{32}',nonce):return
        conn=http.client.HTTPConnection('127.0.0.1',port,timeout=.6)
        try:
            conn.request('GET','/instance')
            reply=conn.getresponse()
            if reply.status==200 and json.loads(reply.read(160))=={'instance':nonce}:
                return f'http://127.0.0.1:{port}'
        finally:conn.close()
    except (ValueError,OSError,http.client.HTTPException):
        return

def run(open_window=True):
    import hashlib
    marker=KEYFILE.with_name('launcher-'+hashlib.sha256(str(ROOT).encode()).hexdigest()[:16]+'.txt')
    reuse=open_window and '--cloud' not in sys.argv and '--setup' not in sys.argv
    if reuse and '--new' not in sys.argv:
        existing=running_url(marker)
        if existing:
            print('Miri',existing,'Already running',flush=True)
            webbrowser.open(existing)
            return
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        # Per-install permission, never distributed with the public project.
        if os.name=='nt' and 'LOCALAPPDATA' in os.environ and '--test' not in sys.argv:
            server.vault_account=windows_vault.Account(vault)
        server.free_defaults=(ROOT/'private/free-ai.enabled').is_file() and '--test' not in sys.argv
        server.shared_defaults=server.free_defaults and (ROOT/'private/shared-turns.enabled').is_file()
        preferences=ROOT/'private'/'chat-settings.json'
        server.chat_settings=preferences if preferences.exists() and '--test' not in sys.argv else None
        server.api_key=''
        with contextlib.suppress(Exception):
            server.api_key=load_secret()
        env_key=os.environ.pop('OPENROUTER_API_KEY','').strip()
        server.api_key=server.api_key or env_key
        if '--cloud' in sys.argv and not server.api_key:
            import getpass
            if not sys.stdin.isatty():
                raise RuntimeError("Use the interactive launcher")
            server.api_key=getpass.getpass("Free OpenRouter key (hidden, Enter for local tools only): ").strip()
        url='http://127.0.0.1:'+str(server.server_port)
        if reuse:
            with contextlib.suppress(OSError):
                marker.parent.mkdir(parents=True,exist_ok=True)
                marker.write_text(f'{server.server_port} {INSTANCE}',encoding='ascii')
        print('Miri',url,'Free key loaded' if server.api_key else 'Keyless AI enabled' if server.free_defaults else 'Local tools only',flush=True)
        def warm_voice():
            try:
                import neural_voice
                if (ROOT/'voice/lessac.onnx').is_file():
                    neural_voice.prime_fast()
                else:neural_voice.warm()
            except Exception:
                print('Neural voice unavailable',flush=True)
        threading.Thread(target=warm_voice,daemon=True).start()
        if open_window: webbrowser.open(url+('#setup' if '--setup' in sys.argv else ''))
        server.timeout=.4
        while not closing.is_set(): server.handle_request()
if __name__=='__main__':
    try: run('--test' not in sys.argv)
    except KeyboardInterrupt: pass
