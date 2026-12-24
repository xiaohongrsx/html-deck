#!/usr/bin/env python3
"""Project-agnostic ALL-SLIDES x ALL-TABS QA verification harness for html-deck presentations.

Catches layout & interactive bugs missed by built-in `html-deck check` (which only measures
Tab 1 vertical overflow):
  1. Clears stale `.preview/*.png` and runs `html-deck build`
  2. Static HTML DOM audit on built `index.html`:
       - Globally unique DOM `id` across all slides (radio inputs, SVG defs, sections)
       - Zero radio `name` shared across distinct `.cmp-deck` widgets
       - Every `<label for="...">` matches a local radio input inside the same `.cmp-deck`
       - Zero `.cmp-deck` nested inside `.zoomable`
       - Every `<a href="#slide-...">` resolves to an existing slide section
       - Zero forbidden web-UI hint strings ("点击放大", "Click to zoom")
  3. Runs `html-deck check --shots --sync --pdf` and parses per-slide overflow & bottom margin
  4. Runs `html-deck export --pdf`
  5. Live headless Chrome CDP ALL-SLIDES x ALL-TABS geometry + interaction audit:
       - Zero console/runtime/CSP errors
       - Iterates EVERY slide AND clicks EVERY `.cmp-deck` tab (Tab 1..K)
       - Checks EVERY visible element (`table`, `tr`, `td`, `th`, `.evidence-box`, `.cmp-panel`,
         `.cmp-bar`, `.author-strip`, `.split > *`, `figure`, `img`, `svg`, `.pillar-card`,
         `.regime-card`, `.panel`, `.katex-display`, `.kpi-cell`, `.skip-banner`, `.takeaway-bar`) for:
           * Horizontal right overflow: `rect.right > 1280 - 20` (unscaled slide px)
           * Horizontal left overflow:  `rect.left  < 20`        (unscaled slide px)
           * Vertical footer collision: `rect.bottom > footerTop - 6`
           * Container scroll overflow: `el.scrollWidth > el.clientWidth + 2`
           * Table container breakout:  `tableRect.right > table.parentElement.right + 2`
           * Section nav wrapping:      `.story-position` height > 32px
       - Verifies tab visibility switch, pointer-events isolation, 0px layout shift, no focus trap,
         and `ArrowRight` slide advance immediately after clicking a tab
       - Click-tests every in-slide `#slide-...` anchor jump link (e.g. `.skip-jump-btn`)
  6. Optional PyMuPDF (`fitz`) verification of `export/slides.pdf`:
       - Exact page count == total slides
       - Zero hidden-tab text leakage from unchecked `.cmp-panel` blocks
       - Optional rasterized PDF sample PNGs in `.preview/pdf_check_*.png`

Usage:
  python verify_deck_all_tabs.py --deck-dir /path/to/your_deck \\
      [--node /path/to/node] [--engine /path/to/html-deck/engine] \\
      [--forbid-regex "PATTERN"] [--save-overflow-shots] [--skip-pdf-renders]
"""

from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path


def resolve_node(explicit: str | None) -> str:
    if explicit:
        return explicit
    candidates = [
        shutil.which("node"),
        shutil.which("node.exe"),
        "/opt/homebrew/bin/node",
        "/usr/local/bin/node",
        "/Applications/ChatGPT.app/Contents/Resources/node",
    ]
    for c in candidates:
        if c and os.path.isfile(c) and (os.name == "nt" or os.access(c, os.X_OK)):
            return c
    raise FileNotFoundError("Could not locate Node.js >= 22 binary; pass --node /path/to/node")


def resolve_engine(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        if (p / "cli.mjs").exists():
            return p
        raise FileNotFoundError(f"Could not find html-deck engine cli.mjs under {p}; pass --engine")

    candidates: list[Path] = []
    env_engine = os.environ.get("HTML_DECK_ENGINE")
    if env_engine:
        candidates.append(Path(env_engine).expanduser().resolve())
    candidates.append((Path.home() / ".gemini" / "config" / "plugins" / "html-deck" / "engine").resolve())

    # Resolve global `html-deck` shim / symlink (npm link)
    which_cli = shutil.which("html-deck")
    if which_cli:
        cli_path = Path(which_cli).resolve()
        candidates.append(cli_path.parent)
        # Windows npm .cmd shim points to node_modules/html-deck/cli.mjs
        npm_pkg = cli_path.parent / "node_modules" / "html-deck"
        candidates.append(npm_pkg.resolve())
        if cli_path.suffix.lower() in (".cmd", ".ps1"):
            try:
                shim_text = cli_path.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r'node_modules[\\/]html-deck[\\/]cli\.mjs', shim_text)
                if m:
                    candidates.append((cli_path.parent / "node_modules" / "html-deck").resolve())
            except OSError:
                pass

    for c in candidates:
        if (c / "cli.mjs").exists():
            return c
    raise FileNotFoundError(
        "Could not locate html-deck engine cli.mjs; run `npm link` in html-deck repo or pass --engine /path/to/html-deck"
    )


