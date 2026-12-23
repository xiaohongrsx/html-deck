# Swiss-Engineering 视觉系统、图表协同与引擎避坑手册

本参考手册沉淀了 `html-deck` 在真实学术报告、课堂展示与 PDF 导出中的视觉规范、双模绘图法与 5 项引擎级避坑守则。配套样式模板见 [`swiss-theme.css`](swiss-theme.css)。

---

## A. Swiss-Engineering 视觉系统与同源 Matplotlib 图表规范

### 1. 三级表面高度（Surface Elevation）

避免纯白死板与高饱和装饰色块，用三层低饱和度冷灰表面建立清晰层级：

| 层级 | Token / 色值 | 用途 |
| --- | --- | --- |
| **L0 幻灯片底板** | `--bg: #F6F7F9` | `.slide` 主背景，柔和抗投影眩光 |
| **L1 卡片与数据面板** | `--surface: #FFFFFF` + `1px solid #DCE1E8` | `.panel`、`.pillar-card`、`.regime-card`、`.swiss-table`、Matplotlib `axes.facecolor` |
| **L2 工程图纸画布** | `--vellum: #FAFBFD`（配 16px `#DCE1E8` 点阵） | `.viz-canvas` 示意图底板、Matplotlib `figure.facecolor` |

### 2. 七组语义色阶（7 Semantic Color Triads）

每组包含 `Accent`（主色线/顶边）、`Ink`（高对比文字）、`Bg`（低饱和底色）、`Border`（边框），在 CSS 与 Python 绘图脚本中保持 **1:1 严格同源**：

| 语义组 | Accent | Ink | Bg Tint | Border | 推荐语义分工 |
| --- | --- | --- | --- | --- | --- |
| **Teal** | `#0F766E` | `#0F766E` | `#EDF8F6` | `#A7DBD4` | 主强调色、本文/推荐方法、正向增益 |
| **Blue** | `#2563EB` | `#1D4ED8` | `#EFF5FF` | `#B8D1FA` | 解析/全局方法、主公式块、当前焦点 |
| **Orange** | `#C2410C` | `#9A3412` | `#FEF2EC` | `#F5C3AC` | 次级对比基线（局部策略）、代价标注 |
| **Amber** | `#D97706` | `#92400E` | `#FEF9EC` | `#E9CE88` | 相变边界、临界区间、阈值提示 |
| **Slate** | `#64748B` | `#334155` | `#F8FAFC` | `#CBD5E1` | 默认基线（Vanilla）、中性设施、页脚元信息 |
| **Crimson** | `#BE123C` | `#9F1239` | `#FEF4F7` | `#F3B5C6` | 失效区间、拥堵峰值、洪峰冲击、告警 |
| **Purple** | `#7C3AED` | `#5B21B6` | `#F5F3FF` | `#C4B5FD` | 认识论诚实与人工核验（`.panel-defer`）、方法论框 |

### 3. 教室投影字号下限（Classroom Typography Floor）

- `h2` 页标题：`30px`（`font-weight: 750`）
- `.lead` 导语：`19px`
- 正文 / 要点 / 表格单元格 / 卡片正文：`15.5–17px`
- 图注 / 胶囊 / 坐标轴标签 / 元信息：`≥ 12.5px`
- 离线 KaTeX：`.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`（严禁压到 `< 1.04em`，防止 `=` 发虚）

### 4. 同源 Matplotlib 绘图规范（与 `swiss-theme.css` 零割裂）

若在页面中嵌入 Python 生成的实验曲线图，统一使用以下 `rcParams` 与排版约束：

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

VELLUM, PLATE, SPINE, GRID = "#FAFBFD", "#FFFFFF", "#94A3B8", "#E2E8F0"
INK, INK_SEC, INK_MUTED = "#111827", "#374151", "#64748B"

