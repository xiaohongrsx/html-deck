/* ============================================================================
   check.mjs — 自检：静态 DOM / 全页全 Tab 横纵版心 / 交互与锚点 / 双窗口同步 / PDF 页数
   ========================================================================== */
import path from "node:path";
import {pathToFileURL} from "node:url";
import {startBrowser, sleep, waitFor} from "./chrome.mjs";

const STATIC_DOM_AUDIT = `(() => {
  const errors = [];
  const warnings = [];

  // 1. Global DOM id uniqueness across all slides & SVGs (catches duplicate radio ids and SVG <defs> ids)
  const idMap = new Map();
  for (const el of document.querySelectorAll("[id]")) {
    const id = el.id;
    if (!id) continue;
    const sec = el.closest("section.slide");
    const loc = (sec ? sec.id.replace(/^slide-/, "") : "shell") + ":<" + el.tagName.toLowerCase() + ">";
    if (!idMap.has(id)) idMap.set(id, []);
    idMap.get(id).push(loc);
  }
  const duplicateIds = [];
  for (const [id, locs] of idMap.entries()) {
    if (locs.length > 1) {
      duplicateIds.push({id, locs});
      if (duplicateIds.length <= 15) {
        errors.push(\`重复 DOM id="\${id}"（\${locs.join(", ")}）\`);
      }
    }
  }

  // 2. .cmp-deck invariants (radio name uniqueness, local label[for], default checked, no .zoomable ancestor)
  const cmpDecks = [...document.querySelectorAll("section.slide .cmp-deck")];
  const nameToSlides = new Map();
  for (let i = 0; i < cmpDecks.length; i++) {
    const deckEl = cmpDecks[i];
    const slideId = deckEl.closest("section.slide")?.id.replace(/^slide-/, "") || "unknown";
    if (deckEl.closest(".zoomable")) {
      errors.push(\`第 \${slideId} 页：.cmp-deck 严禁嵌套在 .zoomable 内部\`);
    }
    const radios = [...deckEl.querySelectorAll('input[type="radio"]')];
    const names = new Set(radios.map(r => r.getAttribute("name") || ""));
    if (radios.length > 0) {
      if (names.size !== 1 || names.has("")) {
        errors.push(\`第 \${slideId} 页 .cmp-deck #\${i + 1}：radio name 无效或不统一（\${[...names].join(", ")}）\`);
      } else {
        const rname = [...names][0];
        if (!nameToSlides.has(rname)) nameToSlides.set(rname, []);
        nameToSlides.get(rname).push(slideId);
      }
      const radioIds = new Set(radios.map(r => r.id).filter(Boolean));
      if (radioIds.size !== radios.length) {
        errors.push(\`第 \${slideId} 页 .cmp-deck #\${i + 1}：存在缺失或重复的 radio id\`);
      }
      if (!radios.some(r => r.hasAttribute("checked"))) {
        errors.push(\`第 \${slideId} 页 .cmp-deck #\${i + 1}：缺少默认 checked 的 radio\`);
      }
      for (const lbl of deckEl.querySelectorAll("label[for]")) {
        const target = lbl.getAttribute("for");
        if (!radioIds.has(target)) {
          errors.push(\`第 \${slideId} 页 .cmp-deck：label[for="\${target}"] 未匹配本组件内 radio id\`);
        }
      }
    }
  }
  for (const [rname, slides] of nameToSlides.entries()) {
    if (slides.length > 1) {
      errors.push(\`radio name="\${rname}" 被多个 .cmp-deck 复用（\${slides.join(", ")}）\`);
    }
  }

  // 3. In-slide #slide-... jump links target existence
  const slideIds = new Set([...document.querySelectorAll("section.slide")].map(s => s.id.replace(/^slide-/, "")));
  const jumpLinks = [];
  for (const a of document.querySelectorAll('section.slide a[href^="#slide-"]')) {
    const fromSlide = a.closest("section.slide")?.id.replace(/^slide-/, "") || "unknown";
    const href = a.getAttribute("href") || "";
    const targetSlide = href.replace(/^#slide-/, "");
    if (!slideIds.has(targetSlide)) {
      errors.push(\`第 \${fromSlide} 页：跳转锚点 \${href} 指向不存在的幻灯片\`);
    } else {
      jumpLinks.push({fromSlide, href, targetSlide});
    }
  }

  // 4. Forbidden web-UI hint strings (warning only)
  const badHints = ["点击放大", "Click to zoom", "click to zoom"];
  for (const sec of document.querySelectorAll("section.slide")) {
    const text = sec.textContent || "";
    for (const bad of badHints) {
      if (text.includes(bad)) {
        warnings.push(\`第 \${sec.id.replace(/^slide-/, "")} 页包含网页提示字样 "\${bad}"\`);
        break;
      }
    }
  }

  return {
    cmpDeckCount: cmpDecks.length,
    jumpLinks,
    errors,
    warnings,
  };
})()`;

