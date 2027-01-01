# 双预设视觉系统、图表协同与引擎避坑手册（v0.4.0）

本参考手册沉淀了 `html-deck` 在真实学术报告、清华组会汇报、课堂展示与 PDF 导出中的**双预设视觉体系**、同源 Matplotlib 规范、双模绘图法与 **9 项实战引擎避坑守则**。

配套主题与工具：
- Preset A（工科/系统工程/课堂展示）：[`swiss-theme.css`](swiss-theme.css)
- Preset B（清华/高校学术组会/答辩，零绿零青）：[`tsinghua-seminar-theme.css`](tsinghua-seminar-theme.css)、[`tsinghua-components.md`](tsinghua-components.md)、[`plot_style_thu.py`](plot_style_thu.py)
- 实景背景图、母版水印、校徽与 `.pptx` 模板贴图指南：[`custom-background-and-pptx-theming.md`](custom-background-and-pptx-theming.md)
- 扩展 QA 与 PDF 隐层文本审计脚本：[`verify_deck_all_tabs.py`](verify_deck_all_tabs.py)

---

## A. 双预设视觉体系与同源 Matplotlib 规范

### 1. Preset A（Swiss-Engineering）vs Preset B（Tsinghua Academic Seminar）对照

| 维度 | Preset A：`swiss-theme.css` | Preset B：`tsinghua-seminar-theme.css` |
| --- | --- | --- |
| **适用场景** | 工科系统架构、计算思维/工程实验课堂展示、产品与开源方案演示 | 清华及高校 CS/AI 学术组会、论文精读、文献综述、开题/中期/结题答辩 |
| **画布底板** | 柔灰 `#F6F7F9` + 工程点阵图纸 `#FAFBFD` | **纯白 `#FFFFFF`** + 极浅紫灰表面 `#FAF7FC` |
| **主色与辅助色** | 青绿 Teal `#0F766E`、工程蓝 `#2563EB`、暖橙 `#C2410C`、琥珀 `#D97706`、暗红 `#BE123C`、核验紫 `#7C3AED` | **清华紫 `#660874`/`#4A0555`**、品红 `#B01E3A`、学术靛蓝 `#2B4C7E`、青铜金 `#9A631A`、梅子紫 `#6D3B8E`（**全稿零绿色/零青色**） |
| **页眉与骨架** | 顶部细导轨 + 左侧 `48px` 短横线 | 顶部 `5px` 清华紫渐变条 + Beamer 导航栏 + `5px` 左侧清华紫竖条标题 + 通栏渐变分割线；封面为 `14px` 全高左侧紫柱 |
| **表格风格** | 轻边卡片表格 `.swiss-table` + `.score-bar` 底边微条 | 经典 LaTeX **`booktabs` 三线表**（`2px` 深紫顶底线 + 浅紫表头），同时提供 `.diff-table` 宣称/实测对比表 |
| **内边距与净高** | `padding: 32px 56px 20px`（净可用约 `1168×540px`） | `padding: 26px 52px 18px`（净可用约 `1176×560px`，更适合高密度组会表格/图证） |

### 2. Preset A 七组语义色阶（`swiss-theme.css`）

| 语义组 | Accent | Ink | Bg Tint | Border | 推荐语义分工 |
| --- | --- | --- | --- | --- | --- |
| **Teal** | `#0F766E` | `#0F766E` | `#EDF8F6` | `#A7DBD4` | 主强调色、本文/推荐方法、正向增益 |
| **Blue** | `#2563EB` | `#1D4ED8` | `#EFF5FF` | `#B8D1FA` | 解析/全局方法、主公式块、当前焦点 |
| **Orange** | `#C2410C` | `#9A3412` | `#FEF2EC` | `#F5C3AC` | 次级对比基线、代价标注 |
| **Amber** | `#D97706` | `#92400E` | `#FEF9EC` | `#E9CE88` | 相变边界、临界区间、阈值提示 |
| **Slate** | `#64748B` | `#334155` | `#F8FAFC` | `#CBD5E1` | 默认基线、中性设施、页脚元信息 |
| **Crimson** | `#BE123C` | `#9F1239` | `#FEF4F7` | `#F3B5C6` | 失效区间、拥堵峰值、洪峰冲击、告警 |
| **Purple** | `#7C3AED` | `#5B21B6` | `#F5F3FF` | `#C4B5FD` | 认识论诚实与人工核验（`.panel-defer`） |

