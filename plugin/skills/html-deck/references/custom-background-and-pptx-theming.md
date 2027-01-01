# 实景背景图、母版水印、校徽与 `.pptx` 模板贴图指南

本手册沉淀了在 `html-deck`（v0.4.0，`1280×720` 单文件离线引擎）中为封面/封底贴全屏实景照片背景（如清华二校门）、为正文页铺母版淡水印（如清华学堂）、为页眉自动贴右上角校徽，以及逆向还原用户指定 `.pptx` 模板母版的标准工程做法。

> **与既有双预设的关系**：本技法既可独立构建「清华人文/校园实景照片模板」（如二校门封面 + 清华学堂底纹 + 紫校徽），也可叠加到 Preset A（`swiss-theme.css`）或 Preset B（`tsinghua-seminar-theme.css`）之上，100% 兼容离线单文件 CSP、`html-deck check --shots --sync --pdf` 全状态几何校验与 16:9 矢量 PDF 导出。

---

## 1. 为什么常规“贴背景图”写法在 `html-deck` 里会翻车？

在 `html-deck` 中切勿直接照搬普通网页的贴图习惯，以下 4 种常规写法都会踩中引擎硬约束：

| 常见错误写法 | 真实根因（`src/build.mjs` / `src/check.mjs`） | 正确解法 |
| --- | --- | --- |
| 在 `theme.css` 写 `background-image: url("images/bg.jpg")` | `build.mjs` 原样内联 `theme.css`，**不解析 CSS 里的相对 `url(...)`**；且页面强制 `CSP: default-src 'none'; img-src data:;`，相对路径会被静默拦截导致白底无图。 | 在 `slides[0].html` 顶部注入**一份** `<style>:root { --bg-cover: url("${image(...)}"); ... }</style>`，走 `data:` URI 内联。 |
| 在 `.slide-content` 里放全屏 `<img class="slide-bg">` | `check.mjs` 会扫描 `section.slide` 内每个可见 `<img>` 的几何边界（`left < 16`、`right > 1264`、`bottom > footerTop - 1.5`）并按 `.slide-content` 直接子元素计算 `spare`，导致**全页报 `left/right/bottom-overflow` 与负余量**。 | 背景图与校徽一律通过 CSS `background-image` 挂在 `.slide`、`header::after`、`.slide-content::after` 上；`<style>` 本身是 `display: none`，完全不干扰 `check.mjs`。 |
| 每页 `html` 里各写一次 `style="background-image: url(${image(...)})"` | 同一张背景图被重复 base64 编码 N 次，15 页即可把单文件 `index.html` 撑大 10–20 倍。 | 只在第 1 页（`slides[0].html`）注入**唯一一份** `:root` CSS 变量；即使翻页后 Slide 0 挂上 `hidden` 属性，其中的 `<style>` 在浏览器渲染、讲者预览与 `@media print` 下仍全局生效（**1× 体积**）。 |
| 忘记在 `@media print` 镜像 `.slide[hidden]` | `deck.css` 打印样式使用 `.slide[hidden]`（优先级 `(0,2,0)`），会覆盖仅写 `.slide.cover`（`(0,2,0)` 但在前）或 `.slide`（`(0,1,0)`）的自定义内边距，造成导出 PDF 第 2..N 页移位或底图丢失。 | 在 `theme.css` 末尾镜像 `.slide, .slide[hidden]` 与 `.slide.cover, .slide.cover[hidden], .slide.ending, .slide.ending[hidden]` 的 `padding` 与 `print-color-adjust: exact`。 |

---

## 2. 核心技法：单份 Base64 `:root` CSS 变量注入（零膨胀 · 过 CSP · 过 `check.mjs`）

### 第 1 步：准备优化后的背景与徽标文件

将处理好的图片放入 `<deck>/images/`，严格控制体量以防单文件过大：
- **封面/封底实景图**（如 `bg-cover-erxiaomen.jpg`）：按原模板裁剪成精确 `16:9`（约 `1600×900` JPEG，`250–400 KB`）。
- **正文母版淡水印**（如 `bg-master-xuetang.jpg`）：若原图是半透明 PNG，先合成到纯白 `#FFFFFF` 底上再转 JPEG（`1280×720`，`60–90 KB`）。
- **页眉/封面品牌校徽**（如 `tsinghua-logo-purple.png`）：裁掉上下多余透明死边，保持透明背景 PNG（宽约 `400px`，`< 60 KB`）。

