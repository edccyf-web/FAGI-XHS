# FAGI Personal

基于 [KcwStudio/FAGI](https://github.com/KcwStudio/FAGI) 的个人独立维护版本，完整保留原包的 10 个 Skill 及引用资源。个人版本新增小红书闭环电商运营专家，共 11 个 Skill（主入口、9 位专家和更新器）。保留 MIT 许可和原作者版权；不表示原作者维护此仓库。

## 安装

请指定仓库的 `skills/` 目录，避免从仓库根目录扫描到 `.claude/skills/` 中的同名旧版。已安装旧版的用户请先备份个人修改。

仅安装到 Codex，使用以下命令。

```bash
npx -y skills add https://github.com/edccyf-web/FAGI-XHS/tree/main/skills -g -a codex -y --skill '*' --full-depth
```

如需安装到所有支持的工具，使用以下命令。

```bash
npx -y skills add https://github.com/edccyf-web/FAGI-XHS/tree/main/skills -g --all --full-depth
```

安装后在新会话中让 FAGI 检索“泰山 夜爬”。应能定位 R084 第 36 页。共享知识库随技能安装，检索脚本使用 Python 3 标准库，无须提供原始报告。缺少原件时会标注“知识库转述，原页待核”。

包含主入口、对标分析、关键词规划、双账号策略、标题、笔记、合规检查、发布前审查、数据复盘、闭环电商经营及更新器。安装会与同名的原版技能重合，请勿在未备份的情况下覆盖已有个人修改。当前交付不修改任何已安装技能。

## 修改与更新

日常只编辑 `skills/fagi/`。先阅读 `SOURCE_OF_TRUTH.md`，修改后检查差异、运行相关测试，在 `CHANGELOG.md` 记录变化，再提交和推送。不要重新解压旧包覆盖工作区。

```bash
git diff
git add skills/fagi CHANGELOG.md
git commit -m "Describe the change"
git push origin main
```

更新器仅从本仓库的 `skills/fagi/` 更新，并沿用原版个人数据保护逻辑。原作者新版本不会自动覆盖个人版本；先对照上游差异再选择合并。需要回退时优先用 `git revert <commit>`，避免覆盖未提交修改。

## 验证

```bash
python3 skills/fagi/fagi-update/tests/test_sync_skills.py
python3 -m unittest discover -s skills/fagi/fagi-xhs-ecommerce-operator/tests
```

部分功能需要网络、浏览器、表格处理或 OCR 等依赖，具体以各技能说明和脚本为准。本次复制不代表已验证真实平台业务效果。

## 资讯报告库

[检索与使用说明](skills/fagi/references/reports/guide.md) · [资料目录](skills/fagi/references/reports/catalog.md)

[七步研究规范](skills/fagi/references/reports/research.md) · [6,035 页核验索引](skills/fagi/references/reports/audit.md)

[OCR 复核与主题查页](skills/fagi/references/reports/review.md) · `python3 skills/fagi/scripts/reports.py 货盘 --review`

当前为 personal-v9。请上传完整 repository 目录中的项目文件，保留 skills/fagi 下的主入口和全部子技能。不要上传 local-reports 或 private。无需安装数据库或连接原始硬盘。

- [133 篇报告知识笔记](skills/fagi/references/reports/catalog.md)
- [12 个跨报告决策专题](skills/fagi/references/reports/methods.md)

在仓库根目录运行 `python3 skills/fagi/scripts/reports.py 家居 装修 --research`，或直接让 FAGI 结合报告分析。执行 `python3 skills/fagi/tests/test_reports.py` 检查知识库。
