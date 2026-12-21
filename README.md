# MutilAgent

MutilAgent 用两个应用演示主智能体如何拆分任务、调用专门的助手，再把结果整理成文档。两个应用都基于 Deep Agents 和 LangChain，可以独立运行。

| 应用 | 从哪里开始 | 可以尝试的任务 | 结果在哪里 |
| --- | --- | --- | --- |
| [DeepSearch](#deepsearch) | 浏览器 | 上传一份产品说明，结合公开资料撰写调研报告 | 聊天回复、可下载的 Markdown 或 PDF |
| [Travel](#travel) | 命令行 | 给出出发地、日期和预算，规划景点、交通与每日行程 | 终端输出和 [行程示例](Travel/results/旅游规划-2026.12.18.md) |

## DeepSearch

DeepSearch 面向企业资料调研。当前[提示词](DeepSearch/backend/prompt/config.yaml)以医药企业的产品信息为例。用户在 Vue 3 页面提交问题和附件，FastAPI 在后台启动任务。[主智能体](DeepSearch/backend/agent/main_agent.py)负责读取文件、分派查询和撰写报告。页面通过 WebSocket 显示调用了哪个助手、用了什么工具以及最终回复。

**第一次试用**可以先做一份只依赖公开资料的报告。在输入框中发送以下请求。

> 查找国家药监局公开发布的药品说明书适老化改革资料，按时间整理关键政策。每条列出发布日期、原文链接和对企业的影响。将原文要求和你的分析分开，生成《政策梳理.md》。

在右侧 **Session Files** 中刷新并下载报告。若要针对自己的产品做对照，可以再上传一份脱敏的说明书，要求助手逐条标注需要人工核对的内容。

### 数据来源与输出

| 能力 | 实现与使用条件 |
| --- | --- |
| 互联网检索 | [网络搜索助手](DeepSearch/backend/agent/subagents/network_search_agent.py)通过 Tavily 搜索网页、新闻或财经资料。 |
| 附件阅读 | [文件读取工具](DeepSearch/backend/tools/upload_file_read_tool.py)支持 TXT、Markdown、DOCX、文本型 PDF 和 Excel。Excel 默认读取首个工作表，返回列名、前五行和统计摘要。扫描件需要先做文字识别。 |
| 企业数据查询 | [MySQL 工具](DeepSearch/backend/tools/db_tool.py)可列出表名、预览最多 100 行样本并执行 SQL。启用前请看下方的数据库配置说明。 |
| 报告导出 | 主智能体可直接写入 Markdown。导出 PDF 时，[转换工具](DeepSearch/backend/utils/word_converter.py)通过 Windows COM 调用桌面版 Microsoft Word。 |

### 准备运行环境

以下命令适用于 Windows PowerShell。示例使用 Python 3.12、Conda 和 Node.js 22.12 以上的兼容版本，Node.js 24 或 26 也可以。使用支持工具调用的 OpenAI 兼容模型。

在仓库根目录执行一次。已有 Python 环境时可跳过创建步骤，直接激活该环境。

```powershell
conda create -n mutilagent python=3.12 -y
conda activate mutilagent
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.teplate .env }
notepad .env
```

仓库中的模板名为 [.env.teplate](.env.teplate)。按需在根目录的 `.env` 中填写下表变量。不要把真实密钥、数据库密码或用户上传的资料提交到仓库。

| 变量 | 用途 |
| --- | --- |
| `OPENAI_API_KEY`、`OPENAI_BASE_URL` | 模型服务密钥与 API 基础地址。使用默认 OpenAI 地址时可省略地址变量。 |
| `LLM_MODEL` | DeepSearch 使用的模型名称。 |
| `TAVILY_API_KEY` | Tavily 搜索密钥。后端启动时会创建搜索客户端，请提前填写。 |
| `MYSQL_HOST`、`MYSQL_PORT`、`MYSQL_USER`、`MYSQL_PASSWORD`、`MYSQL_DATABASE` | 查询业务数据时配置。建议使用仅有目标表读取权限的账号。 |
| `MODEL` | Travel 使用的模型名称。运行 Travel 时单独添加，可与 `LLM_MODEL` 相同。 |

### 启动网页应用

**终端一**在已激活 Python 环境的仓库根目录运行后端。

```powershell
Set-Location .\DeepSearch\backend
python -m uvicorn api.server:app --host 127.0.0.1 --port 8000 --reload
```

打开 [FastAPI 接口文档](http://127.0.0.1:8000/docs) 检查服务是否就绪。前端会连接本机的 8000 端口。

**终端二**从仓库根目录启动前端。首次安装依赖时运行 `npm ci`，之后可直接运行 `npm run dev`。

```powershell
Set-Location .\DeepSearch\ui
node -v
npm ci
npm run dev
```

打开 Vite 输出的 Local 地址，通常为 [http://localhost:5173](http://localhost:5173)。如果遇到 `styleText` 报错，先用 `node -v` 确认当前终端实际使用的版本。已用 fnm 安装新版时，可在 PowerShell 中运行 `fnm env --shell powershell | Out-String | Invoke-Expression` 加载默认版本。

**启用数据库助手前**，检查 [database_query_agent.py](DeepSearch/backend/agent/subagents/database_query_agent.py)。当前代码从 `tavily` 节点读取数据库助手配置，导致助手名称为空。应从 `sub_agents_config["db"]` 分别读取 `name`、`description` 和 `system_prompt`，与 [config.yaml](DeepSearch/backend/prompt/config.yaml) 保持一致。

### 接口与会话文件

自定义客户端可以先生成一个 UUID 作为 `thread_id`，再按下表顺序调用[服务端接口](DeepSearch/backend/api/server.py)。同一次任务的连接、附件和提问共用一个 ID。

| 方法与路径 | 用法 |
| --- | --- |
| `WS /ws/{thread_id}` | 订阅会话事件，包括工作目录、助手调用、工具启动、任务结果和错误。 |
| `POST /api/upload` | 可选。使用表单字段 `files` 和 `thread_id` 上传一个或多个附件。 |
| `POST /api/task` | 提交 JSON 字段 `query` 和 `thread_id`。返回 `started` 表示后台任务已启动，最终回复通过 WebSocket 发送。 |
| `GET /api/files` | 将 `session_created` 事件中的 `data.path` 作为查询参数 `path`，获取文件列表。 |
| `GET /api/download` | 将文件列表中选定文件的 `path` 作为同名查询参数，下载文件。 |

上传文件暂存在 `DeepSearch/backend/updated/session_<thread_id>/`。任务开始时，后端将附件复制到 `DeepSearch/backend/output/session_<thread_id>/`，生成的报告也保存在这里。刷新网页会创建新的会话 ID，旧文件仍可在本地目录查找。

## Travel

Travel 是独立的命令行旅行规划示例。它可以直接从仓库根目录运行，无需启动 DeepSearch 的前后端。

[旅行主智能体](Travel/main_agent.py)先提取出发地、目的地、日期、预算和偏好，再将工作交给三个助手。

- [地图助手](Travel/subagents/map_sub_agent.py)筛选景点并安排游览顺序。仓库附带[高德地图脚本](Travel/skills/amap-lbs-skill/README.md)，可单独查询地点和路线。
- [票务助手](Travel/subagents/ticket_sub_agent.py)通过 12306 MCP 服务查询车次和票价，比较直达与中转方案。它只提供建议，不会下单。
- [汇总助手](Travel/subagents/summary_sub_agent.py)整合交通、预算、每日行程与备选方案。

先完成上面的 Python 环境准备，并在 `.env` 中配置模型服务和 `MODEL`。在仓库根目录执行以下命令。当前 [requirements.txt](requirements.txt) 尚未列出 MCP 适配器，因此需要单独安装。

```powershell
conda activate mutilagent
python -m pip install langchain-mcp-adapters==0.2.1
python -m Travel.main_agent
```

看到输入提示后，可以试试下面的需求。

> 我从西安出发，计划下周五去北京，玩三天。单人预算 3500 元，优先直达高铁，每天最多安排两个景点。请列出每天的交通时间、预计花费和下雨时的替代安排。

查看终端中的模型回复和 [Travel/results](Travel/results/) 下的行程文件。票务助手在程序启动时连接 MCP 服务，如果尚未出现输入提示就报连接错误，请先检查服务地址是否可用。实时余票与价格以 12306 为准。

如需单独运行高德地点搜索，在当前 PowerShell 会话中配置 `AMAP_KEY`，再从仓库根目录执行以下命令。请勿将真实密钥写入受 Git 跟踪的 `config.json`。

```powershell
Set-Location .\Travel\skills\amap-lbs-skill
npm install
node .\scripts\poi-search.js --keywords=博物馆 --city=北京
```