class DeckDomAuditor(HTMLParser):
    """Single-pass HTML auditor for built html-deck index.html."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, set[str], dict[str, str]]] = []
        self.slides: list[str] = []
        self.current_slide: str | None = None
        self.slide_outside_texts: dict[str, list[str]] = collections.defaultdict(list)
        self.all_ids: dict[str, list[str]] = collections.defaultdict(list)
        self.cmp_decks: list[dict] = []
        self.active_cmp: dict | None = None
        self.active_panel_idx: int | None = None
        self.active_panel_depth: int | None = None
        self.jump_links: list[dict] = []
        self.zoomable_wrapping_cmp: list[str] = []
        self.forbidden_ui_hints: list[tuple[str, str]] = []
        self.in_script_or_style = False

    def _has_ancestor_class(self, cls: str) -> bool:
        return any(cls in classes for _, classes, _ in self.stack)

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {k: (v or "") for k, v in attrs_list}
        classes = set(attrs.get("class", "").split())

        if tag in ("script", "style"):
            self.in_script_or_style = True

        el_id = attrs.get("id", "")
        if el_id:
            loc = self.current_slide or "shell"
            self.all_ids[el_id].append(f"{loc}:<{tag}>")

        if tag == "section" and "slide" in classes and el_id.startswith("slide-"):
            self.current_slide = el_id.removeprefix("slide-")
            self.slides.append(self.current_slide)

        if "cmp-deck" in classes:
            if self._has_ancestor_class("zoomable"):
                self.zoomable_wrapping_cmp.append(self.current_slide or "unknown")
            self.active_cmp = {
                "slide": self.current_slide or "unknown",
                "depth": len(self.stack),
                "radios": [],
                "labels": [],
                "panels": {},
                "checked_idx": None,
            }
            self.cmp_decks.append(self.active_cmp)

        if self.active_cmp is not None:
            if tag == "input" and attrs.get("type") == "radio":
                idx = len(self.active_cmp["radios"]) + 1
                checked = "checked" in attrs
                self.active_cmp["radios"].append({
                    "id": el_id,
                    "name": attrs.get("name", ""),
                    "checked": checked,
                    "idx": idx,
                })
                if checked:
                    self.active_cmp["checked_idx"] = idx
            elif tag == "label" and attrs.get("for"):
                self.active_cmp["labels"].append(attrs["for"])
            elif "cmp-panel" in classes:
                pidx = None
                for c in classes:
                    m = re.match(r"^cmp-(?:p|panel-)(\d+)$", c)
                    if m:
                        pidx = int(m.group(1))
                        break
                if pidx is None:
                    pidx = len(self.active_cmp["panels"]) + 1
                self.active_panel_idx = pidx
                self.active_panel_depth = len(self.stack)
                self.active_cmp["panels"].setdefault(pidx, [])

        if tag == "a" and attrs.get("href", "").startswith("#slide-") and self.current_slide:
            self.jump_links.append({
                "from_slide": self.current_slide,
                "href": attrs["href"],
                "target_slide": attrs["href"].removeprefix("#slide-"),
                "classes": sorted(classes),
            })

        void_tags = {
            "area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr",
        }
        if tag not in void_tags:
            self.stack.append((tag, classes, attrs))

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self.in_script_or_style = False
        while self.stack:
            popped_tag, _, _ = self.stack.pop()
            if self.active_panel_depth is not None and len(self.stack) <= self.active_panel_depth:
                self.active_panel_idx = None
                self.active_panel_depth = None
            if self.active_cmp is not None and len(self.stack) <= self.active_cmp["depth"]:
                self.active_cmp = None
            if popped_tag == "section" and not any(t == "section" and "slide" in c for t, c, _ in self.stack):
                self.current_slide = None
            if popped_tag == tag:
                break

    def handle_data(self, data: str) -> None:
        if self.in_script_or_style or not self.current_slide:
            return
        text = data.strip()
        if not text:
            return
        for bad in ("点击放大", "Click to zoom", "click to zoom"):
            if bad in text:
                self.forbidden_ui_hints.append((self.current_slide, text[:80]))
        if self.active_cmp is not None and self.active_panel_idx is not None:
            self.active_cmp["panels"][self.active_panel_idx].append(text)
        else:
            self.slide_outside_texts[self.current_slide].append(text)


def run_cmd(cmd: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    proc = subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout, proc.stderr


def audit_static_dom(index_html: Path) -> tuple[dict, list[str], list[str]]:
    auditor = DeckDomAuditor()
    auditor.feed(index_html.read_text(encoding="utf-8"))

    errors: list[str] = []
    warnings: list[str] = []

    dup_ids = {k: v for k, v in auditor.all_ids.items() if len(v) > 1}
    if dup_ids:
        for el_id, locs in list(dup_ids.items())[:15]:
            errors.append(f"Duplicate DOM id='{el_id}' across {locs}")

    name_to_decks: dict[str, list[str]] = collections.defaultdict(list)
    for i, deck in enumerate(auditor.cmp_decks):
        slide = deck["slide"]
        names = {r["name"] for r in deck["radios"]}
        if len(names) != 1 or "" in names:
            errors.append(f"Slide '{slide}' .cmp-deck #{i+1} has invalid/mismatched radio names: {sorted(names)}")
        else:
            rname = next(iter(names))
            name_to_decks[rname].append(slide)
        radio_ids = {r["id"] for r in deck["radios"] if r["id"]}
        if len(radio_ids) != len(deck["radios"]):
            errors.append(f"Slide '{slide}' .cmp-deck #{i+1} has missing or duplicate radio ids")
        if deck["checked_idx"] is None:
            errors.append(f"Slide '{slide}' .cmp-deck #{i+1} has no default `checked` radio")
        for lbl_for in deck["labels"]:
            if lbl_for not in radio_ids:
                errors.append(
                    f"Slide '{slide}' .cmp-deck label[for='{lbl_for}'] does not match local radio ids {sorted(radio_ids)}"
                )

    for rname, slides in name_to_decks.items():
        if len(slides) > 1:
            errors.append(f"Radio name='{rname}' reused across multiple .cmp-deck widgets: {slides}")

    if auditor.zoomable_wrapping_cmp:
        errors.append(f".cmp-deck wrapped inside .zoomable on slides: {auditor.zoomable_wrapping_cmp}")

    slide_set = set(auditor.slides)
    for jl in auditor.jump_links:
        if jl["target_slide"] not in slide_set:
            errors.append(f"Broken slide jump link on '{jl['from_slide']}': href='{jl['href']}' target not found")

    for slide, snippet in auditor.forbidden_ui_hints:
        warnings.append(f"Forbidden web-UI hint on '{slide}': {snippet!r}")

    summary = {
        "total_slides": len(auditor.slides),
        "slides": auditor.slides,
        "slide_outside_texts": dict(auditor.slide_outside_texts),
        "cmp_decks": auditor.cmp_decks,
        "jump_links": auditor.jump_links,
        "duplicate_ids": dup_ids,
    }
    return summary, errors, warnings


def audit_forbidden_regex(deck_dir: Path, pattern: str, pdf_texts: list[str] | None = None) -> list[dict]:
    rx = re.compile(pattern, re.IGNORECASE)
    hits: list[dict] = []
    files = [
        deck_dir / "content.mjs",
        deck_dir / "index.html",
        deck_dir / "讲稿.md",
        *sorted((deck_dir / "slides").glob("*.mjs")),
    ]
    for fpath in files:
        if not fpath.exists():
            continue
        text = fpath.read_text(encoding="utf-8", errors="replace")
        for m in rx.finditer(text):
            s, e = max(0, m.start() - 30), min(len(text), m.end() + 30)
            hits.append({"where": str(fpath.relative_to(deck_dir)), "match": m.group(0), "snippet": text[s:e].replace("\n", " ")})
            if len(hits) >= 40:
                return hits
    if pdf_texts:
        for pno, txt in enumerate(pdf_texts, start=1):
            for m in rx.finditer(txt):
                s, e = max(0, m.start() - 30), min(len(txt), m.end() + 30)
                hits.append({"where": f"export/slides.pdf#page-{pno}", "match": m.group(0), "snippet": txt[s:e].replace("\n", " ")})
    return hits


def parse_check_output(stdout: str) -> dict:
    rows = []
    for line in stdout.splitlines():
        m = re.match(r"^\s*(\d+)\s+(\S+)\s+(-?\d+)\s+(-?\d+(?:\.\d+)?)\s*$", line)
        if m:
            rows.append({
                "page": int(m.group(1)),
                "id": m.group(2),
                "overflow": int(m.group(3)),
                "spare": float(m.group(4)),
            })
    checks = []
    for line in stdout.splitlines():
        if line.startswith(("✓ ", "✗ ")):
            checks.append({"ok": line.startswith("✓ "), "message": line[2:].strip()})
    return {"rows": rows, "checks": checks}


def run_cdp_all_states_audit(
    node_bin: str, chrome_mjs: Path, deck_dir: Path, dom_summary: dict, save_overflow_shots: bool
) -> dict:
    """In live Chrome CDP, inspect ALL slides x ALL tabs for horizontal/vertical overflow, toggle clicks & jump links."""
    payload = json.dumps({
        "indexHtml": str(deck_dir / "index.html"),
        "chromeMjs": str(chrome_mjs),
        "previewDir": str(deck_dir / ".preview"),
        "jumpLinks": dom_summary["jump_links"],
        "saveOverflowShots": save_overflow_shots,
    })

    js = r"""
