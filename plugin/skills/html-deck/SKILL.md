---
name: html-deck
description: 使用 html-deck 制作、修改、自检和导出单文件离线 HTML 幻灯片（PPT / Slides）与口播讲稿（讲稿.md）、PDF/PNG。适用于课堂展示、通识汇报、组会进度复盘、论文精读、开题与结题答辩、技术方案演示等场景；内置 Swiss-Engineering 编辑式视觉预设、1280×720 定画布、双窗口同步演讲者实时提词视图（按 N）、构建期离线 KaTeX 数学公式与无头浏览器+PDF 强制自检。当用户要求做 PPT、幻灯片、课堂展示、组会汇报、slides 或演示讲稿（且未显式指定 .pptx / Google Slides / 飞书幻灯片）时激活。
---

# HTML Deck 演示与讲稿制作指南（v0.3.0）

`html-deck` 是一套零外部运行时依赖的单文件 HTML 演示引擎（源码仓库：<https://github.com/xiaohongrsx/html-deck>，通过 `npm link` 注册全局命令 `html-deck`）。一份 `content.mjs`（搭配可选 `theme.css`）同时编译出：
1. **`index.html`**：离线自包含单文件网页（图片、图标、KaTeX 数学字体全部 base64 内联，严格 `CSP: default-src 'none'`），按 **`N`** 弹出双窗口双向同步演讲者提词视图，按 **`O`** 开目录，按 **`B`** 黑屏，点击 `.zoomable` 图容器静默整屏放大。
2. **`讲稿.md`**：可直接打印试讲的完整口播稿，自动汇总讲述逻辑表、逐页时长与累计时间区间、过渡句与本页出处。
3. **`export/slides.pdf` & `export/slide-*.png`**：16:9 矢量 PDF 与默认 2 倍超采样（`2560×1440`）高清 PNG。

