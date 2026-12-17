# 本地装配数据格式

沿用 `scripts/export_xlsx.py` 的字段：

- `meta`：`industry/category/pain_points/stage/month/brand_name/ip_name`，补充 `previous_month/supplementary` 保存上月依据和最终补充信息。
- `strategy`：`[{dim, ip_value, brand_value}]`，保留原有全部策略维度和账号简介参考。
- `ip_content_types`、`brand_content_types`：各 5 条 `{type,pct,desc,example}`。`pct` 为百分数 `40` 或 `"40%"`，不是小数 `0.4`。
- `ip_topics`：12 条 `{seq,week,type,title,core,visual,linkage}`。
- `brand_topics`：12 条 `{seq,week,type,title,core,visual,cta}`。
- `linkage`：`{core_idea,items:[{dim,ip_action,brand_action}]}`。
- `cta_strategy`：`[{stage,ip_cta,brand_cta}]`。
- `checklist`：`[{item,done}]`，只有实际完成的语义检查才写 `done:true`。

完整 Markdown 所需的新增字段（避免导出时遗漏原模板内容）：

- `stage_rhythm`：三阶段节奏的完整 Markdown，或 `[{stage,action}]`。
- `month_echo`：跨月呼应、系列延续、深化方向、阶段升级、下月预告的完整 Markdown；首次规划如实说明无上月数据。
- `search_keywords`：至少 15 个实际行业搜索词的字符串数组，用于检测标题及内容核心中的文字覆盖。文字覆盖不等于搜索量或语义有效性。
- `next_month`：下月使用提示。
- `summary`：一句话总结。

```bash
python3 scripts/render_report.py strategy_data.json 报告.md --xlsx 策略.xlsx
```

无 `--xlsx` 时只生成 Markdown；兼容原独立 Excel 命令。新增字段写入完整 Markdown，Excel 保留原有 6 个 Sheet 结构。策略 JSON 是交付的共同来源，不要分别改两份表造成内容分叉。脚本不推导选题、不调用模型。

## 买点信息的保存

不增加必填 JSON 字段：`strategy` 增加 `dim: "买点分析"`，两个账号值使用可读文本保存品类、人群、场景、价值、证据状态、限制及反馈；各选题 `core` 写买点编号及对应分析，不只写编号。`visual` 对应支撑材料，`cta/linkage` 对应真实目标，纯审美可写“纯审美展示，无转化引导”。`checklist` 追加实际完成的买点语义检查。原结构校验不会验证买点推理，脚本通过后仍需人工语义检查。

## 1.2.0 双号分析与直播社群

旧数据只用于复盘。正式导出前补齐以下字段，缺项先追问，不猜测。

- meta 新增 role（创作者、商家、品牌方，可兼任）、creator_age（本人确认的岁数或区间）、audience（具体消费者与决策场景）、account_status（两号、认证及直播和群权限）。上述信息只写内部策划报告。
- strategy 保留原项，以下 dim 必填，每项分别填写 ip_value 与 brand_value。使用「角色与年龄依据」「目标人群与定位」「价值偏好」「决策旅程」「传播路径」「选品与测试」「买点分析」「视觉规范」「直播分工」「社群分工」。按方法文档作具体判断。
- 每条 core 包含买点编号、任务、依据与传播目标。visual 按「主体：…；构图：…；光色：…；证据：…」写可拍方案，证据可为具体可见的审美细节。linkage.items 至少两组对应题号。
- live_plan 与 community_plan 均为对象数组，各行统一使用 week（周次或相对时段）、owner（负责人及账号）、topic（主题与对象）、action（具体脚本、画面或群话术）、followup（承接题号及后续动作）、metric（观察指标与时窗）。直播按场次和分段逐行填，社群按栏目与周次逐行填。筹备或明确停用时如实标注。两表接在 Markdown 板块 1 和 Excel 第 5 张表，保留 6 张表。
- checklist 加入角色及年龄依据、两号差异、理论取舍、选题画面一致性、直播脚本、社群日历及隐私检查。无成片时不得勾选成片验收。
