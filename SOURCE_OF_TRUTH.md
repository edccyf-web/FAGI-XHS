# 数据与文件真源

- 技能唯一编辑真源：`skills/fagi/`，保留上游嵌套布局。
- 个人远端：`https://github.com/edccyf-web/FAGI-XHS`，分支 `main`。
- 原作者来源：`https://github.com/KcwStudio/FAGI`；初始版本来源提交：`690c88dbe0fe08ceb13087402d9dcba1286ef7be`。
- 原始压缩包和展开快照单独保留在本地交付目录，不参与技能更新。
- 初始版本的原作者 README 提到 1.4.0，包内主入口 package.json 为 1.3.0；保留原值，个人仓库版本独立记录在 CHANGELOG.md。
- 当前本地版本为 personal-v14（主入口 1.15.0，视觉设计师 3.0.0）。原创版式示意为视觉设计师目录中的 layout-atlas.png。视觉设计师的公开审美方向和方法分别在 skills/fagi/fagi-xhs-visual-designer/ 下的 directions.json 与 methods.json。personal-v6（主入口 1.7.0），在 personal-v5 基础上接入共享资讯报告库。personal-v5（主入口 1.6.0），新增闭环电商运营专家 `skills/fagi/fagi-xhs-ecommerce-operator/`，沿用 personal-v3 的热词库，基于 personal-v2，合入桌面 fagi 目录的 1.5.1 版本，未提供对应提交号。双号策略改编自用户提供的《小红书账号运营：内容高效营销4部曲》，方法和理论出处见双账号技能的 references/strategy-method.md。各技能版本以各自的 package.json 为准。更新器保留个人仓库配置。
- 关键词研究员的历史热词表为 `skills/fagi/fagi-xhs-keyword-planner/references/top-search-2025-01.csv`。原包 `小红书全品类TOP搜索热词 2025.01.zip` 的 SHA-256 为 `fbcf738f6a11fee655dd7847d83a02ac4c39fb0065715206263b6d06dcd71d0b`。

- 共享资讯报告库来自《资讯报告.zip》和《小红书种草学》（R134 至 R146）。报告名、原件 SHA-256 和编号以 `skills/fagi/references/reports/catalog.json` 为准。文件页序从 1 开始。
- 原件按编号放在本地 `local-reports/`。提取文本在 `skills/fagi/references/reports/private/`，两处均由 Git 忽略。仓库包含页关键词、目录、检索脚本及使用方法。R030 复用已核对一致的关键词研究员历史词表。
- 可分发的报告知识以 `skills/fagi/references/reports/cards/` 内的 146 篇 Markdown 笔记和 `methods.md` 为准。全部技能共用。研究按同目录 research.md 执行。pages/ 与 page-audit.json.gz 是页级线索，重要判断回查原页。安装不依赖原件。