const INSPECT_ACTIVE_STATE = (slideIdx, tabLabel) => `(() => {
  const slide = document.querySelector(".slide:not([hidden])");
  const slideRect = slide.getBoundingClientRect();
  const sx = slideRect.width / 1280 || 1;
  const sy = slideRect.height / 720 || 1;
  const content = slide.querySelector(".slide-content");
  const footer = slide.querySelector(".slide-footer");
  const footerRect = footer ? footer.getBoundingClientRect() : null;
  const footerTop = footerRect ? (footerRect.top - slideRect.top) / sy : 720;

  const isVisible = el => {
    let cur = el;
    while (cur && cur !== slide) {
      const cs = getComputedStyle(cur);
      if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) === 0) return false;
      cur = cur.parentElement;
    }
    const r = el.getBoundingClientRect();
    return r.width > 0.5 && r.height > 0.5;
  };

  const describe = el => {
    const tag = el.tagName.toLowerCase();
    const cls = typeof el.className === "string"
      ? el.className.trim().split(/\\s+/).slice(0, 3).join(".")
      : "";
    const txt = (el.textContent || "").trim().replace(/\\s+/g, " ").slice(0, 32);
    return tag + (cls ? "." + cls : "") + (txt ? " [" + txt + "]" : "");
  };

  const contentBoxes = content
    ? [...content.children].filter(isVisible).map(node => (node.getBoundingClientRect().bottom - slideRect.top) / sy)
    : [];
  const maxDirectBottom = contentBoxes.length ? Math.max(...contentBoxes) : 0;
  const spare = Math.round((footerTop - maxDirectBottom) * 10) / 10;
  const overflow = Math.max(0, slide.scrollHeight - slide.clientHeight);

  const violations = [];
  const selectors = [
    "table", "tr", "td", "th", ".evidence-box", ".cmp-panel", ".cmp-bar",
    ".author-strip", ".exp-cfg-bar", ".split > *", "figure", "img", "svg",
    ".pillar-card", ".regime-card", ".panel", ".card", ".katex-display",
    ".kpi-cell", ".kpi-card", ".skip-banner", ".takeaway-bar"
  ].join(", ");

  for (const el of slide.querySelectorAll(selectors)) {
    if (el.closest(".slide-footer")) continue;
    if (!isVisible(el)) continue;
    const r = el.getBoundingClientRect();
    const left = (r.left - slideRect.left) / sx;
    const right = (r.right - slideRect.left) / sx;
    const bottom = (r.bottom - slideRect.top) / sy;

    if (right > 1280 - 16 + 0.5) {
      violations.push({
        kind: "right-overflow",
        px: Math.round((right - 1264) * 10) / 10,
        el: describe(el),
      });
    }
    if (left < 16 - 0.5) {
      violations.push({
        kind: "left-overflow",
        px: Math.round((16 - left) * 10) / 10,
        el: describe(el),
      });
    }
    if (bottom > footerTop - 1.5) {
      violations.push({
        kind: "bottom-overflow",
        px: Math.round((bottom - footerTop) * 10) / 10,
        el: describe(el),
      });
    }
    if (el.tagName === "TABLE" && el.parentElement) {
      const pr = el.parentElement.getBoundingClientRect();
      const diff = (r.right - pr.right) / sx;
      if (diff > 2.0) {
        violations.push({
          kind: "table-wider-than-parent",
          px: Math.round(diff * 10) / 10,
          el: describe(el),
        });
      }
    }
  }

  const scrollContainers = [slide, ...slide.querySelectorAll(".cmp-panel, .split > *, .author-strip, .exp-cfg-bar")];
  for (const el of scrollContainers) {
    if (el !== slide && !isVisible(el)) continue;
    if (el.scrollWidth > el.clientWidth + 2) {
      violations.push({
        kind: "scroll-overflow-x",
        px: Math.round(el.scrollWidth - el.clientWidth),
        el: describe(el),
      });
    }
  }
  if (overflow > 1) {
    violations.push({kind: "slide-scroll-y", px: overflow, el: "section.slide"});
  }
  const navBar = slide.querySelector(".story-position");
  if (navBar && isVisible(navBar)) {
    const nr = navBar.getBoundingClientRect();
    if (nr.height / sy > 32) {
      violations.push({kind: "nav-wrapped", px: Math.round(nr.height / sy), el: "div.story-position"});
    }
  }

  const hasTableRight = violations.some(v => v.kind === "right-overflow" && v.el.startsWith("table"));
  const deduped = violations.filter(v => {
    if (hasTableRight && v.kind === "right-overflow" && /^(tr|td|th)\\b/.test(v.el)) return false;
    return true;
  });

  return {
    slideIdx: ${slideIdx},
    id: slide.id.replace(/^slide-/, ""),
    tab: ${JSON.stringify(tabLabel)},
    overflow,
    spare,
    violations: deduped.slice(0, 10),
    totalViolations: deduped.length,
  };
})()`;