plt.rcParams.update({
    "font.sans-serif": ["Microsoft YaHei", "Noto Sans SC", "PingFang SC", "DejaVu Sans"],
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
1. **槽位匹配 `figsize`**：按目标 `.viz-stage` 槽位的真实宽高比定图尺寸（例如通栏三联图 `11.4 × 3.25`，64% 左栏上下子图 `7.2 × 4.6`），禁止把宽图硬塞窄槽导致字号缩到不可读。
2. **色盲友好 + 1:1 色阶同源**：不同策略同时区分**色相 + 线型 + 标记 + 线宽**——主推方法（Teal `#0F766E`）用最粗实线 + 实心圆点 + 最高 `zorder`；全局对照（Blue `#2563EB`）用实线 + 空心菱形；局部对照（Orange `#C2410C`）用点划线 + 空心三角；默认基线（Slate `#64748B`）用虚线 + 空心方块。
3. **右端直接标注（Direct End-of-Line Labels）与无框顶图例**：曲线终点右侧直接标注策略短名与终值（加纵向防重叠松弛与细引导线），避免听众来回扫图例；多子图共用一条无边框顶部图例（`frameon=False`）。
4. **零穿线箭头**：注释框必须放在图内天然空白区，引线严禁穿越其他数据曲线。
5. **导出收边**：`fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.07, facecolor="#FAFBFD")`，放进 `<figure class="viz-stage zoomable"><div class="viz-canvas is-img"><img ...></div>...</figure>` 实现无缝融底。

---

## B. 双模示意图法则（Mode A vs Mode B）

根据图中是否需要数学公式/下标，二选一严格执行：

| 维度 | Mode A：纯正交曼哈顿 SVG | Mode B：混合 HTML/CSS Grid + 真 KaTeX + SVG 连线层 |
| --- | --- | --- |
| **适用场景** | 网络拓扑蓝图、流程脉络图、时空信号带、实验输入剖面（仅含纯文字、数字与单位） | 离散网格/元胞示意、算法决策流水线、含公式/上下标/分式的机制图 |
| **文本与公式** | 仅允许纯文本与单位（如 `270 m`、`10–25 min`），**严禁 `<svg><text>` 写下标或数学公式** | 全部节点与变量用 HTML + 离线 `` ${math`...`} `` 渲染，与正文 100% 共享真 KaTeX 排印 |
| **排印与几何铁律** | ① `viewBox` 坐标内字号 **`≥ 11px`**（建议 `11.5–12.5px`）；② 禁止 `preserveAspectRatio="none"` 导致文字与圆角拉伸变形；③ **每个 `<svg>` 的 `<defs>` ID 必须加页/图前缀**（如 `id="s02-arr-blue"`、`id="cov-hatch-teal"`），因为全套幻灯片编译在同一个 HTML DOM 中，重名 `id="arrow"` 会引发跨页箭头/图案串色或丢失 | ① 用 `.cell-strip`、`.pipe-stage` / `.pipe-grid` / `.pipe-node`、`.hatch-bg-*` 搭建结构与配色；② 箭头、连接线、引脚点放在覆盖全区的 `<svg class="svg-wire-layer">`（`position: absolute; inset: 0; pointer-events: none; overflow: visible`），且该层**只放纯几何元素**，零 `<text>` |
| **数量一致铁律** | 正文写「5 个路口」「9 格车道」「12 个入口」，图中几何元素数量必须与数字 **1:1 严格一致** | 同左，格子数、算例状态与公式代入值 **1:1 严格一致** |

---

## C. 5 项实战 `html-deck` 引擎避坑与解法

### 坑 1：`@media print` `.slide[hidden]` 选择器优先级 `(0,2,0)` 陷阱

- **现象**：`html-deck check` 屏幕测量全部 `溢出px = 0`，但导出的 `slides.pdf` 第 2 页起底部被截断或压到页脚。
- **根因**：`deck.css` 底部打印样式写了 `.slide, .slide[hidden] { padding: 42px 70px 26px; ... }`。打印时除当前激活页外，其余页面全部带有 `hidden` 属性；`.slide[hidden]` 优先级为 **`(0,2,0)`**，直接覆盖了 `theme.css` 里常规 `.slide { padding: 32px 56px 20px; }`（优先级 `(0,1,0)`），导致第 2..N 页上下各多吃掉 `20px` 净高！
- **解法**：
  1. 在 `theme.css` 末尾**强制镜像** `@media print` 规则（`swiss-theme.css` 已内置）：同时覆写 `.slide, .slide[hidden]` 与 `.slide.cover, .slide.cover[hidden]` 的 `padding`、`gap`、`background: var(--bg) !important` 及 `print-color-adjust: exact`。
  2. 交付 PDF 前，用 PyMuPDF（`fitz`）把导出 PDF 的封面、密集页与末页渲染为 PNG 抽查，确保打印版式与屏幕版式 100% 一致。

### 坑 2：`.split { flex: 1; min-height: 0; }` 撑大测高盒与右栏悬空

- **现象**：双栏页左图右卡时，`check.mjs` 报出的 `底边余量px` 明显偏小甚至失真，且右侧卡片堆叠结束后下方留下大片不协调的空白。
- **根因**：`deck.css` 默认 `.split { flex: 1; min-height: 0; }` 会把 `.split` 整块拉伸到撑满 `.slide-content`，而 `check.mjs` 通过 `footer.top - max(content.children.bottom)` 计算底边余量，读到的是被虚撑的 `.split` 底边；同时右栏子卡片没有等高撑开。
- **解法**：在 `theme.css` 将 `.split` 默认改为 `flex: 0 0 auto;`（仅需占满剩余高度时显式加 `.split.fill`），并在左图右卡页面组合使用 `.split.align-stretch` + `.stack.fill-cards`，让右侧卡片上下齐平贴合左图高度，消除底部悬空感。

### 坑 3：`.zoomable` 绑在 `<svg>` 上静默失效，且禁止在幻灯片印网页提示语

- **现象**：直接写 `<svg class="zoomable">` 点击后弹出空白或无缩放；或者在交互控件容器上加 `.zoomable` 导致拖动滑块时误弹出放大弹窗；或者图注右侧印着「点击放大」字样，投影和导出 PDF 时显得像廉价网页截图。
- **根因**：`player.js` 的 `fitZoom()` 读取 `item.offsetWidth` / `item.offsetHeight`，而原生 `SVGElement` 没有 `offsetWidth`（返回 `undefined`），导致缩放计算直接 `return`；`openZoom()` 克隆 DOM 时还会剥离全部 `id` 并丢失事件监听。
- **解法**：
  1. `.zoomable` **永远挂在 HTML 容器** `<figure class="viz-stage zoomable">` 上，**严禁**直接挂在 `<svg>` 或包含滑块/按钮的交互组件上。
  2. **保持点击放大完全静默**：依靠鼠标 `cursor: zoom-in` 与轻微悬停边框提示即可，**严禁在幻灯片画面中印出「点击放大」「Click to zoom」等网页 UI 提示文字**。

### 坑 4：KaTeX 数学模式静默吞掉短横线 `–`，以及小字号 `=` 发虚

- **现象**：写成 `` ${math`3–4`} `` 或 `` ${math`10–25\text{ min}`} `` 时，页面渲染成 `3 4`、`10 25 min`，范围连接号消失无踪；此外在紧凑卡片或表格中，小字号 KaTeX 的等号 `=` 两条横线发虚糊成减号 `-`。
- **根因**：KaTeX 数学模式不识别 Unicode en-dash（`–`, U+2013），直接警告丢弃；Chromium 低像素栅格化下 `< 1.04em` 的 KaTeX 等号笔画容易亚像素淡化。
- **解法**：
  1. 数值区间尽量写在 `${math}` 外的普通 HTML 中（如 `3–4`、`10–25&nbsp;min`），若必须在公式内部出现范围连字符，使用 `\text{–}` 或 `-`。
  2. 全局保持 `.katex { font-size: 1.06em; -webkit-font-smoothing: subpixel-antialiased; }`（不低于 `1.04em`）。

### 坑 5：重命名 `slide.id` 后 `.preview/` 残留幽灵 PNG

- **现象**：调整大纲、删页或修改 `slide.id` 后，`.preview/` 目录里同时出现旧的 `p05-old-id.png` 与新的 `p05-new-id.png`，视觉巡检时容易看错旧图误判。
- **根因**：`html-deck check --shots` 直接覆盖同名文件，不会预先清空 `.preview/` 中的历史 PNG。
- **解法**：每次重跑截图验收前先清理 `.preview/*.png`（例如 PowerShell `Remove-Item "<目录>\.preview\*.png" -ErrorAction SilentlyContinue`），再执行 `html-deck check "<目录>" --shots --sync --pdf`。
