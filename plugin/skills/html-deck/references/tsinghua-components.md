# 清华学术组会预设（`tsinghua-seminar-theme.css`）组件参考手册

本手册记录 **Preset B: Tsinghua Academic Seminar (`tsinghua-seminar-theme.css`)** 在基础组件之外新增的学术汇报组件。所有组件均针对 **`1280×720` 定画布**、纯白 `#FFFFFF` 底板、清华紫 `#660874`/`#4A0555` VI 主色、**零绿色/零青色**及 `@media print` 导出一致性打磨过，已在 42 页 / 92 状态长汇报实测通过。

> `swiss-theme.css`（Preset A）现已同步内置 `.cmp-deck` 与 `.skip-banner`/`.skip-jump-btn` 对应青绿版样式，可直接复用相同 HTML 骨架。

---

## 1. 纯 CSS 交互对比标签页（`.cmp-deck`）

零 JavaScript、零焦点陷阱（`input[type="radio"]` 隐藏，点击 `<label>` 切换后 `ArrowRight` 仍能立即翻页）、零高度跳动（CSS Grid `grid-area: 1 / 1` 叠层）、导出 PDF 时自动只保留默认 `checked` 标签页零文字串页泄漏。

### 支持 2–4 个标签页

- Radio 类名：`.cmp-t1` .. `.cmp-t4`
- Label 类名：`.cmp-l1` .. `.cmp-l4`（亦兼容 `.cmp-tab-1` .. `.cmp-tab-4`），可叠加 `.is-warn` / `.is-crimson`（品红警示态）或 `.is-blue`（靛蓝对照态）
- Panel 类名：`.cmp-p1` .. `.cmp-p4`（亦兼容 `.cmp-panel-1` .. `.cmp-panel-4`）

### 标准 HTML 骨架

```html
<div class="cmp-deck">
  <!-- 规则 1：name 与 id 全稿全局唯一，按 slide id 加前缀，如 p07-mode -->
  <input class="cmp-t1" type="radio" name="p07-mode" id="p07-m1" checked>
  <input class="cmp-t2" type="radio" name="p07-mode" id="p07-m2">
  <input class="cmp-t3" type="radio" name="p07-mode" id="p07-m3">

  <div class="cmp-bar">
    <div class="seg-group" role="tablist">
      <label class="seg-btn cmp-l1" for="p07-m1">① 论文宣称 / 基线设置</label>
      <label class="seg-btn cmp-l2 is-crimson" for="p07-m2">② 实测反差 / 问题定位</label>
      <label class="seg-btn cmp-l3 is-blue" for="p07-m3">③ 改进方案与消融</label>
    </div>
    <span class="cmp-bar-meta">可点击上方标签切换视角</span>
  </div>

  <div class="cmp-stack">
    <div class="cmp-panel cmp-p1">
      <!-- Tab 1 内容（同时作为 PDF 导出默认静态页） -->
    </div>
    <div class="cmp-panel cmp-p2">
      <!-- Tab 2 内容 -->
    </div>
    <div class="cmp-panel cmp-p3">
      <!-- Tab 3 内容 -->
    </div>
  </div>
</div>
```

### 硬性避坑约束

1. **严禁**将 `.cmp-deck` 放在 `.zoomable` 容器内部（否则点击标签页会误弹出缩放弹窗）。
2. 全套幻灯片编译为单个 HTML DOM，不同页面复用相同 `name` 或 `id` 会导致跨页串态；`html-deck check` 现已内置自动拦截校验。
3. 导出 PDF 时仅打印默认 `checked` 面板，因此**默认 Tab 1 必须承载完整、自洽的核心结论**。

---

## 2. 论文/作者背景单行条（`.author-strip`）

适合论文精读、文献综述、案例剖析页顶部，单行高度仅 `33px`，不吞噬正文净高：

```html
<div class="author-strip is-agent">
  <div class="as-main">
    <span class="as-name">一作姓名（不确定中文名时保留英文原名）</span>
    <span class="as-role">PhD Student</span>
    <span class="as-affil">所属机构 / 实验室</span>
  </div>
  <div class="as-meta">
    <span class="as-venue">ICLR 2026</span>
    <span class="as-div"></span>
    <span class="as-metric">Spotlight</span>
  </div>
</div>
```

左侧 4px 色条可选修饰类：`.is-agent`（深清华紫）、`.is-arch`（梅子紫）、`.is-infra`（学术靛蓝）、`.is-cv`（品红）、`.is-embodied`（暖青铜金）、`.is-crimson`（品红警示）。

---

## 3. 方向、分类与年份语义标签（`.tag-*`）

清华学术主题内全套零绿色，按领域和年份和谐区分：

- 方向标签：`.tag-agent`（深紫）、`.tag-arch`（梅紫）、`.tag-infra`（靛蓝）、`.tag-cv`（品红）、`.tag-embodied`（青铜金）
- 分类标签：`.tag-c1` / `.tag-c2`（品红）、`.tag-c3` / `.tag-c4`（青铜金）、`.tag-c5`（清华紫）、`.tag-c6`（靛蓝）
- 年份标签：`.tag-2024`（浅灰紫）、`.tag-2025`（浅紫底深紫字）

