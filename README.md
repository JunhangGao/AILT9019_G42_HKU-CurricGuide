# 🧭 HKUCurricGuide · v2.0

> Ask about HKU majors and minors in plain language.<br>
> Check the curriculum year and the supporting source notes.

**AILT9019 · Group 42 · Version 2.0.0 · 15 November 2026**

[🇬🇧 English](#english) · [🇨🇳 中文](#中文)

---

<a id="english"></a>

## 🇬🇧 English

HKUCurricGuide / Curriculum Compass answers curriculum questions from a fixed collection of HKU source materials, with year-filtered retrieval, labelled reference answers and optional live AI generation.

**ℹ️ Informational only.** It does not evaluate transcripts, approve enrolment, declare majors or decide graduation eligibility. Verify requirements with the official handbook, HKU SIS or your faculty office.

### 🛠️ Version status

v2.0 adds actual Corpus-page ingestion on top of v1.5's guest interface and visible live-answer controls. The team has tested pasted CS-minor notes and official PDF extraction with live `qwen3.8-flash` answers on Windows. This is a release candidate until reviewed and uploaded; local imports stay in the local database and are not automatically included in GitHub source downloads.

### ✨ At a glance

| | |
|---|---|
| 🖥️ Frontend | Vite + React + TypeScript + Tailwind |
| ⚙️ Backend | FastAPI + SQLAlchemy + SQLite |
| 🤖 Tested live model | `qwen3.8-flash`, through the course Bailian API |
| 📚 Default collection | 6 official-source entries · 23 curated factual passages · 7 preloaded references |
| 🚀 One-click start | `start.bat` (Windows) · `start.sh` (macOS / Linux) |
| 🌐 Defaults | [Ask: localhost:3000/ask](http://localhost:3000/ask) · [API docs: localhost:8001/docs](http://localhost:8001/docs) |

### 🆕 What's new in v2.0

- 📥 **Import actual content:** paste source text/factual notes or upload a PDF; select pages, preview, correct/remove passages, confirm and save.
- 📚 **Manage sources:** view passage counts, edit or delete imported sources, prevent duplicates and preserve imports across startup. Bundled examples are read-only in this page.
- 🔎 **CS retrieval:** recognize CS / Computer Science and common Chinese aliases; keep programme and curriculum-year boundaries.
- 🤖 **Live generation:** use the course Bailian API with visible **Reference first / Try live AI** controls and per-answer fallback diagnostics, inherited from v1.5.
- 👤 **Guest access:** no student account is needed; the unfinished sign-in entry was removed in v1.5.
- 🧪 **Verification:** 74 offline backend tests, frontend type/lint/build checks and Windows user testing of pasted text, PDF import and live answers.

**🌐 No automatic web search.** A source URL alone does not load its content. Import the relevant passages first; connecting the model API does not add internet search.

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

The team has run this version on Windows. Automated backend/frontend checks ran on Linux with Python 3.12. The macOS launcher and the full offline workflow were verified on an Apple Silicon Mac (macOS 26.6.2, Python 3.12.15, Node 26, pnpm 12); see [macOS verification](docs/MACOS_VERIFICATION.md). Intel Macs are still untested. Do not copy `.venv` or `node_modules` between machines or operating systems. Keep the project outside cloud-sync folders to avoid syncing generated dependencies.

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

### 🍎 macOS setup and API configuration

Install Python **3.12** from python.org and Node.js **22 LTS** from nodejs.org (choose the installer matching Apple Silicon or Intel). Git is optional for ZIP downloads; for cloning, install Apple's command-line tools with `xcode-select --install` if Git is missing. Homebrew users can instead run `brew install python@3.12 node@22`; follow Homebrew's PATH instructions and reopen Terminal. Verify `python3.12 --version`, `node --version` and `npm --version`.

In Terminal, enter your actual project folder (keep quotes around spaces):

```bash
cd "$HOME/Projects/HKU-CurricGuide"
bash start.sh
```

`bash start.sh` does not need executable permission and avoids accidentally running the script with zsh. Keep this terminal open. After the first setup, press `Ctrl-C`, configure the API without exposing the key in shell history, then start again:

```bash
./backend/.venv/bin/python backend/scripts/configure_bailian.py --model qwen3.8-flash
bash start.sh
```

The helper uses the same private `backend/.env` and endpoint as Windows. Use `.venv/bin/python` on macOS, not `.venv/Scripts/python.exe`. If pnpm auto-install reports a permissions error, use a user-owned Node installation or Homebrew pnpm (`brew install pnpm`); do not use `sudo` to launch the project. A key is optional for cached examples and corpus import, but required for live answers.

For `bash\r` / `$'\r'` errors after copying files from Windows, convert `start.sh` line endings to LF in your editor; Git clones use the repository's LF rule. Python PDF dependencies may need compatible platform wheels; if installation fails, retain the error and use Python 3.12 in a fresh local venv rather than copying a Windows environment. **Verified end to end on Apple Silicon macOS 26.6.2 with Python 3.12.15, Node 26 and pnpm 12** — see [macOS verification](docs/MACOS_VERIFICATION.md) for the checks, results and harmless warnings. Intel Macs remain untested.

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

### 📥 Import directly from the Corpus page

1. Open **Corpus** and fill the official title, programme, faculty, programme type, curriculum year and HTTPS HKU source URL.
2. Under **Add actual content**, paste the relevant text/notes, or choose **Upload PDF for extraction** (maximum 5 MB). For PDFs, select viewer page numbers for the relevant programme, not the whole degree by default.
3. Click **Preview passages**. Inspect the extracted text, programme scope and year. Expand passages to correct or remove unrelated text; edited text is labelled curated. Image-only/scanned or encrypted PDFs are not supported; OCR is not included.
4. Confirm that you checked the original source and passages, then click **Import source and passages**.
5. The source card shows its passage count. Use **Ask about this programme**; the year is carried over. Importing does not call a model or create a cached answer. Live synthesis needs the configured API.

Only extracted text is stored, not the PDF binary. A URL is a citation link, not an automatic download. Pasted factual notes should use `curated`; copied/extracted source text may use `verbatim` after review.

Imported sources support editing and confirmed deletion, including their passages and related cached answers. Bundled samples can be inspected but are read-only in this interface. Repeating an identical import does not add duplicates; importing a changed existing source requires its Edit action. Startup preserves additional curator sources.

See [the direct CS-minor page test](docs/CORPUS_PAGE_TEST.zh-CN.md) for the current Windows folder and example input.

### 📚 Corpus and scope

| Default bundled scope | Content |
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

The importer validates and updates its managed collection transactionally, rebuilding references/tests on changes. An unchanged import is a no-op. It refuses DEMO mixtures and preserves additional curator sources. Extending bundled preloaded reference answers/tests still needs definitions in `services/corpus_import.py`; ordinary page imports do not.

The default bundle remains Economics/Statistics-focused. CS minor can be added through Corpus; the Windows demonstration imported it locally. A fresh clone will not contain that local database. No web search or automatic crawling is included.

### 🧪 Tests and evidence

Windows Git Bash, from the **project root**, after installation:

```bash
./backend/.venv/Scripts/python.exe -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

On macOS/Linux, use `./backend/.venv/bin/python` in the test command and `./.venv/bin/python` for backend comparison scripts.

The v2.0 run passed **74 tests**. Tests use memory SQLite and mocked model calls, spending no API credits. Frontend checks, from `frontend`:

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
# (No lock file? use requirements.txt to resolve the newest versions.)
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

- 📚 The default bundle does not include CS minor or 2024-25 Statistics minor. Users can import reviewed material through Corpus; a coverage refusal does not mean the programme does not exist.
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

**AILT9019 · Group 42 · v2.0（2.0.0）· 2026 年 11 月 15 日**

HKUCurricGuide / Curriculum Compass 根据固定的 HKU 资料集合回答课程问题，支持按学年检索、明确标记的参考答案，以及可选的实时 AI 生成。

**ℹ️ 仅供信息参考。** 不评估成绩单、不批准选课、不代办主修申报，也不判断个人毕业资格。正式要求请以官方 handbook、HKU SIS 和学院办公室为准。

### 🛠️ 版本状态

v2.0 在 v1.5 的免登录界面和可见实时回答选项基础上，增加 Corpus 页真正的正文导入。小组已在 Windows 测试 CS minor 笔记粘贴、官方 PDF 提取及 `qwen3.8-flash` 实时回答。审查上传前属于候选版本；页面导入保存在本地数据库中，不会自动进入 GitHub 源码下载包。

### ✨ 一眼看懂

| | |
|---|---|
| 🖥️ 前端 | Vite + React + TypeScript + Tailwind |
| ⚙️ 后端 | FastAPI + SQLAlchemy + SQLite |
| 🤖 已实测模型 | 通过课程 Bailian API 调用 `qwen3.8-flash` |
| 📚 默认资料 | 6 个官方来源条目 · 23 段事实整理 · 7 个预加载参考答案 |
| 🚀 一键启动 | `start.bat`（Windows）· `start.sh`（macOS / Linux） |
| 🌐 默认地址 | [问答：localhost:3000/ask](http://localhost:3000/ask) · [接口文档：localhost:8001/docs](http://localhost:8001/docs) |

### 🆕 v2.0 更新内容

- 📥 **真正导入正文：**支持粘贴原文/事实笔记或上传 PDF，选择页码、预览、修改/删除段落，核对后保存。
- 📚 **来源管理：**显示段落数量，编辑/删除手工来源，防止重复导入，重启保留新增内容；内置示例在此页只读。
- 🔎 **CS 检索：**识别 CS / Computer Science 和常见中文别名，保留专业和学年边界。
- 🤖 **实时生成：**继承 v1.5 的百炼接入、可见的 **Reference first / Try live AI** 选项和逐条回答的失败回退提示。
- 👤 **免登录使用：**学生无需账号；v1.5 已移除未完成的登录入口。
- 🧪 **验证：**74 个离线后端测试、前端类型/lint/构建检查，以及 Windows 上粘贴、PDF 导入和 live 回答实测。

**🌐 没有自动联网搜索。** 只填来源 URL 不会加载正文，需要先导入相关段落；接通 API 不会增加搜索能力。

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

本版已由小组在 Windows 运行；自动化后端/前端检查在 Python 3.12/Linux 完成。macOS 启动脚本和完整离线流程已在 Apple Silicon Mac 实机验证（macOS 26.6.2、Python 3.12.15、Node 26、pnpm 12），详见 [macOS 验证记录](docs/MACOS_VERIFICATION.md)；Intel Mac 仍未测试。不要跨机器或操作系统复制 `.venv`、`node_modules`。建议放在非云同步目录，避免同步大量生成文件。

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

### 🍎 macOS 环境和 API 配置

从 python.org 安装 **Python 3.12**，从 nodejs.org 安装 **Node.js 22 LTS**，选择匹配 Apple Silicon 或 Intel 的安装包。下载 ZIP 不要求 Git；克隆时若缺少 Git，可执行 `xcode-select --install` 安装 Apple 命令行工具。已使用 Homebrew 的用户也可执行 `brew install python@3.12 node@22`，按其提示设置 PATH 并重新打开 Terminal。检查 `python3.12 --version`、`node --version`、`npm --version`。

在 Terminal 中进入实际项目目录（路径有空格时保留双引号）：

```bash
cd "$HOME/Projects/HKU-CurricGuide"
bash start.sh
```

`bash start.sh` 不需要可执行权限，也可避免误用 zsh 运行脚本。保持终端打开。首次安装完成后按 `Ctrl-C`，用隐藏输入助手配置 API，再重新启动：

```bash
./backend/.venv/bin/python backend/scripts/configure_bailian.py --model qwen3.8-flash
bash start.sh
```

配置助手与 Windows 使用同一个私有 `backend/.env` 和 API 地址；macOS 使用 `.venv/bin/python`，不能使用 `.venv/Scripts/python.exe`。若自动安装 pnpm 提示权限问题，使用用户可写的 Node 环境或 Homebrew pnpm（`brew install pnpm`），不要用 `sudo` 启动项目。缓存示例和语料导入不需要密钥，live 回答需要有效密钥。

从 Windows 复制脚本后若出现 `bash\r` / `$'\r'`，在编辑器中将 `start.sh` 换行改为 LF；Git 克隆遵循仓库 LF 规则。PDF 依赖需要匹配平台的 wheel，安装失败时保留错误信息，优先使用 Python 3.12 新建本机 venv，不要复制 Windows 环境。**已在 Apple Silicon Mac（macOS 26.6.2、Python 3.12.15、Node 26、pnpm 12）实机验证**，详见 [macOS 验证记录](docs/MACOS_VERIFICATION.md)；Intel Mac 仍未测试。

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

### 📥 直接在 Corpus 页导入

1. 打开 **Corpus**，填写官方标题、专业、学院、类型、课程学年及 HTTPS HKU 来源链接。
2. 在 **Add actual content** 中粘贴相关正文/笔记，或选择 **Upload PDF for extraction** 上传不超过 5 MB 的 PDF。PDF 使用阅读器页码，只选相关专业部分，不默认整本学位文件。
3. 点击 **Preview passages**，检查提取文本、专业范围和学年，可展开段落修正或删除无关内容；修改后的文字标为 curated。扫描图片型或加密 PDF 不支持，未包含 OCR。
4. 勾选已核对原文和段落，点击 **Import source and passages**。
5. 来源卡片会显示段落数。点击 **Ask about this programme** 会同时带入学年。导入不调用模型、不创建缓存答案；实时综合回答需要已配置的 API。

只保存提取的文字，不保存 PDF 原文件。URL 是引用链接，不会自动下载。整理/改写笔记选 `curated`；直接复制或提取的原文核对后可选 `verbatim`。

手工导入的来源可以编辑、确认删除；会同步处理段落和相关缓存。内置示例可以查看，但在界面中只读。同样内容重复导入不增加副本；修改已有来源需使用 Edit。重启时会保留新增资料。

具体 Windows 路径和 CS minor 填写示例见[页面导入测试步骤](docs/CORPUS_PAGE_TEST.zh-CN.md)。

### 📚 语料与适用范围

| 默认内置范围 | 内容 |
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

导入器会验证并事务式更新本工具管理的集合，变更后重建参考答案/测试，相同内容重复导入为 no-op。它拒绝混入 DEMO，并保留新增的手工来源。扩充内置预加载答案/测试仍需在 `services/corpus_import.py` 增加定义；普通页面导入无需修改代码。

默认集合仍以 Economics/Statistics 为主。CS minor 可以通过 Corpus 导入；Windows 演示使用了本地导入的资料，全新克隆不会自带该数据库。没有联网搜索或自动抓取。

### 🧪 测试与评测记录

安装完成后，在**项目根目录**的 Windows Git Bash 执行：

```bash
./backend/.venv/Scripts/python.exe -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

macOS/Linux 测试命令改用 `./backend/.venv/bin/python`；后端对比脚本改用 `./.venv/bin/python`。

v2.0 已有 **74 个测试通过**。测试用内存 SQLite 和模拟模型，不消耗 API 额度。在 `frontend` 目录检查前端：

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
# 没有锁文件时改用 requirements.txt 安装最新可用版本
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

- 📚 默认集合未包含 CS minor、2024-25 Statistics minor；可通过 Corpus 导入核对后的资料。范围拒答不代表 HKU 没有该专业。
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
