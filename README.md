# ppt-brain

面向化学师范生和中学化学教师的**教学设计 + 课件校验工具**：把「学情—目标—活动—评价—情境—问题链—板书」和「PPT 分步呈现、版式、语言、成品动画」拆成可执行的规则，在进教室前先把问题抓出来。

它不替老师写课，也不替老师做审美判断；它只检查那些**能明确说对错、而且上课时真的会翻车**的地方。

## 解决什么问题

用 AI 或模板快速生成教案、课件时，常见的问题不是「没内容」，而是：

- 教学目标写了「理解」「掌握」，无法观察、无法评价；
- 教学目标、活动、评价各说各话，没有一一对应；
- 情境只在导入出现一次，后面再也不回访；
- 问题链全是「是不是」「对不对」，缺少必须拿证据回答的追问；
- 课件把现象、分析、结论、答案一次性投在屏幕上，学生没有思考时间；
- 练习题答案跟题目同时出现，或者答案不在最后一次点击；
- 一页塞进两个主观点，字号太小，字体超过 2 种，强调色超过 1 种；
- 化学式写成 `H2O`、`CO2`，投影上看起来像普通数字；
- 计划里的标题、关键数字和化学式，成品 PPT 里根本没落地；
- 多步页面只有静态内容，没有逐次点击出现的 timing 动画；
- 形状越出画布、出现空白页、深色页页脚看不清。

`ppt-brain` 把这些问题拆成 **35 条规则**，覆盖 **教案 JSON → 幻灯片计划 JSON → 成品 `.pptx`** 三个环节，并附带一个不依赖图片素材的可编辑示例课件生成器。

## 核心能力

1. **教学设计校验（L01–L08）**
   学情三点（已知 / 障碍 / 发展）、ABCD 教学目标、目标—活动—评价对齐、难点可溯源、教材与课标定位、情境五特征、问题链四特征与四类型、主副板书。

2. **幻灯片计划校验（S01–S10、V01–V08、C01–C02）**
   封面、学练交织、情境回访 ≥3 次、证据问题、习题证据动作、目标覆盖、现象与分析分步、答案独立且最后、Appear 动画约束、页码连续；标题/正文字号、字体数、强调色数、图注邻近、单页焦点、文字密度、点击次数上限；报告腔/AI 腔禁词、化学式 Unicode 下标。

3. **成品 `.pptx` 校验（D01–D07，基于 python-pptx）**
   文件可读与页数一致、计划标题出现在成品、分步关键数字/化学式落地、多步页存在 timing 动画、形状不越界、无空白页、成品全文禁词与化学式扫描。

4. **可选的可编辑课件生成器**
   读取 `slide_plan.json`，输出 16:9 的可编辑 `.pptx`：原生形状、原生文本框、每步独立点击组，并注入 PowerPoint 的 Appear 动画。适合作为「结构校验 + 快速出可改底稿」的起点，不追求替代专业设计。

## 快速开始

环境：Python 3.10+，唯一运行依赖 `python-pptx>=1.0`。

```bash
pip install -e .

# 查看全部规则
pptbrain rules

# 1) 校验教案 JSON
pptbrain lesson check examples/01_reaction_rate/lesson.json

# 2) 校验幻灯片计划 JSON
pptbrain plan check examples/01_reaction_rate/slide_plan.json

# 3) 由计划生成可编辑 PPTX
pptbrain build examples/01_reaction_rate/slide_plan.json -o /tmp/demo.pptx

# 4) 用 python-pptx 核对成品
pptbrain deck check /tmp/demo.pptx --plan examples/01_reaction_rate/slide_plan.json

# 只显示警告和不通过项
pptbrain plan check examples/01_reaction_rate/slide_plan.json --brief

# 输出 JSON（方便接 CI 或别的脚本）
pptbrain deck check /tmp/demo.pptx --plan examples/01_reaction_rate/slide_plan.json --json

# 运行回归测试
python -m unittest discover -s tests -v
```

退出码：`0` 表示没有不通过项（可以有警告），`1` 表示存在不通过项（或文件无法读取）。

## 三个示例课件

仓库自带三套完整示例，每套都包含 `lesson.json`、`slide_plan.json` 和由 builder 生成的 `.pptx`；三套示例均通过全部规则（8 条教案规则 + 20 条计划/版式/语言规则 + 7 条成品规则）。

