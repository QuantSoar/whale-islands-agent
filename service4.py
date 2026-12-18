"""鲸灯群岛第四关 | 只访问本机 Ollama，返回代码文本，不执行模型输出。"""
from pathlib import Path
import json,os,re,sys,webbrowser
from urllib.request import build_opener,ProxyHandler,Request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Semaphore
ROOT=Path(__file__).parent
HOST='127.0.0.1:18784'
client=build_opener(ProxyHandler({}))
gate=Semaphore(1)
def call(api,body=None):
    req=Request('http://127.0.0.1:11434/api/'+api,data=None if body is None else json.dumps(body,ensure_ascii=False).encode('utf8'),headers={'Content-Type':'application/json'})
    with client.open(req,timeout=80 if body else 3) as r:return json.load(r)
def models():
    try:
        names=[m['name'] for m in call('tags')['models']]
        return list(dict.fromkeys(m for m in (os.getenv('WHALE_MODEL',''),'qwen2.5vl:7b','qwen2.5-coder:7b','qwen2.5:7b','qwen2.5:0.5b') if m and m in names and 'cloud' not in m.lower()))
    except Exception:return []
def patch(data):
    name=data['model']
    if name not in models():raise ValueError('model')
    text=data['prompt'].strip()
    if not 1<=len(text)<=360 or re.search(r'\d{7,}|学号|手机号|密码|密钥|sk-',text):raise ValueError('input')
    system="""你是飞行 Agent 的结对开发员。按本轮委托给出配置补丁。band是接收频段，dual为双频，high只收高频。speed是引擎倍率，可选1或1.45。paint是涂装，amber琥珀或mint薄荷。旧版为dual、1、amber。事故版为high、1.45、mint。对未提及的项目一律返回keep，除非要求整版恢复。用户只提问时全keep。note用中文简述改动及建议测试，不超过60字，不得声称已测试。"""
    schema={'type':'object','properties':{k:{'type':'string','enum':['keep']+v} for k,v in {'band':['dual','high'],'speed':['1','1.45'],'paint':['amber','mint']}.items()},'required':['band','speed','paint','note'],'additionalProperties':False}
    schema['properties']['note']={'type':'string'}
    msgs=[{'role':'system','content':system},{'role':'user','content':'当前配置 '+str(data.get('context',''))[:280]+'\n本轮委托 '+text}]
    r=json.loads(call('chat',{'model':name,'messages':msgs,'format':schema,'stream':False,'options':{'temperature':0,'num_ctx':2048,'num_predict':180},'keep_alive':'5m'})['message']['content'])
    return {k:str(r[k])[:150] for k in schema['required']}

class Game(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,status,data):
        if isinstance(data,bytes):ct="text/html; charset=utf-8"
        else:ct="application/json; charset=utf-8";data=json.dumps(data).encode()
        self.send_response(status)
        for k,v in [('Content-Type',ct),('Content-Length',str(len(data))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY')]:self.send_header(k,v)
        self.end_headers()
        try:self.wfile.write(data)
        except OSError:pass
    def do_GET(self):
        if self.headers.get('Host')!=HOST:return self.reply(403,{})
        if self.path in ('/','/index.html'):return self.reply(200,(ROOT/'磁暴回声.html').read_bytes())
        if self.path=='/status':return self.reply(200,{'models':models()})
        self.reply(404,{})
    def do_POST(self):
        if self.path!='/patch' or self.headers.get('Host')!=HOST or self.headers.get('Origin')!='http://'+HOST or self.headers.get('Content-Type')!='application/json':return self.reply(403,{})
        if not gate.acquire(False):return self.reply(429,{})
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=7500:return self.reply(400,{})
            self.reply(200,patch(json.loads(self.rfile.read(n))))
        except Exception:self.reply(503,{})
        finally:gate.release()
if __name__=='__main__':
    try:server=ThreadingHTTPServer(('127.0.0.1',18784),Game)
    except OSError:
        print('端口18784已被占用。可双击磁暴回声.html离线体验。');sys.exit(1)
    print('磁暴回声  http://'+HOST+'  Ctrl+C 停止',flush=True)
    if '--quiet' not in sys.argv:webbrowser.open('http://'+HOST+'/')
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
