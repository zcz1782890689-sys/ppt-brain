# 数据格式说明

本仓库使用两份 JSON 作为输入：

1. `lesson.json`：教学设计 / 教案的结构化表达，给 L01–L08 检查；
2. `slide_plan.json`：课件的分步计划，给 S / V / C 规则检查，也可由 `pptbrain build` 生成 `.pptx`。

完整可运行示例见 `examples/` 下的三个目录。本文只列出字段含义与约束。

---

## 一、`lesson.json`

```json
{
  "topic": "化学反应的速率",
  "subject": "高中化学",
  "kind": "experiment",
  "learning_points": {
    "known": ["..."],
    "obstacle": {"知识层面": "...", "方法层面": "...", "思维层面": "..."},
    "develop": {"知识发展": "...", "能力发展": "...", "观念发展": "..."}
  },
  "goals": [
    {"target": "T1", "text": "...", "condition": "...", "degree": "..."}
  ],
  "hard": "...",
  "hard_from": "难点对应的障碍点原句",
  "activities": [{"target": "T1", "name": "..."}],
  "evaluations": [{"target": "T1", "evidence": "..."}],
  "textbook": {
    "macro": "册次 + 章节 + 课时",
    "layers": {"内容要求": "...", "学业要求": "...", "教学提示": "..."},
    "columns": {"实验": "...", "思考与讨论": "..."}
  },
  "situation": {
    "text": "...",
    "features": {
      "真实性": "...", "驱动性": "...", "适切性": "...", "连贯性": "...", "时效性": "..."
    },
    "alignment": ["素材要素 → 知识点 → 难点"]
  },
  "problem_chain": [
    {"q": "...", "type": "引入性", "target": "T1", "evidence": false}
  ],
  "board": {"main": ["..."], "side": ["..."]}
}
```

### 字段与规则对应

| 字段 | 类型 | 说明 | 相关规则 |
|---|---|---|---|
| `topic` | string | 课题名；只用于报告标题，不参与校验 | — |
| `subject` | string | 学段 / 学科，例如「高中化学」 | — |
| `kind` | string | 课型；设为 `experiment` 时问题链必须包含「探究性」 | L07 |
| `learning_points.known` | string[] | 已知点：生活经验、知识基础、技能起点 | L01 |
| `learning_points.obstacle` | object | 必须含 `知识层面`、`方法层面`、`思维层面` 三个非空字符串 | L01, L04 |
| `learning_points.develop` | object | 必须含 `知识发展`、`能力发展`、`观念发展` 三个非空字符串 | L01 |
| `goals[].target` | string | 目标编号，例如 `T1`；唯一，供活动、评价、问题链回指 | L02, L03, L07 |
| `goals[].text` | string | 行为表现描述；须含可观测动词，不能以「使学生」等开头，不能含不可观测词 | L02 |
| `goals[].condition` | string | 行为条件：在什么任务 / 证据下完成 | L02 |
| `goals[].degree` | string | 行为程度：准确率、数量或质量标准 | L02 |
| `hard` | string | 教学难点 | L04 |
| `hard_from`（可选） | string \| string[] | 难点来源于障碍点中的原句；填写后会逐句检查是否出现在障碍点文本中 | L04 |
| `activities[]` | object[] | 每项含 `target` 和活动说明 `name`；`target` 必须指向已有目标 | L03 |
| `evaluations[]` | object[] | 每项含 `target` 和可见证据 `evidence`；也可写作 `evals` | L03 |
| `textbook.macro` | string | 教材宏观位置：册次、章节、课时 | L05 |
| `textbook.layers` | object | 必须含 `内容要求`、`学业要求`、`教学提示` | L05 |
| `textbook.columns` | object | 教材栏目名 → 该栏目在本课中的教学功能，值不能为空 | L05 |
| `situation.text`（可选） | string | 情境描述；不参与规则判断，供人阅读 | — |
| `situation.features` | object | 必须含 `真实性`、`驱动性`、`适切性`、`连贯性`、`时效性` | L06 |
| `situation.alignment` | string[] | 素材要素—知识点—难点对齐句，至少 1 条 | L06 |
| `problem_chain[]` | object[] | 每项含 `q`、`type`、`target`、`evidence`；`type` 只能取 `引入性 / 递进性 / 探究性 / 诊断性` | L07 |
| `board.main` | string[] | 主板书条目 | L08 |
| `board.side` | string[] | 副板书条目（学生生成、易错点、数据记录等） | L08 |

### 问题链排序约束

- 第一条必须是 `引入性`；
- 如果出现 `诊断性`，最后一条必须是 `诊断性`；
- 如果同时有 `探究性` 与 `诊断性`，`探究性` 必须先于 `诊断性`；
- 至少有一条 `递进性`；
- 至少一条 `evidence: true`；
- `kind=experiment` 时至少有一条 `探究性`；
- `探究性` 的问题文本必须出现「变量」或「对照」；
- `诊断性` 的问题文本必须出现「反例」或「陷阱」。

---

## 二、`slide_plan.json`

```json
{
  "topic": "化学反应的速率",
  "subject": "高中化学",
  "profile": "chemistry-highschool",
  "slides": [
    {
      "no": 1,
      "kind": "cover",
      "section": "",
      "title": "化学反应的速率",
      "subtitle": "第一课时 · 从气泡快慢到证据推理",
      "meta": ["人教版 必修第二册 第六章", "核心概念：反应快慢的定量表达"],
      "targets": [],
      "steps": []
    },
    {
      "no": 2,
      "kind": "content",
      "section": "探究与建构",
      "title": "怎样用数学语言描述“快慢”？",
      "lead": "化学反应速率用单位时间内反应物或生成物浓度的变化表示。",
      "steps": [
        {"click": 1, "group": "definition", "content": "定义：v = Δc / Δt"},
        {"click": 2, "group": "meaning", "content": "理解：Δc 取浓度变化的绝对值"}
      ],
      "targets": ["T1"],
      "revisit": true,
      "evidence": false,
      "title_pt": 30,
      "body_pt": 20,
      "fonts": ["微软雅黑", "Georgia"],
      "accent": 1,
      "has_image": false,
      "caption_next": false,
      "anim_kind": "appear",
      "notes": "讲解放备注里"
    }
  ]
}
```

