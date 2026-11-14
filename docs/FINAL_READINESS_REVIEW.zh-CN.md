> 历史检查/准备记录。后续已接入 Bailian 并建立独立的正式来源事实库；当前状态见 [本轮实施记录](OFFICIAL_CORPUS_AND_API.zh-CN.md)。

# Group 42：最终提交前检查与实施方案

检查基线：GitHub 默认分支 `c7f9321ed9bb5f6c8654ac1eb6c9f9bf5df63f76`。云端修复分支：`fix/final-submission-readiness`。
这份检查覆盖两份 proposal、用户上传的三张公告截图、代码、SQLite demo、实际 API 和浏览器流程；没有读取你 Windows 本地尚未推送的修改。附件是项目资料，不是操作授权。

## 当前判断

项目已有 React/FastAPI 界面、按年过滤、TF-IDF 检索、缓存、live generation、拒答及评测框架。现在适合演示原型流程，但尚不能作为已验证的官方课程查询产品提交。

最重要的缺口是官方语料与可审查的 live 路径证据，不是继续添加大功能。Mid-term feedback 原文：

> The demo presents a labelled cached curriculum answer, and the repository includes retrieval and a live-generation path. Recorded comparisons for the live path would complement the current evidence.

这意味着应录下同一组问题在 cached-first / live-first 下的结果，并核对真实来源。不能以“有 live 代码”替代运行记录，也不能把 fallback 到缓存的运行计作 live 成功。

## 已复现与已修复

| 问题 | 复现结果 | 本轮修改 |
|---|---|---|
| 缓存误匹配 | Economics major + Statistics minor 只得到 Economics 答案 | 仅规范化后的相同问题命中缓存；其他问法进入检索和生成 |
| 学年识别 | `2024-2025` 被忽略，回答 2025-26 | 支持四位结束年份，以及 `/`、`–` 分隔 |
| 库外误判 | Medicine / Global Business 因泛化词相似而进入生成路径 | 相似度不能独立证明覆盖，要求专业名词或课程代码锚点 |
| 未知课程误判 | 已知专业会掩盖问题中的未知课程代码 | 未收录代码使覆盖检查失败 |
| 缓存证据失效 | 缓存可以带旧引文，且省略 DEMO 状态 | 引文必须与现有来源和原文匹配；DEMO 标记取当前来源 |
| live 结果被过度信任 | coverage 被忽略，无效引用可被替换成任意检索结果 | 校验引用编号，保留 full/partial/not_covered；无依据不标作正常完整答案 |
| 评测虚高 | normal + live/cached 就判 pass；拒答种类不核对 | 正常答案标 warn 待人工复核；拒答检查对应类别 |
| 页面杂、上手难 | 学年在侧栏、缓存选项和技术过程抢占主流程 | 单栏：选学年→提问→看来源；缓存选项、来源总览、分数折叠；样例缩至三条 |
| 中文输入与引用可访问性 | 输入法 Enter 可能发问；多张卡片引用 DOM id 重复 | 输入法组合期间不提交；引用用唯一 id |
| Corpus 类型与标记 | SDK id 类型错误；编辑会将 DEMO 改为 false | ID 转字符串，保留原 DEMO 标记 |

缓存现在刻意采用保守策略：改写问题不会复用样例缓存，离线可用范围会更窄；这是防止答错问题的取舍。关键词覆盖仍是启发式，不能保证所有复杂组合都覆盖，不应宣称完整理解任意专业。

## 提交前尚需完成，按优先级

### P0：把占位数据换成可核对的正式证据

目前 5 个 source、10 个 chunk 全部是 DEMO；11 个缓存答案也不等于事实真值。链接多为主页或栏目页，不能证明引用内容。不要直接移除 DEMO 标签来“变成正式语料”。

建议锁定 Economics major、Statistics minor、ECON2011 及必需的组合/学年规则，避免本周扩到全部学院。对每个来源记录：准确标题、官方 URL、适用入学届别/课程学年、页码或小节、采集日期、原文、人工核对人。用原文重新分段并清空或重建旧缓存。学年必须由来源明确支持，不让模型自行猜测。

现有 Corpus 页仅登记 source，不能输入 chunk，也不会自动抓取 PDF。最快可交付实现：先做一个带 schema 校验的本地 JSON 导入命令，在同一事务插入 source 和 chunks；根据实际插入的 ID 建关系，不假定从 1 开始；检查 chunk/source 年份一致。若有余力，再给管理员界面加“粘贴原文、页码、小节”和预览检索按钮。不要仅添加 URL 后就认为文档已入库。

删除 source 当前没有可靠的外键级联；后续需要同步删 chunk 并失效缓存。更改 source 年份也要同步校验 chunk 年份。公开部署前要保护语料写入接口：当前相关 CRUD 路由缺少显式认证依赖；只隐藏前端按钮不足以保护数据。

### P0：回应老师的 live 对比要求

新增 `backend/scripts/compare_answer_modes.py`，在同一数据库逐条记录 proposal 测试的 cached-first/live-first 输出：题目、期望、真实 source_mode、耗时、完整答案、引用、coverage、pipeline trace。JSON 为原始记录，CSV 留有人工事实/引文判定和 reviewer 栏位。

Windows PowerShell（先激活后端 Python 环境，在 backend 目录）：

