---
name: html-deck
description: 使用 html-deck 制作、修改、自检和导出单文件离线 HTML 幻灯片（PPT / Slides）与口播讲稿（讲稿.md）、PDF/PNG。适用于清华及高校学术组会、论文精读、文献综述、开题/中期/结题答辩、课堂展示与工程方案演示等场景；内置双视觉预设（Swiss-Engineering 工科预设 + Tsinghua Academic Seminar 清华紫纯白零绿 Beamer 预设）、1280×720 定画布、纯 CSS 对比标签页（.cmp-deck）、模块化多页拆分、双窗口同步演讲者实时提词视图（按 N）、构建期离线 KaTeX 数学公式与全页全 Tab 横纵版心 + PDF 强制自检。当用户要求做 PPT、幻灯片、课堂展示、组会汇报、slides 或演示讲稿（且未显式指定 .pptx / Google Slides / 飞书幻灯片）时激活。
---

# HTML Deck 演示与讲稿制作指南（v0.4.0）

`html-deck` 是一套零外部运行时依赖的单文件 HTML 演示引擎（源码仓库：<https://github.com/xiaohongrsx/html-deck>，通过 `npm link` 注册全局命令 `html-deck`）。一份 `content.mjs`（长汇报可按章节拆为 `slides/*.mjs`，搭配 `theme.css`）同时编译出：
1. **`index.html`**：离线自包含单文件网页（图片、图标、KaTeX 数学字体全部 base64 内联，严格 `CSP: default-src 'none'`），按 **`N`** 弹出双窗口双向同步演讲者提词视图，按 **`O`** 开目录，按 **`B`** 黑屏，点击 `.zoomable` 图容器静默整屏放大。
2. **`讲稿.md`**：可直接打印试讲的完整口播稿，自动汇总讲述逻辑表、逐页时长与累计时间区间、过渡句与本页出处。
3. **`export/slides.pdf` & `export/slide-*.png`**：16:9 矢量 PDF 与默认 2 倍超采样（`2560×1440`）高清 PNG。