### 3. Preset B 清华学术色阶（`tsinghua-seminar-theme.css` · 零绿零青）

| 语义组 | Accent | Ink | Bg Tint | Border | 推荐语义分工 |
| --- | --- | --- | --- | --- | --- |
| **THU Purple**（兼 `--teal` 映射） | `#660874` | `#4A0555` | `#F6F0F8` | `#D2B8DF` | 主强调色、学术主轴、正向结论、核验方法论 |
| **Magenta-Crimson** | `#B01E3A` | `#8E152D` | `#FDF2F4` | `#EABAC4` | 核心警示、反常实证、关键失败案例 |
| **Academic Indigo**（`--blue`/`--navy`） | `#2B4C7E` | `#1E3A5F` | `#EFF3F9` | `#B8C9E0` | 系统/Infra 方向、对照基线（替代亮蓝与绿色） |
| **Plum** | `#6D3B8E` | `#532670` | `#F4EEFA` | `#D0BCE3` | 模型架构 / 后训练 / 二级分组 |
| **Bronze-Gold**（`--amber`） | `#9A631A` | `#7A4B0E` | `#FBF6EC` | `#E3CBA0` | 具身方向、边界警告、阈值标注 |
| **Violet-Slate** | `#645E6E` | `#383340` | `#F7F5F9` | `#D4CEDB` | 中性基线、文献元信息、页脚 |

### 4. 教室投影字号下限（双预设通用）

- `h2` 页标题：`29–30px`（`font-weight: 750`）
- `.lead` 导语：`19px`
- 正文 / 要点 / 表格单元格 / 卡片正文：`15.5–17px`（高密 `.diff-table.compact` 最低 `13px`）
- 图注 / 胶囊 / 坐标轴标签 / 元信息：`≥ 12.5px`
- 离线 KaTeX：`.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`（严禁压到 `< 1.04em`，防止 `=` 发虚）

### 5. 同源 Matplotlib 绘图规范

