# HTML Deck · 学术演示引擎插件（v0.3.0）

基于零外部运行时依赖的 [`html-deck`](https://github.com/xiaohongrsx/html-deck) 引擎封装的 Antigravity 演示制作插件，适用于课堂展示、通识汇报、组会进度复盘、论文精读与技术方案答辩。

## 包含组件

- **Skill ([`skills/html-deck/SKILL.md`](skills/html-deck/SKILL.md))**：核心数据契约（`content.mjs`）、离线 KaTeX 标签模板写法、场景化开场与冷受众自洽准则、实验透明（`.exp-cfg-bar`）、反 AI 包装腔与极简收尾规范、演讲者视图第一人称实时提词工作流，以及无头浏览器 + PDF 打印双重验收门禁。
- **Swiss-Engineering 视觉预设 ([`skills/html-deck/references/swiss-theme.css`](skills/html-deck/references/swiss-theme.css))**：开箱即用的学术/工程主题起步模板，内置三级冷灰表面高度、七组语义色阶、教室投影可读性字号下限、底边 `3.5px` `.score-bar` 表格微条、极简 `.closing-stage` 收尾与两大引擎守卫（`@media print` `.slide[hidden]` 镜像防 PDF 截断、`.split { flex: 0 0 auto; }` + `.stack.fill-cards` 齐平右栏）。
- **编辑工艺与引擎避坑手册 ([`skills/html-deck/references/editorial-craft-and-pitfalls.md`](skills/html-deck/references/editorial-craft-and-pitfalls.md))**：同源 Matplotlib 300 dpi 绘图规范、Mode A（纯正交 SVG）/ Mode B（HTML Grid + 真 KaTeX + SVG 连线层）双模示意图法则，以及 5 项实战 `html-deck` 引擎避坑解法。
- **Subagent ([`agents/deck-author.md`](agents/deck-author.md))**：专属幻灯片与讲稿排版子智能体。在独立上下文中套用 Swiss 主题编写多页 `content.mjs`、清理 `.preview/*.png` 并运行 `html-deck check --shots --sync --pdf`，同步完成页面截图、讲者视图零滚动提词与导出 PDF 真实页面渲染的闭环巡检。

## 安装前置条件

1. 本机安装 **Node.js ≥ 22** 以及 Chrome 或 Edge（供无头浏览器版心自检与 PDF 导出使用）。
2. 在 `html-deck` 仓库根目录运行 `npm link` 全局注册 `html-deck` 命令，再执行一键安装脚本（Windows 运行 `.\install-plugin.ps1`，macOS/Linux 运行 `bash ./install-plugin.sh`）将本目录复制到 `~/.gemini/config/plugins/html-deck/`。
3. 重启 Antigravity，并在 Plugins Manager 中启用 `html-deck`。

## 一次构建的产物

1. **`index.html`**：单文件离线网页（图片、图标、按需 KaTeX WOFF2 字体全部 base64 内联，严格 `CSP: default-src 'none'`）。打开后按 <kbd>N</kbd> 弹出双窗口双向同步演讲者提词视图（右栏直接呈现第一人称简要口播 `notes`，无需滚动即可开讲），按 <kbd>O</kbd> 查看目录，按 <kbd>B</kbd> 黑屏，点击 `.zoomable` 图容器静默整屏缩放。
2. **`讲稿.md`**：自动汇总讲述逻辑表、逐页计划与累计时间区间、完整逐字口播稿（`script`）、承接过渡句（`transition`）与出处（`sources`）。
3. **`export/slides.pdf` / `export/slide-*.png`**：16:9 矢量 PDF 与默认 2× 超采样（`2560×1440`）高清 PNG。

## 常用提示词示例

- 「把当前目录下的专题研究和实验数据整理成一份 10 分钟课堂汇报 PPT，套用 Swiss 主题、写好第一人称讲者提词稿，顺便导出 PDF」
- 「把这份实验日志做成 12 页组会进度复盘 slides（结论先行），先和我对齐 `stages` 和 `logic` 大纲」
- 「帮我清理旧截图并跑一遍完整版心、讲者视图和 PDF 打印一致性自检，把溢出页和打印裁切都修干净」
