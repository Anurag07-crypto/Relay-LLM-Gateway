from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading,subprocess,os,time,tempfile
class Mock(BaseHTTPRequestHandler):
 def do_POST(self):
  self.send_response(429 if self.path=='/a' else 200)
  self.end_headers()
  self.wfile.write(b'{"model":"mock","choices":[{"message":{"content":"hello"}}]}')
s=ThreadingHTTPServer(('127.0.0.1',8776),Mock)
threading.Thread(target=s.serve_forever,daemon=True).start()
os.environ['HOME']=tempfile.mkdtemp()
import gateway as g
for k in 'ab':
 g.state['providers'].append(dict(url='http://127.0.0.1:8776/'+k,name=k,model='mock',enabled=True,secret='',id=k))
d=dict(messages=[dict(role='user',content='hi')])
assert g.route(d)[1]['relay_provider']=='b'
g.state['mode']='rotate'
assert g.route(d)[0]==200 and g.route(d)[0]==200
assert g.route(d,'a')[0]==503
print('passed')
