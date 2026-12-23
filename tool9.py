"""Native tool-calling relay for the buoy simulation. No tool is run on the server."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request
from relay import local6, target, gate6, inventory


def bridge9(h, host):
    if (h.command != 'POST' or h.headers.get('Origin') != 'http://' + host
            or h.headers.get('Content-Type') != 'application/json'):
        return h.reply(403, {'error': '请从本机课程网站调用。'})
    if not gate6.acquire(False):
        return h.reply(429, {'error': '模型正忙，请稍后再试。'})
    try:
        size = int(h.headers.get('Content-Length', 0))
        if not 1 <= size <= 13000:
            raise ValueError()
        d = json.loads(h.rfile.read(size))
        model, msg, tools = d['model'], d['messages'], d['tools']
        roles = [m['role'] for m in msg]
        if roles not in (['system','user'], ['system','user','assistant','tool','user'],
                         ['system','user','assistant','tool','user','assistant','tool']):
            raise ValueError()
        for m in msg:
            if set(m) - {'role','content','tool_name','tool_calls'} or not isinstance(m['content'],str):
                raise ValueError()
            if len(m['content']) > 600 or re.search(r'\d{7,}|手机号|学号|密码|密钥|sk-', m['content'], re.I):
                raise ValueError()
        if d.get('purpose') == 'lab':
            if len(roles) != 2 or len(tools) != 2 or tools[1]['function']['name'] != 'scan_buoy':
                raise ValueError()
            power = tools[0]['function']
            if not re.fullmatch('[a-z][a-z0-9_]{2,28}', power['name']):
                raise ValueError()
            if set(power['parameters']['properties']) != {'energy','cost','wind'}:
                raise ValueError()
            if len(power['description']) > 110 or re.search(r'\d{7,}|学号|密码|密钥|sk-',power['description'],re.I):
                raise ValueError()
        elif len(roles) < 7:
            name = 'scan_buoy' if len(roles) == 2 else 'light_buoy'
            if len(tools) != 1 or tools[0]['type'] != 'function' or tools[0]['function']['name'] != name:
                raise ValueError()
        elif tools:
            raise ValueError()
        if model not in inventory():
            return h.reply(404, {'error':'模型未就绪，请检查 Ollama。'})
        body = dict(model=model, messages=msg, stream=False, options=dict(temperature=0,num_predict=120,num_ctx=2048))
        if tools:
            body['tools'] = tools
        req = Request(target+'chat', data=json.dumps(body,ensure_ascii=False).encode(),
                      headers={'Content-Type':'application/json'})
        with local6.open(req,timeout=60) as response:
            result = json.loads(response.read(90000))
        if not result.get('done') or result.get('done_reason')=='length':
            return h.reply(502,{'error':'回复截断，本次没有执行。'})
        return h.reply(200,result)
    except HTTPError as e:
        return h.reply(e.code,{'error':'模型不接受本次请求，请检查工具调用支持。'})
    except (URLError,TimeoutError,OSError):
        return h.reply(503,{'error':'未能连接本机模型或等待超时。'})
    except (KeyError,TypeError,ValueError,IndexError):
        return h.reply(400,{'error':'请检查工具名、消息轮次和内容。'})
    finally:
        gate6.release()

