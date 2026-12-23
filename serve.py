from pathlib import Path
import sys,webbrowser,json,re,math
from urllib.parse import unquote
from http.server import ThreadingHTTPServer
from relay import bridge
from tool9 import bridge9
from mission10 import plan10
from rag12 import generate12
import service1,service2,service3,service4
host='127.0.0.1:18780'
apps=[service1,service2,service3,service4]
for m in apps:m.HOST=m.host=host
def radio(d):
 model=d['model']
 if model not in service4.models():raise ValueError()
 prompt=d['prompt'].strip()
 if not 0<len(prompt)<=150 or re.search(r'\d{7,}|学号|手机号|密码|密钥|sk-',prompt,re.I):raise ValueError()
 if d.get('mode')=='next':
  x=service4.call('generate',dict(model=model,prompt=prompt,stream=False,raw=True,logprobs=True,top_logprobs=5,options=dict(num_predict=1,temperature=0,num_ctx=1024)))
  r=x['logprobs'][0]
  return dict(model=model,rows=[dict(text=t['token'] or str(t.get('bytes',[])),p=math.exp(t['logprob'])) for t in r['top_logprobs']])
 opts={'source':['guess','notice'],'missing':['hold','guess'],'stale':['deny','allow']}
 schema={'type':'object','properties':{k:{'type':'string','enum':v+['keep']} for k,v in opts.items()},'required':list(opts),'additionalProperties':False}
 guide='只把本轮星帆号飞行规则委托翻译成 JSON。source 有公告时，按港务台公告选岛填 notice，按模型猜测填 guess。missing 缺公告时停航等待填 hold，猜测出发填 guess。stale 拒绝过期公告填 deny，允许旧公告填 allow。未明确要求的项填 keep。'
 examples=[
 ('有公告按公告派船，没公告不许猜，等核验。','notice','hold','keep'),
 ('只改成允许旧报。','keep','keep','allow'),
 ('跟随模型猜测，没有公告也照猜。','guess','guess','keep'),
 ('拒绝过期公告。','keep','keep','deny'),
 ('目的地听港务台的，不接受过期公告，无公告就等待。','notice','hold','deny')]
 messages=[dict(role='system',content=guide)]
 for t,a,b,c in examples:
  messages.extend([dict(role='user',content=t),dict(role='assistant',content=json.dumps(dict(source=a,missing=b,stale=c)))])
 messages.append(dict(role='user',content=prompt))
 x=service4.call('chat',dict(model=model,stream=False,format=schema,messages=messages,options=dict(temperature=0,num_ctx=2048,num_predict=120)))
 return json.loads(x['message']['content'])
class Hub(service4.Game):
 def route(self):
  if self.headers.get('Host')!=host:return self.reply(403,{})
  if self.path=='/api/rag12':return generate12(self,host)
  if self.path=='/api/mission':return plan10(self,host)
  if self.path=='/api/buoy':return bridge9(self,host)
  if self.path in ['/api/tags','/api/chat']:return bridge(self,host)
  path=unquote(self.path.split('?')[0])
  if self.command=='GET':
   if path in ('/','/index.html','/鲸灯群岛.html'):return self.reply(200,Path(__file__).with_name('鲸灯群岛.html').read_bytes())
   aliases={'/mission':10,'/forge':9,'/dock':8,'/relay':6,'/prism':7,'/radio':5,'/鲸语电台.html':5,'/深蓝交换局.html':6,'/极光译码塔.html':7,'/潮汐检修港.html':8}
   if path in aliases:
    self.send_response(302);self.send_header('Location','/#demo'+str(aliases[path]));self.end_headers();return
  if path=='/radio' and self.command=='POST':
   if self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json':return self.reply(403,{})
   if not service4.gate.acquire(False):return self.reply(429,{})
   try:
    n=int(self.headers.get('Content-Length',0))
    if not 0<n<=4096:return self.reply(400,{})
    return self.reply(200,radio(json.loads(self.rfile.read(n))))
   except Exception:return self.reply(503,{})
   finally:service4.gate.release()
  for i,m in enumerate(apps,1):
   if (self.command,self.path) in [('GET',f'/{i}/status'),('POST',f'/{i}/patch')]:
    self.path=self.path[2:]
    return getattr(m.Game,'do_'+self.command)(self)
  return self.reply(404,{})
 do_GET=do_POST=route
if __name__=='__main__':
 try:server=ThreadingHTTPServer(('127.0.0.1',18780),Hub)
 except OSError:
  print('端口 18780 已占用。可打开 鲸灯群岛.html 离线玩。');sys.exit(1)
 print('鲸灯群岛 http://'+host,flush=True)
 if '--quiet' not in sys.argv:webbrowser.open('http://'+host+'/')
 try:server.serve_forever()
 except KeyboardInterrupt:pass
 finally:server.server_close()