```html
<div class="tag-row">
  <span class="tag-agent">Agent / RL</span>
  <span class="tag-c1">核心瓶颈</span>
  <span class="tag-2025">2025</span>
</div>
```

---

## 4. LaTeX Booktabs 三线对比表（`.diff-table` & `.swiss-table`）

清华学术预设将 `.swiss-table` 与 `.diff-table` 统一为经典 LaTeX `booktabs` 风格（`2px solid #4A0555` 顶底粗线 + `1.25px solid #7E248C` 表头中线 + 浅紫表头 `#F6F0F8`，零重外框），并默认允许表头与单元格自然换行防止超出 1280px 右边界：

```html
<table class="diff-table compact">
  <thead>
    <tr>
      <th>评测指标</th>
      <th class="num-col">论文宣称 / 基线</th>
      <th class="num-col">复现 / 改进实测</th>
      <th class="num-col">差值</th>
    </tr>
  </thead>
  <tbody>
    <tr class="is-alert">
      <th scope="row">Pass@1（严格评测）</th>
      <td class="num-col"><span class="val-claim is-struck">72.4%</span></td>
      <td class="num-col"><span class="val-real">41.8%</span></td>
      <td class="num-col"><span class="val-delta">-30.6 pp</span></td>
    </tr>
    <tr>
      <th scope="row">端到端吞吐</th>
      <td class="num-col"><span class="val-claim">1.00×</span></td>
      <td class="num-col"><span class="val-real is-teal">2.34×</span></td>
      <td class="num-col"><span class="val-delta is-teal">+134%</span></td>
    </tr>
  </tbody>
</table>
```

- 关键强调行：`.is-alert`（亦兼容 `.is-fraud`，淡品红底）、`.is-warn`（淡金底）
- 数值语义类：`.val-claim`（可加 `.is-struck` 加删除线）、`.val-real`（默认品红，正向结果加 `.is-teal` 映射为清华紫）、`.val-delta`（胶囊徽章，支持 `.is-amber` / `.is-blue` / `.is-teal` / `.is-slate`）

---

## 5. Beamer 证据块（`.evidence-box`）与对照数值对（`.stat-pair`）

```html
<div class="evidence-box is-crimson is-tint">
  <div class="ev-head">
    <span>关键实证：数据泄露排查</span>
    <span class="pill is-crimson">核心发现</span>
  </div>
  <div class="ev-body">
    评测集与微调语料存在 <b>18.4%</b> 的精确子串重合，剔除后指标回落至基线水平。
  </div>
  <div class="ev-code">overlap_ratio = 184 / 1000 (exact 13-gram match)</div>
  <div class="ev-foot"><span>来源：公开仓库 eval_split.jsonl</span><span>复现验证</span></div>
</div>

<div class="stat-pair">
  <div class="sp-col">
    <span class="sp-label">默认协议</span>
    <span class="sp-val is-claim">68.2%</span>
  </div>
  <span class="sp-arrow">→</span>
  <div class="sp-col">
    <span class="sp-label">去重重测</span>
    <span class="sp-val is-real">49.5%</span>
  </div>
</div>
```

---

## 6. 选讲分支与页内一键跳转（`.skip-banner` + `.skip-jump-btn`）

适合 20–45 页长组会/跨方向文献汇报：在专题开头放一条分支横幅与一键跳转按钮，利用 `player.js` 内置 `#slide-<id>` `hashchange` 监听零 JS 瞬间跳往下一大节或总结页：

```html
<div class="skip-banner">
  <div class="sb-main">
    <span class="sb-kicker">OPTIONAL TRACK · 选讲分支</span>
    <h3 class="sb-title">跨领域拓展案例（视觉与具身方向）</h3>
    <p class="sb-desc">若本次组会时间紧张或仅关注大模型推理主线，可直接跳过本小节进入总结与方法论。</p>
  </div>
  <div class="sb-actions">
    <span class="sb-note">本节 6 页 · 约 5 分钟</span>
    <a class="skip-jump-btn" href="#slide-conclusion">跳过本节 → 直达总结与启示</a>
  </div>
</div>
```

`href` 目标 `#slide-<id>` 必须与目标页的 `slide.id` 完全一致；`html-deck check` 会自动验证目标页存在且真实点击后 `scrollTop === 0`。

---

## 7. 清华紫封面与极简收尾骨架

### 封面（14px 左侧清华紫立柱 + 顶部细紫线）

```html
<p class="masthead-eyebrow">TSINGHUA UNIVERSITY · LAB SEMINAR</p>
<h1>报告主标题：<em>核心关键词高亮</em></h1>
<p class="cover-sub">一句话说明本场汇报的研究范围、主线结构与核心问题。</p>
<div class="cover-meta">
  <span><b>汇报人：</b>姓名</span>
  <span><b>单位：</b>清华大学 · 院系/实验室</span>
  <span><b>日期：</b>2026 年 12 月</span>
</div>
```

### 极简收尾（6px 顶部紫条 + 纯净居中）

```html
<div class="closing-stage">
  <p class="closing-eyebrow">Q &amp; A · DISCUSSION</p>
  <h1 class="closing-title">感谢聆听</h1>
  <div class="closing-accent"></div>
  <p class="closing-sub">欢迎各位老师与同学批评指正、交流讨论</p>
</div>
```
