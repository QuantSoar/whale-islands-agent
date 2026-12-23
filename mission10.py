"""Local, bounded next-action selector. The browser owns all simulated devices."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request
from relay import target, inventory, gate6, local6


def plan10(h, host):
    if (h.command != 'POST' or h.headers.get('Origin') != 'http://' + host
            or h.headers.get('Content-Type') != 'application/json'):
        return h.reply(403, {'error': '请从本机站点发起请求。'})
    if not gate6.acquire(False):
        return h.reply(429, {'error': '模型正在处理上一轮。'})
    try:
        n = int(h.headers.get('Content-Length', 0))
        if not 0 < n < 8500:
            raise ValueError()
        d = json.loads(h.rfile.read(n))
        goal, choices, state = d['goal'], d['choices'], d['state']
        if (not 1 <= len(goal) <= 140 or len(state) > 1850
                or re.search(r'\d{7,}|手机号|密码|密钥|学号|sk-|@', goal + state, re.I)
                or not isinstance(choices, list) or not 2 <= len(choices) <= 10
                or not all(re.fullmatch(r'[ABC]{1,3}|[ABC]:[a-z0-9_]{2,32}', x) for x in choices)):
            raise ValueError()
        if d['model'] not in inventory():
            return h.reply(404, {'error':'本机未找到该模型。'})
        instruction = ('你是双湾救援调度员。只选一个候选项。航序阶段根据委托选择目标顺序，'
                       '无指定顺序时优先预计充电次数最少的路线。工具阶段根据最近的工具结果和缺失条件选择下一项。'
                       '优先确认公告。只输出 JSON，choice 必须是候选原文。')
        text = '委托 '+goal+'\n当前状态 '+state+'\n候选 '+json.dumps(choices,ensure_ascii=False)
        schema = dict(type='object',properties={'choice':dict(type='string',enum=choices)},
                      required=['choice'],additionalProperties=False)
        body = dict(model=d['model'],messages=[dict(role='system',content=instruction),
                    dict(role='user',content=text)],stream=False,format=schema,
                    options=dict(temperature=0,num_ctx=2048,num_predict=70))
        req = Request(target+'chat',data=json.dumps(body,ensure_ascii=False).encode(),
                      headers={'Content-Type':'application/json'})
        with local6.open(req,timeout=55) as resp:
            result = json.loads(resp.read(90000))
        raw = result['message']['content']
        choice = json.loads(raw)['choice']
        if not result.get('done') or choice not in choices:
            raise ValueError()
        return h.reply(200,{'choice':choice,'raw':raw,'model':d['model'],'messages':body['messages']})
    except HTTPError as e:
        return h.reply(e.code, {'error':'本机模型拒绝请求，检查结构化输出支持。'})
    except (URLError,OSError,TimeoutError):
        return h.reply(503, {'error':'无法连接本机 Ollama 或等待超时。'})
    except (TypeError,KeyError,ValueError):
        return h.reply(400, {'error':'委托、候选项或模型回信不合法。'})
    finally:
        gate6.release()