> **配套参考（按需读取）**：
> - **Preset A（工科/系统架构/课堂展示）**：[`references/swiss-theme.css`](references/swiss-theme.css)
> - **Preset B（清华/高校学术组会/论文精读/答辩，纯白底清华紫零绿）**：[`references/tsinghua-seminar-theme.css`](references/tsinghua-seminar-theme.css)、[`references/tsinghua-components.md`](references/tsinghua-components.md)、[`references/plot_style_thu.py`](references/plot_style_thu.py)
> - **双预设色阶、同源 Matplotlib、Mode A/B 双模绘图法与 9 项引擎避坑手册**：[`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md)
> - **实景背景图 / 母版水印 / 校徽与 `.pptx` 模板贴图指南（内置清华二校门+清华学堂素材包）**：[`references/custom-background-and-pptx-theming.md`](references/custom-background-and-pptx-theming.md)（素材位于 [`references/tsinghua-photo/`](references/tsinghua-photo/)）
> - **扩展全状态 QA + PyMuPDF 隐藏 Tab 防泄露与禁用词审计脚本**：[`references/verify_deck_all_tabs.py`](references/verify_deck_all_tabs.py)

---

## 1. 标准工作流与子智能体分工

为了保证叙事质量并避免长篇 `content.mjs` 撑爆主对话上下文，遵循两阶段工作流：

1. **阶段一：预设选型、受众定位、材料提炼与大纲对齐（主智能体）**
   - **选定视觉预设**（见 §5.1 路由表）：清华/高校学术组会、论文精读、文献综述、开题/中期/结题答辩 → **Preset B（清华学术组会预设）**；工科系统架构、工程课程实验展示、产品/开源方案演示 → **Preset A（Swiss-Engineering 预设）**。
   - **判断受众类型**：熟客受众（组会/进度复盘）→ 第 2 页结论先行；冷受众（课堂展示/通识汇报/跨专业答辩）→ 第 2 页背景引入与核心概念定义（详见 §6.1–§6.2）。
   - 阅读用户的论文、实验日志、代码或笔记，核实核心定量指标、控制变量协议、作者原名与图表素材。
   - 规划 `stages`（3–5 个顶栏环节，务必保持单行不换行）与 `logic`（讲述逻辑递进表）；若页数 `> 15` 页，提前规划 `slides/*.mjs` 模块拆分。
   - 若需求开放（未定页数/时长/受众），先用简短大纲确认；若用户已明确指令，直接进入阶段二。
2. **阶段二：撰写、构建与零溢出闭环验收（推荐委派 `deck-author` 子智能体）**
   - **整套新建或大改（≥ 5 页）**：使用 `invoke_subagent` 调用 `TypeName: "deck-author"`，传入目标目录、选定预设（`tsinghua` 或 `swiss`）、受众场景、确认的大纲、真实定量数据/公式/图片路径与目标时长，让子智能体在独立上下文中初始化主题、编写 `content.mjs`（或 `slides/*.mjs`）并完成全页全 Tab 横纵版心、讲者视图与 PDF 闭环验收。
   - **局部小改（1–4 页微调、修某页溢出、导出 PDF/PNG）**：主智能体直接修改 `content.mjs` / `slides/*.mjs` / `theme.css` 并按 §7 跑完验收即可。

---

## 2. CLI 命令速查

通过 `html-deck` 仓库根目录执行 `npm link` 注册全局命令 `html-deck`（若 PATH 未刷新或未链接，回退执行 `node "<html-deck 仓库路径>/cli.mjs" <子命令>`）：

```bash
html-deck new <目录> --title "汇报标题" --theme tsinghua  # 新建清华学术组会 deck（支持 default | swiss | tsinghua）
html-deck new <目录> --title "汇报标题" --theme swiss     # 新建 Swiss-Engineering 工科/课堂展示 deck
html-deck build <目录>                                    # 构建 → index.html + 讲稿.md（加 --open 自动开浏览器）
html-deck check <目录> --shots                            # 静态 DOM + 全页全 Tab 横纵边界测量，截图到 .preview/
html-deck check <目录> --shots --sync --pdf               # 交付必跑完整门禁：全 Tab 版心 + 锚点跳转 + 讲者双窗口同步 + PDF 页数
html-deck export <目录> --pdf                             # 导出矢量 PDF → <目录>/export/slides.pdf
html-deck export <目录> --png --scale 2                   # 导出每页 2560×1440 PNG → <目录>/export/slide-01.png ...
```

> **铁律**：`index.html` 和 `讲稿.md` 是编译产物，**严禁手改**；所有修改都在 `content.mjs`（或 `slides/*.mjs`）与 `theme.css` 中进行。每次重跑 `--shots` 前先清空 `<目录>/.preview/*.png`，防止改名后的旧截图残留干扰视觉巡检。

---

## 3. `content.mjs` 数据契约与长汇报模块化拆分

`src/build.mjs` 在构建期执行强校验，任一必填项缺失或越界会直接抛错拒绝产出半成品：

```js
export const meta = {
  title: "主标题",
  subtitle: "一句话说明要回答的问题与核心方法",
  prepared: "2026-12",
};

// 顶部导轨环节名（单行防折行，建议 3–5 项）；封面/结语/参考文献页设 stage: null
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
      "接下来我将按问题建模、算法机制与对比实验的顺序展开。",
      "【过渡】先从日常最直观的现象说起。",
    ],
    script: [                     // 【推荐】完整丰满的口播逐字稿，优先写入 讲稿.md（不影响讲者视图里的精简 notes）
      "老师、同学们好，今天我汇报的主题是……",
    ],
    transition: "我们先从核心背景说起，并界定整场汇报会用到的关键概念。", // 【可选】写入 讲稿.md 的加粗过渡句
    sources: ["研究报告 §1", "实验结果 results.json"], // 【可选】讲者视图「本页出处」与讲稿来源
  },
];
```

### 长汇报模块化拆分规则（`> 15` 页必用）

当汇报超过 15 页（如 25–45 页组会综述、论文精读合集或开题答辩）时，**严禁把全部 HTML 塞进一个上千行巨型 `content.mjs`**。在 `<deck>/slides/` 下按章节拆成多个小模块（每文件 5–10 页），由 `content.mjs` 作为轻量汇总入口拼装：

```js
// content.mjs（长汇报轻量入口）
import {openingSlides} from "./slides/01_opening.mjs";
import {methodSlides} from "./slides/02_method.mjs";
import {caseSlides} from "./slides/03_cases.mjs";
import {closingSlides} from "./slides/04_closing.mjs";

export const meta = { /* ... */ };
export const stages = [ /* ... */ ];
export const logic = [ /* ... */ ];