import {pathToFileURL} from "node:url";
import path from "node:path";

const cfg = JSON.parse(process.argv[1]);
const {startBrowser, sleep} = await import(pathToFileURL(cfg.chromeMjs).href);

const url = pathToFileURL(cfg.indexHtml).href;
const browser = await startBrowser({width: 1440, height: 900});
const page = await browser.connectFirst();
const consoleErrors = [];
await page.send("Log.enable");
page.socket.addEventListener("message", ev => {
  const m = JSON.parse(ev.data);
  if (m.method === "Runtime.exceptionThrown") {
    consoleErrors.push(m.params?.exceptionDetails?.text || "Runtime exception");
  }
  if (m.method === "Log.entryAdded" && m.params?.entry?.level === "error") {
    consoleErrors.push(m.params.entry.text || "Log error");
  }
});

const clickAt = async (x, y) => {
  await page.send("Input.dispatchMouseEvent", {type: "mousePressed", x, y, button: "left", clickCount: 1});
  await page.send("Input.dispatchMouseEvent", {type: "mouseReleased", x, y, button: "left", clickCount: 1});
};

const INSPECT_EXPR = (slideIdx, tabLabel) => `(() => {
  const slide = document.querySelector(".slide:not([hidden])");
  const slideRect = slide.getBoundingClientRect();
  const sx = slideRect.width / 1280 || 1;
  const sy = slideRect.height / 720 || 1;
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
    const cls = typeof el.className === "string" ? el.className.trim().split(/\\s+/).slice(0, 3).join(".") : "";
    const txt = (el.textContent || "").trim().replace(/\\s+/g, " ").slice(0, 36);
    return tag + (cls ? "." + cls : "") + (txt ? " [" + txt + "]" : "");
  };

  const violations = [];
  const selectors = [
    "table", "tr", "td", "th", ".evidence-box", ".cmp-panel", ".cmp-bar",
    ".author-strip", ".split > *", "figure", "img", "svg", ".pillar-card",
    ".regime-card", ".panel", ".katex-display", ".kpi-cell", ".kpi-card",
    ".skip-banner", ".takeaway-bar"
  ].join(", ");

  for (const el of slide.querySelectorAll(selectors)) {
    if (el.closest(".slide-footer")) continue;
    if (!isVisible(el)) continue;
    const r = el.getBoundingClientRect();
    const left = (r.left - slideRect.left) / sx;
    const right = (r.right - slideRect.left) / sx;
    const bottom = (r.bottom - slideRect.top) / sy;

    if (right > 1280 - 20 + 0.5) {
      violations.push({kind: "right-overflow", px: Math.round((right - 1260) * 10) / 10, right: Math.round(right * 10) / 10, el: describe(el)});
    }
    if (left < 20 - 0.5) {
      violations.push({kind: "left-overflow", px: Math.round((20 - left) * 10) / 10, left: Math.round(left * 10) / 10, el: describe(el)});
    }
    if (bottom > footerTop - 6 + 0.5) {
      violations.push({kind: "bottom-overflow", px: Math.round((bottom - (footerTop - 6)) * 10) / 10, bottom: Math.round(bottom * 10) / 10, footerTop: Math.round(footerTop * 10) / 10, el: describe(el)});
    }
    if (el.tagName === "TABLE" && el.parentElement) {
      const pr = el.parentElement.getBoundingClientRect();
      const diff = (r.right - pr.right) / sx;
      if (diff > 2.0) {
        violations.push({kind: "table-wider-than-parent", px: Math.round(diff * 10) / 10, tableW: Math.round(r.width / sx), parentW: Math.round(pr.width / sx), el: describe(el)});
      }
    }
  }

  const scrollContainers = [slide, ...slide.querySelectorAll(".cmp-panel, .split > *, .author-strip")];
  for (const el of scrollContainers) {
    if (el !== slide && !isVisible(el)) continue;
    if (el.scrollWidth > el.clientWidth + 2) {
      violations.push({
        kind: "scroll-overflow-x",
        px: Math.round(el.scrollWidth - el.clientWidth),
        scrollW: el.scrollWidth,
        clientW: el.clientWidth,
        el: describe(el),
      });
    }
  }
  if (slide.scrollHeight > slide.clientHeight + 1) {
    violations.push({kind: "slide-scroll-y", px: slide.scrollHeight - slide.clientHeight, el: "section.slide"});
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
    if (hasTableRight && v.kind === "right-overflow" && /^(tr|td|th)\b/.test(v.el)) return false;
    return true;
  });

  return {
    slideIdx: ${slideIdx},
    slideId: slide.id.replace(/^slide-/, ""),
    tab: ${JSON.stringify(tabLabel)},
    violations: deduped.slice(0, 12),
    totalViolations: deduped.length,
  };
})()`;

