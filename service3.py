"""鲸灯群岛第三关 | 只访问本机 Ollama，返回代码文本，不执行模型输出。"""
from pathlib import Path
import json,os,re,sys,webbrowser
from urllib.request import build_opener,ProxyHandler,Request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Semaphore
ROOT=Path(__file__).parent
HOST='127.0.0.1:18783'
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
    system="""你是鲸灯群岛的结对编程助手阿弧。帮学生按本轮中文委托修改 function shouldCharge(energy,cost,wind) 的返回表达式。energy是离港前电量0到14，cost是单程耗电2到6，去程cost，回程cost+wind，wind为回程额外耗电0到2。返回true则在港充满14再出发。只编辑这一行，不改选岛、接引等代码。只返回JSON：expr是可运行JS布尔表达式，不含return、分号、代码块或赋值。能使用的仅有 energy cost wind 非负整数 true false 圆括号 + - * < <= > >= === !== && || !。note用中文简要解释改动、建议一个具体反例或边界，限65个汉字。不能声称已运行测试。若用户只提问、要求解释或委托太模糊，expr留空字符串，note给出具体回复或追问。忠实实现用户明确要求，包括故意出错的方案；不要自作主张修正。按本轮委托修改当前代码，之前对话和测试仅为背景。单提往返默认只计算两次cost，提到逆风额外耗电才加wind。"""
    schema={'type':'object','properties':{'expr':{'type':'string'},'note':{'type':'string'}},'required':['expr','note'],'additionalProperties':False}
    msgs=[{'role':'system','content':system}]
    for q,e,n in [('电量不足7格再充','energy < 7','阈值改为7。请试电量8、单程5。'),('只看去程，不够才充','energy < cost','只比较去程，留意返程。'),('每次起飞前都充','true','无条件充电。即使电量足够也会调用充电工具。'),('不管何时都不充电','false','从不充电，电量不足会断电。'),('正常天气下不够来回用才充','energy < 2 * cost','往返需要两倍单程用电。建议测单程4、电量8。'),('剩余电量不超过往返耗电就充','energy <= 2 * cost','相等时也会充电，可能多充一次。'),('考虑逆风增加的回程能耗，不足整趟才充','energy < 2 * cost + wind','去程与回程再加风耗。建议测试单程5、风耗2、电量11。'),('为什么会多充？','','请看等号，试试电量正好够的情况。')]:
        msgs.extend([{'role':'user','content':q},{'role':'assistant','content':json.dumps({'expr':e,'note':n},ensure_ascii=False)}])
    context=str(data.get('context',''))[:960]
    msgs.append({'role':'user','content':'工作区记录\n'+context+'\n本轮委托：'+text})
    payload={'model':name,'stream':False,'messages':msgs,'format':schema,'options':{'temperature':0,'num_ctx':3072,'num_predict':210},'keep_alive':'5m'}
    r=json.loads(call('chat',payload)['message']['content'])
    if not isinstance(r.get('expr'),str) or not isinstance(r.get('note'),str):raise ValueError()
    return dict(expr=r['expr'][:200],note=r['note'][:260],model=name)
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
        if self.path in ('/','/index.html'):return self.reply(200,(ROOT/'最后一格电.html').read_bytes())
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
    try:server=ThreadingHTTPServer(('127.0.0.1',18783),Game)
    except OSError:
        print('端口18783已被占用。可双击最后一格电.html离线体验。');sys.exit(1)
    print('最后一格电  http://'+HOST+'  Ctrl+C 停止',flush=True)
    if '--quiet' not in sys.argv:webbrowser.open('http://'+HOST+'/')
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
