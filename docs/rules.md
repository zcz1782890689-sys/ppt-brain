# 35 条规则逐条说明

级别约定：

- **fail / 不通过**：必须改，`pptbrain ... check` 返回退出码 1。
- **warn / 提醒**：建议改，通常意味着需要人工目检或取舍，不影响退出码 0。
- 未触发 fail / warn 的规则会自动记为 pass。

运行 `pptbrain rules` 可以查看当前已注册规则的简表；规则源码在 `pptbrain/rules/`，每条规则一个函数。

---

## 一、教案规则（`lesson_rules.py`，L01–L08）

输入：`lesson.json`。

| 编号 | 名称 | 检查什么 | 何时 fail / warn |
|---|---|---|---|
| L01 | 学情三点定位 | 已知点、障碍点、发展点是否齐全 | 缺 `known`；障碍点缺「知识层面 / 方法层面 / 思维层面」任一层；发展点缺「知识发展 / 能力发展 / 观念发展」任一层 → fail |
| L02 | 教学目标 ABCD | 行为主体、可观测动词、条件、程度 | 没有目标、目标文本为空、编号重复、以「使学生 / 帮助学生 / 让学生…」开头、没有可观测动词、含「掌握 / 了解 / 理解 / 知道 / 体会 / 感受 / 认识 / 培养 / 提高」等不可观测词、缺 `condition` 或 `degree` → fail；缺 `target` 编号 → warn |
| L03 | 目标—活动—评价对齐 | 每条目标是否都有活动和评价证据 | 某目标没有对应活动或评价 → fail；活动/评价引用了不存在的目标，或同一目标对应多条评价 → warn |
| L04 | 教学难点可溯源 | 难点是否来自学情障碍点 | 缺 `hard` 或缺障碍点 → fail；填写了 `hard_from` 但原句不在障碍点文本中 → fail；未填 `hard_from` 且关键词重合率 < 30% → fail，30%–50% → warn |
| L05 | 教材与课标定位 | 教材宏观位置、课标三层、教材栏目功能 | 缺 `textbook.macro`、`内容要求`、`学业要求`、`教学提示` 任一项；缺 `columns` 或存在空说明 → fail |
| L06 | 情境五特征 | 真实性、驱动性、适切性、连贯性、时效性；素材—知识—难点对齐 | 五特征缺任一项，或缺 `alignment` → fail |
| L07 | 问题链四特征 | 指向性、递进性、启发性、系统性；四类型约束 | 缺问题链、缺问题文本、缺目标或目标不存在、类型不合法、未用「引入性」开篇、有诊断性但未用其收尾、探究性晚于诊断性、缺「递进性」、全部问题都没有 `evidence: true`、实验课缺「探究性」、探究性未含「变量 / 对照」、诊断性未含「反例 / 陷阱」 → fail |
| L08 | 板书设计 | 主板书与副板书 | 缺 `board.main` 或 `board.side` → fail |

> 说明：L02 的 `text` 是目标的行为表现描述，条件与程度分别放在 `condition`、`degree`，这样便于逐项检查；`activities` 与 `evaluations` 用 `target` 字段回指 `goals[].target`。

---

## 二、幻灯片计划规则（`slide_rules.py`，S01–S10）

输入：`slide_plan.json`。

| 编号 | 名称 | 检查什么 | 何时 fail / warn |
|---|---|---|---|
| S01 | 存在封面页 | 计划中是否有 `kind=cover` | 没有任何封面页 → fail |
| S02 | 学练交织 | 每个含 `content` 或 `experiment` 的 `section` 是否有 `exercise` | 该板块无练习页 → fail |
| S03 | 情境回访 | `revisit: true` 的页数 | 少于 3 页 → fail |
| S04 | 证据问题 | 是否有必须拿证据回答的探究/诊断问题 | 不存在同时满足 `evidence=true` 且 `problem_type` 为「探究性 / 诊断性」的页 → fail |
| S05 | 习题证据动作 | 习题页是否有可见证据/评价动作 | 没有 `kind=exercise` 且 `evidence=true` 的页 → fail |
| S06 | 目标覆盖 | 知识/实验/练习页是否标注 `targets` | 非封面/分隔/路线/结束页缺 `targets` → warn |
| S07 | 现象与分析分步 | 同一点击组是否同时给出现象和分析结论 | 同一页的步骤中同时出现现象词（现象 / 结果）和分析词（分析 / 结论 / 本质），且出现在同一个 step 里；或只有 1 个 step 却同时包含两类词 → fail；实验/图片页没有 steps → warn |
| S08 | 答案独立且最后 | 习题页答案是否独立成组、放在最后一次点击 | 没有任何答案组（`group` 以 `_ans` 结尾或 `content` 含「答案」）→ fail；最后一 step 不是答案 → warn |
| S09 | 动画克制 | 是否只声明 Appear 动画 | `anim_kind` 存在且不是 `appear` → fail |
| S10 | 页码连续 | `slide.no` 是否唯一、从 1 连续 | 缺整数页码、页码重复 → fail；不是从 1 连续递增 → warn |

