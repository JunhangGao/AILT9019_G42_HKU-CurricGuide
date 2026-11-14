# 本轮实施记录：Bailian、正式来源事实库与真实评测

代码基线为已合并的 main `7e7d60b`，不是覆盖用户 Windows 文件。最终报告尚未撰写。

## 已完成

- 使用课程公告提供的 OpenAI-compatible endpoint 和 `qwen3.8-flash`。最小连通请求成功，记录在 `bailian-connectivity.json`，报告用量为 90 tokens。
- 后端读取私有 `backend/.env`，shell 环境优先；PyCharm 调试和普通启动统一。新增隐藏输入密钥的配置脚本，示例配置不含密钥。
- 请求 60 秒超时、无自动重试。Q&A 同一进程最多一个生成请求；CLI 对比顺序执行。Qwen 请求关闭非必需思考模式，其他 OpenAI-compatible 提供方不发送此扩展参数。
- 建立 6 个来源、23 段事实整理的独立 `curriculum.db`，不载入旧 DEMO。已有 `demo.db` 保留。
- 事务式导入、真实生成的 source ID、schema/URL/年份校验、重复导入无变化时跳过；更新集合重建缓存与评测。遇到 DEMO 或非本工具管理的资料时拒绝覆盖。
- 7 个明确标记的预加载参考答案、18 个评测案例。缓存答案由事实段落拼接，不能冒充 live 输出或人工审定真值。
- 修复 `in 2024` 被识别成伪课程代码 IN2024、BEcon 简称无法命中、单专业检索混入另一个专业、问题/选择学年冲突、引用编号错位和模型漏加免责声明的问题。
- 支持有限的中英专业别名与中文行政拒答规则；不宣称完整多语言理解。
- 更新 README、依赖快照和启动脚本；启动默认正式来源事实库。旧 DEMO 仍用于独立回归测试。

## 语料来源与范围

`backend/corpus/hku_focused.json` 保留来源 URL、学年、适用范围、获取日期和原文件 SHA256。只整理事实与课程代码，不打包整份第三方 PDF；不声称取得原文再分发许可。

| 来源 | 载入内容 | 范围和注意事项 |
|---|---|---|
| FBE Major/Minor Programmes 2025-26 PDF | Economics major/minor，学分、规定课和选择项 | non-FBE 学生，2025-26 intake；不是所有学位的通用要求 |
| 同系列 2024-25 PDF | Economics major/minor | statistics 选择项另含 STAT1603，不能串到新学年 |
| Statistics minor 官方页面 | 48 学分、初高阶各 24 学分、选项、互斥组合及重复计分规则 | 页面明示 2025/2026 admissions；本轮只为 2025 intake 建索引；SDST 代码不擅自映射为 STAT |
| ECON2210 2025-26 outline p.1 | 先修、数学并修条件、互斥课程及主题 | 教学学年，不是入学届别；不收录教师联系方式 |
| BEcon 2025-26 syllabuses p.1 | 学位结构、高阶学分、faculty-core overlap | BEcon degree；PDF 标 subject to approval |
| BEcon 2025-26 Suggested Order p.1 | Year 1 和后续修读顺序 | 建议路径、subject to approval；不是个人选课批准 |

事实整理经过程序与 AI 辅助对照原文件；**小组成员的人工核验仍待完成**。界面展示的是 curated corpus passage，不是逐字官方引文。链接中的原文件才是核对依据。

## 真实 live 记录及失败改进

目录按实验阶段保留，不能把不同阶段混算为最终准确率：

1. `docs/evidence/bailian/`：初次 18 题双模式运行。发现一次 60 秒超时并回退缓存，以及 BEcon Year 1 误拒答。若只看正常响应是否出现，会掩盖这些问题。
2. `docs/evidence/bailian-final/`：加入 BEcon 锚点、扩大检索窗口、约束单专业检索并关闭思考后复测。阅读输出发现个别课程名被模型补写得不准确。
3. `docs/evidence/bailian-reviewed/`：在事实库补充官方课程名称，收紧标题/来源范围提示，修复数字引用映射后记录的 18 题双模式结果。该目录的 summary.json 是机器统计，不是人工准确率评分。

最终这轮 live-first 中，8 个正常问题均获得 live 响应，10 个边界/行政/个人/无关案例由规则处理，无 fallback。正常题的模型 coverage 自报与耗时见 summary.json；这是一次小样本运行，不保证下一次 API 都可用。

每种模式的自动路由评估为 10 pass、8 warn、0 fail。warn 表示需要人核对事实、完整性、来源支持和学年，不能把 18 条写成 100% 正确。CSV 中人工核验字段留空。

**仍保留的局限：**最终运行的 Economics 通用问题中，模型对“non-FBE major”和“second major”上下文的表述过于保守，曾说相应总学分未明确提供；但原始事实段落明确给出 78 学分。2024-25 问题则以缺少 first-major 语境为由返回 partial。部分输出自报 full 仍可能有这种语义问题。因此不能靠模型自报 coverage 判断准确，正式提交前要由组员逐条核对并记录。这也是可用于报告的真实失败/边界分析。

所有实验顺序运行。能从已成功响应统计出的 tokens 不是账户计费总量；超时请求可能没有 usage，不能据此准确推算剩余额度。

## 可复现与界面验证

- 自动测试：40 passed，包含原 DEMO 回归和正式来源整合测试；测试不访问付费 API。
- Python 语法、启动 shell 语法、TypeScript、ESLint、生产构建通过。
- Chromium 实际页面：Statistics 48 学分、2024-25 的 STAT1603 差异、ECON2011 库外拒答、390px 无横向溢出。截图为 official-corpus-desktop/mobile.png。
- 新本地克隆、独立 Python 3.12.14 环境安装锁定依赖成功，40 测试通过，首次导入 changed=true、第二次 changed=false；实际 ASGI 路由返回 6 来源/23 段/7 缓存，并验证 Statistics 和未知课程案例。见 fresh-clone-check.json。
- 固定依赖快照在 requirements.lock.txt；Linux 专用 uvloop 有 Windows 排除标记。仍需小组在自己的 Windows 机器运行验证，不能把 Linux 检查写成 Windows 已测。

## Final report 模板已核对，但未代写

正文五页限制包含参考文献。按实际结果填 7 节：Background；Pipeline and domain customisation；Evaluation；Reproducibility/failures/limitations；Ethics & AI-use disclosure；Individual contributions；References。

Section 5 的七项披露都要填：工具/模型、支持任务、代表交互、保留产物、人工核验、已知限制、负责成员。Section 6 对每一节、每位成员填写具体工作或 none，并记录网页/视频工作与审阅状态。不要把本次 AI 检查冒充组员人工核验，也不要预填贡献。

## 尚未完成

- 小组人工核验和正式准确率统计；课程 API 到期后的运行预案。
- Windows fresh-clone 验证、公开项目网页、Zoom presentation、独立 demo 和真实链接。
- 若公开部署动态后台，必须保护写接口、限制访问/额度；本轮不是公网安全部署。
- 语料自动抓取/PDF 上传管理不在本轮范围；新增专业需补事实整理、参考答案及测试。
- 不需要为了课程提交额外接 Pi Agent；Course Overview 明确是 optional。
