"""Local manual import for ChatGPT guest replies. No service calls."""
import html,json
from http.server import BaseHTTPRequestHandler,HTTPServer
from suite import ROOT,rounds
from urllib.parse import parse_qs

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path!='/':return self.send_error(404)
        section=[]
        for i,q in enumerate(rounds,1):
            done=(ROOT/f'runs/chatgpt/{i}.json').exists()
            section.append(f'<h2>Round {i} {"saved" if done else ""}</h2><pre id="q{i}">{html.escape(q)}</pre><form method=post><input type=hidden name=i value={i}><textarea aria-label="Answer {i}" name=a></textarea><button>Save {i}</button></form>')
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(('<title>Miri comparison</title><style>pre{white-space:pre-wrap}</style>'+''.join(section)).encode())
    def do_POST(self):
        if self.headers.get('Origin')!='http://127.0.0.1:'+str(self.server.server_port):return self.send_error(403)
        d=parse_qs(self.rfile.read(min(80000,int(self.headers['Content-Length']))).decode())
        i=int(d['i'][0])
        if not 1<=i<=6:return self.send_error(400)
        p=ROOT/f'runs/chatgpt/{i}.json'
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():p.write_text(json.dumps(dict(text=d['a'][0].replace('\r',''),served='ChatGPT guest',round=i),ensure_ascii=False),encoding='utf8')
        self.send_response(303)
        self.send_header('Location','/')
        self.end_headers()

if __name__=='__main__':
    with HTTPServer(('127.0.0.1',0),Handler) as s:
        print('http://127.0.0.1:'+str(s.server_port),flush=True)
        s.serve_forever()