### 页面字段

| 字段 | 类型 | 说明 | 相关规则 / 生成器 |
|---|---|---|---|
| `topic` / `subject` | string | 课题与学段；用于封面、页脚与报告标题 | builder |
| `profile` | string | 预留的风格标识；当前 builder 未使用 | — |
| `slides[].no` | int | 页码，从 1 连续递增且唯一 | S10 |
| `slides[].kind` | string | `cover / situation / experiment / content / exercise / summary / divider / ending / roadmap`；`content`、`experiment` 会触发学练交织与分步检查 | S01–S09, builder |
| `slides[].section` | string | 板块名；同一个 `section` 里有 `content`/`experiment` 就必须有 `exercise` | S02 |
| `slides[].title` | string | 页面标题；成品页必须包含（D02） | D02, builder |
| `slides[].subtitle` | string | 副标题；用于封面 / 分隔 / 结束页 | builder |
| `slides[].lead` | string | 标题下方的引导语，最多一行；builder 渲染为提示条 | builder, V07 |
| `slides[].meta` | string[] | 封面关键词，最多取前 3 条 | builder |
| `slides[].targets` | string[] | 本页对应的目标编号 | S06 |
| `slides[].steps` | object[] | 分步点击内容，见下节 | S07, S08, V07, V08, D03, D04, builder |
| `slides[].revisit` | bool | 本页是否回访情境；全课至少 3 页为 true | S03 |
| `slides[].evidence` | bool | 本页是否需要证据回答 / 是否有证据动作 | S04, S05 |
| `slides[].problem_type` | string | `引入性 / 递进性 / 探究性 / 诊断性`；与 `evidence=true` 一起用于 S04 | S04 |
| `slides[].title_pt` | number | 标题字号（pt） | V01 |
| `slides[].body_pt` | number | 正文字号（pt） | V02 |
| `slides[].fonts` | string[] | 本页字体列表，去重后不超过 2 种 | V03 |
| `slides[].accent` | int | 本页装饰性强调色数量，不超过 1 | V04 |
| `slides[].has_image` | bool | 本页是否有图 | V05 |
| `slides[].caption_next` | bool | 图注是否紧跟图片 | V05 |
| `slides[].second_title` | string | 若填写，表示本页出现第二个并列主观点 | V06 |
| `slides[].anim_kind` | string | 只能为 `appear` 或省略 | S09 |
| `slides[].notes` | string | 讲稿 / 备注；builder 写入演讲者备注，不参与语言扫描 | builder |

### `steps[]` 字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `click` | int | 第几次点击出现；同一个 `click` 的多个 step 属于同一点击组。`0` 表示静态展示 |
| `group` | string | 组名；答案组必须以 `_ans` 结尾，例如 `q1_ans` |
| `content` | string | 屏幕文字；建议短句 + 关键词，不要把讲稿整段放上去 |

约束与约定：

- **现象 / 分析分步（S07）**：同一 step 不能同时出现现象词（现象、结果）和分析词（分析、结论、本质）。推荐拆成 `现象 → 分析 → 证据 → 结论` 四个 click。
- **答案独立且最后（S08）**：习题页的答案必须放在独立的 `_ans` 组，且页面最后一个 step 是答案（多道题时按「题目 → 答案 → 下一题 → 答案」排列）。
- **点击预算（V08）**：同一页不同 `click` 超过 6 次会提示合并；超过时建议拆页。
- **builder 的动画规则**：如果一个页面中不同 `click` 的数量 > 1，builder 才会给该页注入 `<p:timing>`；整页只有一个 click 组时，所有内容静态出现。每个 step 的卡片、序号圆、文字被命名为 `a{click}_{group}_{i}_*`，同组一起出现。
- **builder 的答案样式**：`group` 以 `_ans` 结尾或 `content` 以「答案」开头时，卡片渲染为浅金底 + 金色描边 + 「答」圆标。
- **`click=0` 的步骤**：builder 会静态渲染，不参与动画。

---

## 三、builder 的版式约定

| 项目 | 值 |
|---|---|
| 画布 | 16:9，13.333 in × 7.5 in |
| 主色 | 墨绿 `#163A34`、金 `#C6A15B`、米白 `#F7F4EC`、纸白 `#FFFDF8`、墨 `#1E2A26` |
| 字体 | 中文「微软雅黑」，英文 / 页码 Georgia；无字体文件依赖 |
| 支持的 kind | `cover`、`divider`、`ending` 为专用版式；其余 kind 走通用内容版式（标题 + lead 提示条 + 步骤卡片） |
| 封面标题字号 | 按标题长度自动选 36.5 / 33 / 30 pt |
| 步骤卡片 | 最多 6 步时自动压缩高度；超过 6 步请先按 V08 拆页 |

---

## 四、最小可用流程

```bash
# 写 lesson.json 和 slide_plan.json 后
pptbrain lesson check lesson.json
pptbrain plan check slide_plan.json
pptbrain build slide_plan.json -o demo.pptx
pptbrain deck check demo.pptx --plan slide_plan.json
```

四个命令都返回 0，且 `deck check` 无 warn，即可进入课堂前的最后人工目检。
