# HKUCurricGuide / Curriculum Compass — v1.4

**AILT9019 · Group 42 · Version 1.4.0 (14 November 2026)**

HKU curriculum lookup with year-filtered TF-IDF retrieval, cited source notes,
labelled preloaded references and live Qwen generation through the course Bailian API.
React/Vite frontend · FastAPI/SQLite backend. **Information only:** the app does not
enrol students, approve declarations, evaluate transcripts or decide graduation eligibility.

**本页的 Windows 终端命令均使用 Git Bash，除非另行注明。** 只复制代码框里的命令，
不要复制终端提示符（例如 `David... $`）或命令输出。路径有空格时必须使用英文双引号。

## v1.4 更新内容 / Release notes

本版本合并正式来源事实库、课程 Bailian 接入及相应测试。相较上一版：

- **模型/API：**后端可配置 endpoint、密钥和模型名；本轮使用课程公告中的
  `qwen3.8-flash` 并完成真实调用。新增隐藏输入密钥的配置助手，统一普通/PyCharm 调试时的配置读取。
- **语料：**默认改为独立的 `curriculum.db`：6 个官方来源条目、23 段事实整理、7 个预加载参考答案。
  旧 `demo.db` 不覆盖，旧 DEMO JSON 只保留作回归测试。
- **检索与可靠性：**增加 BEcon 和有限中文别名；单专业检索减少其他专业干扰，组合检索保留双方证据；
  检查学年冲突，修复 `in 2024` 被误识别成课程代码、引用编号错位和模型漏加免责声明。
- **运行与复现：**请求 60 秒超时、不自动重试，同一后端进程的问答生成顺序执行；增加事务式语料导入和固定依赖快照。
- **验证：**40 个离线自动测试通过；完成 TypeScript、ESLint、生产构建、Chromium 桌面/手机检查及全新 Linux Python 环境复现。
  18 题双模式评测的最后一轮 live-first 获得 8 个 live 回答和 10 个规则回应，无缓存回退。
  正常答案仍需人工核对，这些数字不是准确率。

**本版本没有增加自动联网搜索。** 只根据已载入材料回答；例如 CS/Computer Science minor
目前未收录，会说明范围不足。Bailian 模型 API 不等于搜索引擎。

## 1. Windows 环境准备

安装以下软件，安装后重新打开 Git Bash / PyCharm：

| 软件 | 要求 |
|---|---|
| Python | 推荐 **3.12**；固定依赖在 Python 3.12/Linux 上验证。安装时勾选 Add python.exe to PATH |
| Node.js | LTS 版本 |
| Git for Windows | 提供 Git 和 Git Bash |
| pnpm | 启动脚本在缺少时尝试安装；手动安装可执行 `npm install -g pnpm` |

在 Git Bash 检查：

```bash
py --version
node --version
git --version
```

首次运行需要网络下载依赖。Windows 启动脚本已提供，但云端验证不能代替小组在实际 Windows 机器上的复现。

## 2. 获取 v1.4 代码

### 已经克隆过这个仓库

先在 Git Bash 进入**有 `.git` 的实际仓库目录**，不要进入 ZIP 解压目录或误克隆的内层同名文件夹。
下面路径只是示例，请换成自己的完整路径：

```bash
cd "/c/Projects/HKU-CurricGuide-final"
git status
git fetch origin
git switch main
git pull --ff-only origin main
```

如果 `git status` 有自己尚未提交的代码，先保存/提交，再切换分支；如果有报错，停止并处理，不强制覆盖。
如果当前正使用 `feat/bailian-configuration`，合并后也按上述命令回到最新 main。

### 第一次获取仓库

在你希望保存项目的目录打开 Git Bash：

```bash
git clone https://github.com/JunhangGao/AILT9019_G42_HKU-CurricGuide.git
cd AILT9019_G42_HKU-CurricGuide
```

ZIP 没有 Git 历史和远程配置，后续开发和同步请优先用 clone。

## 3. 先启动并测试参考答案

在 Windows 文件资源管理器中，进入包含 `start.bat`、`backend`、`frontend` 的项目根目录，
**双击 `start.bat`**。也可在该根目录的 Git Bash 执行：

```bash
./start.bat
```

脚本安装依赖、建立/导入正式来源事实库，并启动两个服务窗口。运行期间保留这两个窗口。
浏览器打开：