export const slides = helpers => [
  ...openingSlides(helpers),
  ...methodSlides(helpers),
  ...caseSlides(helpers),
  ...closingSlides(helpers),
];
```

这样既方便按章节并行编写和单章定修，也彻底避免单文件过长导致的编辑失误与上下文臃肿。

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

- **局部高亮**：Swiss 主题用 `\textcolor{#0F766E}{主推项}` / `\textcolor{#2563EB}{解析项}` / `\textcolor{#BE123C}{风险项}`；清华主题用 `\textcolor{#660874}{主推项}` / `\textcolor{#2B4C7E}{解析项}` / `\textcolor{#B01E3A}{风险项}`（**清华主题公式内同样禁绿禁青**）。
- **外层模板字符串转义**：正文 HTML 或代码块若出现字面量反引号或 `${`，务必转义为 `\`` 与 `\${`。
- **防坑 1（吞短横线 `–`）**：KaTeX 数学模式会**静默丢弃** Unicode en-dash（`–`, U+2013），把 `` ${math`3–4`} `` 渲染成 `3 4`！数值范围一律写在 `${math}` 外的普通 HTML 中（如 `3–4`），确需留在公式内时写 `\text{–}`。
- **防坑 2（`=` 发虚）**：全局保持 `.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`（不低于 `1.04em`）。

### 4.2 双模示意图法则（Mode A vs Mode B）与下标统一

严禁在 `<svg><text>` 中手写含下标、分数或运算符的伪公式（如 `Q上 = 9`、`n停 = 6`）。根据内容二选一（详规见 [`references/editorial-craft-and-pitfalls.md`](references/editorial-craft-and-pitfalls.md) §B）：

- **Mode A（纯正交曼哈顿 SVG）**：仅含纯文字与单位的图形。`viewBox` 内字号 **`≥ 11px`**；禁止 `preserveAspectRatio="none"`；**每个 `<svg>` 的 `<defs>` ID 必须加页/图前缀**（如 `id="s02-arr-blue"`）以防单文件 DOM 跨页冲突；零 `<svg><text>` 数学公式。
- **Mode B（混合 HTML/CSS Grid + 真 KaTeX + 纯几何 `.svg-wire-layer`）**：凡含公式、上下标或离散格子状态推演的机制图，一律用 HTML/CSS Grid（`.cell-strip`、`.pipe-grid`、`.pipe-node`、`.hatch-bg-*`）承载体块与真 `` ${math`...`} ``，并用 `inset: 0` 叠层 `.svg-wire-layer` 绘制纯几何连线与箭头（零 `<text>`）。
- **数学下标全稿统一**：严格区分单向流量与相位总和、单点指标与全网指标等易混符号，同一符号不得跨页换义。

---

## 5. 双视觉预设体系、交互组件与版式节奏

画布锁定 **`1280×720`**。`html-deck` v0.4.0 提供两套生产级完整视觉预设，**按场景二选一**，禁止混用两套配色（尤其禁止在清华预设中出现任何绿色/青色）：

### 5.1 双预设路由决策表

| 维度 | Preset A：`swiss-theme.css`（工科/课堂/系统） | Preset B：`tsinghua-seminar-theme.css`（清华学术组会/答辩） |
| --- | --- | --- |
| **何时选用** | 工科系统架构、计算思维/工程实验课堂展示、产品发布与技术方案评审；或用户未提清华/学术答辩的通用工程汇报 | **清华大学**及高校 CS/AI 学术组会、论文精读、文献综述、开题/中期/结题答辩、严谨科研专题报告 |
| **一键初始化** | `html-deck new <目录> --theme swiss`（或复制 `references/swiss-theme.css`） | `html-deck new <目录> --theme tsinghua`（或复制 `references/tsinghua-seminar-theme.css`） |
| **画布与主色** | 柔灰 `#F6F7F9` + 工程图纸点阵 `#FAFBFD`；主色 Teal `#0F766E` + 蓝/橙/琥珀/红/紫 | **纯白 `#FFFFFF`** + 浅紫灰 `#FAF7FC`；官方清华紫 `#660874`/`#4A0555` + 品红 `#B01E3A` + 学术靛蓝 `#2B4C7E` + 青铜金 `#9A631A`（**零绿零青**） |
| **结构特征** | 轻边卡片、`.viz-stage` 工程点阵画布、`.swiss-table .score-bar` 底边微条 | 顶部 `5px` 清华紫渐变条、Beamer 导航栏、`5px` 左竖条标题、**LaTeX `booktabs` 三线表**、封面 `14px` 全高左紫柱 |
| **同源出图** | `editorial-craft-and-pitfalls.md` §A.5（`#FAFBFD` 图底） | 直接导入 `references/plot_style_thu.py`（`#FFFFFF` 纯白图底、零绿零青、跨平台中文字体） |
| **净可用版心** | 约 `1168 × 540px`（`padding: 32px 56px 20px`） | 约 `1176 × 560px`（`padding: 26px 52px 18px`） |

### 5.2 核心组件与 `1280×720` 安全容量上限

两套预设共享同一套核心组件类名；清华预设新增的 `.author-strip`、`.diff-table`、`.evidence-box`、`.stat-pair`、`.tag-*` 详例见 [`references/tsinghua-components.md`](references/tsinghua-components.md)：

| 组件 | 推荐结构 | 1280×720 安全容量上限与注意 |
| --- | --- | --- |
| **封面** (`kind: "cover"`) | `.masthead-eyebrow` + `<h1>` + `.cover-sub` + `.cover-meta` | `h1` ≤ 2 行，`cover-sub` ≤ 2 行，禁提前堆砌实验数字 |
| **纯 CSS 对比标签页** `.cmp-deck` | 隐藏 `input[type=radio].cmp-t1..4` + `.cmp-bar` (`label.cmp-l1..4`) + `.cmp-stack > .cmp-panel.cmp-p1..4` | **零 JS、零焦点陷阱、0px 跳动**；`name`/`id` 必须带本页前缀全局唯一；**严禁套在 `.zoomable` 内**；默认 Tab 1 必须承载 PDF 静态核心结论 |
| **一键跳节横幅** `.skip-banner` | `.sb-main` + `<a class="skip-jump-btn" href="#slide-目标id">跳过本节 → ...</a>` | 适合长汇报选讲分支；利用 `player.js` `hashchange` 零 JS 跳转 |
| **实验配置 / 作者背景条** | `.exp-cfg-bar`（实验固定/变量/样本）或 `.author-strip`（一作/机构/会议） | 严格 **1 行**，不吞噬净高 |
| **导语** `.lead` | `<p class="lead">一句清晰核心判断，关键词用 <em>主强调色</em> 标出。</p>` | 1–2 行（≤ 75 字） |
| **图纸画布** `.viz-stage` | `<figure class="viz-stage zoomable"><div class="viz-canvas is-img"><img ...></div><figcaption class="viz-bar">...</figcaption></figure>` | `.zoomable` **只挂 `<figure>`**，**严禁印出「点击放大」等网页提示字样** |
| **顶部/左色条卡片** | `.pillar-card`（2–3 列） / `.regime-card` / `.evidence-box` | 右栏 `.stack.fill-cards` 堆叠 2–3 张（内置防 `<table>` 变 flex-column 补丁） |
| **三线/对比表格** | `.swiss-table`（可选 `.score-bar`）或 `.diff-table`（宣称/实测/差值） | 3–5 列、≤ 6 行；两套预设已允许文字表头/单元格自动折行防横向越界 |
| **紫色核验卡** `.panel.panel-defer` | `.defer-title` + `.defer-list.c2/.c3 > .defer-item` | 放方法适用边界、复现局限或人工核验，2–3 条 |
| **底栏收束条** `.takeaway-bar` | `<div class="takeaway-bar is-blue"><b>要点：</b>一句话收束本页推论。</div>` | 1–2 行，无花哨渐变 |
| **极简收尾** `.closing-stage` | `closing-eyebrow` + `感谢聆听` + `closing-accent` + 1 句副题 | 居中极简，零左侧信息框、零小字文件清单 |

### 5.3 反千篇一律版式节奏与克制留白

- **禁止连续 ≥ 3 页撞版**：主动轮换版式节奏（通栏图 + 底部收束、64/36 双栏图 + 齐平阶段卡、纯 CSS `.cmp-deck` 多视角对照、Mode B 混合机制图、Booktabs 对比表 + 证据卡、选讲分节横幅等）。
- **克制留白（Anti AI-Slop）**：严禁 3 层以上圆角框套娃、严禁单页堆砌 6–8 个碎片化仪表盘卡片、严禁无坐标轴刻度的悬浮装饰折线。

### 5.4 实景背景图、母版水印与 `.pptx` 模板复刻贴图法则

当需要给封面/结语贴实景照片背景（如清华二校门）、正文铺母版淡水印（如清华学堂）、页眉右上角贴校徽，或还原用户提供的 `.pptx` 模板母版时：
- **严禁**在 `theme.css` 写相对 `url("images/...")`（会被离线 CSP `img-src data:` 静默拦截），也**严禁**在 `.slide-content` 内放全屏 `<img class="slide-bg">`（会触发 `check.mjs` 越界与负余量报错）。
- **标准解法（单份 base64 `:root` 注入）**：在 `slides[0].html` 顶部注入一次 `<style>:root { --bg-cover: url("${image(...)}"); --bg-master: ...; --logo-brand: ...; }</style>`，通过 `.slide`、`header::after`、`.slide-content::after` 渲染，并在 `@media print` 镜像 `.slide[hidden]` / `.slide.cover[hidden]` 的内边距与 `print-color-adjust: exact`。完整 CSS 骨架、内置清华实景素材包（[`references/tsinghua-photo/`](references/tsinghua-photo/)）与 `.pptx` 母版提取规程见 [`references/custom-background-and-pptx-theming.md`](references/custom-background-and-pptx-theming.md)。

---

## 6. 学术与课堂汇报品味准则

### 6.1 场景化开场（告别第 2 页一刀切）

- **组会 / 进度复盘**（熟客受众）→ 第 2 页采用**「结论先行」**或（面向敏感复现/学术争议类内部研讨时）先放 1 页简短克制的**内部研讨声明 / 讨论口径页**，再进入核心结论总览。
- **课堂展示 / 通识汇报 / 跨专业答辩**（冷受众）→ 第 2 页采用**「研究背景 + 痛点引入 + 1–2 个核心概念直观小图」**，自然递进。

### 6.2 冷受众自洽与零内部暗码铁律

时刻假定台下听众**从未读过你的报告、论文、原始笔记或内部编号**：
- **封面克制干净**：严禁提前剧透脱离语境的实验参数向量，严禁暴露 `节奏：约 X 分钟` 等内部提纲备注。
- **零未定义内部代号 / 评审暗码**：绝对禁止在幻灯片正文、卡片、表格、讲稿或图表里泄漏仅作者自己懂的内部缩写或草稿标签（例如未在画面定义过的 `S1/S2/S3`、`F1/F2`、`V3_final`、`Exp-B2`）。所有分类与评级必须用直白中文短语写明（如「实证确凿」「待核验」「主实验对比」）。
- **人名严谨（严禁臆测中文译名）**：引用论文作者时，除非原始可靠资料中明确给出了作者规范中文名，否则**一律保留论文原文英文拼写**（如 `Yiming Zhang`），**绝对禁止凭拼音猜汉字**（例如把 `Jian Li` 瞎猜成「李健」或「李建」）。
- **人话优先，先定义后使用**：首次出现专业术语时先用 1 句平实清晰的话（配小图）讲透物理含义，拒绝用晦涩黑话人为抬高门槛。

### 6.3 标题即判断、克制人话与单页单焦点

- 每页 `heading` 写成一句完整的判断或明确任务，拒绝无信息量的章节词（`"实验分析（二）"`）。
- 凡给结论必须写清**基线是什么、变化方向与具体量级**，杜绝「有一定提升」等空话与无来由的「魔法数字」。
- **禁用营销腔、硬造比喻与 AI 包装黑话**：严禁出现「工作台 / 实验台」「算法组合拳」「带走一句话」「诚实边界声明」「降维打击」等浮夸表达。

### 6.4 实验透明、视觉先导与机制严谨

- **顶部配置/背景条**：定量实验页顶部放单行 `.exp-cfg-bar`（`固定 | 扫描/变化 | 样本/种子`）；论文精读/案例页顶部放单行 `.author-strip`。
- **新场景先给设置图，再上结果曲线**；实验口径不统一时从源头修齐再重跑，不用尴尬文字补丁硬圆；图表靠右端直接标注自明，淘汰机械的灰底「读图说明」框。
- **物理拓扑先行，再走完「输入 → 输出」数值闭环**；全稿数学下标 100% 统一；图元个数与文案数字 1:1 严格一致；页内交互控件逐点核验数学真实性，拦截方向键 `stopPropagation()`。

### 6.5 演讲者视图第一人称提词稿（`notes` vs `script`）与极简收尾

- **`notes`（演讲者视图右栏，按 `N` 打开）**：统一写成**第一人称简要口播稿**（每页 2 短段约 80–120 汉字 + 1 条简短 `【过渡】`/`【现场点击】` 提示），保证按 `N` 后**零滚动直念**，严禁写成第三人称舞台指令。
- **`script` + `transition`（编译进 `讲稿.md`）**：保留完整丰满逐字口播稿与自然过渡句。
- **克制收尾**：阶段性组会/开题在倒数第二页列下一步计划；已结题课程/答辩不硬凑下一步计划，末页使用极简居中 `.closing-stage`（`感谢聆听` + 1 句副题，隐藏左侧页脚）。

---

## 7. 硬性验收门禁（交付前必跑）

任何新建或修改完成后，必须严格执行以下 4 步闭环验收：

### 第 1 步：清理残留旧图 + 跑 v0.4.0 全套无头浏览器自检

```powershell
# PowerShell（Windows）：先清空历史幽灵截图，再跑完整自检
Remove-Item "<目录>\.preview\*.png" -ErrorAction SilentlyContinue
html-deck check "<目录>" --shots --sync --pdf
```

（macOS / Linux 用 `rm -f "<目录>/.preview/"*.png`。）

`html-deck check` v0.4.0 已内置完整自动化门禁：
- **静态 DOM 审计**：全局 DOM `id` 唯一性（捕获重复 radio `id` 与跨页 SVG `<defs>` `id` 冲突）、`.cmp-deck` radio `name` 唯一性与默认 `checked`、`<label for>` 匹配、禁止 `.zoomable` 包裹 `.cmp-deck`、悬空 `#slide-...` 锚点及网页提示语告警；
- **全页 × 全 Tab 横纵几何检查**：逐页并真实点击每个 `.cmp-deck` 的 Tab 1..K，检测左/右越界、容器 `scrollWidth > clientWidth`、表格撑破父容器、压页脚碰撞、`.story-position` 换行、0px 高度抖动与 `ArrowRight` 翻页不拦截；
- **锚点跳转 + 讲者双窗口同步（兼容 `< 5` 页短 deck）+ PDF 页数核对 + 零 Console/CSP 报错**。

### 第 2 步：版心与高阶审计硬门槛

- **所有页面及所有隐藏标签态必须满足 `溢出px === 0`、`底边余量px >= 0`、零横向/纵向几何越界、零静态 DOM 报错**。
- 非封面/非极简收尾内容页保持舒适呼吸余量 **`20px – 160px`**，严禁为压余量硬塞装饰框。
- 若 deck 包含多个 `.cmp-deck` 标签页或敏感禁用词红线，推荐再运行扩展脚本做 PyMuPDF 隐藏 Tab 文本防泄露与全库正则禁用词扫描：
  ```bash
  python "<插件目录>/skills/html-deck/references/verify_deck_all_tabs.py" --deck-dir "<目录>" [--forbid-regex "内部代号正则"]
  ```

### 第 3 步：多维视觉、演讲者视图与 PDF 真实渲染巡检

使用 `read_file` 抽检截图与 PDF 真实栅格化页面：
1. **重点页 `.preview/p*.png` 巡检**：零「点击放大」字样、零连续 ≥ 3 页撞版、零 `<svg><text>` 伪公式、零 KaTeX 吞 `–` 或 `=` 发虚、清华预设零绿零青、零未定义内部代号、图元个数 1:1 吻合。
2. **演讲者视图 `.preview/presenter.png` 巡检**：确认右栏第一人称 `notes` **无需滚动即可完整阅读**。
3. **PDF 打印一致性抽检**：运行 `html-deck export "<目录>" --pdf` 后，用 PyMuPDF（`fitz`）将封面、最密集 2–3 页（含 `.cmp-deck` 页）与末页渲染为临时 PNG 并目测检查（验证第 2..N 页无底部裁切、无底色丢失、无隐藏 Tab 文字重影）。

### 第 4 步：交付链接

在回复中附上生成的 [index.html](file:///path/to/index.html)、[讲稿.md](file:///path/to/%E8%AE%B2%E7%A8%BF.md) 和 [slides.pdf](file:///path/to/export/slides.pdf) 的可点击链接，并汇总总页数（含检测的页面/标签态总数）、计划总时长、所选预设与最终 `check` 余量概况。