const clickAt = async (page, x, y) => {
  await page.send("Input.dispatchMouseEvent", {type: "mousePressed", x, y, button: "left", clickCount: 1});
  await page.send("Input.dispatchMouseEvent", {type: "mouseReleased", x, y, button: "left", clickCount: 1});
};

export async function checkDeck({dir = ".", shots = false, sync = false, pdf = false, quiet = false} = {}) {
  const deckDir = path.resolve(dir);
  const entry = pathToFileURL(path.join(deckDir, "index.html")).href;
  const previewDir = path.join(deckDir, ".preview");
  const failures = [];
  const log = line => { if (!quiet) console.log(line); };
  const check = (ok, label, extra = "") => {
    log(`${ok ? "✓" : "✗"} ${label}${extra ? ` — ${extra}` : ""}`);
    if (!ok) failures.push(label);
  };

  const browser = await startBrowser();
  const main = await browser.connectFirst();
  const consoleErrors = [];
  await main.send("Log.enable").catch(() => {});
  main.on("Runtime.exceptionThrown", params => {
    consoleErrors.push(params?.exceptionDetails?.text || "Runtime exception");
  });
  main.on("Log.entryAdded", params => {
    if (params?.entry?.level === "error") consoleErrors.push(params.entry.text || "Console error");
  });

  try {
    await main.load(entry);
    const count = await main.evaluate("document.querySelectorAll('.slide').length");

    // 1. Static DOM audit (duplicate ids, .cmp-deck invariants, jump links, UI hints)
    const staticAudit = await main.evaluate(STATIC_DOM_AUDIT);
    check(
      staticAudit.errors.length === 0,
      "静态 DOM 与交互结构校验",
      staticAudit.errors.length
        ? staticAudit.errors.slice(0, 5).join("；")
        : (staticAudit.cmpDeckCount ? `${staticAudit.cmpDeckCount} 个 .cmp-deck 均合法` : "无重复 id / 悬空锚点"),
    );
    if (!quiet && staticAudit.warnings.length) {
      for (const w of staticAudit.warnings) console.log(`! ${w}`);
    }

    // 2. Per-slide & per-tab geometry + interaction audit
    const rows = [];
    const layoutViolations = [];
    const toggleFailures = [];
    let statesChecked = 0;
    let totalCmpDecksTested = 0;

    for (let index = 0; index < count; index++) {
      await main.evaluate(`deck.goTo(${index})`);
      await sleep(shots ? 120 : 40);

      const base = await main.evaluate(INSPECT_ACTIVE_STATE(index, "tab-1"));
      statesChecked++;
      let worstOverflow = base.overflow;
      let minSpare = base.spare;
      if (base.totalViolations > 0) layoutViolations.push(base);

      if (shots) {
        await main.screenshot(path.join(previewDir, `p${String(index + 1).padStart(2, "0")}-${base.id}.png`));
      }

      // Inspect every .cmp-deck on this slide (Tab 2..K)
      const decksInfo = await main.evaluate(`(() => {
        const sec = document.querySelector(".slide:not([hidden])");
        const decks = [...sec.querySelectorAll(".cmp-deck")];
        return decks.map((deckEl, deckIdx) => {
          const radios = [...deckEl.querySelectorAll('input[type="radio"]')];
          const labels = radios.map(r => deckEl.querySelector('label[for="' + CSS.escape(r.id) + '"]'));
          const panels = [...deckEl.querySelectorAll(".cmp-panel")];
          const box = (deckEl.querySelector(".cmp-stack") || deckEl.querySelector(".cmp-panels"))?.getBoundingClientRect();
          const defaultIdx = Math.max(0, radios.findIndex(r => r.checked));
          return {
            deckIdx,
            numTabs: radios.length,
            numPanels: panels.length,
            defaultIdx,
            initialBoxH: box ? Math.round(box.height * 10) / 10 : null,
            labelCoords: labels.map(l => {
              if (!l) return null;
              const r = l.getBoundingClientRect();
              return {x: r.left + r.width / 2, y: r.top + r.height / 2, text: l.textContent.trim()};
            }),
          };
        });
      })()`);

      let slideHadInteractiveTabs = false;
      for (const info of decksInfo) {
        if (info.numTabs < 2) continue;
        slideHadInteractiveTabs = true;
        totalCmpDecksTested++;

        for (let t = 0; t < info.numTabs; t++) {
          if (t === info.defaultIdx) continue;
          const pt = info.labelCoords[t];
          if (!pt) {
            toggleFailures.push(`p${String(index + 1).padStart(2, "0")} ${base.id} tab-${t + 1}：缺少 label`);
            continue;
          }
          await clickAt(main, pt.x, pt.y);
          await sleep(110);

          const st = await main.evaluate(`(() => {
            const sec = document.querySelector(".slide:not([hidden])");
            const deckEl = sec.querySelectorAll(".cmp-deck")[${info.deckIdx}];
            const radios = [...deckEl.querySelectorAll('input[type="radio"]')];
            const panels = [...deckEl.querySelectorAll(".cmp-panel")];
            const box = (deckEl.querySelector(".cmp-stack") || deckEl.querySelector(".cmp-panels"))?.getBoundingClientRect();
            const vis = panels.map(p => getComputedStyle(p).visibility);
            const ptr = panels.map(p => getComputedStyle(p).pointerEvents);
            return {
              checked: Boolean(radios[${t}]?.checked),
              targetVis: vis[${t}] || "",
              targetPtr: ptr[${t}] || "",
              visibleCount: vis.filter(v => v === "visible").length,
              boxH: box ? Math.round(box.height * 10) / 10 : null,
              zoomOpen: Boolean(document.getElementById("zoom-dialog")?.open),
            };
          })()`);

          const heightOk = info.initialBoxH === null || st.boxH === null || Math.abs(st.boxH - info.initialBoxH) <= 1.2;
          const tabOk = st.checked && st.targetVis === "visible" && st.targetPtr === "auto"
            && st.visibleCount === 1 && !st.zoomOpen && heightOk;
          if (!tabOk) {
            toggleFailures.push(
              `p${String(index + 1).padStart(2, "0")} ${base.id} tab-${t + 1}（${pt.text}）：checked=${st.checked}, vis=${st.targetVis}, visible=${st.visibleCount}, zoom=${st.zoomOpen}`,
            );
          }

          const tabLabel = decksInfo.length > 1 ? `deck${info.deckIdx + 1}-tab-${t + 1}` : `tab-${t + 1}`;
          const tabAudit = await main.evaluate(INSPECT_ACTIVE_STATE(index, tabLabel));
          statesChecked++;
          worstOverflow = Math.max(worstOverflow, tabAudit.overflow);
          minSpare = Math.min(minSpare, tabAudit.spare);
          if (tabAudit.totalViolations > 0) layoutViolations.push(tabAudit);
        }

        // Restore default tab so later screenshots/PDF/navigation start clean
        const defPt = info.labelCoords[info.defaultIdx];
        if (defPt) {
          await clickAt(main, defPt.x, defPt.y);
          await sleep(50);
        }
      }

      // Verify ArrowRight isn't focus-trapped after interacting with .cmp-deck
      if (slideHadInteractiveTabs && index + 1 < count) {
        await main.send("Input.dispatchKeyEvent", {
          type: "keyDown", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39,
        });
        await main.send("Input.dispatchKeyEvent", {
          type: "keyUp", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39,
        });
        await sleep(70);
        const afterArrow = await main.evaluate("deck.currentIndex");
        if (afterArrow !== index + 1) {
          toggleFailures.push(`p${String(index + 1).padStart(2, "0")} ${base.id}：点击标签后 ArrowRight 未能翻页（停在 ${afterArrow + 1}）`);
        }
        await main.evaluate(`deck.goTo(${index})`);
      }

      rows.push({
        id: base.id,
        overflow: worstOverflow,
        spare: minSpare,
        tabsChecked: 1 + decksInfo.reduce((s, d) => s + Math.max(0, d.numTabs - 1), 0),
      });
    }

    if (!quiet) {
      console.log("页码  id                  溢出px   底边余量px");
      rows.forEach((row, index) => {
        console.log(`${String(index + 1).padStart(2)}    ${row.id.padEnd(18)}${String(row.overflow).padStart(6)}${String(row.spare).padStart(11)}`);
      });
    }

    const tight = rows.filter(row => row.overflow > 0 || row.spare < -1);
    check(
      tight.length === 0,
      `${count} 页全部在 1280×720 以内`,
      tight.length ? `第 ${tight.map(row => rows.indexOf(row) + 1).join("、")} 页撑出去了` : `共巡检 ${statesChecked} 个页面/标签态`,
    );

    if (layoutViolations.length > 0 && !quiet) {
      for (const lv of layoutViolations.slice(0, 12)) {
        const desc = lv.violations.slice(0, 3).map(v => `${v.kind}(+${v.px}px ${v.el})`).join("; ");
        console.log(`  [越界] p${String(lv.slideIdx + 1).padStart(2, "0")} ${lv.id} [${lv.tab}]：${desc}`);
      }
    }
    check(
      layoutViolations.length === 0,
      "全页全标签横纵边界与滚动检查",
      layoutViolations.length
        ? `${layoutViolations.length} 个状态出现越界/滚动溢出`
        : `${statesChecked}/${statesChecked} 个状态零横向/纵向越界`,
    );

    if (totalCmpDecksTested > 0) {
      check(
        toggleFailures.length === 0,
        "交互标签页 (.cmp-deck) 切换与翻页不拦截",
        toggleFailures.length ? toggleFailures.slice(0, 3).join("；") : `${totalCmpDecksTested} 组标签切换 + ArrowRight 正常`,
      );
    }

    // 3. Test visible in-slide #slide-... jump links
    const jumpFailures = [];
    for (const jl of staticAudit.jumpLinks) {
      const fromIdx = await main.evaluate(`deck.meta.slides.findIndex(s => s.id === ${JSON.stringify(jl.fromSlide)})`);
      const toIdx = await main.evaluate(`deck.meta.slides.findIndex(s => s.id === ${JSON.stringify(jl.targetSlide)})`);
      if (fromIdx < 0 || toIdx < 0) continue;
      await main.evaluate(`deck.goTo(${fromIdx})`);
      await sleep(80);
      const pt = await main.evaluate(`(() => {
        const a = document.querySelector('#slide-' + CSS.escape(${JSON.stringify(jl.fromSlide)}) + ' a[href=' + JSON.stringify(${JSON.stringify(jl.href)}) + ']');
        if (!a) return null;
        const r = a.getBoundingClientRect();
        if (r.width < 1 || r.height < 1) return null;
        return {x: r.left + r.width / 2, y: r.top + r.height / 2};
      })()`);
      if (!pt) continue;
      await clickAt(main, pt.x, pt.y);
      await sleep(140);
      const after = await main.evaluate(`({
        currentIndex: deck.currentIndex,
        scrollTop: document.documentElement.scrollTop + document.body.scrollTop,
      })`);
      if (after.currentIndex !== toIdx || after.scrollTop !== 0) {
        jumpFailures.push(`${jl.fromSlide} -> ${jl.href}（落到 ${after.currentIndex + 1}，scrollTop=${after.scrollTop}）`);
      }
    }
    if (staticAudit.jumpLinks.length > 0) {
      check(
        jumpFailures.length === 0,
        "页内锚点跳转链接 (#slide-...)",
        jumpFailures.length ? jumpFailures.join("；") : `${staticAudit.jumpLinks.length} 处跳转正常`,
      );
    }

    check(
      consoleErrors.length === 0,
      "浏览器运行时零报错 / 零 CSP 拦截",
      consoleErrors.length ? consoleErrors.slice(0, 3).join("；") : "",
    );

    // 4. Presenter dual-window sync check (safe for decks with < 5 slides)
    if (sync) {
      await main.evaluate("deck.goTo(0)");
      await main.evaluate(`document.getElementById("presenter-button").click()`);
      const speaker = await browser.connectTo(
        item => item.type === "page" && item.url.includes("presenter=1"),
        {label: "讲者窗口没有打开（浏览器拦截了弹窗？）"},
      ).catch(error => (check(false, "讲者窗口被打开", error.message), null));

      if (speaker) {
        await waitFor(async () =>
          (await speaker.evaluate("document.readyState")) === "complete", {timeout: 8000}).catch(() => {});
        await sleep(600);
        const presenter = await speaker.evaluate("document.body.classList.contains('presenter')");
        check(presenter, "讲者窗口进入两栏布局");
        const notes = await speaker.evaluate("document.querySelectorAll('#speaker-notes p').length");
        check(notes > 0, "备注已填进面板", `${notes} 段`);

        const jumpTarget = count >= 2 ? Math.min(3, count - 2) : -1;
        if (jumpTarget >= 0) {
          const heading = await main.evaluate(`deck.meta.slides[${jumpTarget}]?.heading`);
          await main.evaluate(`deck.goTo(${jumpTarget})`);
          await sleep(500);
          const shown = await speaker.evaluate("document.getElementById('speaker-current').textContent");
          check(shown === heading, "主窗口翻页 → 讲者面板跟着换", `第 ${jumpTarget + 1} 页：${heading}`);
          await speaker.evaluate(`document.getElementById("next-button").click()`);
          await sleep(500);
          const back = await main.evaluate("deck.currentIndex");
          check(back === jumpTarget + 1, "讲者窗口点下一页 → 主窗口跟着翻", `主窗口在第 ${back + 1} 页`);
        }
        if (shots) {
          await speaker.evaluate("deck.goTo(0)");
          await sleep(200);
          await speaker.screenshot(path.join(previewDir, "presenter.png"));
        }
        speaker.close();
      }
    }

    // 5. PDF print page count check
    if (pdf) {
      await main.evaluate("deck.goTo(0)");
      await sleep(80);
      const bytes = await main.pdf(path.join(previewDir, "deck.pdf"));
      const pages = (bytes.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
      check(pages === count, "打印 PDF 页数等于幻灯片页数", `${pages} 页，${(bytes.length / 1024).toFixed(0)} KB`);
    }

    return {ok: failures.length === 0, failures, rows, layoutViolations, staticAudit, statesChecked};
  } finally {
    main.close();
    await browser.close();
  }
}
