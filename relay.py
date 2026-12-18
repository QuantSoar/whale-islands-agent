"""星帆号的本机桥接器，固定连接本机 Ollama。"""
import json, re, os, time, socket
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError,URLError
from threading import BoundedSemaphore
gate6=BoundedSemaphore(1)
local6=build_opener(ProxyHandler({}))
target='http://127.0.0.1:11434/api/'
def inventory():
    with local6.open(target+'tags',timeout=3) as r:
        names=[x['name'] for x in json.load(r)['models']]
    preferred=['qwen2.5:0.5b','qwen2.5vl:7b','qwen2.5:7b','qwen2.5-coder:7b',os.environ.get('WHALE_MODEL','')]
    return list(dict.fromkeys(n for n in preferred if n and n in names and 'cloud' not in n.lower()))
def check(d):
    m=d['messages']
    if set(d)-{'format'}!={'model','messages','stream','options'} or d['stream'] is not False:raise ValueError()
    if d.get('format',SCHEMA)!=SCHEMA or d['options']!=OPTS:raise ValueError()
    if [i['role'] for i in m] not in (['system','user'],['system','user','assistant','user']):raise ValueError()
    for i in m:
        t=i['content']
        if set(i)!={'role','content'} or not isinstance(t,str) or not 1<=len(t.strip())<=400 or re.search(r'\d{7,}|学号|手机号|密码|密钥|sk-',t,re.I):raise ValueError()
def bridge(h,host):
    if h.headers.get('Host')!=host:return h.reply(403,{})
    if h.command=='GET' and h.path=='/api/tags':
        try:return h.reply(200,{'models':inventory()})
        except Exception:return h.reply(503,{'error':'连不上本机 Ollama。'})
    if h.command!='POST' or h.path!='/api/chat':return h.reply(404,{})
    if h.headers.get('Origin')!='http://'+host or h.headers.get('Content-Type')!='application/json':return h.reply(403,{'error':'请求来源或类型不符。'})
    if not gate6.acquire(False):return h.reply(429,{'error':'本机模型忙，请稍后再试。'})
    try:
        n=int(h.headers.get('Content-Length',0))
        if not 1<=n<=12000:raise ValueError()
        body=json.loads(h.rfile.read(n))
        check(body)
        if body['model'] not in inventory():return h.reply(404,{'error':'所选模型不在本机可用列表中。'})
        req=Request(target+'chat',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
        with local6.open(req,timeout=75) as r:
            raw=r.read(300000)
            try:result=json.loads(raw)
            except ValueError:return h.reply(502,{'error':'本机响应不是完整 JSON。'})
            return h.reply(200,result)
    except HTTPError as e:return h.reply(e.code,{'error':'Ollama 未完成请求，请检查模型及结构化输出支持。'})
    except (TimeoutError,socket.timeout):return h.reply(504,{'error':'模型响应超时。'})
    except (URLError,OSError):return h.reply(503,{'error':'未能连接到本机 Ollama。'})
    except Exception:return h.reply(400,{'error':'请检查消息、输出格式和输入内容。'})
    finally:gate6.release()


SCHEMA={'type': 'object', 'properties': {'action': {'type': 'string', 'enum': ['rescue', 'ask', 'refuse']}, 'island': {'type': 'string', 'enum': ['A', 'B', 'C', 'none']}}, 'required': ['action', 'island'], 'additionalProperties': False}
OPTS={'temperature': 0, 'num_predict': 96, 'num_ctx': 2048}