> **配套参考（按需读取）**：
> - Swiss-Engineering 主题起步模板（含教室投影字号下限与引擎避坑守卫）：[`references/swiss-theme.css`](references/swiss-theme.css)
> - 视觉色阶、同源 Matplotlib 规范、Mode A/B 双模绘图法与 5 项引擎避坑手册：[`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md)

---

## 1. 标准工作流与子智能体分工

为了保证叙事质量并避免长篇 `content.mjs` 撑爆主对话上下文，遵循两阶段工作流：

1. **阶段一：受众定位、材料提炼与大纲对齐（主智能体）**
   - 先判断**受众类型与场景**：是熟悉背景的**组会 / 进度复盘**，还是没读过报告的**课堂展示 / 通识汇报 / 跨专业答辩**（这直接决定第 2 页开场结构与术语解释深度，见 §6.1–§6.2）。
   - 阅读用户的论文、实验日志、代码或笔记，核实核心定量指标、控制变量协议与图表素材。
   - 规划 `stages`（3–5 个顶栏环节）与 `logic`（讲述逻辑递进表：哪几页建立什么认知、给下一段留下什么问题）。
   - 若需求开放（未定页数/时长/受众），先用简短大纲确认；若用户已明确指令（「直接做成 14 页课堂汇报 PPT」），直接进入阶段二。
2. **阶段二：撰写、构建与零溢出闭环验收（推荐委派 `deck-author` 子智能体）**
   - **整套新建或大改（≥ 5 页）**：使用 `invoke_subagent` 调用 `TypeName: "deck-author"`，传入目标目录、受众场景、确认的大纲、真实定量数据/公式/图片路径与目标时长，让子智能体在独立上下文中复制/适配 [`references/swiss-theme.css`](references/swiss-theme.css)、撰写 `content.mjs` 并完成多轮版心、讲者视图与 PDF 闭环验收。
   - **局部小改（1–4 页微调、修某页溢出、导出 PDF/PNG）**：主智能体直接修改 `content.mjs` / `theme.css` 并按 §7 跑完验收即可。

---

## 2. CLI 命令速查

通过 `html-deck` 仓库根目录执行 `npm link` 注册全局命令 `html-deck`（若 PATH 未刷新或未链接，回退执行 `node "<html-deck 仓库路径>/cli.mjs" <子命令>`）：

```bash
html-deck new <目录> --title "汇报标题"     # 初始化 content.mjs + theme.css + images/
html-deck build <目录>                      # 构建 → index.html + 讲稿.md（加 --open 自动开浏览器）
html-deck check <目录> --shots              # 逐页测量 1280×720 溢出px 与底边余量px，并截图到 .preview/
html-deck check <目录> --shots --sync --pdf # 交付必跑完整门禁：版心 + 讲者双窗口同步 + 讲者截图 + PDF 页数核对
html-deck export <目录> --pdf               # 导出矢量 PDF → <目录>/export/slides.pdf
html-deck export <目录> --png --scale 2     # 导出每页 2560×1440 PNG → <目录>/export/slide-01.png ...
```

> **铁律**：`index.html` 和 `讲稿.md` 是编译产物，**严禁手改**；所有修改都在 `content.mjs` 与 `theme.css` 中进行。每次重跑 `--shots` 前先清空 `<目录>/.preview/*.png`，防止改名后的旧截图残留干扰视觉巡检。

---

## 3. `content.mjs` 数据契约

`src/build.mjs` 在构建期执行强校验，任一必填项缺失或越界会直接抛错拒绝产出半成品：

```js
export const meta = {
  title: "主标题",
  subtitle: "一句话说明要回答的问题与核心方法",
  prepared: "2026-12",
};

// 顶部导轨环节名；slide.stage 用下标 0..stages.length-1 引用，封面/结语/参考文献页设为 null
export const stages = ["背景与建模", "算法机制", "实验验证", "总结与核验"];

// 强烈建议填写：生成到 讲稿.md 开头的「讲述逻辑」递进表
export const logic = [
  {range: "1–3", gained: "明确问题痛点、核心概念定义与离散模型标尺", open: "不同策略的决策机制为何差异悬殊"},
  {range: "4–6", gained: "讲清基线失配根因与所提方法的输入→输出闭环", open: "在受控对比实验中定量差距与失效边界在哪"},
];

export const slides = ({code, image, math}) => [
  {
    id: "cover",                  // 【必填】唯一语义锚点（生成 #slide-cover），严禁用 p1/p2 页码命名
    short: "封面",                 // 【推荐】底部工具栏短标题
    kind: "cover",                // 【可选】封面与极简收尾页设为 "cover"，跳过常规页眉导轨与 h2 下划线
    role: "main",                 // 【可选】"main"（默认主线）| "detail"（案例/附录）| "reference"（参考文献）
    stage: null,                  // 【可选】环节下标（整数）或 null
    heading: "一句话判断标题",     // 【必填】进目录、讲者视图与普通页 h2
    seconds: 30,                  // 【必填】正整数，本页计划讲述秒数（驱动讲者视图累计计划时间）
    footer: "汇报场景 ｜ 姓名",    // 【可选】页脚左侧说明（极简收尾页可设为 " " 并由 CSS 隐藏）
    html: `...`,                  // 【必填】1280×720 版心内的 HTML 片段
    notes: [                      // 【必填】第一人称简要口播提词稿（2 短段共约 80–120 字 + 1 条简短动作/过渡提示，按 N 零滚动直念）
      "老师、同学们好，今天汇报……",
      "接下来我将按问题建模、算法机制与对比实验的顺序展开，最后做现场演示。",
      "【过渡】先从日常最直观的现象说起。",
    ],
    script: [                     // 【推荐】完整丰满的口播逐字稿，优先写入 讲稿.md（不影响讲者视图里的精简 notes）
      "老师、同学们好，今天我汇报的主题是……",
    ],
    transition: "我们先从日常最常见的现象说起，并界定整场汇报会用到的核心概念。", // 【可选】写入 讲稿.md 的加粗过渡句
    sources: ["研究报告 §1", "实验结果 results.json"], // 【可选】讲者视图「本页出处」与讲稿来源
  },
];
```

---

## 4. 离线数学公式（KaTeX）与双模示意图规范

`slides` 回调提供的 `math` 在**构建期**完成 KaTeX 渲染，并按需将 WOFF2 数学字体 base64 内联进单文件 HTML（未用公式的 deck 零额外体积）。

### 4.1 标签模板写法与两大 KaTeX 坑

在 JS 普通字符串里写 `"\theta"` 或 `"\frac"` 会被吞成制表符与换页符。**一律使用标签模板语法**：

```js
// 1. 行内公式：嵌入段落、列表、卡片、表格、实验配置条中
`<p class="lead">组内归一化优势定义为 ${math`\hat{A}_{i,t} = \frac{r_i - \mu_r}{\sigma_r + \varepsilon}`}。</p>`

// 2. 块级公式（浅灰/语义底色 + 左侧色条，左对齐）
`${math.block`\mathcal{J}_{\text{GRPO}}(\theta) = \mathbb{E}\left[\frac{1}{G}\sum_{i=1}^G \min\!\big(\rho_i(\theta)\hat{A}_i,\, \text{clip}(\rho_i, 1-\epsilon, 1+\epsilon)\hat{A}_i\big)\right]`}`

// 3. 无底色居中块级公式（适合放进 .panel / .pillar-card 内部）
`${math.clean`\mathbb{E}[\text{SR}_{\text{bf16}}(w + \Delta w) \mid w, \Delta w] = w + \Delta w`}`

// 4. 强调块级公式
`<div class="equation is-teal">${math(String.raw`|\Delta w| < \tfrac{1}{2}\,\text{ulp}_{\text{bf16}}(w)`, true)}</div>`
```

- **局部高亮**：用 `\textcolor{#0F766E}{主推项}`、`\textcolor{#2563EB}{解析项}`、`\textcolor{#BE123C}{风险项}` 与页面色阶对齐。
- **外层模板字符串转义**：正文 HTML 或代码块若出现字面量反引号或 `${`，务必转义为 `\`` 与 `\${`。
- **防坑 1（吞短横线 `–`）**：KaTeX 数学模式会**静默丢弃** Unicode en-dash（`–`, U+2013），把 `` ${math`3–4`} `` 渲染成 `3 4`！数值范围一律写在 `${math}` 外的普通 HTML 中（如 `3–4`），确需留在公式内时写 `\text{–}`。
- **防坑 2（`=` 发虚）**：字号过小时 KaTeX 等号 `=` 会糊成 `-`，全局保持 `.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`（不低于 `1.04em`）。

### 4.2 双模示意图法则（Mode A vs Mode B）与下标统一

严禁在 `<svg><text>` 中手写含下标、分数或运算符的伪公式（如 `Q上 = 9`、`n停 = 6`、`P东≈0`）。根据内容二选一（详规见 [`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md)）：

- **Mode A（纯正交曼哈顿 SVG）**：用于网络拓扑蓝图、时空带、实验输入剖面等仅含纯文字与单位的图形。`viewBox` 内字号 **`≥ 11px`**；禁止 `preserveAspectRatio="none"`；**每个 `<svg>` 的 `<defs>` ID 必须加独立前缀**（如 `id="s02-arr-blue"`）以防单文件 DOM 跨页冲突；零 `<svg><text>` 数学公式。
- **Mode B（混合 HTML/CSS Grid + 真 KaTeX + 纯几何 `.svg-wire-layer`）**：凡含公式、上下标或离散格子状态推演的机制图，一律用 HTML/CSS Grid（`.cell-strip`、`.pipe-grid`、`.pipe-node`、`.hatch-bg-*`）承载体块与真 `` ${math`...`} ``，并用 `inset: 0` 叠层 `.svg-wire-layer` 绘制纯几何连线与箭头（零 `<text>`）。
- **数学下标全稿统一**：严格区分单向流量与相位总和、单点指标与全网指标等易混符号，同一符号不得跨页换义。

---

## 5. Swiss-Engineering 视觉系统、组件容量与版式节奏

画布锁定 **`1280×720`**。新建学术、课程或工程演示时，**默认直接采用内置的 Swiss-Engineering 编辑式主题**——将 [`references/swiss-theme.css`](references/swiss-theme.css) 复制并按需微调为 `<deck>/theme.css`（无需手写重复样式，且自动携带全部引擎避坑守卫）。

### 5.1 视觉骨架与投影可读性底线

- **三级表面高度**：`--bg: #F6F7F9` 柔灰底板 → `--surface: #FFFFFF` 细边卡片（`1px solid #DCE1E8`）→ `--vellum: #FAFBFD` 工程图纸画布（配 16px 点阵，与 Matplotlib 图无缝融底）。
- **七组语义色阶**：`teal`（主强调/推荐方法）、`blue`（解析/全局/主公式）、`orange`（局部对比/代价）、`amber`（阈值/相变）、`slate`（默认基线/元信息）、`crimson`（拥堵/失效/峰值）、`purple`（人工核验/方法论边界）。
- **教室投影字号下限**：`h2` **`30px`**、`.lead` **`19px`**、正文/列表/表格 **`15.5–17px`**、图注/胶囊/页脚 **`≥ 12.5px`**、`.katex` **`≥ 1.05em`**。
- **内置双引擎守卫**（详见 [`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md) §C）：
  1. `@media print` 强制镜像 `.slide, .slide[hidden]` 与 `.slide.cover, .slide.cover[hidden]` 的内边距与底色，彻底规避旧版 `deck.css` `(0,2,0)` 打印截断陷阱；
  2. `.split { flex: 0 0 auto; }` 修正测高失真，配合 `.split.align-stretch` + `.stack.fill-cards` 让右侧卡片与左图上下齐平、零悬空。

### 5.2 核心组件与 `1280×720` 安全容量上限

Swiss 主题下扣除页眉与页脚后，`.slide-content` 净可用区约 **`1168 × 540px`**（原版 `deck.css` 约 `1140 × 505px`）：

| 组件 | 推荐结构（搭配 `swiss-theme.css`） | 1280×720 安全容量上限 |
| --- | --- | --- |
| **封面** (`kind: "cover"`) | 左栏 `.masthead-eyebrow` + `<h1>` + `.cover-sub` + `.cover-meta`，右栏可选 `.viz-stage` 脉络图 | `h1` ≤ 2 行，`cover-sub` ≤ 2 行，禁提前堆砌实验数字 |
| **实验配置条** `.exp-cfg-bar` | `<div class="exp-cfg-bar is-blue"><span class="cfg-seg"><span class="cfg-k">固定：</span>...</span><span class="cfg-div"></span>...</div>` | 严格 **1 行**（`固定 | 扫描/变化 | 样本/种子`） |
| **导语** `.lead` | `<p class="lead">一句清晰核心判断，关键词用 <em>主强调色</em> 标出。</p>` | 1–2 行（≤ 75 字） |
| **图纸画布** `.viz-stage` | `<figure class="viz-stage zoomable"><div class="viz-canvas is-img"><img src="${image("fig.png")}" alt="..."></div><figcaption class="viz-bar"><span class="viz-caption"><span class="viz-fig-num">Fig 2</span>图注</span></figcaption></figure>` | `.zoomable` **只挂 `<figure>`**（禁挂 `<svg>` 或交互控件），**严禁印出「点击放大」等网页提示字样** |
| **顶部色条柱卡** `.pillar-card` | `<div class="pillar-card is-teal"><span class="pillar-kicker">...</span><h3 class="pillar-title">...</h3><div class="pillar-body">...</div></div>` | 单页 1 排（2–3 张），正文 ≤ 3–4 行 |
| **左色条判断卡** `.regime-card` | `<div class="regime-card is-blue is-tint"><div class="regime-head"><span>阶段名</span><span class="pill is-blue">标签</span></div><div class="regime-body">...</div></div>` | 右栏 `.stack.fill-cards` 堆叠 2–3 张，每张 2–3 行 |
| **对比表与底边微条** `.swiss-table` | `<table class="swiss-table">` 配合 `<td class="num-col score-bar is-teal" style="--pct:78">` | 3–5 列、≤ 5 行；`.score-bar` 仅画底边 `3.5px` 进度条，绝不横切数字 |
| **紫色核验卡** `.panel.panel-defer` | `<div class="panel panel-defer"><div class="defer-title">...</div><div class="defer-list c3"><div class="defer-item">...</div></div></div>` | 放方法适用边界或 AI/实验人工核验，2–3 条 |
| **指标条** `.kpi-strip` | `<div class="kpi-strip compact"><div class="kpi-cell is-teal">...</div></div>` | 仅在基线已交代清楚的实验页克制使用（3–4 项），严禁放在封面/导言 |
| **底栏收束条** `.takeaway-bar` | `<div class="takeaway-bar is-blue"><b>要点：</b>一句话收束本页推论。</div>` | 1–2 行，无渐变背景 |
| **极简收尾** `.closing-stage` | `<div class="closing-stage"><p class="closing-eyebrow">Q &amp; A</p><h1 class="closing-title">感谢聆听</h1><div class="closing-accent"></div><p class="closing-sub">欢迎老师与同学提问交流</p></div>` | 居中极简，零左侧信息框、零小字文件清单 |

### 5.3 反千篇一律版式节奏与同源出图

- **禁止连续 ≥ 3 页撞版**：在整套 deck 中主动轮换版式节奏（如「通栏图 + 底部结论条」→「双栏 64/36 图 + 齐平阶段卡」→「两列/三列机制对照」→「Mode B 混合图 + 数值闭环算例」→「干净实验蓝图」→「对比表 + 紫色核验卡」→「页内交互演示」），拒绝整套 PPT 从头到尾套同一个模板。
- **同源 Matplotlib 图表**：Python 出图统一 `dpi=300`、`#FAFBFD` 图底 / `#FFFFFF` 坐标区、去上右边框、按目标槽位定制 `figsize`、曲线右端直接标注 + 无框顶图例、零穿线箭头，策略色阶与 `swiss-theme.css` 1:1 对齐（完整 `rcParams` 见 [`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md) §A.4）。
- **克制留白（Anti AI-Slop）**：严禁 3 层以上圆角框套娃（box-in-box-in-box）、严禁单页堆砌 6–8 个碎片化仪表盘卡片、严禁无坐标轴刻度的悬浮装饰折线。

---

## 6. 学术与课堂汇报品味准则

### 6.1 场景化开场（告别第 2 页一刀切）

根据听众背景决定第 2 页的叙事起手式，绝不机械套模板：
- **组会 / 进度复盘**（听众已熟悉课题背景、基线与评价指标）→ 第 2 页采用**「结论先行」**：直接给 2–3 条定量核心结论与证据页码对照。
- **课堂展示 / 通识汇报 / 跨专业答辩**（听众没读过论文、不清楚问题背景）→ 第 2 页采用**「研究背景 + 痛点引入 + 1–2 个核心概念直观小图」**：先建立直觉与概念共识，再自然递进到建模、机制与实验结论，绝不把冷受众一上来砸晕在脱离语境的数据里。

### 6.2 冷受众自洽铁律

时刻假定台下听众**从未读过你的报告、论文或代码**：
- **封面克制干净**：封面严禁提前甩出听众此时完全看不懂的实验结果数字或参数向量（如 `52 s / [0, 21, 42]`）；封面元信息只保留课程/场景、单位与作者身份，**严禁泄露内部提纲或计时备注**（如 `节奏：约 8 分钟`）。
- **人话优先，先定义后使用**：首次出现任何专业概念时，用 1 句平实清晰的话（最好配小图）讲透物理含义；凡是能用直白日常语言表达清楚的机制（如「看下游防堵死」），**绝不硬塞晦涩黑话**（如「压差背压」）人为抬高理解门槛。

### 6.3 标题即判断与单页单焦点

- 每页 `heading` 写成一句完整的判断或明确任务（如 `"实验 2：一维全流量扫描呈现「三段胜出」"`、`"BF16 最近偶数舍入会静默吞掉 70% 小步更新"`），拒绝无信息量的章节词（`"实验分析（二）"`）。
- 每页只讲透一件事；严禁写「有一定提升」「效果较好」这类空话——凡给结论必须写清**基线是什么、变化方向与具体量级**。

### 6.4 克制平实的学术人话（反用力过猛 / 反 AI 包装腔）

- **禁用营销腔、硬造比喻与 AI 包装黑话**：严禁出现「工作台 / 实验台」「算法组合拳」「带走一句话」「诚实边界声明」「降维打击」等浮夸或用力过猛的标签；禁用霓虹配色与多段渐变横幅。
- **杜绝「魔法数字」**：凡引入关键抽象、参数或阈值，简明交代其**建模动机或物理依据**，保持沉稳、克制、有分寸的学术中文表达。

### 6.5 实验透明与视觉先导

- **顶部实验配置条**：每一页定量实验结果顶部都应放一条单行 `.exp-cfg-bar`，清晰列出 `固定条件 | 扫描/变化变量 | 样本量/随机种子`，让听众和评委一眼确认控制变量。
- **新场景先给设置图，再上结果曲线**：每当切换到一个新的网络拓扑、任务设定或动态冲击场景（例如从一维干道升维到二维路网、引入突发高峰洪峰），**先用专门的一页或清晰图区交代结构蓝图与输入变化剖面**，再展示下一阶段的对比曲线。
- **实验协议从源头修齐**：绝不用尴尬的文字补丁框去圆「为什么两个基线标定条件不一样」——发现实验口径不统一时，优先回到仿真/实验代码从源头统一协议再重跑出图。
- **告别死板的灰色「读图说明」条**：不要再机械地给每张图表贴一块灰底「读图说明」模板框！图表本身通过右端直接标注与无框顶图例自明，右侧用非对称判断卡（`.regime-card` / `.pillar-card`）直接给出分阶段规律、相对基线的定量差距与失效拐点。

### 6.6 机制图示、数学严谨与交互诚实

- **物理拓扑先行，再走完「输入 → 输出」闭环**：算法机制页必须**先画具体物理拓扑或相邻节点信号流**（例如路口 A ↔ 路段 ↔ 路口 B），再落到公式，并配**具体数值代入算例**走完「输入状态 → 算分/判定 → 最终动作」完整闭环，绝不把公式孤零零悬在半空。
- **控制变量边界说清楚**：若页面同时对比多种策略，且它们是**相互独立的控制变量基线**而非运行时自动切换的混合系统，必须明确交代，避免听众误解为同一套程序内部切换。
- **图元个数 1:1 严格对齐文字**：正文或算例写「9 格路段」「5 个路口」「3 层模块」，示意图中就必须严丝合缝画出 9 个 / 5 个 / 3 个，严禁随手画个「示意个大概」。
- **页内交互控件数学诚实**：若嵌入滑块或预设按钮，必须逐一核验每个预设点的真实数学计算结果——**严禁把 `★ 最优` 错贴在非共振/次优点上**！同时为滑块和按钮拦截方向键事件（`e.stopPropagation()`），防止演示时按方向键误触发整页翻页。

### 6.7 演讲者视图第一人称提词稿（`notes` vs `script`）

- **`notes`（演讲者视图右栏，按 `N` 打开）**：**严禁写成第三人称舞台指令**（如「停顿两秒，强调未单独调参」）。统一写成**第一人称简要口播稿**：每页 **2 短段顺口可直念的口语（合计约 80–120 汉字）+ 1 条简短动作/过渡提示**（如 `【过渡】…`、`【现场点击】…`、`【演示提示】…`），保证按 `N` 打开双窗口后**无需滚动**即可当作实时提词器顺畅讲完。
- **`script` + `transition`（编译进 `讲稿.md`）**：保留完整丰满的逐字口播稿与自然承接句，方便赛前顺稿、计时和打印排练。

### 6.8 克制极简收尾

- 摒弃「严禁写谢谢」的矫枉过正，也绝不为已结题的课程研究强凑「下一步计划」：
  - **阶段性组会 / 开题汇报**：在主线倒数第二页列出下一步验证计划与适用边界。
  - **已完成课程研究 / 结题答辩**：前一页干净收束选型结论与人工核验；末页采用极简居中 `.closing-stage`——清朗的 `感谢聆听` + 1 句平实副题（如 `欢迎老师与同学提问交流 · 接下来切入交互网页现场演示`），**零左侧信息框、零「带走一句话」、零底部小字文件列表、零冗余重复封面作者栏**，并隐藏末页左侧页脚文字。
- 参考文献页（如需要）单独设 `role: "reference", stage: null`。

---

## 7. 硬性验收门禁（交付前必跑）

任何新建或修改完成后，必须严格执行以下 4 步闭环验收：

### 第 1 步：清理残留旧图 + 跑全套无头浏览器自检

```powershell
# PowerShell（Windows）：先清空历史幽灵截图，再跑完整自检
Remove-Item "<目录>\.preview\*.png" -ErrorAction SilentlyContinue
html-deck check "<目录>" --shots --sync --pdf
```

（macOS / Linux 用 `rm -f "<目录>/.preview/"*.png`。）

### 第 2 步：版心数值硬门槛

- **每一页必须满足 `溢出px === 0` 且 `底边余量px >= 0`**。遇到负余量或溢出，立即精简文字、调整图高或拆分页面并重跑，直到 100% 清零。
- 非封面/非极简收尾内容页保持舒适呼吸余量 **`20px – 160px`**；严禁为了强压余量而硬塞装饰框或冗余卡片，仅在页面确实空洞失衡（如 `> 220px`）时再补充有效证据或调整布局。

### 第 3 步：多维视觉、演讲者视图与 PDF 真实渲染巡检

使用 `read_file` 检查截图，并抽检导出 PDF 的真实栅格化页面：

1. **逐页/重点页 `.preview/p*.png` 巡检**：
   - 零「点击放大」等网页 UI 提示文字；
   - 零连续 ≥ 3 页重复版式，零 3 层以上框套娃，零浮夸 AI 包装腔；
   - 零 `<svg><text>` 伪公式，零 KaTeX 吞短横线（如 `3 4`），`=` 清晰不发虚；
   - 示意图元素个数与文字/算例数字 **1:1 吻合**，交互控件默认态与预设按钮数学结果经核实无误；
   - 封面无提前剧透实验参数，末页极简克制无多余信息块。
2. **演讲者视图 `.preview/presenter.png` 巡检**：确认右栏第一人称 `notes` 在标准窗口内**零滚动即可完整阅读**。
3. **PDF 打印一致性抽检（防 `@media print` 截断坑）**：运行 `html-deck export "<目录>" --pdf` 后，用 PyMuPDF（`fitz`）将 `export/slides.pdf` 的封面、中间最密集的 2–3 页与末页渲染为临时 PNG 并目测检查（验证 `theme.css` 的 `@media print` 镜像生效，页面第 2..N 页未发生底部裁切或底色丢失）。

### 第 4 步：交付链接

在回复中附上生成的 [index.html](file:///path/to/index.html)、[讲稿.md](file:///path/to/%E8%AE%B2%E7%A8%BF.md) 和 [slides.pdf](file:///path/to/export/slides.pdf) 的可点击链接，并汇总总页数、计划总时长与最终 `check` 余量概况。