| 示例 | 学段 / 主题 | 设计看点 | 预览 |
|---|---|---|---|
| `examples/01_reaction_rate/` | 高中 · 化学反应的速率 | 双氧水情境；现象—分析—证据—结论分步；变量控制与对照实验；反例诊断 | `docs/previews/01_reaction_rate.jpg` |
| `examples/02_ethanol_acetic_acid/` | 高中 · 乙醇与乙酸 | 料酒 / 食醋生活情境；羟基与羧基对比；酯化反应断键；三题诊断练习 | `docs/previews/02_ethanol_acetic_acid.jpg` |
| `examples/03_co2_properties/` | 初中 · 二氧化碳的性质与用途 | 灭火器 / 汽水情境；倾倒蜡烛实验；石蕊变色对照；石灰水检验 | `docs/previews/03_co2_properties.jpg` |

示例说明见 [`examples/README.md`](examples/README.md)。

## 仓库结构

```text
ppt-brain/
├── README.md
├── LICENSE                     # MIT
├── pyproject.toml
├── pptbrain/
│   ├── cli.py                  # 命令行入口
│   ├── report.py               # 体检报告与 JSON 输出
│   ├── deck.py                 # python-pptx 成品结构审计
│   ├── builder.py              # 16:9 可编辑课件生成 + Appear 动画注入
│   └── rules/
│       ├── base.py             # 规则注册器与上下文
│       ├── lesson_rules.py     # L01–L08
│       ├── slide_rules.py      # S01–S10
│       ├── layout_rules.py     # V01–V08
│       ├── language_rules.py   # C01–C02
│       └── deck_rules.py       # D01–D07
├── examples/
│   ├── README.md
│   ├── 01_reaction_rate/
│   ├── 02_ethanol_acetic_acid/
│   └── 03_co2_properties/
├── docs/
│   ├── rules.md                # 35 条规则逐条说明
│   ├── schemas.md              # lesson.json / slide_plan.json 字段说明
│   ├── backgrounds.md          # 背景图版权处理说明
│   └── previews/               # 示例课件渲染缩略图
└── tests/
    ├── test_rules.py
    └── test_examples.py
```

## 关于 21 张背景图库：不随仓库分发

`ppt-brain` 原生态里曾整理过 21 张化学教学 PPT 背景图（`bg01–bg21`）。这次**一张都没有放进 GitHub 仓库**，原因如下：

- 背景图清单 `manifest.json` 只记录了文件名、视觉属性（roles / tone / text_zone / accent）和整理者，没有 `license`、`copyright`、`source`、`author` 或授权范围字段；
- 其中 20 张原图为用户上传的 webp，无法从仓库内材料追溯到原始作者与许可；其中 `bg08`、`bg18` 原图带水印；
- 在版权与授权链无法确认的情况下，按「没把握就别放图」处理：**不打包、不复制、不在示例中嵌入任何一张背景图，也不把加工后的 jpg 当作可自由分发的素材**。

本仓库实际包含的图片只有 `docs/previews/` 下 3 张示例课件渲染缩略图，它们由本仓库代码生成的纯色块、线条和文字渲染而来，不含任何第三方图片。背景图库的完整核查记录与后续合规接入建议见 [`docs/backgrounds.md`](docs/backgrounds.md)。

## 规则设计原则

- **只检查可执行、可解释的规则**：每条规则有编号、级别（fail / warn / pass）和修改提示；不把「好不好看」伪装成客观判断。
- **先结构，后成品**：先查教案与计划，再查 `.pptx` 实际内容；计划里写了但成品没落地，会被 D02–D04 抓出来。
- **分步优先**：教案层面看问题链是否递进，课件层面看现象、分析、结论、答案是否分开点击出现。
- **不依赖模板库**：示例生成器只用 `python-pptx` 原生形状和文字，不依赖外部图片、字体文件或第三方模板；默认字体为「微软雅黑」（Windows 常见），Linux 下会回退到系统可用字体。
- **可扩展**：新增一条规则只需在对应模块加一个 `@rule(...)` 函数，自动进入 CLI、报告和测试。

## 已知边界

- 规则是启发式检查，**不能替代教师对学情与学科理解的判断**；例如「难点是否真的难」「问题是否有启发性」仍需要人来把关。
- 规则只读 JSON 和 `.pptx` 中显式声明的内容；备注页文字不参与语言/化学式扫描，图片内容不参与 OCR。
- 生成器输出的是「结构正确、可继续编辑」的底稿，不是视觉设计成品；需要精修时请在 PowerPoint / WPS 中继续调整。
- Appear 动画通过注入 `<p:timing>` 实现；不同版本的 PowerPoint / WPS / LibreOffice 对 timing 的渲染可能有差异，交付前请在目标软件中逐页点击检查。
- 化学式检查采用常见物质映射 + Unicode 下标提示，不覆盖所有配合物、离子和反应条件；未收录的写法请人工复核。
- 本仓库从个人教学工具链中抽离而来，示例中的课标表述与教材定位为**示例性写法**，正式提交或参赛前请以教材、课标原文和学校要求为准。

## 许可证

[MIT](LICENSE) © 2026 张昌正