> **内置清华校园实景素材包（开箱即用）**：本插件已直接内置处理好的 3 张清华实景母版素材于同目录 [`tsinghua-photo/`](tsinghua-photo/)（即 `<插件目录>/skills/html-deck/references/tsinghua-photo/`）：
> - `bg-cover-erxiaomen.jpg`（`1600×900`，357 KB，清华二校门封面/封底）
> - `bg-master-xuetang.jpg`（`1280×720`，71 KB，清华学堂纯白底淡水印）
> - `tsinghua-logo-purple.png`（`411×143`，55 KB，裁边透明清华紫校徽）
>
> 制作清华实景风格展示时直接复制到 `<deck>/images/` 即可复用；若用户提供了其他院系或老师的 `.pptx` 模板，则按 §4 现场提取。

### 第 2 步：在 `content.mjs` 第 1 页注入唯一一份 `<style>`

```js
// content.mjs（长汇报模块化拆分时放在 01_opening.mjs 第 1 页即可）
export const slides = ({code, image, math}) => {
  const assetVars = `<style>
  :root {
    --bg-cover: url("${image("bg-cover-erxiaomen.jpg")}");
    --bg-master: url("${image("bg-master-xuetang.jpg")}");
    --logo-brand: url("${image("tsinghua-logo-purple.png")}");
  }
</style>`;

  return [
    {
      id: "cover",
      short: "封面",
      kind: "cover",
      stage: null,
      heading: "主标题",
      seconds: 20,
      footer: "课程或汇报名称 · Tsinghua University",
      html: `${assetVars}
        <p class="cover-kicker">TSINGHUA UNIVERSITY · SEMINAR</p>
        <h1>主标题</h1>
        <p class="cover-sub">副标题或核心问题</p>
        <div class="cover-rule"></div>
        <p class="cover-meta">汇报人姓名<span class="cover-date">2026 年 12 月 · 清华大学</span></p>`,
      notes: ["..."],
    },
    // 其余页面直接复用 :root 变量，无需再调用 image()
  ];
};
```

---

## 3. 清华校园实景模板 CSS 骨架（二校门封面/封底 + 清华学堂底纹 + 紫校徽）

以下骨架来自真实清华课程/人文展示母版（`960×540pt` = `1280×720px` 精确 `4/3` 换算），已在 12 页实景展示与 PDF 导出中零溢出验证通过。可直接作为 `theme.css` 基础（如需与 Preset B 结合，保留其中组件样式并覆盖 `.slide` / `header` / `.slide.cover` 区块即可）：

```css
:root {
  --paper: #ffffff;
  --ink: #27212b;
  --ink-strong: #0d0d0d;
  --muted: #595959;
  --subtle: #76707c;
  --line: #ddd8e2;
  --soft: #f6f4f8;

  /* 清华实景模板色阶 */
  --th-plum: #441351;        /* 封面底部紫渐变与底座 */
  --th-purple: #6c2280;      /* 页眉 2px 通栏分割线与主强调 */
  --th-purple-sub: #6a287c;  /* 副标题/栏标题紫 */
  --th-orchid: #912c8d;      /* 渐变过渡停靠色 */
  --purple-soft: #f3ecf6;

  /* 正文水印白雾遮罩强度：0.42–0.52 兼顾清华学堂隐约可见与 WCAG AAA 正文对比度；设 1 则切纯白 */
  --content-bg-veil: 0.48;
}

/* 1. 正文画布：纯白底 + 清华学堂母版淡水印 */
.slide {
  padding: 24px 48px 18px;
  gap: 16px;
  isolation: isolate;
  overflow: hidden;
  background-color: var(--paper);
  background-image:
    linear-gradient(
      rgba(255, 255, 255, var(--content-bg-veil)),
      rgba(255, 255, 255, var(--content-bg-veil))
    ),
    var(--bg-master, none);
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

/* 2. 正文页眉：通栏 2px 清华紫分割线 + 右上角自动挂载清华校徽 */
.slide:not(.cover):not(.ending) > header {
  position: relative;
  padding-right: 132px; /* 给右上角校徽留出安全净空 */
  padding-bottom: 10px;
  border-bottom: 2px solid var(--th-purple);
}
.slide:not(.cover):not(.ending) > header::after {
  content: "";
  position: absolute;
  right: 0;
  bottom: 9px;
  width: 108px;
  height: 38px;
  background: var(--logo-brand, none) right center / contain no-repeat;
  pointer-events: none;
}
.slide h2::after { display: none; } /* 替换为上方 header 通栏紫线 */

/* 3. 封面 (.cover) 与首尾呼应封底 (.ending)：二校门实景 + 14° 紫渐变 + 半透明白雾带 + 41px 深紫底座 */
.slide.cover,
.slide.ending {
  padding: 0;
  gap: 0;
  justify-content: flex-end;
  background-color: var(--th-plum);
  background-image:
    linear-gradient(14deg, #441351 0%, rgba(145, 44, 141, 0) 62%),
    var(--bg-cover, none);
  background-size: 100% 100%, cover;
  background-position: center, center bottom;
  background-repeat: no-repeat;
}
.slide.ending > header { display: none; }

.slide.cover .slide-content,
.slide.ending .slide-content {
  position: relative;
  flex: 0 0 349px;
  margin-top: 330px; /* 顶部 0..330px 完整露出二校门门额与蓝天 */
  padding: 32px 268px 24px 92px;
  background: rgba(255, 255, 255, 0.85);
  justify-content: center;
  gap: 0;
}
.slide.cover .slide-content::after,
.slide.ending .slide-content::after {
  content: "";
  position: absolute;
  right: 44px;
  top: 28px;
  width: 194px;
  height: 68px;
  background: var(--logo-brand, none) right top / contain no-repeat;
  pointer-events: none;
}
.cover-rule {
  width: 620px;
  height: 3px;
  background: rgba(68, 19, 81, 0.79);
  margin: 16px 0 14px;
}

/* 关键技巧：让 .slide-footer 自然落在底部 41px 深紫底座内，保证 check.mjs spare > 0 */
.slide.cover .slide-footer,
.slide.ending .slide-footer {
  height: 41px;
  padding: 0 48px;
  border-top: 0;
  align-items: center;
  color: rgba(255, 255, 255, 0.78);
  background: transparent;
}

/* 4. 打印 / PDF 导出必备守卫（抵消 deck.css 的 .slide[hidden] 优先级） */
@media print {
  .slide,
  .slide[hidden] {
    padding: 24px 48px 18px;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .slide.cover,
  .slide.cover[hidden],
  .slide.ending,
  .slide.ending[hidden] {
    padding: 0;
  }
}
```

