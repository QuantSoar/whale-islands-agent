# 鲸灯群岛 · AI Agent 动手做

高职与应用型本科学生的 Vibe Coding 互动课程。当前包含前三个模块，共十二个关卡，每关建议 45 分钟。学生持续开发同一艘星帆号，上一站验收通过的策略会装入下一站。

**[直接开始游戏](https://quantsoar.github.io/whale-islands-agent/)** · [下载十二关离线包](https://github.com/QuantSoar/whale-islands-agent/releases/download/v0.3.0/whale-islands-agent-v0.3.0.zip) · [十二关通关手册](https://quantsoar.github.io/whale-islands-agent/#help) · [教师与学生指南](使用说明.txt)

[十二关接力](https://quantsoar.github.io/whale-islands-agent/#showcase) · [第三模块带练](https://quantsoar.github.io/whale-islands-agent/?v=full12#teacher3) · [联航实验](https://quantsoar.github.io/whale-islands-agent/?v=full12#finale)

![鲸灯群岛航图](docs/map12.png)

## 快速体验

1. 点击 **直接开始游戏** 在线体验，或下载离线包，解压后双击 **鲸灯群岛.html**。可直接使用课程内置的规则、样例与回放。需要真实调用本机模型时，请按下方说明运行本机服务。
2. 地图下方的 **十二关接力** 可以直接查看每一站的交接证据。点 **从本关练起** 带上前面的样例。退出演示即返回个人档案。
3. 学生从第一关连续交接，每关 100 XP。点击 **帮助** 查看本关四步操作、解法和合订手册。教师站可按模块切换带练、计时和收取成绩单。
4. 在 **联航实验** 里对四种海况做预测。未通关使用临时样例，完成第十二关交接后使用自己的版本。实验采用固定场景与本地模拟回信，执行随船规则和仿真工具。课堂成绩单包含联航摘要。可单独下载作品 HTML 和实验记录 JSON。

![最后一封鲸歌](docs/finale12.png)

| 航段 | 教学任务 | 新增能力 |
| --- | --- | --- |
| 01 初次领航 | 跟随鲸歌、签收归航 | 感知、决策、行动、反馈 |
| 02 迷雾鲸歌 | 识别保护区与回声 | 规则优先级 |
| 03 最后一格电 | 用自然语言迭代充电补丁 | Vibe Coding 与测试 |
| 04 磁暴回声 | 排障、回归、回滚、发布 | 版本管理 |
| 05 鲸语电台 | 拆分词元、续写、采样 | 公告核验 |
| 06 深蓝交换局 | 连接角色、请求和响应 | 大模型 API 接入 |
| 07 极光译码塔 | 改写提示词、压缩历史、盲测 | 上下文管理 |
| 08 潮汐检修港 | 校验 JSON、处理异常、双线海试 | 可靠地驱动仿真工具 |
| 09 雾海引灯台 | 工具装配、参数测试、引灯与夜班 | 函数注册、调用、回传与去重 |
| 10 双湾救援局 | 依赖拼图、双湾竞速、风暴重排、自主委托 | 任务分解、多工具调度与局部重规划 |
| 11 月汐记忆馆 | 回声潜捞、断电续航、新旧对决、七夜养成 | 工作记忆、检查点、检索、冲突及遗忘 |
| 12 云帆藏书塔 | 收书、切分、检索、核验引用、换版复航 | 知识库构建、RAG 与证据约束 |

## 第十二关

进入[云帆藏书塔](https://quantsoar.github.io/whale-islands-agent/?v=12#level12)，或用[教师演示](https://quantsoar.github.io/whale-islands-agent/?v=12#demo12)。整站顶部「帮助」提供 12 关[通关手册](https://quantsoar.github.io/whale-islands-agent/?v=12#help)，也支持离线下载。手册数据在 `src/manuals.json`。第十二关的外部资料、词法检索、引用核验与仿真工具在 `src/rag12.js`。主线可离线摘录。运行本机服务后可选 Ollama 生成草稿。参见[第十二关教学指南](第十二关教学指南.md)。

## 第十一关

进入[月汐记忆馆](https://quantsoar.github.io/whale-islands-agent/?v=11#level11)，点「先看记忆实验」，拖动同步回放时间轴。第十关的调度策略和随船设备会继续参与仿真。`src/memory11.js` 负责读取、更新、状态恢复和多夜对照。主线支持离线运行。遗忘实验可选用本机模型决策。参见[教学指南](第十一关教学指南.md)或[教师演示](https://quantsoar.github.io/whale-islands-agent/?v=11#demo11)。

## 第十关

启动后打开 [双湾救援局](https://quantsoar.github.io/whale-islands-agent/?v=10#level10)，或进 [教师演示](https://quantsoar.github.io/whale-islands-agent/?v=10#demo10)。点「先看自主救援」，从「查看明细」进入预测回放。学生接续第九关的个人工具，演示采用样例。`src/planner10.js` 负责子任务和工具选择，离线可用。本机 Ollama 可参与航序与多个就绪工具的选择。详见[第十关教学指南](第十关教学指南.md)。

## 第九关

启动本机服务后可[直接进入引灯台](https://quantsoar.github.io/whale-islands-agent/#level9)。先前已交接 S08 的档案会沿用本人版本，否则用独立教学样例。网页内的工具只操作仿真设备。

基础任务有两件工具。加赛可以把第三关充电表达式封装为新的只读工具。连接本机 Ollama 后，使用原生 [Tool calling](https://docs.ollama.com/capabilities/tool-calling) 请求，保留模型的原始提议、实际参数和回传记录。推演模式以明确标注的本地规则生成提议，执行相同的浏览器函数。

## 本机模型实调

安装 Python 3.10+，启动本机 Ollama，准备 qwen2.5:0.5b。Windows 双击 **启动远航.cmd**，其他系统可在项目根目录运行 `python serve.py`。浏览器打开 [本机航图](http://127.0.0.1:18780/)。服务使用 Python 标准库，只监听本机，模型权重需自备。

离线录音使用固定输入。要比较自定义提示词的实际效果，请在界面中确认已切换本机实调。港口、故障与飞行工具均为课程仿真。

## 源码与构建

- `src/shell.html`、`src/style.css` 和 `src/hub.js` 管理地图、版本交接、档案和教师站。
- `src/expedition.js`、`src/relay-sample.json` 与 `src/finale.html` 负责接力样例和联航实验。`src/manuals.json` 存放十二关操作说明与解法。
- `src/level01.html` 至 `src/level12.html` 是嵌入整站的关卡源码，依赖外层页面提供的接口。
- 修改后运行 `python build.py` 重新生成单文件网站，再运行 `python build.py --check` 验证源码与交付版一致。
- `serve.py`、`relay.py`、`tool9.py`、`mission10.py`、`rag12.py` 和 `service1.py` 至 `service4.py` 提供本机服务。

## 课堂数据

档案保存在浏览器本地。GitHub Pages、离线文件与本机服务各自独立存档。建议固定使用一种入口，定期导出学习证据。课堂成绩单经教师手动汇总，完整档案可能包含学生输入及模型记录。请使用虚构案例，避免提交个人信息或密钥。