- **Preset B（清华学术组会）**：直接复用同目录 [`plot_style_thu.py`](plot_style_thu.py)（`from plot_style_thu import apply_thu_style, COLORS, save_figure`），纯白 `#FFFFFF` 画布、零绿零青、已内置 Windows + macOS + Linux 跨平台中文字体自动检测。
- **Preset A（Swiss-Engineering）**：统一 `dpi=300`、`#FAFBFD` 图底 / `#FFFFFF` 坐标区、去上右边框、策略色与 `swiss-theme.css` 1:1 同源：

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VELLUM, PLATE, SPINE, GRID = "#FAFBFD", "#FFFFFF", "#94A3B8", "#E2E8F0"
INK, INK_SEC, INK_MUTED = "#111827", "#374151", "#64748B"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": VELLUM,
    "axes.facecolor": PLATE,
    "axes.edgecolor": SPINE,
    "axes.linewidth": 1.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 11.8,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "axes.labelsize": 10.5,
    "axes.labelcolor": INK_SEC,
    "xtick.labelsize": 9.8,
    "ytick.labelsize": 9.8,
    "xtick.color": INK_MUTED,
    "ytick.color": INK_MUTED,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.75,
    "legend.frameon": False,
    "legend.fontsize": 9.8,
    "savefig.dpi": 300,
    "savefig.facecolor": VELLUM,
})
```

核心出图守则：
1. **槽位匹配 `figsize`**：按目标 `.viz-stage` 槽位的真实宽高比定图尺寸（例如通栏三联图 `11.4 × 3.25`，64% 左栏上下子图 `7.2 × 4.6`），禁止宽图硬塞窄槽导致字号缩到不可读。
2. **色盲友好 + 1:1 色阶同源**：不同策略同时区分色相、线型、标记与线宽；清华预设中严禁混入任何绿/青线条或色块。
3. **右端直接标注与无框顶图例**：曲线终点右侧直接标注策略短名与终值，多子图共用一条 `frameon=False` 顶图例；注释框放图内天然空白区，零穿线箭头。
4. **导出收边**：`fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.07, facecolor=...)` 与目标预设 `.viz-canvas.is-img` 底色保持 100% 一致，无缝融底。

---

## B. 双模示意图法则（Mode A vs Mode B）

根据图中是否需要数学公式/下标，二选一严格执行：

| 维度 | Mode A：纯正交曼哈顿 SVG | Mode B：混合 HTML/CSS Grid + 真 KaTeX + SVG 连线层 |
| --- | --- | --- |
| **适用场景** | 网络拓扑蓝图、流程脉络图、时空信号带、实验输入剖面（仅含纯文字、数字与单位） | 离散网格/元胞示意、算法决策流水线、含公式/上下标/分式的机制图 |
| **文本与公式** | 仅允许纯文本与单位（如 `270 m`、`10–25 min`），**严禁 `<svg><text>` 写下标或数学公式** | 全部节点与变量用 HTML + 离线 `` ${math`...`} `` 渲染，与正文 100% 共享真 KaTeX 排印 |
| **排印与几何铁律** | ① `viewBox` 坐标内字号 **`≥ 11px`**；② 禁止 `preserveAspectRatio="none"`；③ **每个 `<svg>` 的 `<defs>` ID 必须加页/图前缀**（如 `id="s02-arr-blue"`），防单文件 DOM 跨页冲突 | ① 用 `.cell-strip`、`.pipe-stage` / `.pipe-grid` / `.pipe-node`、`.hatch-bg-*` 搭建结构与配色；② 箭头、连接线放在 `<svg class="svg-wire-layer">`（纯几何，零 `<text>`） |
| **数量一致铁律** | 正文写「5 个路口」「9 格车道」，图中几何元素数量必须 **1:1 严格一致** | 同左，格子数、算例状态与公式代入值 **1:1 严格一致** |

---

## C. 9 项实战 `html-deck` 引擎避坑与解法

### 坑 1：`@media print` `.slide[hidden]` 选择器优先级 `(0,2,0)` 陷阱

- **现象**：屏幕巡检无溢出，但导出 `slides.pdf` 第 2 页起底部裁切或底色丢失。
- **解法**：在 `theme.css` 末尾镜像 `@media print` 的 `.slide, .slide[hidden]` 与 `.slide.cover, .slide.cover[hidden]` 内边距与底色（两个预设已内置），且打印期对 `.cmp-panel` 设 `display: none !important;` 并仅显示 `:checked` 对应面板，杜绝隐藏 Tab 文字串入 PDF。

### 坑 2：`.split { flex: 1; min-height: 0; }` 撑大测高盒与右栏悬空

- **现象**：`check` 报出的 `底边余量px` 失真，右栏卡片下方大片悬空。
- **解法**：将 `.split` 设为 `flex: 0 0 auto;`（仅需拉满时显式加 `.split.fill`），并在左图右卡页组合 `.split.align-stretch` + `.stack.fill-cards`。

### 坑 3：`.stack.fill-cards > *` 把直接子 `<table>` 变成 Flex Column 导致列错位

- **现象**：把 `<table>` 直接放进 `.stack.fill-cards` 里时，`.stack.fill-cards > * { display: flex; flex-direction: column; }` 会把 `<table>` 的 `<thead>` 和 `<tbody>` 强行拆成两个独立 flex 子块，表头列宽与数据行彻底错位！
- **解法**：已在两套预设中统一内置补丁 `.stack.fill-cards > table { display: table; flex: 0 0 auto; width: 100%; }`；同时避免对 `<table>` 施加 flex-column 覆写。

### 坑 4：横向溢出（缺少 `min-width: 0` + 宽表格强制 `white-space: nowrap`）

- **现象**：旧版 `check.mjs` 只检查纵向高度，当双栏 `.split > *`、`.cmp-panel` 缺少 `min-width: 0; max-width: 100%; box-sizing: border-box;`，或宽表在 `th`/`td` 上写死 `white-space: nowrap` 时，表格向右冲出 `1280px` 画布甚至裁断文字，旧检查却全绿放行。
- **解法**：
  1. 两套预设已为 `.split > *`、`.stack`、`.panel`、`.cmp-deck`、`.cmp-bar`、`.cmp-stack`、`.cmp-panel`、`table` 统一加上 `min-width: 0; max-width: 100%; box-sizing: border-box;`；
  2. 宽表格的表头与文字单元格允许 `white-space: normal; overflow-wrap: break-word;`，仅对短数值徽章（`.val-delta`、`.kpi-delta`、`.pill`）保留 `nowrap`；
  3. 引擎 `v0.4.0` 的 `html-deck check` 现已内置全页全 Tab 横向边界（`left` / `right` / `scrollWidth > clientWidth` / `table` 越父容器）与导航栏换行检查。

### 坑 5：`.cmp-deck` 隐性 Tab（Tab 2..K）漏检、Radio 串态与 `.zoomable` 劫持

- **现象**：仅看 Tab 1 一切正常，现场切到 Tab 2/Tab 3 时发生纵向压页脚或横向撑破；或跨页复制粘贴了相同 `name`/`id` 导致点第 12 页把第 7 页切掉；或把 `.cmp-deck` 塞进 `.zoomable` 导致一点标签就弹大图弹窗。
- **解法**：
  1. `.cmp-deck` **严禁**放进 `.zoomable`，每个组件 `name` 与 `id` 必须带本页 `slide.id` 前缀；
  2. `v0.4.0` 引擎的 `html-deck check` 现已自动执行全静态 DOM 唯一性检查，并在真实 Chrome 中逐页逐个点击每个 `.cmp-deck` 的 Tab 1..K 验证切换、0px 高度抖动、横纵边界与 `ArrowRight` 翻页不拦截；如需额外做 PyMuPDF 隐藏 Tab 文字防泄露与正则禁用词检查，可再运行 [`verify_deck_all_tabs.py`](verify_deck_all_tabs.py)。

### 坑 6：`.zoomable` 绑在 `<svg>` 上静默失效，且禁止画面印出网页提示语

- **解法**：`.zoomable` 永远只挂 HTML 容器 `<figure class="viz-stage zoomable">`，严禁挂在 `<svg>` 或交互控件上；依靠鼠标 `cursor: zoom-in` 与悬停边框静默缩放，**严禁在幻灯片中印出「点击放大」「Click to zoom」等网页 UI 提示文字**。

### 坑 7：KaTeX 数学模式静默吞掉短横线 `–`，以及小字号 `=` 发虚

- **解法**：数值区间写在 `${math}` 外的普通 HTML（如 `3–4`），确需留在公式内写 `\text{–}`；全局保持 `.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`。

### 坑 8：重命名 `slide.id` 后 `.preview/` 残留幽灵 PNG，以及短 deck `--sync` 索引越界

- **解法**：每次重跑 `--shots` 前先清空 `.preview/*.png`；引擎 `v0.4.0` 已修复 `check --sync` 在 `< 5` 页短 deck 上硬编码跳第 4→5 页导致失败的 bug（现自动适配 `Math.min(3, count - 2)`）。

### 坑 9：直接用 CSS `url(...)` 或 `<img class="slide-bg">` 贴背景图导致 CSP 拦截、`check.mjs` 越界或体积膨胀

- **现象**：在 `theme.css` 写 `background-image: url("images/bg.jpg")` 不会被 `build.mjs` 内联且会被严格 `CSP: img-src data:` 静默拦截；把全屏 `<img class="slide-bg">` 放进 `.slide-content` 会触发 `check.mjs` 全页 `left/right/bottom-overflow` 与负余量报错；逐页内联 `${image(...)}` 则会让单文件体积膨胀 N 倍。
- **解法**：只在第 1 页 `slides[0].html` 顶部注入**唯一一份** `<style>:root { --bg-cover: url("${image(...)}"); --bg-master: ...; --logo-brand: ...; }</style>`，再由 `theme.css` 挂到 `.slide`、`header::after` 与 `.slide-content::after`，并在 `@media print` 镜像 `.slide[hidden]` / `.slide.cover[hidden]` 的内边距与 `print-color-adjust: exact`。完整清华实景封面/水印骨架、内置素材包（`references/tsinghua-photo/`）与 `.pptx` 母版提取规程见 [`custom-background-and-pptx-theming.md`](custom-background-and-pptx-theming.md)。
