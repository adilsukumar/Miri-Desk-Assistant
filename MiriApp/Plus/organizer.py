"""Windows-only personal organizer. No shell language or model-supplied actions."""
from pathlib import Path
import threading, json, os, secrets, time, re, subprocess, ctypes, atexit
from datetime import datetime, timedelta
import win32crypt

STORE=Path(__file__).with_name('tasks.dpapi')
GATE=threading.Lock()
def read():
    if not STORE.exists():return []
    return json.loads(win32crypt.CryptUnprotectData(STORE.read_bytes(),None,None,None,1)[1])
def write(rows):
    data=json.dumps(rows,ensure_ascii=False).encode()
    if len(data)>4000000:raise ValueError
    tmp=STORE.with_suffix('.new')
    tmp.write_bytes(win32crypt.CryptProtectData(data,None,None,None,None,1))
    tmp.replace(STORE)
def change(q):
    with GATE:
        rows=read()
        op=q['op']
        if op=='view':return {'rows':rows}
        now=int(time.time()*1000)
        if op=='add':
            name=q['name'].strip()
            group=q['group'].strip()
            due=q.get('due')
            if not 0<len(name)<=500 or not 0<len(group)<=60:raise ValueError
            if due is not None and (type(due)!=int or due<=now or due>now+3660*86400000):raise ValueError
            if not any(r['name']==name and r['group']==group and r['due']==due and not r['done'] for r in rows):
                rows.insert(0,dict(id=secrets.token_hex(12),name=name,group=group,due=due,done=False,created=now))
        else:
            row=next(r for r in rows if r['id']==q['id'])
            if op=='delete':rows.remove(row)
            elif op=='complete':row['done']=True
            elif op=='reopen':row['done']=False
            elif op=='snooze':
                row.update(due=now+600000,done=False)
            elif op=='reschedule':
                due=q['due']
                if type(due)!=int or due<=now or due>now+3660*86400000:raise ValueError
                row.update(due=due,done=False)
            else:raise ValueError
        write(rows)
        return {'rows':rows}

ADB=Path.home()/'AppData/Local/Android/Sdk/platform-tools/adb.exe'
BRIDGE=Path(__file__).resolve().parent/'bridge/scrcpy-win64-v5.1'
if not ADB.is_file():ADB=BRIDGE/'adb.exe'
ANDROID={'louder':24,'quieter':25,'mute':164,'play':85,'next':87,'previous':88,'home':3,'back':4,'wake':224}
WINDOWS={'louder':175,'quieter':174,'mute':173,'play':179,'next':176,'previous':177}
def adb(*args):
    return subprocess.run([str(ADB),*args],capture_output=True,text=True,timeout=8,check=True,
                          creationflags=subprocess.CREATE_NO_WINDOW).stdout.strip()
def devices():
    if not ADB.is_file():return []
    rows=[]
    for line in adb('devices','-l').splitlines():
        m=re.match(r'^([A-Za-z0-9][\w.-]{0,127})\s+device\s+(.*)$',line)
        if not m:continue
        model=re.search(r'\bmodel:([A-Za-z0-9_.-]+)',m[2])
        rows.append({'id':m[1],'name':(model[1] if model else 'Android')+' · '+m[1][-4:]})
    return rows
class Control:
    def __init__(self):
        self.lock=threading.Lock()
        self.until=0
        self.targets={}
        self.session=None
        self.windows={}
    def shutdown(self):
        for p in self.windows.values():
            if p.poll() is None:p.terminate()
        self.windows.clear()
        self.until=0
        self.targets={}
        self.session=None
    def expire(self,session):
        with self.lock:
            if self.session==session:self.shutdown()
    def handle(self,q):
        with self.lock:
            if q['op']=='scan':return {'devices':devices()}
            if q['op']=='off':
                if q.get('session')!=self.session:raise ValueError
                self.shutdown()
                return {'ok':True}
            if q['op']=='enable':
                targets={}
                if q.get('pc'):targets['laptop']='windows'
                available={r['id'] for r in devices()} if q.get('phone') or q.get('tablet') else set()
                for kind in ('phone','tablet'):
                    serial=q.get(kind)
                    if not serial:continue
                    if serial not in available or serial in targets.values():raise ValueError
                    targets[kind]=serial
                if not targets:raise ValueError
                self.shutdown()
                self.targets=targets
                self.session=secrets.token_hex(24)
                self.until=time.monotonic()+600
                expiry=threading.Timer(600,self.expire,[self.session])
                expiry.daemon=True
                expiry.start()
                return {'session':self.session,'targets':list(targets)}
            if q['op']!='run' or not self.session or q['session']!=self.session or time.monotonic()>self.until:raise ValueError
            kind=q['target'];action=q['action']
            target=self.targets[kind]
            if kind=='laptop':
                if action in ('calculator','notepad'):
                    exe='calc.exe' if action=='calculator' else 'notepad.exe'
                    subprocess.Popen([str(Path(os.environ['SystemRoot'])/'System32'/exe)])
                else:
                    key=WINDOWS[action]
                    ctypes.windll.user32.keybd_event(key,0,0,0)
                    ctypes.windll.user32.keybd_event(key,0,2,0)
            else:
                if target not in {r['id'] for r in devices()}:raise ValueError
                if action=='mirror':
                    if target in self.windows and self.windows[target].poll() is None:return {'ok':True}
                    cmd=[str(BRIDGE/'scrcpy.exe'),'--serial='+target,'--no-audio','--no-clipboard-autosync','--max-size=1600','--window-title=Miri '+kind]
                    p=subprocess.Popen(cmd,cwd=BRIDGE,env=dict(os.environ,ADB=str(ADB)),creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                    self.windows[target]=p
                    try:p.wait(timeout=1.2)
                    except subprocess.TimeoutExpired:return {'ok':True}
                    raise RuntimeError
                out=adb('-s',target,'shell','input','keyevent',str(ANDROID[action]))
                if out:raise RuntimeError
            return {'ok':True}
control=Control()
atexit.register(control.shutdown)
