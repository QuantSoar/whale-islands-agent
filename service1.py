"""鲸灯群岛 · 可选本机模型服务，仅开放本机回环。"""
import json, os, webbrowser, re, sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.request import Request,build_opener,ProxyHandler
from pathlib import Path
from threading import Semaphore
ROOT=Path(__file__).resolve().parent
NAME=os.getenv("WHALE_MODEL","qwen2.5:0.5b")
client=build_opener(ProxyHandler({}))
gate=Semaphore(1)
def call(endpoint,payload=None):
    req=Request("http://127.0.0.1:11434/api/"+endpoint,data=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with client.open(req,timeout=3 if payload is None else 33) as res:return json.load(res)
def model():
    try:
        names=[m["name"] for m in call('tags')["models"]]
        return NAME if NAME in names and "cloud" not in NAME else ""
    except Exception:return ""
options={"empty":["track","A","B","C","wait"],"full":["港","wait","say"],"missing":["wait","B","say"],"stop":["home","pickup"]}
def make(text,p):
    if not isinstance(p,dict) or set(p)!=set(options) or not all(p[k] in v for k,v in options.items()):raise ValueError()
    prompt='用户给你四句指令。翻译成四个英文键值。empty 跟随鲸歌填track，固定前往某岛则填岛名。full 返航回港填港，原地等待填wait。missing 等待填wait，去B岛填B。stop 接到即停填pickup，签收后停填home。'
    schema={"type":"object","properties":{k:{"type":"string","enum":v} for k,v in options.items()},"required":list(options),"additionalProperties":False}
    payload={"model":NAME,"stream":False,"messages":[{"role":"system","content":prompt}],"format":schema,"options":{"temperature":0,"num_predict":100}}
    for q,r in [('只去B岛，满载等待，无信号也去B岛，接到就停。',['B','wait','B','pickup']),('听见鲸歌就跟随，接上后返航，听不见时等待，收到灯塔回执才结束。',['track','港','wait','home']),('固定飞向A岛，满载返港，无信号等待，到港后结束。',['A','港','wait','home'])]:
     payload['messages']+=[{'role':'user','content':q},{'role':'assistant','content':json.dumps(dict(zip(options,r)),ensure_ascii=False)}]
    payload["messages"].append({"role":"user","content":text})
    rule=json.loads(call("chat",payload)["message"]["content"])
    if type(rule)!=dict or set(rule)!=set(options) or not all(rule[k] in v for k,v in options.items()):raise ValueError()
    return rule
class Game(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,status,data):
        if isinstance(data,bytes):ct="text/html; charset=utf-8"
        else:ct="application/json; charset=utf-8";data=json.dumps(data).encode()
        self.send_response(status)
        for k,v in [("Content-Length",str(len(data))),("Content-Type",ct),("Cache-Control","no-store"),("X-Frame-Options","DENY"),("X-Content-Type-Options","nosniff")]:self.send_header(k,v)
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get("Host")!=host:return self.reply(403,{})
        if self.path in ("/","/index.html"):return self.reply(200,(ROOT/"初次领航.html").read_bytes())
        if self.path=="/status":return self.reply(200,{"model":model()})
        return self.reply(404,{})
    def do_POST(self):
        if self.path !="/patch" or self.headers.get("Origin")!="http://"+host or self.headers.get("Host")!=host or self.headers.get("Content-Type")!="application/json":return self.reply(403,{})
        if not gate.acquire(False):return self.reply(429,{})
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 1<=size<=3000:return self.reply(400,{})
            self.body=self.rfile.read(size);text=json.loads(self.body)["prompt"]
            if not isinstance(text,str) or not 1<=len(text)<=180 or re.search(r"\d{7,}|学号|手机号",text):return self.reply(400,{})
            if not model():return self.reply(503,{})
            self.reply(200,make(text,json.loads(self.body)["policy"]))
        except Exception:self.reply(503,{})
        finally:gate.release()
if __name__=='__main__':
    host="127.0.0.1:18779"
    try:server=ThreadingHTTPServer(("127.0.0.1",18779),Game)
    except OSError:
        print("端口 18779 已占用。请查看之前的游戏窗口，或双击初次领航.html使用离线版。")
        sys.exit(1)
    print("鲸灯群岛游戏 http://"+host+"  |  Ctrl+C 停止。",flush=True)
    if "--quiet" not in sys.argv:webbrowser.open("http://"+host+"/")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
