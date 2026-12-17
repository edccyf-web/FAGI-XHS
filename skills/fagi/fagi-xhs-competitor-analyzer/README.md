# 小红书竞品分析师 1.6.0

接收 1–3 个小红书主页链接或截图，输出行业赛道、粉丝数据、爆文数据、爆款逻辑、可借鉴内容点和选题机会六维报告，报告首页用同一张竞品分析表呈现六维结论。选题机会沿用前期对话中确认的能力与素材，给出可从竞品样本缺口切入的具体选题、制作依据和首发验证方式。

## 在 WorkBuddy 使用

在桌面版的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择独立 ZIP。已有同名旧版时，在新对话使用新版并确认选中的版本。可发送「用竞品分析师看这两个账号，我做荒野旅拍，这次想学获客」，附上主页链接。只有截图也能开始。

默认每账号最多取 12 篇样本、核验榜内最多 3 篇详情。明确要求 TOP10 或深度分析时，最多取 30 篇样本、核验 10 篇详情。遇到小红书登录提示，在 Skill 打开的可见浏览器里登录。同一浏览器配置可以复用登录状态，平台会话过期时需重新登录。

## 本地响应监听（可选）

宿主已经能在可见浏览器里监听页面响应时，直接用宿主工具。宿主只支持 DOM 也能运行。若要启用包内 Playwright 采集器，需在带图形桌面、允许本地脚本运行的环境准备 Node.js 18+，并在 Skill 解压目录一次性运行以下命令。浏览器保持可见，专用配置保存在本机的 `~/.fagi/xiaohongshu-browser`。

```sh
npm install --no-save --package-lock=false playwright
npx playwright install chromium
```

使用方式、登录续跑和数据边界见 [浏览器采集](references/browser-collection.md)。有关官方入口，见 [WorkBuddy 技能导入](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 和 [右侧浏览器面板](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Right-Sidebar)。

## 离线检查

在 Skill 目录运行 `python3 tests/run_offline_checks.py`。其中的截图和报告使用虚构资料。安装 Playwright 后运行 `node tests/browser-smoke.cjs`，可用模拟页面检查可见登录、会话复用和响应归属。另见 `tests/acceptance-cases.md`，其中列出宿主端验证条件。