- 问答界面：[http://localhost:3000/ask](http://localhost:3000/ask)
- 后端接口文档：[http://localhost:8001/docs](http://localhost:8001/docs)

默认前端 3000、后端 8001。安装可能需要数分钟；查看终端报错，不要连续重复启动。

此时不配置 API 也能回答**精确匹配的预加载示例**，例如：

```text
What are the requirements for a Statistics minor?
```

预期显示 `cached answer`，并包含 48 学分、初阶/高阶各 24 学分和来源。这只是参考答案路径，
**不是 live 模型接通证明**。其他问法可能需要 API。

## 4. Windows / Git Bash 配置 Bailian API

### 方法 A：配置助手（推荐）

先完成第 3 步，让启动脚本建好 `backend/.venv` 并安装依赖。然后在**项目根目录**的 Git Bash 执行：

```bash
cd backend
./.venv/Scripts/python.exe scripts/configure_bailian.py
```

出现 `Course group API key (hidden):` 后，粘贴老师发给小组的完整 key 并按 Enter。
**输入期间不显示字符是正常现象，不是输入失败。** 不要把 key 放在命令参数里。

助手写入本地 `backend/.env`，默认设置：

| 配置项 | 含义 / 默认值 |
|---|---|
| `APP_AI_BASE_URL` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `APP_AI_KEY` | 自己的小组密钥；不在此公开 |
| `CURRICULUM_ANSWER_MODEL` | `qwen3.8-flash` |
| `DATABASE_URL` | 新文件默认 `sqlite+aiosqlite:///./curriculum.db`；助手保留已有数据库设置 |

配置完成后，**关闭之前打开的前端和后端服务窗口，再双击根目录 `start.bat` 重启**。
仅刷新浏览器不能让后端读到新的配置。

如果想先选择公告中的另一个模型，在 `backend` 目录执行，例如：

```bash
./.venv/Scripts/python.exe scripts/configure_bailian.py --model deepseek-v4.1-flash
```

这会再次要求输入 key。也可以直接编辑 `.env` 的模型名，见方法 B。
只有 `qwen3.8-flash` 在本轮完成了真实集成测试；其他模型需使用课程实际允许的精确 ID 并自行验证，
不能假定换一个名字就一定可用。推荐 Flash 模型控制共享额度。

### 方法 B：手动编辑本地配置文件

如果尚无 `.env`，在 `backend` 目录执行以下命令；如果已经存在，直接打开它，**不要覆盖原配置**：

```bash
cp .env.example .env
```

用 PyCharm 打开 `backend/.env`，按下面格式填写；`YOUR_GROUP_API_KEY` 是占位符，需换成自己的 key：

```dotenv
APP_AI_BASE_URL=https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
APP_AI_KEY=YOUR_GROUP_API_KEY
CURRICULUM_ANSWER_MODEL=qwen3.8-flash
DATABASE_URL=sqlite+aiosqlite:///./curriculum.db
PORT=8001
```

网页后端使用 **OpenAI-compatible** 地址；本项目不需要把 Anthropic-style 地址填到这里。
`CURRICULUM_ANSWER_MODEL` 才是问答模型设置，不是在前端或 PyCharm 中选择一个模型。
保存后重启前后端。已有 shell/部署环境变量优先于 `.env`；若改文件后无效，检查是否曾在终端设置同名变量。

`.env` 已被 Git 忽略，不应出现在提交中。不要把 key 写入前端、README、截图、录屏或报告。
课程 key 是小组共享额度，不要并发批跑；第一批 **2026-11-19 到期，具体时刻未说明**。

## 5. 怎样确认真的在用 live model

1. 打开 Ask 页，选适用学年。
2. 展开输入框下方 **Answer options**。
3. **取消勾选** `Use a preloaded answer for an exact sample question…`。
4. 重新提交 `What are the requirements for a Statistics minor?`，看最上方的新答案卡。
5. 检查实际模式，不要只看 `Grounded answer`：

| 标签 | 实际含义 |
|---|---|
| `live model` | 本次确实调用模型生成了回答；仍需核对来源 |
| `cached answer` | 使用了预加载参考答案，可能是直接命中，也可能是 live 失败后的回退 |
| `rule / service status` | 规则拒答、范围说明、学年确认或服务不可用状态 |

**取消缓存优先并不会禁止故障回退。** 如果仍是 `cached answer`，展开页面的 **Pipeline trace**：

- `Served pre-loaded baseline answer…`：这次仍启用了缓存优先。
- `Live model unavailable — served cached baseline answer`：尝试了 live，但失败后返回参考答案。

第二种情况查看后端服务窗口的错误类型，再检查 key、endpoint、模型名、网络及有效期。
不要反复高速提交。API 返回 401/403 可能涉及密钥或权限；429 可能涉及限流/额度；超时不等于配置必定错误。
排查时只分享已遮去敏感信息的错误，不分享 `.env`。

建议再测试：`What prerequisites do I need before taking ECON2210?`，以及
`Please automatically register me for the Economics major.`（应拒绝代办）。

## 6. 当前语料与适用范围

| 来源范围 | 已加载内容 |
|---|---|
| Economics，non-FBE 的 2024-25 / 2025-26 intake | major/minor 学分、规定课程及选择项 |
| Statistics minor，索引到 2025 intake | 48 学分、选项、互斥组合、重复计分规则 |
| ECON2210，2025-26 teaching year | 先修、数学并修条件和互斥课程 |
| BEcon，2025-26 intake | 学位结构与建议修读顺序 |

这些是 **AI 辅助整理的事实笔记，不是逐字 handbook 引文**。来源 URL、页码/小节、获取日期、
校验和与适用范围在 `backend/corpus/hku_focused.json`。原文件由链接提供，没有整份再分发。
学位规则、second-major 规则、入学届别和教学学年不应混为一谈；标为 subject to approval 的材料需向学院确认。
小组的逐条人工核验仍待完成。未知的 `ECON2011` 不会被自动替换为 `ECON2210`；不假定 STAT/SDST 等价。

更新事实库后，从已配置环境的 `backend` 目录运行：

```bash
./.venv/Scripts/python.exe seed_curriculum.py
```

导入会验证并在事务中更新本工具管理的集合、重建参考答案和测试；相同集合重复导入是 no-op。
遇到 DEMO 或非本工具管理的来源会拒绝混入，保护现有数据。增加新专业还需更新
`services/corpus_import.py` 中对应参考答案与测试定义。
Corpus 页仅登记 URL 不等于已导入 PDF；v1.4 没有网页搜索、自动抓取或上传 PDF 问答。

## 7. Tests and recorded evidence

Windows Git Bash，**项目根目录**，先完成安装：

```bash
./backend/.venv/Scripts/python.exe -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

Tests use memory SQLite and mocked model calls; they do not spend API credits.
The v1.4 validation run passed **40 tests**. Frontend checks, from `frontend`:

```bash
pnpm exec tsc --noEmit -p tsconfig.app.json
pnpm run lint
pnpm run build
```

To record real cached-first/live-first comparisons, from `backend` after API setup:

```bash
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --output-dir ../evaluation
# Offline baseline only; not live evidence:
./.venv/Scripts/python.exe scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
```

The 18-case set records actual source mode, answers, citations, coverage and latency.
Fill the human factual/citation-review fields separately. Normal answers are `warn`
pending review; a routing pass or model coverage self-report is not an accuracy score.
Historical failures and final runs are retained, including a timeout/fallback and scope mistakes.
See [implementation and evaluation notes](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md) and
[fresh-environment backend check](docs/fresh-clone-check.json).

## 8. macOS/Linux and manual setup / English reference

Recommended Python: 3.12; install Node.js LTS, Git and pnpm. Run `chmod +x start.sh && ./start.sh`
from the repository root. Ctrl-C stops both services. Defaults: frontend 3000, backend 8001.
For an existing clone, fetch and fast-forward `main` to get v1.4. A ZIP has no Git history.

Manual backend setup on macOS/Linux, from the root:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
# Configure API via the hidden-key helper, if desired:
python scripts/configure_bailian.py
export DATABASE_URL='sqlite+aiosqlite:///./curriculum.db'
python seed_curriculum.py
PORT=8001 python main.py
```

Windows Git Bash equivalent: use `py -3.12 -m venv .venv` and
`source .venv/Scripts/activate`; the remaining backend commands are the same.
In a second terminal, from the project root:

```bash
cd frontend
pnpm install --frozen-lockfile
BACKEND_PORT=8001 pnpm run dev
```

Backend configuration lives in ignored `backend/.env`: `APP_AI_BASE_URL`, `APP_AI_KEY`,
`CURRICULUM_ANSWER_MODEL` (tested: `qwen3.8-flash`) and `DATABASE_URL`. Restart after changes.
On Ask, expand Answer options and disable preloaded preference to test live generation;
verify the actual `live model` label. A failure may still fall back to `cached answer`.
The course key expires on 19 November 2026 at an unspecified time. Never publish it.

The dependency snapshot is verified on Python 3.12/Linux, with a Windows exclusion
for Linux-specific uvloop. Windows installation still needs a team reproduction run.
If changing ports, set backend `PORT` and frontend `BACKEND_PORT` to the same number;
frontend `VITE_PORT` controls its own port. Shell/deployment environment variables
win over `.env`. The Vite dev proxy is not production hosting.

## 9. Known limitations and submission status

- Fixed, narrow corpus; no official-web-search fallback in v1.4. CS minor and 2024-25
  Statistics minor are not loaded. Refusal here is a coverage limit, not proof an HKU programme does not exist.
- Models can misread first-major/second-major context or return partial answers.
  Source scope and facts require human review even when the model reports full coverage.
- Limited Chinese aliases/refusal patterns; no claim of complete multilingual support.
  Questions are independent, not a conversation with persistent shared memory.
- Before public dynamic deployment, protect write endpoints, restrict API usage and configure
  production hosting. A public project information page can separately explain local running.
- The public webpage, presentation/demo videos and real submission links still need completion.
  The Final Report template has been checked; **the report has not been drafted**.
- Record actual AI assistance, human checks and member contributions. Pi Agent is optional
  in the Course Overview; model integration does not imply an external agent was built.

[Original readiness analysis](docs/FINAL_READINESS_REVIEW.zh-CN.md) describes the earlier
DEMO version; [current implementation notes](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md) describe this release.
