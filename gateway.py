import json, secrets, os, threading, webbrowser, urllib.request as http, urllib.parse, urllib.error
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

origin='http://127.0.0.1:8787'
config=Path.home()/'.relay-llm.json'
lock=threading.Lock()
admin=secrets.token_hex(32)
state=json.loads(config.read_text()) if config.exists() else dict(key='relay-'+secrets.token_hex(24),providers=[],mode='priority')
cursor=0

def save():
    tmp=config.with_suffix('.tmp')
    with os.fdopen(os.open(tmp,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600),'w') as f:
        json.dump(state,f)
    tmp.replace(config)
save()

class Direct(http.HTTPRedirectHandler):
    def redirect_request(self,*args): return None

def route(data,target=None):
    global cursor
    if data.get('stream') or not isinstance(data.get('messages'),list) or not data['messages']:
        return 400,{'error':'Supply messages and disable streaming'}
    with lock:
        pool=[p for p in state['providers'] if (p['id']==target if target else p['enabled'])]
        if pool and not target and state['mode']=='rotate':
            n=cursor%len(pool)
            cursor+=1
            pool=pool[n:]+pool[:n]
    errors=[]
    for p in pool:
        body={**data,'model':p['model']}
        headers={'Content-Type':'application/json'}
        if p['secret']: headers['Authorization']='Bearer '+p['secret']
        try:
            req=http.Request(p['url'],json.dumps(body).encode(),headers)
            with http.build_opener(Direct).open(req,timeout=60) as response:
                result=json.load(response)
            result['choices'][0]['message']
            result['relay_provider']=p['name']
            return 200,result
        except urllib.error.HTTPError as e:
            reason='HTTP '+str(e.code)
            if e.code in (400,413,422):
                return 400,{'error':p['name']+' rejected the request ('+reason+')'}
        except Exception:
            reason='Connection failed or invalid response'
        errors.append(p['name']+' — '+reason)
    return 503,{'error':' • '.join(errors) or 'Add or enable a provider first'}

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,obj):
        self.send_response(status)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Type',('text/html' if isinstance(obj,str) else 'application/json')+'; charset=utf-8')
        self.end_headers()
        self.wfile.write((obj if isinstance(obj,str) else json.dumps(obj)).encode())

    def valid(self):
        return self.headers.get('Host')==origin[7:] and self.headers.get('Origin',origin)==origin

    def do_GET(self):
        if self.valid() and self.path=='/':
            return self.reply(200,Path(__file__).with_name('index.html').read_text(encoding='utf8').replace('__ADMIN__',admin))
        self.reply(404,{})

    def do_POST(self):
        if not self.valid(): return self.reply(403,{})
        try:
            size=int(self.headers['Content-Length'])
            assert 0<size<=8000000
            d=json.loads(self.rfile.read(size))
            assert isinstance(d,dict)
            if self.path=='/v1/chat/completions':
                if self.headers.get('Authorization')!='Bearer '+state['key']: return self.reply(401,{'error':'Invalid gateway key'})
                return self.reply(*route(d))
            if self.headers.get('X-Admin')!=admin: return self.reply(403,{})
            if self.path=='/test':
                return self.reply(*route({'messages':[{'role':'user','content':'Reply OK'}]},d['id']))
            with lock:
                rows=state['providers']
                if self.path=='/add':
                    url=urllib.parse.urlsplit(d['url'])
                    if not url.hostname or url.username or url.fragment or url.query or not (url.scheme=='https' or (url.scheme=='http' and url.hostname in ('localhost','127.0.0.1'))):
                        raise ValueError()
                    p={k:d[k].strip() for k in ('name','model','url','secret')}
                    assert p['model'] and p['name']
                    rows.append(dict(**p,id=secrets.token_hex(8),enabled=True))
                elif self.path=='/mode':
                    assert d['mode'] in ('priority','rotate')
                    state['mode']=d['mode']
                elif self.path in ('/remove','/toggle','/up'):
                    i=next(i for i,p in enumerate(rows) if p['id']==d['id'])
                    if self.path=='/remove': rows.pop(i)
                    elif self.path=='/toggle': rows[i]['enabled']=not rows[i]['enabled']
                    elif i: rows[i-1],rows[i]=rows[i],rows[i-1]
                elif self.path!='/state': return self.reply(404,{})
                if self.path!='/state': save()
                self.reply(200,{**state,'providers':[{k:v for k,v in p.items() if k!='secret'} for p in rows]})
        except Exception:
            self.reply(400,{'error':'Check the input. Use an HTTPS endpoint or local HTTP URL without query parameters.'})

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8787),Handler)
    print('Relay running at',origin,flush=True)
    if not os.getenv('NO_BROWSER'): webbrowser.open(origin)
    server.serve_forever()
