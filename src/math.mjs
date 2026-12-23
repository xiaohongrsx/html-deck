/* ============================================================================
   math.mjs — 构建期离线数学公式渲染（KaTeX → HTML+MathML + base64 WOFF2 内联）
   特性：
   1. 支持标签模板 math`\nabla_\theta J(\theta)`（无需双反斜杠转义）与函数调用 math(tex, displayMode)
   2. math.block`...` / mathBlock(...) 生成带版式容器的块级公式；math.clean`...` 生成无底色居中公式
   3. 仅当页面实际出现 .katex 时才内联 KaTeX 样式与 WOFF2 字体，无公式 deck 零体积开销
   ========================================================================== */
import fs from "node:fs/promises";
import path from "node:path";
import {createRequire} from "node:module";
import {fileURLToPath} from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const KATEX_DIR = path.join(HERE, "vendor", "katex");
const require = createRequire(import.meta.url);

let katexInstance = null;
let cachedCssPromise = null;

function getKatex() {
  if (!katexInstance) {
    const mod = require(path.join(KATEX_DIR, "katex.min.cjs"));
    katexInstance = mod.default ?? mod;
  }
  return katexInstance;
}

function resolveTex(first, rest) {
  if (Array.isArray(first) && Array.isArray(first.raw)) {
    return {tex: String.raw({raw: first.raw}, ...rest), option: undefined};
  }
  return {tex: String(first ?? ""), option: rest[0]};
}

export function renderMath(tex, options = false) {
  const opts = typeof options === "boolean" ? {displayMode: options} : (options || {});
  try {
    return getKatex().renderToString(String(tex), {
      throwOnError: true,
      strict: false,
      output: "htmlAndMathml",
      ...opts,
    });
  } catch (error) {
    throw new Error(`数学公式语法错误：${error.message}\n  公式：${tex}`);
  }
}

export function math(first, ...rest) {
  const {tex, option} = resolveTex(first, rest);
  return renderMath(tex, option ?? false);
}

export function mathBlock(first, ...rest) {
  const {tex, option} = resolveTex(first, rest);
  const cls = typeof option === "string" && option.trim() ? ` ${option.trim()}` : "";
  return `<div class="equation${cls}">${renderMath(tex, true)}</div>`;
}

export function mathClean(first, ...rest) {
  const {tex} = resolveTex(first, rest);
  return `<div class="equation clean">${renderMath(tex, true)}</div>`;
}

math.block = mathBlock;
math.clean = mathClean;

export async function getKatexStyles() {
  if (!cachedCssPromise) {
    cachedCssPromise = (async () => {
      let css = await fs.readFile(path.join(KATEX_DIR, "katex.min.css"), "utf8");
      const fontFaces = Array.from(css.matchAll(/@font-face\{[^}]+\}/g));
      for (const match of fontFaces) {
        const fontName = match[0].match(/fonts\/([A-Za-z0-9_.-]+\.woff2)/)?.[1];
        if (!fontName) throw new Error("KaTeX @font-face 缺少 WOFF2 字体源");
        const bytes = await fs.readFile(path.join(KATEX_DIR, "fonts", fontName));
        const replacement = match[0].replace(
          /src:[^;}]+;?/,
          `src:url(data:font/woff2;base64,${bytes.toString("base64")}) format("woff2");`,
        );
        css = css.replace(match[0], replacement);
      }
      if (/url\((?:["'])?fonts\//.test(css)) {
        throw new Error("KaTeX 样式仍残留外部字体引用，违反单文件离线约束");
      }
      return css;
    })();
  }
  return cachedCssPromise;
}
