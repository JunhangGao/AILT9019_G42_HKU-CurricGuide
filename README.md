# 🧭 HKUCurricGuide

> Ask about HKU majors and minors in plain language.  
> Get a structured answer, with the year and the cited passage.

HKUCurricGuide answers questions about HKU major and minor requirements from a fixed handbook corpus.  
Every answer is grounded in loaded sources. If the corpus does not cover something, the tool says so instead of guessing.

**ℹ️ Informational only.** This is not academic advising. It does not evaluate transcripts, approve enrolments, or replace your faculty office. Always verify requirements with the official handbook or HKU SIS.

---

## ✨ At a glance

| | |
|---|---|
| 🖥️ Frontend | Vite + React + TypeScript + Tailwind |
| ⚙️ Backend | FastAPI + SQLAlchemy (SQLite for local use) |
| 🚀 One-click start | `start.bat` (Windows) · `start.sh` (macOS / Linux) |
| 🌐 Defaults | Frontend `http://localhost:3000` · Backend `http://localhost:8001` |

---

## ⚡ Quick start (recommended)

For anyone who just wants to open the interface.

### 📦 Install once

1. [Python 3.10+](https://www.python.org/downloads/) — Windows: tick **Add python.exe to PATH**.
   The backend uses Python 3.10 syntax, so 3.9 will not start.
2. [Node.js LTS](https://nodejs.org)

> **macOS:** the `python3` that ships with macOS (or Xcode Command Line Tools) is 3.9, which is too old. Install Python 3.12 from [python.org](https://www.python.org/downloads/) or run `brew install python@3.12`. `start.sh` picks the first Python 3.10+ it finds, and tells you if there is none.

### ▶️ Then

| OS | How to start |
|---|---|
| Windows | Double-click `start.bat` |
| macOS / Linux | `chmod +x start.sh && ./start.sh` (the `chmod` is only needed once) |

The script will:

- ✅ Check your environment (Python 3.10+, Node.js, pnpm)
- ✅ Create a virtual environment and install dependencies
- ✅ Build the database and load the demo corpus
- ✅ Start the backend and frontend
- ✅ Open your browser

**Windows:** two new windows open — leave them open, closing them stops the app.

**macOS / Linux:** both services run in the terminal you started from. Press `Ctrl-C` to stop them. Logs go to `logs/backend.log` and `logs/frontend.log`.

Need different ports? Run `BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh` (macOS / Linux), or edit the two `set` lines in `start.bat` (Windows).

---

## 🛠️ Manual start

### Backend

**Windows (cmd):**

```bat
cd backend
py -m venv .venv
.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
set DATABASE_URL=sqlite+aiosqlite:///./demo.db
py seed_demo.py
set PORT=8001
py main.py
```

**macOS / Linux:**

```bash
cd backend
python3.12 -m venv .venv          # any Python 3.10+; adjust the name to what you have
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="sqlite+aiosqlite:///./demo.db"
python seed_demo.py
PORT=8001 python main.py
```

### Frontend

In a second terminal.

**Windows (cmd):**

```bat
cd frontend
pnpm install
set BACKEND_PORT=8001
pnpm run dev
```

**macOS / Linux:**

```bash
cd frontend
pnpm install
BACKEND_PORT=8001 pnpm run dev
```

Open the URL shown in the terminal (default `http://localhost:3000`).

---

## 🔧 Configuration

| Variable | Where | What it does |
|---|---|---|
| `PORT` | Backend | Backend port. Default is `8000`. Use `8001` if `8000` is blocked |
| `DATABASE_URL` | Backend | Database URL. Local: `sqlite+aiosqlite:///./demo.db` |
| `BACKEND_PORT` | Frontend | Vite proxy target. Must match the backend `PORT` |
| `VITE_PORT` | Frontend | Frontend port. Default `3000` |
| `VITE_API_BASE_URL` | `frontend/.env` | Optional. Usually unnecessary; the proxy handles it |

Do not commit `.env` files. Do not commit API keys. 🔐

If a port is taken, change the number on both sides and restart.  
Example: backend on `8002` means the frontend starts with `BACKEND_PORT=8002`.

---

## 📁 Project layout

```text
HKUCurricGuide/
├── start.bat                 # One-click start (Windows)
├── start.sh                  # One-click start (macOS / Linux)
├── frontend/                 # UI
│   └── src/pages/            # Home / Ask / Corpus / Evaluation / How to use
└── backend/
    ├── seed_demo.py          # Create tables and load the demo corpus
    ├── mock_data/            # DEMO placeholders (not official text)
    ├── routers/              # API
    └── services/             # Intent, year filter, retrieval, answering
```

---

## 🗺️ What it does

| You want to… | Go to |
|---|---|
| 💬 Ask in plain language and see citations | Ask page |
| 📚 See loaded years and sources | Corpus panel on the right |
| 🧪 Run the test table and export results | Evaluation page |
| 🚫 Ask something administrative, personal, or off-topic | The tool declines it and points you to SIS or your faculty office |

Pipeline:

**Question → intent → year filter → retrieval → grounded answer or safe refusal**

---

## ⚠️ Important

- The current corpus is marked **DEMO**. It is **not** official handbook text. Replace it with real sources and links before submission.
- The tool only provides information. It does not evaluate transcripts, approve enrolments, or replace a faculty office.
- Requirements from different years are never mixed. Passages outside the selected year are excluded before scoring.

---

## 🩹 Troubleshooting

**The page opens, but Ask fails**

The frontend proxy port and the backend port do not match. Start the frontend with `BACKEND_PORT=8001` and the backend on `8001`.

**`no such table: curriculum_chunks`**

The database has not been seeded. From `backend`:

```bash
# macOS / Linux
DATABASE_URL="sqlite+aiosqlite:///./demo.db" python seed_demo.py
```

```bat
REM Windows
set DATABASE_URL=sqlite+aiosqlite:///./demo.db
py seed_demo.py
```

**`node: command not found` or `py: command not found`**

Python or Node is missing, or the terminal was not restarted after install. Install both, then open a new terminal. On macOS / Linux the interpreter is usually `python3`, not `py`.

**`TypeError: unsupported operand type(s) for |` or `TypeError: dataclass() got an unexpected keyword argument 'slots'`**

You are running Python 3.9 or older; the backend needs 3.10+. Check with `python3 --version` and install a newer Python (macOS: `brew install python@3.12`).

**Port already in use**

Pick another port, update both sides, and restart.

---

Made for AILT9019 · Group 42  
Ask clearly. Cite honestly. Don't guess. ✨

---

# 🧭 HKUCurricGuide

> 用自然语言问 HKU 的主修和辅修。  
> 得到结构化答案，并带上年份和引用原文。

HKUCurricGuide 从固定的 handbook 语料库回答 HKU 主修 / 辅修要求。  
答案都有来源。库里没有的，它会说没有，不会瞎编。

**ℹ️ 仅供信息参考。** 这不是学业指导。它不评估成绩单，不批准选课，也不代替学院办公室。正式要求请以官方 handbook 或 HKU SIS 为准。

---

## ✨ 一眼看懂

| | |
|---|---|
| 🖥️ 前端 | Vite + React + TypeScript + Tailwind |
| ⚙️ 后端 | FastAPI + SQLAlchemy（本地用 SQLite） |
| 🚀 一键启动 | `start.bat`（Windows）· `start.sh`（macOS / Linux） |
| 🌐 默认地址 | 前端 `http://localhost:3000` · 后端 `http://localhost:8001` |

---

## ⚡ 最快上手（推荐）

适合想先看界面、不想记命令的同学。

### 📦 只要装一次

1. [Python 3.10+](https://www.python.org/downloads/)（Windows 安装时勾选 **Add python.exe to PATH**）。后端用了 Python 3.10 的语法，3.9 启动不了。
2. [Node.js LTS](https://nodejs.org)

> **macOS 注意：** macOS 自带（或 Xcode Command Line Tools 提供）的 `python3` 是 3.9，版本不够。请从 [python.org](https://www.python.org/downloads/) 安装 Python 3.12，或运行 `brew install python@3.12`。`start.sh` 会自动挑选第一个 3.10+ 的解释器，找不到时会明确报错。

### ▶️ 然后

| 系统 | 启动方式 |
|---|---|
| Windows | 双击 `start.bat` |
| macOS / Linux | `chmod +x start.sh && ./start.sh`（`chmod` 只需执行一次） |

脚本会自动：

- ✅ 检查环境（Python 3.10+、Node.js、pnpm）
- ✅ 建虚拟环境、装依赖
- ✅ 建库并灌入 demo 语料
- ✅ 启动前后端
- ✅ 打开浏览器

**Windows：** 会另开两个窗口，要留着，关掉就停了。

**macOS / Linux：** 前后端都在当前终端里跑，按 `Ctrl-C` 一起停掉。日志在 `logs/backend.log` 和 `logs/frontend.log`。

想换端口？macOS / Linux 运行 `BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh`；Windows 改 `start.bat` 里那两行 `set`。

---

## 🛠️ 手动启动

### 后端

**Windows (cmd)：**

```bat
cd backend
py -m venv .venv
.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
set DATABASE_URL=sqlite+aiosqlite:///./demo.db
py seed_demo.py
set PORT=8001
py main.py
```

**macOS / Linux：**

```bash
cd backend
python3.12 -m venv .venv          # 任意 3.10+ 版本，按你装的名字改
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="sqlite+aiosqlite:///./demo.db"
python seed_demo.py
PORT=8001 python main.py
```

### 前端

另开一个终端。

**Windows (cmd)：**

```bat
cd frontend
pnpm install
set BACKEND_PORT=8001
pnpm run dev
```

**macOS / Linux：**

```bash
cd frontend
pnpm install
BACKEND_PORT=8001 pnpm run dev
```

浏览器打开终端里显示的地址（默认 `http://localhost:3000`）。

---

## 🔧 配置小抄

| 变量 | 用在哪 | 做什么 |
|---|---|---|
| `PORT` | 后端 | 后端端口。默认 `8000`。本机常被占，建议用 `8001` |
| `DATABASE_URL` | 后端 | 数据库地址。本地用 `sqlite+aiosqlite:///./demo.db` |
| `BACKEND_PORT` | 前端 | Vite 代理目标端口，必须和后端 `PORT` 一致 |
| `VITE_PORT` | 前端 | 前端端口，默认 `3000` |
| `VITE_API_BASE_URL` | `frontend/.env` | 可选。一般不用改，代理已处理 |

`.env` 不要提交。API key 也不要进仓库。🔐

端口被占用时，改数字再重启即可。例如后端改 `8002`，前端就用 `BACKEND_PORT=8002`。

---

## 📁 目录结构

```text
HKUCurricGuide/
├── start.bat                 # 一键启动（Windows）
├── start.sh                  # 一键启动（macOS / Linux）
├── frontend/                 # 界面
│   └── src/pages/            # 首页 / Ask / Corpus / Evaluation / How to use
└── backend/
    ├── seed_demo.py          # 建表 + 灌入 demo 语料
    ├── mock_data/            # DEMO 占位数据（不是官方原文）
    ├── routers/              # API
    └── services/             # 意图分类、年份过滤、检索、回答
```

---

## 🗺️ 功能地图

| 你想做的事 | 去哪 |
|---|---|
| 💬 自然语言提问 + 引用 | Ask 页 |
| 📚 看已加载的年份和来源 | 右侧 Corpus 面板 |
| 🧪 跑测试表、导出结果 | Evaluation 页 |
| 🚫 行政 / 个人成绩 / 无关问题 | 会被规则直接拒绝，并指向 SIS 或学院办公室 |

管线大致是：

**问题 → 意图分类 → 按年份过滤 → 检索 → 有据回答 / 安全拒绝**

---

## ⚠️ 重要提醒

- 现在库里是标了 **DEMO** 的占位条目，**不是**官方 handbook 原文。提交前请换成真实来源与链接。
- 工具只提供信息。它不评估成绩单，不批准选课，不代替学院办公室。
- 年份不同的要求不会混在一起。选了某一年，其他年份的段落会在检索前被排除。

---

## 🩹 常见小问题

**页面能开，但 Ask 失败**

前端代理端口和后端端口不一致。确认前端是用 `BACKEND_PORT=8001` 启动的，且后端也在 `8001`。

**`no such table: curriculum_chunks`**

还没灌库。在 `backend` 里跑一次：

```bash
# macOS / Linux
DATABASE_URL="sqlite+aiosqlite:///./demo.db" python seed_demo.py
```

```bat
REM Windows
set DATABASE_URL=sqlite+aiosqlite:///./demo.db
py seed_demo.py
```

**`node: command not found` / `py: command not found`**

环境没装好，或装完没重启终端。先装 Python 和 Node，再开一个新终端。macOS / Linux 上的解释器通常叫 `python3`，不是 `py`。

**`TypeError: unsupported operand type(s) for |` 或 `TypeError: dataclass() got an unexpected keyword argument 'slots'`**

用的是 Python 3.9 或更老的版本，后端需要 3.10+。用 `python3 --version` 确认，然后装新版本（macOS：`brew install python@3.12`）。

**端口被占用**

换一个端口，前后端一起改，然后重启。

---

Made for AILT9019 · Group 42  
问清楚。引准确。不猜测。✨
## Final submission checks and live comparison

See [the readiness review](docs/FINAL_READINESS_REVIEW.zh-CN.md) for known limitations,
submission requirements and the live/cached evaluation protocol.

From the repository root, using the Python environment with backend requirements:

```bash
python -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

Live generation requires **server-side** `APP_AI_BASE_URL` and `APP_AI_KEY`.
The configured model must be supported by that provider. From `backend`, with
`DATABASE_URL` pointing to your seeded database:

```bash
python scripts/compare_answer_modes.py --output-dir ../evaluation
# Offline baseline only, explicitly not live evidence:
python scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
```

The script records actual source mode, answers, citations, coverage and latency.
Review facts and citation support manually against verified official sources.
Normal answers marked `warn` are awaiting review; cached output does not establish accuracy.
The bundled corpus remains DEMO data. Replace and verify it before collecting final evidence.