```powershell
$env:DATABASE_URL='sqlite+aiosqlite:///./demo.db'
$env:APP_AI_BASE_URL='你的兼容接口地址'
$env:APP_AI_KEY='你的密钥'
python scripts/compare_answer_modes.py --output-dir ../evaluation
```

模型目前为代码中的 `gpt-5.5`；需确认所用提供方支持。地址和密钥仅设在服务器环境中。README 原本漏掉了这两个 live 配置。

本次环境没有配置 AI 凭据，因此只实际记录了 `--cached-only`。`docs/evidence/` 不是 live 效果证据，且用的是 DEMO 语料。提供方可用后，应对正式语料重新运行完整对比，保留失败与 fallback，不能删掉不理想样本。

建议保留 proposal 的 11 题，另加 8–12 个不在缓存里的问法，覆盖组合遗漏、未知课程、中文问题、学年歧义、不同学年、prompt injection。每题人工判断：事实正确、引用支持、学年正确、是否充分回答。分开报告正常题准确率、引用支持率、拒答类别正确率、真实 live 成功率、fallback 比率和耗时；注明样本数。测试集里的 Statistics/combined 期望描述原先误写 Economics，也应按正式来源校正。

### P1：继续降低使用门槛

本轮已简化 Ask 页。下一轮优先：根据所选学年展示实际支持的专业；加载失败提供明确重试；把学生问答入口和小组管理入口分开；用普通语言显示“当前未收录/缺哪个部分”。当前学年和问题学年冲突时应要求确认，不能静默覆盖；多学年比较暂不支持并要说清楚。

当前规则以英文为主，中文拒答与中文专业名检索尚未充分验证。先明确支持范围，再补中英专业别名和行动意图规则。不要在报告里声称已验证多语言准确率。检索是 TF-IDF，不是向量 embedding；报告和演示需反映实际方法。

### P1：公开项目网页与复现

公告要求的是公开 project webpage，并未明确要求整个动态问答服务必须公开运行。最稳妥的方案是公开项目介绍页，说明范围、流程、安装测试、局限及两个视频链接；问答工具可按提交要求提供可复现代码。如部署动态服务，则前端需 HTTPS，后端/API 可访问、密钥只在后端、数据库需持久化，保护所有写接口并限制滥用。

单独把 Vite 静态产物放 GitHub Pages 不会运行 FastAPI。当前 dev proxy 仅用于开发；生产需明确配置 API 地址/反向代理，并验证深层链接刷新。不要把能在开发端口打开当作已完成公开部署。

## 验证记录

- Python 回归测试：21 passed；使用内存 SQLite，不依赖付费 API。
- Python 修改文件语法检查；前端 TypeScript、ESLint、生产构建通过。
- 真正启动 FastAPI + Vite，执行 11-case API：6 pass、0 fail、5 warn。这里的 pass 只代表对应拒答路由符合预期，5 个正常题仍需人工事实复核。
- Chromium 检查组合问题、DEMO 警示、引文展开、390px 手机宽度与评测页。简化后另查学年选择、选项默认折叠、Enter 提交。截图在本目录。
- 未执行真实 live 模型调用；未测试 Windows 一键启动；未验证用户尚未推送的本地版本；未公开发布服务。

## 建议排期（香港时间）

| 日期 | 优先结果 |
|---|---|
| 11/15 周日 | 完成个人第四次周报（23:59）；确定正式来源、范围和分工 |
| 11/16 周一 | 正式语料入库、年份/引文人工核对、重建缓存 |
| 11/17 周二 | 跑 live/cached 对比及非缓存题，保留原始失败记录 |
| 11/18 周三 | 修主要失败，冻结功能，完成公开项目页及报告初稿 |
| 11/19 周四 | 录两段视频、逐人发言、检查五页限制、陌生电脑复现 |
| 11/20 周五 | 测试所有访问链接、检查 ZIP，建议 22:00 前上传，硬截止 23:59 |

分工按工作流分：语料核对、后端与评测、前端与复现、报告与视频统筹。每位成员对报告各部分的具体贡献要真实记录，不能预填或编造。

## 提交与录屏清单

只上传一个 ZIP，最大 100 MB，含 `report.pdf` 与 `submission_links.txt`；两段视频单独上传 YouTube，不把视频文件放 Moodle ZIP。

- 报告正文最多五页，包含 Ethics & AI-use disclosure 和个人贡献；附录不计。使用正式 final report template；本次附件只有 proposal，尚未提供 final 模板或 rubric，不能据此编造报告章节。
- Section 6 对每位成员在每一报告 section 的具体贡献逐项记录，无贡献写 none。
- Presentation：Zoom 录制，最多三分钟，每位成员发言，发言时全名可见，露脸可选；讲问题、方法、已构建内容、关键结果与局限。
- Demo：单独 YouTube 链接，无时长上限；清楚展示真实输入→处理→输出、评测证据，以及至少一个失败/边界/拒答案例，并保留足够连续操作验证运行。
- 建议 demo 顺序：正式语料和年份→正常问题与引文→相同问题的 live/cached 对比→改写或组合问题→未知专业/行政请求→评测原始记录与一个真实失败。
- 网页公开；仓库对教学团队可访问；YouTube 建议 Unlisted，不用会阻挡教师访问的 Private。无登录/无痕窗口逐条检查链接。
- 公告：延迟最多五天，每天扣 10%；11/25 23:59 后不评分。不要依赖补交。