> **若课程/汇报规定「页码不投屏」**：严禁把 `.slide-footer` 设为 `display: none`（会导致 `check.mjs` 找不到页脚基准线或算错余量）；正确做法是保留 `.slide-footer` 正常文档流，仅对右侧页码元素设 `.slide-footer > span:last-child { visibility: hidden; }`。

---

## 4. 从任意参考 `.pptx` 逆向提取母版背景的 5 步规程

当用户提供一个 `.pptx` 模板要求「背景和风格参照这个做」时，按以下 5 步无损提取（**严禁修改原 `.pptx`**）：

1. **解包到临时目录**：`.pptx` 本质是 ZIP，解压到 scratch 目录，重点检视：
   - `ppt/theme/theme1.xml`（主色表与字体族）；
   - `ppt/slideMasters/slideMaster1.xml` 与 `ppt/slideLayouts/*.xml`（`<p:bg>` 全局母版底图与装饰条）；
   - `ppt/slides/slide1.xml`（封面底图、`<a:srcRect l/t/r/b>` 精确裁切万分比、`<a:gradFill>` 渐变角度与色标、`<a:alpha>` 雾带透明度）；
   - `ppt/media/*`（原始未压缩图片）。
2. **渲染几页参考图目测确认**：用 PowerPoint COM / LibreOffice 导出关键页 PNG 并用 `read_file` 目测（重点看封面、典型正文页、末页），避免只看 XML 漏掉图层叠放关系或遮罩透明度。
3. **剥离个人/无关信息，只留机构视觉基因**：
   - **保留**：校园/建筑封面底图、母版淡水印、学校官方校徽、主辅色系、页眉分割线、字体声音搭配与留白比例。
   - **剥离**：原 PPT 作者姓名/职称/日期、无关实验室名称、第三方合作机构徽标、临时高亮贴纸框与动画堆叠碎片。
4. **按精确裁剪比与体积预算预处理图片**：
   - 按 XML 的 `<a:srcRect>`（单位 `1/100000`）先裁剪再缩放到 16:9（如 `1600×900`），避免浏览器 `background-size: cover` 居中裁切把建筑门额切歪；
   - 透明 PNG 水印合到白底转 JPEG，校徽裁净透明边距，控制全部模板素材合计 `< 550 KB`。
5. **用 `html-deck check` + PDF 栅格化闭环验收**：
   - 必跑 `html-deck check "<目录>" --shots --sync --pdf`，确认全页 `overflow === 0`、零 `img` 越界违规、封面/封底与正文 `spare >= 20px`；
   - 导出 `export/slides.pdf` 后用 PyMuPDF 栅格化第 1 页、第 2 页与末页目测检查，确认二校门/实景封面满幅无白边、正文淡水印柔和清晰、校徽不遮标题。
