> 历史检查/准备记录。后续已接入 Bailian 并建立独立的正式来源事实库；当前状态见 [本轮实施记录](OFFICIAL_CORPUS_AND_API.zh-CN.md)。

# 课程 Bailian 接入与语料扩充

本轮只准备后端 OpenAI-compatible 接入，不假定老师指定了哪种外部 agent。
必须先阅读 Ed 公告，确认允许的模型 ID、工具要求和预算。本项目原先写死的 gpt-5.5 不等于这把课程 key 支持的模型。

## 本地接入

1. 把 backend/.env.example 复制为 backend/.env。
2. APP_AI_KEY 填入小组密钥；CURRICULUM_ANSWER_MODEL 填 Ed 公告中的精确模型名。不要把密钥粘贴到前端文件、命令截图或报告。
3. 重启后端。常规启动现在会读取 backend/.env；部署环境变量优先。
4. Ask 页展开 Answer options，关闭预加载样例优先，测试一个已收录的问题；核对实际 source mode 为 live。API 失败时仍可能回退到 cached，不能把这种结果算作 live 成功。
5. 在 backend 的已激活 Python 环境运行：

```bash
python scripts/compare_answer_modes.py --output-dir ../evaluation
```

脚本顺序运行。客户端每次请求最长等待 60 秒，不自动重试；不要多开终端或并发批跑课程 API。本轮没有调用课程 API，也没有消耗课程额度。

邮件给出的失效日期为 2026-11-19，没有说明具体时刻。不要假定 11/19 全天可用，建议 11/18 前完成 live 对比和录屏；11/20 的演示准备明确标记的缓存回退，也可向 TA 询问延期方式。

## 语料扩充顺序

先求真实可追溯，再求数量。现有 10 段全部是 DEMO；增加虚构段落不能提高质量。

- 第一批：Economics major、Statistics minor 的官方要求、核心课、先修课、选修规则。两者的适用学年需一致；无法取得同年材料时分开说明。
- 第二批：组合查询真正需要的 double-counting、课程互斥、exemption、major/minor declaration 等官方规则。
- 第三批：加入一个额外的、来源完整的 programme，用未缓存问题检查扩展后是否仍能正确检索。

每段保留原文、准确 URL、文档标题、学年/入学届别、页码/小节、采集日期和核对人。网页中未写明年份时标待核对，不能用抓取年份替代课程适用年份。正式材料与 DEMO 分库，不让演示占位段落混入正式评测。

下一步建议实现事务式导入工具：验证 source 与 chunk 的关系及年份，再按实际数据库 ID 写入；语料变化时使缓存失效。当前 Corpus 页仍只有来源登记，没有 PDF 自动抓取和分段功能。本次没有补入未经核实的官方资料。

## Agent 的范围

网页调用模型是 Q&A/RAG，并不自动等于已经完成外部 agent 对接。若课程要求 Pi Agent 等工具，需要根据 Ed 公告单独实现工具调用入口、参数/返回结构、安装配置和一条真实运行记录。不要为满足名字而给 agent 开放 SIS 或教务写入动作。