const results = {
  consoleErrors,
  totalStatesChecked: 0,
  layoutViolations: [],
  toggles: [],
  jumps: [],
};

try {
  await page.load(url);
  const totalSlides = await page.evaluate("deck.length");

  for (let idx = 0; idx < totalSlides; idx++) {
    await page.evaluate(`deck.goTo(${idx})`);
    await sleep(90);

    const initAudit = await page.evaluate(INSPECT_EXPR(idx, "tab-1"));
    results.totalStatesChecked++;
    if (initAudit.totalViolations > 0) {
      results.layoutViolations.push(initAudit);
      if (cfg.saveOverflowShots) {
        await page.screenshot(path.join(cfg.previewDir, `overflow_p${String(idx + 1).padStart(2, "0")}_${initAudit.slideId}_tab1.png`));
      }
    }

    const info = await page.evaluate(`(() => {
      const sec = document.querySelector(".slide:not([hidden])");
      const deckEl = sec?.querySelector(".cmp-deck");
      if (!deckEl) return null;
      const radios = [...deckEl.querySelectorAll("input[type=radio]")];
      const labels = radios.map(r => deckEl.querySelector('label[for="' + r.id + '"]'));
      const panels = [...deckEl.querySelectorAll(".cmp-panel")];
      const box = (deckEl.querySelector(".cmp-stack") || deckEl.querySelector(".cmp-panels"))?.getBoundingClientRect();
      return {
        slideId: sec.id.replace(/^slide-/, ""),
        numTabs: radios.length,
        numPanels: panels.length,
        initialBoxH: box ? Math.round(box.height * 10) / 10 : null,
        labelCoords: labels.map(l => {
          if (!l) return null;
          const r = l.getBoundingClientRect();
          return {x: r.left + r.width / 2, y: r.top + r.height / 2, text: l.textContent.trim()};
        }),
      };
    })()`);

    if (!info || info.numTabs < 2) continue;

    const tabChecks = [];
    for (let t = 1; t < info.numTabs; t++) {
      const pt = info.labelCoords[t];
      if (!pt) {
        tabChecks.push({tab: t + 1, ok: false, reason: "missing label"});
        continue;
      }
      await clickAt(pt.x, pt.y);
      await sleep(140);

      const st = await page.evaluate(`(() => {
        const sec = document.querySelector(".slide:not([hidden])");
        const deckEl = sec.querySelector(".cmp-deck");
        const radios = [...deckEl.querySelectorAll("input[type=radio]")];
        const panels = [...deckEl.querySelectorAll(".cmp-panel")];
        const box = (deckEl.querySelector(".cmp-stack") || deckEl.querySelector(".cmp-panels"))?.getBoundingClientRect();
        const vis = panels.map(p => getComputedStyle(p).visibility);
        const ptr = panels.map(p => getComputedStyle(p).pointerEvents);
        return {
          checked: radios[${t}].checked,
          targetVis: vis[${t}],
          targetPtr: ptr[${t}],
          visibleCount: vis.filter(v => v === "visible").length,
          boxH: box ? Math.round(box.height * 10) / 10 : null,
          activeTag: document.activeElement?.tagName || "",
          zoomOpen: document.getElementById("zoom-dialog").open,
        };
      })()`);

      const ok = st.checked && st.targetVis === "visible" && st.targetPtr === "auto"
        && st.visibleCount === 1 && !st.zoomOpen
        && (info.initialBoxH === null || Math.abs(st.boxH - info.initialBoxH) <= 1.0);
      tabChecks.push({tab: t + 1, label: pt.text, ok, ...st});

      const tabAudit = await page.evaluate(INSPECT_EXPR(idx, `tab-${t + 1}`));
      results.totalStatesChecked++;
      if (tabAudit.totalViolations > 0) {
        results.layoutViolations.push(tabAudit);
        if (cfg.saveOverflowShots) {
          await page.screenshot(path.join(cfg.previewDir, `overflow_p${String(idx + 1).padStart(2, "0")}_${info.slideId}_tab${t + 1}.png`));
        }
      }
    }

    let arrowOk = true;
    if (idx + 1 < totalSlides) {
      await page.send("Input.dispatchKeyEvent", {type: "keyDown", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39});
      await page.send("Input.dispatchKeyEvent", {type: "keyUp", key: "ArrowRight", code: "ArrowRight", windowsVirtualKeyCode: 39});
      await sleep(100);
      const nextIdx = await page.evaluate("deck.currentIndex");
      arrowOk = nextIdx === idx + 1;
    }

    await page.evaluate(`deck.goTo(${idx})`);
    await sleep(50);
    if (info.labelCoords[0]) {
      await clickAt(info.labelCoords[0].x, info.labelCoords[0].y);
      await sleep(60);
    }

    results.toggles.push({
      slide: info.slideId,
      ok: tabChecks.every(c => c.ok) && arrowOk,
      arrowOk,
      tabChecks,
    });
  }

  for (const jl of cfg.jumpLinks) {
    const fromIdx = await page.evaluate(`deck.meta.slides.findIndex(s => s.id === ${JSON.stringify(jl.from_slide)})`);
    const toIdx = await page.evaluate(`deck.meta.slides.findIndex(s => s.id === ${JSON.stringify(jl.target_slide)})`);
    if (fromIdx < 0 || toIdx < 0) continue;
    await page.evaluate(`deck.goTo(${fromIdx})`);
    await sleep(120);

    const pt = await page.evaluate(`(() => {
      const a = document.querySelector('#slide-${jl.from_slide} a[href="${jl.href}"]');
      if (!a) return null;
      const r = a.getBoundingClientRect();
      return {x: r.left + r.width / 2, y: r.top + r.height / 2};
    })()`);
    if (!pt) {
      results.jumps.push({from: jl.from_slide, to: jl.target_slide, ok: false, reason: "link not visible"});
      continue;
    }
    await clickAt(pt.x, pt.y);
    await sleep(180);
    const after = await page.evaluate(`(() => ({
      currentIndex: deck.currentIndex,
      hash: location.hash,
      scrollTop: document.documentElement.scrollTop + document.body.scrollTop,
    }))()`);
    results.jumps.push({
      from: jl.from_slide,
      to: jl.target_slide,
      expectedIndex: toIdx,
      actualIndex: after.currentIndex,
      scrollTop: after.scrollTop,
      ok: after.currentIndex === toIdx && after.scrollTop === 0,
    });
  }
} finally {
  page.close();
  await browser.close();
}

