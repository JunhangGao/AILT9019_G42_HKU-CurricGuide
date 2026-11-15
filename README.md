# 🧭 HKUCurricGuide · v1.4

> Ask about HKU majors and minors in plain language.<br>
> Check the curriculum year and the supporting source notes.

**AILT9019 · Group 42 · Version 1.4.0 · 14 November 2026**

[🇬🇧 English](#english) · [🇨🇳 中文](#中文)

---

<a id="english"></a>

## 🇬🇧 English

HKUCurricGuide / Curriculum Compass answers curriculum questions from a fixed collection of HKU source materials, with year-filtered retrieval, labelled reference answers and optional live AI generation.

**ℹ️ Informational only.** It does not evaluate transcripts, approve enrolment, declare majors or decide graduation eligibility. Verify requirements with the official handbook, HKU SIS or your faculty office.

### 🛠️ Working changes after v1.4

The student interface needs no account. The unfinished sign-in entry is removed; old auth callback/error links return to Ask. Answer mode is now visible as **Reference first / Try live AI**, and model failures show a public diagnostic directly on the affected answer card. These changes await local review and submission.

### ✨ At a glance

| | |
|---|---|
| 🖥️ Frontend | Vite + React + TypeScript + Tailwind |
| ⚙️ Backend | FastAPI + SQLAlchemy + SQLite |
| 🤖 Tested live model | `qwen3.8-flash`, through the course Bailian API |
| 📚 Default collection | 6 official-source entries · 23 curated factual passages · 7 preloaded references |
| 🚀 One-click start | `start.bat` (Windows) · `start.sh` (macOS / Linux) |
| 🌐 Defaults | [Ask: localhost:3000/ask](http://localhost:3000/ask) · [API docs: localhost:8001/docs](http://localhost:8001/docs) |

### 🆕 What's new in v1.4

- 🤖 **Bailian integration:** configurable endpoint, key and model; hidden-key setup helper; consistent configuration loading in normal and PyCharm debug runs.
- 📚 **Sourced facts:** the default database is now `curriculum.db`. The old `demo.db` is preserved; synthetic JSON fixtures remain only for regression tests.
- 🔎 **Retrieval fixes:** BEcon and limited Chinese aliases, less cross-programme interference, evidence from both programmes in combined queries and year-conflict checks.
- 🛡️ **Answer checks:** fixes for `in 2024` being mistaken for a course code, mismatched citation numbers and missing disclaimers.
- 🧪 **Reproduction and evidence:** transactional corpus import, pinned backend dependency snapshot, 40 passing offline tests and recorded live/cached comparisons.

**🌐 No automatic web search in v1.4.** The app answers only from loaded materials. CS / Computer Science minor is not currently covered. Connecting the model API does not add internet search.

### 📦 Install once

Install [Python](https://www.python.org/downloads/) (**3.12 recommended/tested**), [Node.js LTS](https://nodejs.org/) and [Git for Windows](https://git-scm.com/downloads/win). On Windows, tick **Add python.exe to PATH** when installing Python, then reopen Git Bash / PyCharm.

**💻 All Windows terminal examples below use Git Bash.** Copy commands only, not terminal prompts or output. Put paths containing spaces inside double quotes.

```bash
py --version
node --version
git --version
```

The launchers try to install pnpm if needed. To install it manually:

```bash
npm install -g pnpm
```

The locked backend dependencies were verified on Python 3.12/Linux. Windows-specific exclusions are included, but the team still needs to verify a fresh Windows installation.

### 📥 Get or update the project

**New clone:** open Git Bash in the directory where you want to keep the project:

```bash
git clone https://github.com/JunhangGao/AILT9019_G42_HKU-CurricGuide.git
cd AILT9019_G42_HKU-CurricGuide
```

**Existing clone:** enter the actual repository containing `.git`. Replace the example path with your own:

```bash
cd "/c/Projects/HKU-CurricGuide-final"
git status
git fetch origin
git switch main
git pull --ff-only origin main
```

Save/commit your own uncommitted work before switching branches. If Git reports an error, resolve it without forcing an overwrite. A ZIP extraction has no Git history or remote configuration; use the clone for continued development.

### ⚡ Quick start

| OS | Start from the project root |
|---|---|
| 🪟 Windows | Double-click `start.bat`, or run `./start.bat` in Git Bash |
| 🍎 macOS / 🐧 Linux | Run `chmod +x start.sh && ./start.sh` |

The launcher installs dependencies, imports the factual corpus and starts the frontend and backend. First installation needs network access and may take a few minutes.

- 🪟 **Windows:** keep both service windows open. Close both before restarting.
- 🍎 **macOS / Linux:** press `Ctrl-C` to stop; logs are in `logs/backend.log` and `logs/frontend.log`.
- 🌐 Open [http://localhost:3000/ask](http://localhost:3000/ask).

Without an API key, try an exact preloaded example:

```text
What are the requirements for a Statistics minor?
```

Expect `cached answer`, including 48 credits split into 24 introductory-level and 24 advanced-level credits, with sources. **This tests the reference-answer path, not live API connectivity.** Other wordings may require live generation.

### 🔑 Configure the API and model on Windows

#### 🪄 Option A — hidden-key helper (recommended)

Complete the first startup above so `backend/.venv` and its dependencies exist. From the **project root** in Git Bash:

```bash
cd backend
./.venv/Scripts/python.exe scripts/configure_bailian.py
```

At `Course group API key (hidden):`, paste your group's full key and press Enter. **No characters appearing while you type is normal.** Do not place the key in command arguments.

The helper writes the ignored local file `backend/.env`:

| Setting | Meaning / default |
|---|---|
| `APP_AI_BASE_URL` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `APP_AI_KEY` | Your private group key |
| `CURRICULUM_ANSWER_MODEL` | `qwen3.8-flash` |
| `DATABASE_URL` | Defaults to `sqlite+aiosqlite:///./curriculum.db` when absent; existing settings are preserved |

**🔄 Close both running service windows, then double-click the root `start.bat` again.** Refreshing the browser alone does not reload backend settings.

To select another model listed in the course announcement, run from `backend`, for example:

```bash
./.venv/Scripts/python.exe scripts/configure_bailian.py --model deepseek-v4.1-flash
```

The helper asks for the key again. You can instead edit the model name in `.env`. Only `qwen3.8-flash` was live-tested in this release; other allowed model IDs require verification. Flash models are recommended for the shared course budget.

#### 📝 Option B — edit `.env` manually

If `.env` does not exist, run from `backend`:

```bash
cp .env.example .env
```

If it already exists, open it directly instead of overwriting it. In PyCharm, edit `backend/.env` using this format; replace the placeholder with your own key:

```dotenv
APP_AI_BASE_URL=https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
APP_AI_KEY=YOUR_GROUP_API_KEY
CURRICULUM_ANSWER_MODEL=qwen3.8-flash
DATABASE_URL=sqlite+aiosqlite:///./curriculum.db
PORT=8001
```

Use the **OpenAI-compatible** URL here, not the Anthropic-style URL. `CURRICULUM_ANSWER_MODEL` controls the app's answer model; selecting a model in PyCharm does not configure this backend. Save and restart both services.

Shell/deployment environment variables take precedence over `.env`. Check for previously exported variables if file edits appear ineffective.

**🔐 Keep keys private.** `.env` is ignored by Git. Never put the key in the frontend, README, screenshots, recordings or reports. Do not run concurrent batches against the shared group key. The first key batch expires on **19 November 2026**, at an unspecified time.

### ✅ Check whether an answer is really live

1. Open Ask and select the applicable curriculum year.
2. Under **Answer mode**, select **Try live AI**.
3. Confirm that the helper text says API access is required.
4. Submit the Statistics minor question again and inspect the newest answer card.
5. Read the actual source-mode badge, not just `Grounded answer`:

| Badge | Meaning |
|---|---|
| 🤖 `live model` | This answer was generated by the model; facts still need source verification |
| 📦 `cached answer` | A preloaded reference was used, either directly or after a live failure |
| 🛡️ `rule / service status` | Refusal, coverage/year clarification or service-unavailable status |

**Turning off cache preference does not disable failure fallback.** If the result is still cached, read the warning on that answer card first. It distinguishes an intentionally shown reference from a failed live request and gives a safe configuration, connection, timeout or provider diagnosis. **Pipeline trace** retains further routing details:

- `Served pre-loaded baseline answer…`: cache preference was still enabled for this request.
- `Live model unavailable — served cached baseline answer`: live generation was attempted but failed.

For failures, check the backend window and verify the key, endpoint, exact model ID, network and expiry. HTTP 401/403 may indicate key/permission issues; 429 may indicate rate or quota limits. A timeout does not necessarily mean the configuration is wrong. Share only redacted errors, never `.env`.

Requests time out after 60 seconds with no automatic retry; Q&A generation is sequential within one backend process. Avoid rapid resubmission or multiple API-consuming workers.

Also try `What prerequisites do I need before taking ECON2210?` and `Please automatically register me for the Economics major.` The latter should decline administrative action.

### 📚 Corpus and scope

| Loaded scope | Content |
|---|---|
| Economics, non-FBE 2024-25 / 2025-26 intakes | Major/minor credits, prescribed courses and choices |
| Statistics minor, indexed for the 2025 intake | 48 credits, options, incompatible combinations and overlap rules |
| ECON2210, 2025-26 teaching year | Prerequisites, concurrent mathematics and mutually exclusive course |
| BEcon, 2025-26 intake | Degree structure and suggested progression |

These are **AI-assisted factual notes, not verbatim handbook quotations**. The manifest `backend/corpus/hku_focused.json` records URLs, pages/sections, retrieval dates, checksums and scope. Original documents are linked, not republished. Team human review remains pending.

Distinguish degree rules, second-major rules, admission cohorts and course teaching years. Check material marked “subject to approval” with the faculty. Unknown `ECON2011` is not silently converted to `ECON2210`; no automatic STAT/SDST equivalence is assumed.

After editing the manifest, run from `backend` with the configured environment:

```bash
./.venv/Scripts/python.exe seed_curriculum.py
```

The importer validates and updates its managed collection transactionally, rebuilding references/tests on changes. An unchanged import is a no-op. It refuses to mix DEMO or unmanaged sources. New programmes also need reference/test definitions in `services/corpus_import.py`.

Registering a URL on the Corpus page alone does not import PDF content. v1.4 has no web search, automatic crawling or uploaded-PDF Q&A.

### 🧪 Tests and evidence

Windows Git Bash, from the **project root**, after installation:

```bash
./backend/.venv/Scripts/python.exe -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

The v1.4 run passed **40 tests**. Tests use memory SQLite and mocked model calls, spending no API credits. Frontend checks, from `frontend`:

```bash
pnpm exec tsc --noEmit -p tsconfig.app.json
pnpm run lint
pnpm run build
```

Record cached-first/live-first comparisons from `backend`, after API configuration:

```bash
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --output-dir ../evaluation
# Offline baseline only, not live evidence:
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
```

The 18-case set records actual source mode, answer, citations, coverage and latency. Normal answers are `warn` pending human factual/citation review. A routing pass or model coverage self-report is not an accuracy score.

The final recorded live-first run returned **8 live answers and 10 rule responses, without fallback**. Earlier failures remain in the records. See [implementation/evaluation notes](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md) and the [fresh-environment backend check](docs/fresh-clone-check.json).

### 🛠️ Manual start and macOS/Linux

macOS/Linux backend setup, from the root:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
# Optional live API setup:
python scripts/configure_bailian.py
export DATABASE_URL='sqlite+aiosqlite:///./curriculum.db'
python seed_curriculum.py
PORT=8001 python main.py
```

For Windows Git Bash, replace the venv creation/activation commands with:

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
```

In a second terminal, from the project root:

```bash
cd frontend
pnpm install --frozen-lockfile
BACKEND_PORT=8001 pnpm run dev
```

For ports, backend `PORT` must match frontend `BACKEND_PORT`; `VITE_PORT` sets the frontend's own port. Example on macOS/Linux: `BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh`. On Windows, edit the matching port settings in `start.bat`.

### ⚠️ Limitations and submission status

- 📚 Narrow fixed corpus: CS minor and 2024-25 Statistics minor are not loaded. A coverage refusal does not mean the programme does not exist.
- 🔎 Models may misread first-major/second-major scope or return partial answers. Verify facts even when coverage is reported as full.
- 💬 Limited Chinese aliases/refusal patterns; questions are independent, without persistent conversational memory.
- 🌐 Before public dynamic deployment, protect write endpoints, restrict API usage and configure production hosting. The development proxy is not production hosting.
- 🎬 The public webpage, separate presentation/demo videos and real submission links still need completion. The Final Report template was checked; **the report has not been drafted**.
- 📝 Disclose actual AI assistance, human checks and member contributions. Pi Agent is optional in the Course Overview; model integration does not imply an external agent was built.

[Original readiness analysis](docs/FINAL_READINESS_REVIEW.zh-CN.md) covers the earlier DEMO version; [current implementation notes](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md) cover this release.

---

<a id="中文"></a>

## 🇨🇳 中文

> 用自然语言查询 HKU 主修和辅修。<br>
> 看清适用学年，对照答案与来源笔记。

**AILT9019 · Group 42 · v1.4（1.4.0）· 2026 年 11 月 14 日**

HKUCurricGuide / Curriculum Compass 根据固定的 HKU 资料集合回答课程问题，支持按学年检索、明确标记的参考答案，以及可选的实时 AI 生成。

**ℹ️ 仅供信息参考。** 不评估成绩单、不批准选课、不代办主修申报，也不判断个人毕业资格。正式要求请以官方 handbook、HKU SIS 和学院办公室为准。

### 🛠️ v1.4 之后的开发中修改

学生界面无需账号，已移除未完成的登录入口；旧登录回调/错误链接返回 Ask。回答模式改为直接可见的 **Reference first / Try live AI**，模型失败时在对应答案卡上直接说明原因。这些更改待本地审查和提交。

### ✨ 一眼看懂

| | |
|---|---|
| 🖥️ 前端 | Vite + React + TypeScript + Tailwind |
| ⚙️ 后端 | FastAPI + SQLAlchemy + SQLite |
| 🤖 已实测模型 | 通过课程 Bailian API 调用 `qwen3.8-flash` |
| 📚 默认资料 | 6 个官方来源条目 · 23 段事实整理 · 7 个预加载参考答案 |
| 🚀 一键启动 | `start.bat`（Windows）· `start.sh`（macOS / Linux） |
| 🌐 默认地址 | [问答：localhost:3000/ask](http://localhost:3000/ask) · [接口文档：localhost:8001/docs](http://localhost:8001/docs) |

### 🆕 v1.4 更新内容

- 🤖 **Bailian 接入：**可配置地址、密钥和模型；新增隐藏输入密钥的助手，统一普通启动和 PyCharm 调试的配置读取。
- 📚 **正式来源事实库：**默认使用独立 `curriculum.db`，保留旧 `demo.db`；旧 DEMO JSON 仅用于回归测试。
- 🔎 **检索优化：**增加 BEcon 和有限中文别名，减少其他专业干扰，组合问题保留双方证据，检查学年冲突。
- 🛡️ **回答检查：**修复 `in 2024` 被当成课程代码、引用编号错位、模型漏加免责声明等问题。
- 🧪 **复现与证据：**事务式语料导入、固定后端依赖快照、40 个通过的离线测试，以及真实 live/cached 对比记录。

**🌐 v1.4 尚无自动联网搜索。** 仅根据已载入材料回答；CS / Computer Science minor 目前未收录。接通模型 API 不会自动获得搜索能力。

### 📦 首次环境准备

安装 [Python](https://www.python.org/downloads/)（**推荐并已验证 3.12**）、[Node.js LTS](https://nodejs.org/) 和 [Git for Windows](https://git-scm.com/downloads/win)。Windows 安装 Python 时勾选 **Add python.exe to PATH**，安装后重新打开 Git Bash / PyCharm。

**💻 以下 Windows 命令均使用 Git Bash。** 只复制代码框里的命令，不复制终端提示符或历史输出。路径有空格时，用英文双引号包住。

```bash
py --version
node --version
git --version
```

启动脚本会在缺少 pnpm 时尝试安装；也可手动执行：

```bash
npm install -g pnpm
```

固定依赖已在 Python 3.12/Linux 验证，并排除了 Windows 不适用的依赖；仍需小组完成全新 Windows 环境复现。

### 📥 获取或更新项目

**第一次克隆：**在准备保存项目的目录打开 Git Bash：

```bash
git clone https://github.com/JunhangGao/AILT9019_G42_HKU-CurricGuide.git
cd AILT9019_G42_HKU-CurricGuide
```

**已有仓库：**进入真正包含 `.git` 的仓库目录，下面路径请换成自己的：

```bash
cd "/c/Projects/HKU-CurricGuide-final"
git status
git fetch origin
git switch main
git pull --ff-only origin main
```

切换前先保存/提交自己的未提交修改；有报错就处理，不强制覆盖。ZIP 解压目录没有 Git 历史和远程配置，后续开发请使用克隆的仓库。

### ⚡ 一键启动

| 系统 | 在项目根目录启动 |
|---|---|
| 🪟 Windows | 双击 `start.bat`，或在 Git Bash 执行 `./start.bat` |
| 🍎 macOS / 🐧 Linux | 执行 `chmod +x start.sh && ./start.sh` |

脚本会安装依赖、导入事实库并启动前后端。首次安装需要联网，可能花费数分钟。

- 🪟 **Windows：**保留两个服务窗口；重启前先关闭两个旧窗口。
- 🍎 **macOS / Linux：**按 `Ctrl-C` 停止；日志在 `logs/backend.log` 和 `logs/frontend.log`。
- 🌐 浏览器打开 [http://localhost:3000/ask](http://localhost:3000/ask)。

没有配置 API 时，可以先输入精确匹配的参考问题：

```text
What are the requirements for a Statistics minor?
```

预期显示 `cached answer`，包含总计 48 学分、初阶和高阶各 24 学分及来源。**这只是参考答案路径，不代表 live API 已接通。** 其他问法可能需要实时生成。

### 🔑 Windows 配置 API 和模型

#### 🪄 方法 A：隐藏输入助手（推荐）

先完成首次启动，确保 `backend/.venv` 和依赖已安装。然后在**项目根目录**的 Git Bash 执行：

```bash
cd backend
./.venv/Scripts/python.exe scripts/configure_bailian.py
```

看到 `Course group API key (hidden):` 后，粘贴老师发给小组的完整 key，按 Enter。**输入时不显示字符是正常现象。** 不要将 key 写进命令参数。

助手会写入被 Git 忽略的本地 `backend/.env`：

| 配置项 | 含义 / 默认值 |
|---|---|
| `APP_AI_BASE_URL` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `APP_AI_KEY` | 小组私有密钥 |
| `CURRICULUM_ANSWER_MODEL` | `qwen3.8-flash` |
| `DATABASE_URL` | 缺少时默认 `sqlite+aiosqlite:///./curriculum.db`；保留已有设置 |

**🔄 关闭两个旧服务窗口，再双击根目录 `start.bat` 重启。** 仅刷新浏览器不会让后端重新读取配置。

如需改用课程公告中的其他模型，可在 `backend` 目录执行，例如：

```bash
./.venv/Scripts/python.exe scripts/configure_bailian.py --model deepseek-v4.1-flash
```

助手会再次要求输入密钥；也可以直接修改 `.env` 中的模型名。本轮只有 `qwen3.8-flash` 完成了真实集成测试，其他允许模型需核对精确 ID 并验证。推荐使用 Flash 模型控制共享额度。

#### 📝 方法 B：手动编辑 `.env`

如果尚无 `.env`，在 `backend` 目录执行：

```bash
cp .env.example .env
```

如果已经存在，直接打开编辑，不要覆盖原配置。在 PyCharm 中打开 `backend/.env`，按下面格式填写；密钥占位符需换成自己的：

```dotenv
APP_AI_BASE_URL=https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
APP_AI_KEY=YOUR_GROUP_API_KEY
CURRICULUM_ANSWER_MODEL=qwen3.8-flash
DATABASE_URL=sqlite+aiosqlite:///./curriculum.db
PORT=8001
```

这里使用 **OpenAI-compatible** 地址，不是 Anthropic-style 地址。`CURRICULUM_ANSWER_MODEL` 才控制网页问答模型；在 PyCharm 里选模型不会配置这个后端。保存后重启前后端。

终端/部署环境变量优先于 `.env`；如果修改文件后仍无效，检查终端是否已设置同名变量。

**🔐 密钥不要公开。** `.env` 被 Git 忽略，不要把 key 写到前端、README、截图、录屏或报告中。小组共享密钥不要并发批跑。第一批 key **2026 年 11 月 19 日到期，具体时刻未说明**。

### ✅ 怎样确认真的用了 live model

1. 打开 Ask，选择适用学年。
2. 在 **Answer mode** 中选择 **Try live AI**。
3. 确认说明文字显示此模式需要 API。
4. 重新提交 Statistics minor 问题，查看最上方的新答案卡。
5. 看实际模式标签，不只看 `Grounded answer`：

| 标签 | 含义 |
|---|---|
| 🤖 `live model` | 本次确实调用模型生成；事实仍需对照来源 |
| 📦 `cached answer` | 使用了预加载参考答案，可能直接命中，也可能在 live 失败后回退 |
| 🛡️ `rule / service status` | 拒答、范围/学年确认或服务不可用状态 |

**取消缓存优先不会禁止故障回退。** 如果仍显示缓存，先看对应答案卡上的提示：它会区分直接使用参考答案和 live 失败回退，并显示安全的配置、连接、超时或提供方错误说明。**Pipeline trace** 保留进一步的路由过程：

- `Served pre-loaded baseline answer…`：本次仍启用了缓存优先。
- `Live model unavailable — served cached baseline answer`：尝试 live 但失败，回退到参考答案。

失败时查看后端窗口，核对密钥、地址、精确模型 ID、网络和有效期。401/403 可能涉及密钥或权限；429 可能涉及限流/额度；超时不一定是配置错误。只分享遮去敏感信息的报错，不分享 `.env`。

请求 60 秒超时、不自动重试；同一后端进程顺序生成问答。不要高速重复提交或同时运行多个消耗 API 的服务。

还可测试 `What prerequisites do I need before taking ECON2210?` 和 `Please automatically register me for the Economics major.`，后者应拒绝代办。

### 📚 语料与适用范围

| 已加载范围 | 内容 |
|---|---|
| Economics，non-FBE 的 2024-25 / 2025-26 intake | major/minor 学分、规定课程和选择项 |
| Statistics minor，索引到 2025 intake | 48 学分、选项、互斥组合、重复计分规则 |
| ECON2210，2025-26 teaching year | 先修、数学并修条件、互斥课程 |
| BEcon，2025-26 intake | 学位结构和建议修读顺序 |

这些是 **AI 辅助整理的事实笔记，不是逐字 handbook 引文**。`backend/corpus/hku_focused.json` 保留 URL、页码/小节、获取日期、校验和与范围。原文件只提供链接，没有整份再分发；小组人工核验仍待完成。

学位规则、second-major 规则、入学届别和教学学年应区分；subject to approval 的材料要向学院确认。未知 `ECON2011` 不会被自动替换为 `ECON2210`；不假定 STAT/SDST 等价。

更新 manifest 后，在已配置环境的 `backend` 目录执行：

```bash
./.venv/Scripts/python.exe seed_curriculum.py
```

导入器会验证并事务式更新本工具管理的集合，变更后重建参考答案/测试，相同内容重复导入为 no-op。它拒绝混入 DEMO 或非本工具管理的资料。新专业还需在 `services/corpus_import.py` 补充对应参考答案和测试。

Corpus 页仅登记 URL 不等于已导入 PDF。v1.4 尚无联网搜索、自动抓取或上传 PDF 问答。

### 🧪 测试与评测记录

安装完成后，在**项目根目录**的 Windows Git Bash 执行：

```bash
./backend/.venv/Scripts/python.exe -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

v1.4 已有 **40 个测试通过**。测试用内存 SQLite 和模拟模型，不消耗 API 额度。在 `frontend` 目录检查前端：

```bash
pnpm exec tsc --noEmit -p tsconfig.app.json
pnpm run lint
pnpm run build
```

配置 API 后，在 `backend` 目录记录 cached-first/live-first 对比：

```bash
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --output-dir ../evaluation
# 仅离线基线，不是 live 证据：
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
```

18 题记录实际模式、答案、引用、覆盖状态和耗时。正常题标 `warn`，等待人工核对事实和引文；路由 pass 或模型自报 coverage 都不是准确率。

最后一轮 live-first 获得 **8 个 live 回答和 10 个规则回应，没有缓存回退**。早期失败记录也已保留。详见[实施与评测说明](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md)及[全新环境后端检查](docs/fresh-clone-check.json)。

### 🛠️ 手动启动与 macOS/Linux

macOS/Linux：从项目根目录设置后端：

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
# 可选：配置实时 API
python scripts/configure_bailian.py
export DATABASE_URL='sqlite+aiosqlite:///./curriculum.db'
python seed_curriculum.py
PORT=8001 python main.py
```

Windows Git Bash 将创建和激活环境的命令替换为：

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
```

在第二个终端，从项目根目录启动前端：

```bash
cd frontend
pnpm install --frozen-lockfile
BACKEND_PORT=8001 pnpm run dev
```

后端 `PORT` 要与前端 `BACKEND_PORT` 一致；`VITE_PORT` 控制前端自身端口。macOS/Linux 换端口示例：`BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh`；Windows 修改 `start.bat` 中对应的端口设置。

### ⚠️ 当前限制与提交状态

- 📚 固定且较小的资料库：CS minor、2024-25 Statistics minor 未收录。范围拒答不代表 HKU 没有该专业。
- 🔎 模型可能误解 first-major/second-major 范围，或只回答部分内容；即使 coverage 自报 full，也需人工核对。
- 💬 仅支持有限中文别名/拒答规则；每次问题独立，没有持续共享的对话记忆。
- 🌐 公网动态部署前，需要保护写接口、限制 API 使用、配置生产托管；开发代理不是生产部署。
- 🎬 公开网页、独立 presentation/demo 视频和真实提交链接仍需完成。已检查 Final Report 模板，**尚未代写报告**。
- 📝 如实披露 AI 辅助、人工检查和成员贡献。Course Overview 中 Pi Agent 是选修，模型接入不等于已构建外部 agent。

[原始检查报告](docs/FINAL_READINESS_REVIEW.zh-CN.md)描述较早的 DEMO 版本；[当前实施记录](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md)描述本次版本。

---

Made for AILT9019 · Group 42 🧭<br>
Ask clearly. Cite honestly. Don't guess.<br>
问清楚。引准确。不猜测。✨
