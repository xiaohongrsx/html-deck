# HTML Deck · 学术演示引擎插件（v0.4.0）

基于零外部运行时依赖的 [`html-deck`](https://github.com/xiaohongrsx/html-deck) 引擎封装的 Antigravity 演示制作插件，适用于清华及高校学术组会、论文精读、文献综述、开题/中期/结题答辩、课堂展示与工程方案评审。

## 包含组件

- **Skill ([`skills/html-deck/SKILL.md`](skills/html-deck/SKILL.md))**：双视觉预设路由（Swiss-Engineering vs 清华学术组会）、`content.mjs` 数据契约与 `>15` 页 `slides/*.mjs` 模块拆分规范、纯 CSS `.cmp-deck` 对比标签页与 `.skip-jump-btn` 一键跳节、离线 KaTeX 标签模板写法、冷受众自洽与零内部暗码/作者原名规范、演讲者视图第一人称实时提词工作流，以及全页全 Tab 横纵版心 + PDF 打印双重验收门禁。
- **Preset A — Swiss-Engineering 视觉预设 ([`skills/html-deck/references/swiss-theme.css`](skills/html-deck/references/swiss-theme.css))**：面向工科系统架构、课堂实验展示与产品方案，柔灰 `#F6F7F9` 底板 + 工程点阵图纸 + 青绿/工程蓝七组语义色阶，内置 `.cmp-deck`、`.skip-jump-btn`、`.exp-cfg-bar`、`.swiss-table .score-bar`、`.panel-defer` 与极简 `.closing-stage`。
- **Preset B — 清华学术组会预设 ([`skills/html-deck/references/tsinghua-seminar-theme.css`](skills/html-deck/references/tsinghua-seminar-theme.css))**：面向清华大学及高校 CS/AI 组会、论文精读与学术答辩，纯白 `#FFFFFF` 底板 + 官方清华紫 `#660874`/`#4A0555` + 品红 `#B01E3A` + 学术靛蓝 `#2B4C7E` + 青铜金 `#9A631A`（**全稿零绿色/零青色**）、Beamer 导航栏、LaTeX `booktabs` 三线表与 `14px` 封面左紫柱；配套组件手册 [`tsinghua-components.md`](skills/html-deck/references/tsinghua-components.md) 与跨平台同源 Matplotlib 模板 [`plot_style_thu.py`](skills/html-deck/references/plot_style_thu.py)。
- **编辑工艺、引擎避坑与全状态审计**：[`editorial-craft-and-pitfalls.md`](skills/html-deck/references/editorial-craft-and-pitfalls.md)（双预设色阶、双模绘图法与 8 项实战避坑解法）与 [`verify_deck_all_tabs.py`](skills/html-deck/references/verify_deck_all_tabs.py)（PyMuPDF 隐藏 Tab 文字防泄露 + 全库禁用正则扫描）。
- **Subagent ([`agents/deck-author.md`](agents/deck-author.md))**：专属幻灯片与讲稿排版子智能体，在独立上下文中按场景选用双预设编写内容并闭环通过全状态版心与 PDF 巡检。

## 安装前置条件

1. 本机安装 **Node.js ≥ 22** 以及 Chrome 或 Edge（供无头浏览器版心自检与 PDF 导出使用）。
2. 在 `html-deck` 仓库根目录运行 `npm link` 全局注册 `html-deck` 命令，再执行一键安装脚本（Windows 运行 `.\install-plugin.ps1`，macOS/Linux 运行 `bash ./install-plugin.sh`）将本目录复制到 `~/.gemini/config/plugins/html-deck/`。
3. 重启 Antigravity，并在 Plugins Manager 中启用 `html-deck`。

## 一次构建的产物

1. **`index.html`**：单文件离线网页（图片、图标、按需 KaTeX WOFF2 字体全部 base64 内联，严格 `CSP: default-src 'none'`）。打开后按 <kbd>N</kbd> 弹出双窗口双向同步演讲者提词视图，按 <kbd>O</kbd> 查看目录，按 <kbd>B</kbd> 黑屏，点击 `.zoomable` 图容器静默整屏缩放，支持纯 CSS `.cmp-deck` 多标签页切换与 `#slide-id` 一键跳节。
2. **`讲稿.md`**：自动汇总讲述逻辑表、逐页计划与累计时间区间、完整逐字口播稿（`script`）、承接过渡句（`transition`）与出处（`sources`）。
3. **`export/slides.pdf` / `export/slide-*.png`**：16:9 矢量 PDF（自动隐藏未选中 Tab 面板零重影）与默认 2× 超采样（`2560×1440`）高清 PNG。
