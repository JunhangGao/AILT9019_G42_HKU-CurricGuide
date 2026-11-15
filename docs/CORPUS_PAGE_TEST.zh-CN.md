# 在 Corpus 页面导入 CS minor 并测试

本轮把原来的“来源登记”页面补成可导入正文的页面。不需要额外运行 prepare_cs_test.py，也不需要切换到 cs_test.db。仍由你本地审查、commit 和 push。

## 更新并启动

关闭旧前端/后端。将最新版源码 ZIP **直接解压到现有的**：

D:\HKU Local Files\AILT9019\Project\v1.5

ZIP 内从 backend/、frontend/、README.md 开始，没有额外外层项目文件夹。选择替换同名源码文件；不要删除原目录。压缩包不包含 .env、数据库、.venv 或 node_modules，因此它们保留在本机。

双击 start.bat，打开 http://localhost:3000/corpus。

判断是否真正更新：页面应有 Add actual content、Source text 和 Preview passages。若仍只有 Add source，说明仍是旧前端，或覆盖错了目录；先关闭旧服务并重新启动正确目录。

## 方案一：先测试粘贴笔记

填写下面字段：

| 字段 | 内容 |
|---|---|
| Official title | Computer Science minor — 2025-26 cohort |
| Programme | Computer Science |
| Faculty / department | School of Computing and Data Science |
| Programme type | minor |
| Curriculum year | 2025-26 |
| Source type | pdf |
| Text format | curated |
| Official source URL | 见下方官方 PDF 链接 |
| Scope / curator note | 2025-26 cohort; focused factual notes, not the full elective list. Subject to Approval; verify the official source. |

官方 PDF：
https://csai.cds.hku.hk/RegulationAndSyllabus/Regulation%20and%20Syllabus%20BEng%28CompSc%29%202025-26%20%28Clean%29.pdf

选择 Paste text / factual notes。在 Source text 中粘贴以下**事实整理**（不是逐字官方引文）：

```text
Computer Science minor — 2025-26 cohort.
The minor requires 42 credits: 18 core credits and 24 elective credits.
Core courses: COMP1117, COMP2113 and COMP2118, each worth 6 credits.
At least 12 elective credits must be advanced-level.
Entry requires HKDSE Mathematics Level 3 or above, or equivalent.
This extract is not the full elective catalogue or an individual eligibility decision. The official PDF is marked Subject to Approval.
```

点击 Preview passages，展开提取段落查看正文，勾选已核对来源/专业/年份，再点击 Import source and passages。

若原始库是 6 sources / 23 passages / 7 cached answers，短文本一般导入为一段，完成后为 7 / 24 / 7。缓存数不增加是正常现象：你增加的是检索资料，不是写死的参考答案。

点击 Ask about this programme，确认学年为 2025-26，选择 Try live AI，输入：

```text
What are the requirements for a CS minor?
```

现在 CS、Computer Science 及常见中文名称已做别名处理。检查回答的学分、课程代码和引用是否匹配刚才导入的文本。只问这段材料覆盖的内容；完整选修清单未在这份短笔记中。

如果没有可用 API，界面会说明 live 不可用；可展开 Sources 核对确实检索到了新段落。导入成功与 live 模型可用是两件事，不能以 API 失败认定导入失败。

## 方案二：测试 PDF 提取

先查看方案一的来源卡片，点击 Edit / view passages，在同一个来源上更新正文，避免新建相同来源冲突。

选择 Upload PDF for extraction，上传从官方链接下载的 PDF。第一阶段可选阅读器第 13–15 页，再点击 Preview passages。PDF 阅读器页码不等于印刷页码；查看预览时注意：第 13 页前半仍有 major 的续文，minor 标题在其后。展开预览段落后可以在文字框中删除 minor 标题前的 major 续文，或用 Remove passage 去除无关整段；也可从原 PDF 复制 minor 内容使用粘贴模式。不要把 major 续文当成 minor 规则。

PDF 提取不等于自动理解整个文档范围。只有你核对预览内容、专业和年份后才能保存。修改预览中的文字后会自动标为 curated；保存前需要重新勾选确认。

最大 5 MB、最多选择前 60 页范围、单次最多 80,000 文本字符；扫描件或加密文件不支持。PDF 原文件不落盘，只保存提取的文字和来源信息。

## 验证持久化、编辑和删除

1. 导入后刷新页面，来源及段落仍应存在。
2. 关闭两个服务窗口，再双击 start.bat。新增来源应保留，不再报 unmanaged source 错误。
3. 对自己导入的条目使用 Edit / view passages。正文改变后重新 Preview、确认并保存；段落会整体替换，相关旧缓存会失效。
4. Delete 会要求确认，同时删除该来源的段落和相关缓存。仅删除自己的测试条目；内置示例在此页只读。
5. 相同内容重复导入不会增加重复段落；不同内容但相同来源/专业/年份时，需要通过 Edit 明确更新。

## 测试记录

云端已实际验证：粘贴→预览→导入→CS 别名检索；真实官方 PDF 上传和页码提取；编辑/删除；启动导入后保留新增来源；390px 手机无横向溢出。

没有调用付费模型；实际生成需要你本地已配置且有效的 Bailian API。小组仍需核对官方原文和记录人工准确率。该功能是本地小组管理界面，公网发布前仍需完整保护写接口。
