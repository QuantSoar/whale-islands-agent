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
choices=['send','scan','skip','block']
options={'first':['whale','unknown','reserve'],'whale':choices,'unknown':choices,'reserve':choices,'default':choices}
def make(text):
    prompt="把派船规则翻译成JSON。第一句的条件作为first。whale代表真鲸，reserve保护区，unknown未覆盖，default回声。每种情况都填动作。派船send，补扫scan，排除skip，拦截block。"
    schema={"type":"object","properties":{k:{"type":"string","enum":v} for k,v in options.items()},"required":list(options),"additionalProperties":False}
    payload={"model":NAME,"stream":False,"messages":[{"role":"system","content":prompt}],"format":schema,"options":{"temperature":0,"num_predict":120}}
    for q,r in [('先处理真鲸，派船；未覆盖排除，保护区拦截，回声排除',['whale','send','skip','block','skip']),('未覆盖补扫，保护区拦截，真鲸派船，回声排除',['unknown','send','scan','block','skip']),('先拦截保护区，确认鲸歌后派船，没覆盖补扫，回声排除',['reserve','send','scan','block','skip'])]:
        payload["messages"] += [{"role":"user","content":q},{"role":"assistant","content":json.dumps(dict(zip(options,r)))}]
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
        if self.path in ("/","/index.html"):return self.reply(200,(ROOT/"迷雾鲸歌.html").read_bytes())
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
            self.reply(200,make(text))
        except Exception:self.reply(503,{})
        finally:gate.release()
if __name__=='__main__':
    host="127.0.0.1:18782"
    try:server=ThreadingHTTPServer(("127.0.0.1",18782),Game)
    except OSError:
        print("端口 18782 已占用。请查看之前的游戏窗口，或双击迷雾鲸歌.html使用离线版。")
        sys.exit(1)
    print("鲸灯群岛游戏 http://"+host+"  |  Ctrl+C 停止。",flush=True)
    if "--quiet" not in sys.argv:webbrowser.open("http://"+host+"/")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
