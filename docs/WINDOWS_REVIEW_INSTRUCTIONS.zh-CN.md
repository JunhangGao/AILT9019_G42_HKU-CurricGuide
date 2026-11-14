# 在 Windows 上试用本轮修改

这些修改在云端完成，尚未写入你的 C: 目录，也没有推送 GitHub。

## 推荐：单独解压试用

把 `HKU-CurricGuide-reviewed.zip` 解压到新的目录，例如原 v1.3 旁边的 `v1.3-reviewed`。不要覆盖原目录里的未提交修改或数据库。安装 Python 3.10+、Node.js 后按 README 的 start.bat 或手动步骤运行。本轮在 Linux Chromium 上验证，Windows 启动脚本本身未实测。

包里的 docs/ 有中文检查方案、界面截图、链接文件模板及缓存基线记录。它是源码试用包，不是 Moodle 最终提交 ZIP；没有最终报告或视频链接。

## 可选：在原仓库审查 patch

先在原仓库运行 `git status` 并备份/提交自己的修改。补丁以 GitHub 提交 `c7f9321ed9bb5f6c8654ac1eb6c9f9bf5df63f76` 为基线；本地如果不同，应先审查差异。

```powershell
Set-Location 'C:\Users\David Gao\iCloudDrive\Desktop\HKU\AILT 9019\Project\v1.3'
git switch -c review/final-readiness
git apply --check '你下载的目录\final-readiness.patch'
# 只有上一步通过后执行；失败不要强行覆盖
git apply '你下载的目录\final-readiness.patch'
```

导入后按 README 运行测试。正式语料和 API 凭据仍需小组补齐；截图和 docs/evidence 里的数据是 DEMO，不能用作正式课程事实或 live 准确率证据。