> 说明：S02 按 `section` 分组，所以同一板块里的知识页、实验页和练习页要使用相同的 `section` 名称。S07 只对 `content` 和 `experiment` 页生效，`situation` 页可自由描述现象。

---

## 三、版式规则（`layout_rules.py`，V01–V08）

输入：`slide_plan.json`。封面 / 分隔 / 路线 / 结束页不参与 V01、V02 的字号检查。

| 编号 | 名称 | 检查什么 | 何时 fail / warn |
|---|---|---|---|
| V01 | 标题字号 | `title_pt` | < 24 → fail；24–27 → warn；未声明则不检查 |
| V02 | 正文字号 | `body_pt` | < 12 → fail；12–17 → warn；未声明则不检查 |
| V03 | 字体数量 | `fonts` 去重后的数量 | 超过 2 种 → fail |
| V04 | 强调色数量 | `accent` 的种数 | 大于 1 → fail |
| V05 | 图注邻近 | 有图页是否声明图注紧跟图片 | `has_image=true` 且 `caption_next` 不为 true（封面 / 分隔页除外）→ warn |
| V06 | 一页一个主观点 | 是否出现 `second_title` | 声明了 `second_title` → warn |
| V07 | 单页文字密度 | 标题 + lead + steps 的中文字符数 | 超过 200 字 → warn |
| V08 | 点击次数上限 | 同一页不同 `click` 的数量 | 超过 6 次 → warn |

---

## 四、语言与化学式规则（`language_rules.py`，C01–C02）

输入：`slide_plan.json`（扫描每页的 `title`、`lead`、`subtitle` 和 `steps[].content`；不扫描 `notes`）。

| 编号 | 名称 | 检查什么 | 何时 fail |
|---|---|---|---|
| C01 | 去模板化表达 | 报告腔 / AI 腔禁词 | 命中 `BANNED` 列表任一：值得注意的是、综上所述、总而言之、众所周知、让我们、接下来让我们、赋能、抓手、底层逻辑、闭环、颗粒度、沉浸式体验、有效提升、完美诠释、深度赋能、价值输出、一言以蔽之 |
| C02 | 化学式规范 | 化学式是否使用 Unicode 下标 | 命中 `H2O2`、`FeCl3`、`Cl2`、`CO2`、`O2`、`H2O`、`CaCO3`、`Ca(OH)2`、`SO2`、`SO3`、`NH3`、`N2`、`H2`、`CuCl2`、`Ca(ClO)2`、`CH4` 等普通数字写法，且不在更大数字/字母/括号上下文中 |

> 说明：C02 是提示性检查，不替代人工核对；配合物、离子、反应条件和未收录物质请自行检查。

---

## 五、成品课件规则（`deck_rules.py`，D01–D07）

输入：真实 `.pptx`（通过 `python-pptx` 读取）；其中 D01–D04 需要同时提供 `--plan` 才会做计划比对，D05–D07 仅需 `.pptx`。

| 编号 | 名称 | 检查什么 | 何时 fail / warn |
|---|---|---|---|
| D01 | 文件可读与页数一致 | 文件能否正常打开；有 plan 时页数是否一致 | 无法打开，或计划页数 ≠ 成品页数 → fail |
| D02 | 标题上下一致 | 计划标题是否出现在对应成品页 | 计划标题文本（去除空白和标点差异后）不在对应页全文 → fail |
| D03 | 分步关键信息落地 | 计划步骤里的关键数字 / 已知化学式是否在成品页出现 | 某一步包含数字或 `FORMULA_TRAPS` 的 Unicode 写法，但这些 token 在该页一个都没出现 → fail |
| D04 | 多步页有登场动画 | 多步页面是否注入 timing 动画 | 某页步骤数 > 1 且不同 `click` 数 > 1，但该页没有 `<p:timing>` → fail |
| D05 | 形状不越界 | 形状边界是否在画布范围内（2000 EMU 误差） | 越界 → warn（需目检是否有意出血） |
| D06 | 无空白页 | 每页是否至少有文字或图片 | 无文字且无图片 → fail |
| D07 | 成品语言与化学式 | 成品全文是否命中禁词或普通数字化学式 | 命中 → fail |

> 说明：D02 是「包含」判断而不是「相等」判断；D03 只要求该 step 的 token 至少有一个出现在页面上，用于防止「计划写了、页面没写」。D04 检查的是页面存在 timing 节点，不保证 PowerPoint / WPS 一定能按预期播放，交付前仍需人工点击检查。

---

## 新增一条规则

在对应模块（例如 `slide_rules.py`）里加一个函数即可，注册器会自动把它加入 `specs()`、CLI 报告与测试发现：

```python
from .base import RuleContext, rule
from ..report import Report


@rule("S11", "示例规则", "plan", "一句话说明这条规则检查什么")
def check_example(ctx: RuleContext, report: Report) -> None:
    for s in (ctx.plan or {}).get("slides", []):
        if s.get("your_flag"):
            report.fail("S11", "这里写问题描述", "这里写怎么改", slide=s.get("no"))
            # 或 report.warn("S11", "...", "...", slide=s.get("no"))
```

规则函数只负责调用 `report.fail` / `report.warn`；没有触发时 `run_rules` 自动补一条 pass。