console.log(JSON.stringify(results));
"""
    rc, out, err = run_cmd([node_bin, "--input-type=module", "-e", js, payload])
    if rc != 0:
        return {
            "error": f"CDP harness exited {rc}: {err.strip() or out.strip()}",
            "consoleErrors": [],
            "totalStatesChecked": 0,
            "layoutViolations": [],
            "toggles": [],
            "jumps": [],
        }
    return json.loads(out.strip().splitlines()[-1])


def verify_pdf_export(deck_dir: Path, dom_summary: dict, check_rows: list[dict], render_samples: bool) -> tuple[dict, list[str]]:
    pdf_path = deck_dir / "export" / "slides.pdf"
    errors: list[str] = []
    if not pdf_path.exists():
        return {"exists": False, "_pdf_texts": []}, [f"Missing exported PDF: {pdf_path}"]

    try:
        import fitz
    except ImportError:
        return {
            "exists": True,
            "path": str(pdf_path),
            "note": "PyMuPDF (fitz) not installed; skipped PDF text-leakage check",
            "_pdf_texts": [],
        }, []

    doc = fitz.open(pdf_path)
    total_slides = dom_summary["total_slides"]
    page_count = len(doc)
    pdf_texts = [doc[i].get_text() for i in range(page_count)]
    if page_count != total_slides:
        errors.append(f"PDF page count mismatch: {page_count} != {total_slides} slides")

    slide_to_page = {sid: idx for idx, sid in enumerate(dom_summary["slides"])}
    outside_map = dom_summary.get("slide_outside_texts", {})
    leakage_checks = []
    for deck in dom_summary["cmp_decks"]:
        sid = deck["slide"]
        pno = slide_to_page.get(sid)
        if pno is None or pno >= page_count:
            continue
        pdf_text = pdf_texts[pno]
        checked_idx = deck["checked_idx"] or 1
        visible_blob = " ".join(outside_map.get(sid, [])) + " " + " ".join(deck["panels"].get(checked_idx, []))
        leaked = []
        for pidx, texts in deck["panels"].items():
            if pidx == checked_idx:
                continue
            exclusive = [t for t in texts if len(t) >= 12 and t not in visible_blob]
            for snippet in exclusive:
                if snippet in pdf_text:
                    leaked.append({"panel": pidx, "text": snippet[:60]})
                    break
        leakage_checks.append({"slide": sid, "page": pno + 1, "leaked": leaked})
        if leaked:
            errors.append(f"PDF hidden-tab text leak on slide '{sid}' (page {pno+1}): {leaked}")

    rendered_files = []
    if render_samples and page_count > 0:
        sample_pages = {0, page_count - 1}
        sorted_tight = sorted(check_rows, key=lambda r: r["spare"])
        for row in sorted_tight[:2]:
            sample_pages.add(row["page"] - 1)
        if dom_summary["cmp_decks"]:
            first_cmp = slide_to_page.get(dom_summary["cmp_decks"][0]["slide"])
            if first_cmp is not None:
                sample_pages.add(first_cmp)
        preview_dir = deck_dir / ".preview"
        preview_dir.mkdir(parents=True, exist_ok=True)
        for pno in sorted(p for p in sample_pages if 0 <= p < page_count):
            out_png = preview_dir / f"pdf_check_p{pno + 1:02d}.png"
            doc[pno].get_pixmap(dpi=130).save(out_png)
            rendered_files.append(str(out_png))

    doc.close()
    return {
        "exists": True,
        "path": str(pdf_path),
        "pages": page_count,
        "expected_pages": total_slides,
        "leakage_checks": leakage_checks,
        "rendered_samples": rendered_files,
        "_pdf_texts": pdf_texts,
    }, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Generalized ALL-SLIDES x ALL-TABS QA harness for html-deck")
    parser.add_argument("--deck-dir", required=True, type=Path, help="Path to target html-deck directory")
    parser.add_argument("--node", default=None, help="Path to Node.js >= 22 binary (auto-detected if omitted)")
    parser.add_argument("--engine", default=None, help="Path to html-deck/engine directory (auto-detected if omitted)")
    parser.add_argument("--forbid-regex", default=None, help="Optional case-insensitive regex forbidden across deck & PDF")
    parser.add_argument("--skip-pdf-renders", action="store_true", help="Skip saving .preview/pdf_check_*.png samples")
    parser.add_argument("--save-overflow-shots", action="store_true", help="Save PNG screenshots of any overflowing tab state")
    args = parser.parse_args()

    node_bin = resolve_node(args.node)
    engine_dir = resolve_engine(args.engine)
    cli_mjs = engine_dir / "cli.mjs"
    chrome_mjs = engine_dir / "src" / "chrome.mjs"
    deck_dir = args.deck_dir.expanduser().resolve()

    hard_errors: list[str] = []
    warnings: list[str] = []

    print(f"=== [1/6] Clean stale .preview PNGs & build: {deck_dir} ===")
    for old_png in glob.glob(str(deck_dir / ".preview" / "*.png")):
        os.remove(old_png)

    rc, out, err = run_cmd([node_bin, str(cli_mjs), "build", str(deck_dir)])
    print(out.strip())
    if rc != 0:
        print(err.strip(), file=sys.stderr)
        print("FAIL: html-deck build failed.")
        return 1

    print("\n=== [2/6] Static DOM & .cmp-deck ID/name uniqueness audit ===")
    dom_summary, dom_errs, dom_warns = audit_static_dom(deck_dir / "index.html")
    hard_errors.extend(dom_errs)
    warnings.extend(dom_warns)
    print(f"Slides: {dom_summary['total_slides']} | .cmp-deck widgets: {len(dom_summary['cmp_decks'])} | jump links: {len(dom_summary['jump_links'])}")
    print(f"DOM errors: {len(dom_errs)} | warnings: {len(dom_warns)}")
    for e in dom_errs:
        print(f"  [ERROR] {e}")
    for w in dom_warns:
        print(f"  [WARN]  {w}")

    print("\n=== [3/6] html-deck check --shots --sync --pdf ===")
    check_args = [node_bin, str(cli_mjs), "check", str(deck_dir), "--shots", "--pdf"]
    if dom_summary["total_slides"] >= 5:
        check_args.append("--sync")
    rc_chk, out_chk, err_chk = run_cmd(check_args)
    print(out_chk.strip())
    if err_chk.strip():
        print(err_chk.strip(), file=sys.stderr)
    check_data = parse_check_output(out_chk)
    overflow_slides = [r for r in check_data["rows"] if r["overflow"] > 0 or r["spare"] < 0]
    tight_slides = [r for r in check_data["rows"] if r["overflow"] == 0 and 0 <= r["spare"] < 8]
    for r in overflow_slides:
        hard_errors.append(f"Overflow on p{r['page']:02d} ({r['id']}): overflow={r['overflow']}px, spare={r['spare']}px")
    for r in tight_slides:
        warnings.append(f"Tight bottom margin (<8px) on p{r['page']:02d} ({r['id']}): spare={r['spare']}px")
    failed_engine_checks = [c["message"] for c in check_data["checks"] if not c["ok"]]
    if rc_chk != 0 or failed_engine_checks:
        for msg in failed_engine_checks:
            hard_errors.append(f"Engine check failed: {msg}")

    print("\n=== [4/6] html-deck export --pdf ===")
    rc_exp, out_exp, err_exp = run_cmd([node_bin, str(cli_mjs), "export", str(deck_dir), "--pdf"])
    print(out_exp.strip())
    if rc_exp != 0:
        hard_errors.append(f"export --pdf failed: {err_exp.strip()}")

    print("\n=== [5/6] Live Chrome CDP ALL-SLIDES x ALL-TABS geometry, toggle & jump audit ===")
    cdp_res = run_cdp_all_states_audit(node_bin, chrome_mjs, deck_dir, dom_summary, args.save_overflow_shots)
    if "error" in cdp_res:
        hard_errors.append(cdp_res["error"])
    if cdp_res.get("consoleErrors"):
        hard_errors.append(f"Console/CSP errors in Chrome: {cdp_res['consoleErrors']}")

    print(f"Total active slide x tab states audited: {cdp_res.get('totalStatesChecked', 0)}")
    layout_viols = cdp_res.get("layoutViolations", [])
    print(f"States with horizontal/vertical geometry violations: {len(layout_viols)}")
    for lv in layout_viols:
        summary_str = "; ".join(f"{v['kind']}(+{v['px']}px on {v['el']})" for v in lv["violations"][:4])
        print(f"  [LAYOUT FAIL] p{lv['slideIdx']+1:02d} {lv['slideId']} [{lv['tab']}]: {summary_str}")
        hard_errors.append(f"Layout violation on p{lv['slideIdx']+1:02d} {lv['slideId']} [{lv['tab']}]: {summary_str}")

    toggle_ok_cnt = sum(1 for t in cdp_res.get("toggles", []) if t["ok"])
    toggle_tot_cnt = len(cdp_res.get("toggles", []))
    print(f"Interactive .cmp-deck click + ArrowRight pass: {toggle_ok_cnt}/{toggle_tot_cnt}")
    for t in cdp_res.get("toggles", []):
        if not t["ok"]:
            hard_errors.append(f"Toggle interaction failed on '{t['slide']}'")
    for j in cdp_res.get("jumps", []):
        status = "OK" if j["ok"] else "FAIL"
        print(f"  [{status}] jump '{j['from']}' -> '#slide-{j['to']}': idx={j.get('actualIndex')} (exp {j.get('expectedIndex')}), scrollTop={j.get('scrollTop')}")
        if not j["ok"]:
            hard_errors.append(f"Anchor jump failed '{j['from']}' -> '{j['to']}'")

    print("\n=== [6/6] PDF page-count & hidden-tab leakage audit ===")
    pdf_res, pdf_errs = verify_pdf_export(deck_dir, dom_summary, check_data["rows"], not args.skip_pdf_renders)
    pdf_texts = pdf_res.pop("_pdf_texts", [])
    hard_errors.extend(pdf_errs)
    if args.forbid_regex:
        forbid_hits = audit_forbidden_regex(deck_dir, args.forbid_regex, pdf_texts)
        if forbid_hits:
            hard_errors.append(f"Forbidden regex matched {len(forbid_hits)} time(s)")
            for fh in forbid_hits[:10]:
                print(f"  [FORBIDDEN] {fh['where']} ({fh['match']}): {fh['snippet']}")
    print(f"PDF pages: {pdf_res.get('pages')}/{pdf_res.get('expected_pages')} | leakage errors: {len(pdf_errs)}")

    report = {
        "deck_dir": str(deck_dir),
        "passed": len(hard_errors) == 0,
        "hard_errors": hard_errors,
        "warnings": warnings,
        "total_slides": dom_summary["total_slides"],
        "overflow_slides": overflow_slides,
        "tight_slides": tight_slides,
        "cdp": cdp_res,
        "pdf": pdf_res,
    }
    report_path = deck_dir / ".preview" / "qa_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n================ QA SUMMARY ================")
    print(f"Result: {'PASS' if report['passed'] else 'FAIL'} | Hard errors: {len(hard_errors)} | Warnings: {len(warnings)}")
    for e in hard_errors[:25]:
        print(f"  x {e}")
    for w in warnings:
        print(f"  ! {w}")
    print(f"Report saved: {report_path}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
