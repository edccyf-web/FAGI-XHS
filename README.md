# Fagi-小红书经营工具箱

**[打开在线使用手册 ↗](https://edccyf-web.github.io/FAGI-XHS/)**　查看全部 11 个技能入口、使用场景和可复制的提示词。

从找选题、写笔记到直播卖货和数据复盘，Fagi 提供 1 个主入口、10 位专家和 1 个更新器，共享同一套报告知识库。保留 MIT 许可和原作者版权。本项目由个人独立维护。

## 复制给 AI 安装

复制下面这段话，发给你正在使用的 AI 助手。

```text
请帮我把「Fagi-小红书经营工具箱」安装到当前 Agent，包含全部技能和共享知识库。有旧版请先备份并用「更新 FAGI」保留个人资料，无旧版直接安装。
安装来源：https://github.com/edccyf-web/FAGI-XHS
```

适用于支持安装技能的 Agent。

## 新手入门

安装后打开新会话，把下面这段话发给 AI。不用记技能名，也不用提前准备完整方案。

```text
你好，Fagi！我是第一次使用，请带我新手入门。介绍完用法后，请一次问我一个问题，了解我做什么、想吸引谁、现在卡在哪里，再带我完成第一个小红书运营任务。
```

### 手动安装

请使用支持 `skills.sh.json` 的新版安装器从仓库根目录安装。安装前核对来源与审计提示。若审计阻止安装，保留提示并等待复核。已有用户请先备份个人修改。

仅安装到 Codex，使用以下命令。

```bash
npx -y skills add https://github.com/edccyf-web/FAGI-XHS -g -a codex --skill '*'
```

如需安装到所有支持的工具，使用以下命令。

```bash
npx -y skills add https://github.com/edccyf-web/FAGI-XHS -g --all
```

共享知识库随技能安装，检索脚本使用 Python 3 标准库，无须提供原始报告。缺少原件时会标注“知识库转述，原页待核”。

包含主入口、对标分析、关键词规划、双账号策略、标题、笔记、合规检查、发布前审查、数据复盘、闭环电商经营、视觉设计师及更新器。安装会与同名的原版技能重合，请勿在未备份的情况下覆盖已有个人修改。当前交付不修改任何已安装技能。

## 版本提醒

从主入口 1.12.0 起，完整安装后，用户每次直接调用任一入口时，支持运行 Python 3 且允许联网的助手会读取本仓库 main 分支的公开版本号。发现更新时，答复末尾会显示新旧版本。输入「更新 FAGI」可启动更新器。检查不传入对话或业务资料，不自动安装。离线、权限受限或检查超时时继续使用本地版本。

旧版用户需要先更新一次。检查依赖助手执行技能说明，未调用时没有后台推送。GitHub 缓存可能导致提醒短暂延迟。

## 视觉设计师 2.0

可附上需要改进的旧稿。设计师自行比对方法、试排不同构图并检查手机阅读效果。无需逐条审核。可用技能内的 `scripts/proof.py` 生成本地校样，按顺序传入新的校样文件名和待检查图片。

输入「调用 FAGI 视觉设计师」，说明用途、风格、主题，附上定稿文字与产品素材。支持内容封面、线上物料、店铺详情页和分屏切片。设计时自动参照随包安装的审美方法，无需连接个人账号。成品输出依赖宿主的图像与排版能力，规格检查脚本依赖 Python 3 和 Pillow。无法核实发布规格时仅提供预览。

旧版用户输入「更新 FAGI」，更新后新开会话即可调用。后续方法随新版工具箱发放。

## 修改与更新

每次发布前递增 `skills/fagi/package.json` 的版本号和受影响子技能版本。用 `python3 skills/fagi/tests/test_release.py --base origin/main` 在提交前检查。日常只编辑 `skills/fagi/`。先阅读 `SOURCE_OF_TRUTH.md`，修改后检查差异、运行相关测试，在 `CHANGELOG.md` 记录变化，再提交和推送。不要重新解压旧包覆盖工作区。

```bash
git diff
git add skills/fagi CHANGELOG.md
git commit -m "Describe the change"
git push origin main
```

更新器仅从本仓库的 `skills/fagi/` 更新，并沿用原版个人数据保护逻辑。原作者新版本不会自动覆盖个人版本；先对照上游差异再选择合并。需要回退时优先用 `git revert <commit>`，避免覆盖未提交修改。

## 验证

```bash
python3 skills/fagi/tests/test_release.py
python3 skills/fagi/fagi-update/tests/test_sync_skills.py
python3 -m unittest discover -s skills/fagi/fagi-xhs-ecommerce-operator/tests
```

部分功能需要网络、浏览器、表格处理或 OCR 等依赖，具体以各技能说明和脚本为准。本次复制不代表已验证真实平台业务效果。

## 资讯报告库

[检索与使用说明](skills/fagi/references/reports/guide.md) · [资料目录](skills/fagi/references/reports/catalog.md)

[七步研究规范](skills/fagi/references/reports/research.md) · [6,575 页核验索引](skills/fagi/references/reports/audit.md)

[OCR 复核与主题查页](skills/fagi/references/reports/review.md) · `python3 skills/fagi/scripts/reports.py 货盘 --review`

当前为 personal-v12。请上传完整 repository 目录中的项目文件，保留 skills/fagi 下的主入口和全部子技能。不要上传 local-reports 或 private。无需安装数据库或连接原始硬盘。

- [146 篇报告知识笔记](skills/fagi/references/reports/catalog.md)
- [12 个跨报告决策专题](skills/fagi/references/reports/methods.md)

在仓库根目录运行 `python3 skills/fagi/scripts/reports.py 家居 装修 --research`，或直接让 FAGI 结合报告分析。执行 `python3 skills/fagi/tests/test_reports.py` 检查知识库。
