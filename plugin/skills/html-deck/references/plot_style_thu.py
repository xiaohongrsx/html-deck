"""Reusable Tsinghua Academic Seminar (THU-Beamer / VI) Matplotlib style aligned 1:1 with tsinghua-seminar-theme.css.

Zero green/teal anywhere: Tsinghua Purple (#660874 / #4A0555), Tsinghua Magenta-Crimson (#B01E3A),
Academic Indigo (#2B4C7E), Warm Bronze-Gold / THUGold (#9A631A) on pure white (#FFFFFF) canvas.

Usage:
    from plot_style_thu import apply_thu_style, COLORS, DOMAIN_COLORS, CLASS_COLORS, save_figure
    # `apply_swiss_style` is kept as a backward-compatible alias for `apply_thu_style`.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# --- Pure White Academic Canvas & Lavender-Slate Hairlines (1:1 with tsinghua-seminar-theme.css) ---
VELLUM = "#FFFFFF"      # Pure white figure canvas — blends seamlessly into .viz-canvas.is-img
PLATE = "#FFFFFF"       # Pure white axes plot area
BG = "#FFFFFF"          # Pure white slide canvas
BORDER = "#E4DCEB"
SPINE = "#8B7E96"
GRID = "#ECE6F2"

INK = "#1C1917"         # Charcoal academic primary ink
INK_SEC = "#3D3745"     # Deep slate-violet secondary text
INK_MUTED = "#6C6478"   # Muted violet-grey captions/ticks

# --- Semantic Palette (Tsinghua Official VI — ZERO Green / ZERO Teal) ---
COLORS = {
    # Tsinghua Official VI Purples
    "thu_purple": "#660874",
    "thu_deep": "#4A0555",
    "thu_mid": "#7E248C",
    "thu_magenta": "#9B287B",
    "thu_tint": "#F6F0F8",
    "thu_border": "#D2B8DF",

    # Legacy `teal*` keys remapped 100% to Tsinghua Purple so existing scripts auto-de-green
    "teal": "#660874",
    "teal_ink": "#52065E",
    "teal_bg": "#F6F0F8",
    "teal_border": "#D2B8DF",

    # Tsinghua Magenta-Crimson (critical alert / anomaly / primary contrast)
    "crimson": "#B01E3A",
    "crimson_ink": "#8E152D",
    "crimson_bg": "#FDF2F4",
    "crimson_border": "#EABAC4",

    # Academic Indigo (systems/infra / contrast baseline — replaces green/bright blue)
    "navy": "#2B4C7E",
    "navy_bg": "#EFF3F9",
    "navy_border": "#B8C9E0",

    "blue": "#2B4C7E",
    "blue_ink": "#1E3A5F",
    "blue_bg": "#EFF3F9",

    # Elegant Mid-Purple (model architecture / post-training)
    "plum": "#6D3B8E",
    "plum_bg": "#F4EEFA",
    "plum_border": "#D0BCE3",

    "purple": "#660874",
    "purple_ink": "#4A0555",
    "purple_bg": "#F6F0F8",

    # Warm Bronze-Gold (THUGold — embodied / caution / threshold)
    "amber": "#9A631A",
    "amber_ink": "#7A4B0E",
    "amber_bg": "#FBF6EC",
    "amber_border": "#E3CBA0",

    "orange": "#A3431B",
    "orange_ink": "#7F3111",
    "orange_bg": "#FDF3EE",

    # Neutral Violet-Slate
    "slate": "#645E6E",
    "slate_light": "#9E95A8",
    "slate_pale": "#D4CEDB",
    "slate_bg": "#F7F5F9",
}

DOMAIN_COLORS = {
    "agent": "#4A0555",      # Deep Tsinghua Purple
    "arch": "#7E248C",       # Mid Tsinghua Purple
    "systems": "#2B4C7E",    # Academic Indigo
    "infra": "#2B4C7E",      # Academic Indigo
    "cv": "#B01E3A",         # Tsinghua Magenta-Crimson
    "embodied": "#9A631A",   # Warm Bronze-Gold (THUGold)
    "med": "#9E95A8",        # Muted Lavender-Slate
}

CLASS_COLORS = {
    "C1": "#8E152D",
    "C2": "#B01E3A",
    "C3": "#7A4B0E",
    "C4": "#9A631A",
    "C5": "#52065E",
    "C6": "#1E3A5F",
}

# Cross-platform CJK font stack (macOS + Windows + Linux)
CJK_FONT_CANDIDATES = [
    "Hiragino Sans GB",
    "PingFang SC",
    "Microsoft YaHei",
    "Microsoft YaHei UI",
    "Noto Sans CJK SC",
    "Noto Sans SC",
    "SimHei",
    "PingFang HK",
    "STHeiti",
    "Heiti TC",
    "Arial Unicode MS",
    "DejaVu Sans",
]


def detect_cjk_fonts() -> list[str]:
    """Return installed CJK-capable sans-serif font families ordered by crispness."""
    available = {f.name for f in fm.fontManager.ttflist}
    chosen = [name for name in CJK_FONT_CANDIDATES if name in available]
    if "DejaVu Sans" not in chosen:
        chosen.append("DejaVu Sans")
    return chosen


def apply_thu_style(facecolor: str = VELLUM) -> list[str]:
    """Configure Matplotlib rcParams for Tsinghua academic seminar slides (pure white canvas)."""
    fonts = detect_cjk_fonts()
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": fonts,
        "axes.unicode_minus": False,
        "figure.facecolor": facecolor,
        "axes.facecolor": PLATE,
        "axes.edgecolor": SPINE,
        "axes.linewidth": 0.95,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 13.0,
        "axes.titleweight": "bold",
        "axes.titlecolor": INK,
        "axes.titlelocation": "left",
        "axes.labelsize": 10.8,
        "axes.labelcolor": INK_SEC,
        "xtick.labelsize": 10.0,
        "ytick.labelsize": 10.2,
        "xtick.color": INK_MUTED,
        "ytick.color": INK_SEC,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "grid.color": GRID,
        "grid.linestyle": "-",
        "grid.linewidth": 0.75,
        "legend.frameon": False,
        "legend.fontsize": 10.0,
        "savefig.dpi": 300,
        "savefig.facecolor": facecolor,
    })
    return fonts


# Backward-compatible alias for existing scripts written with Swiss helper naming
apply_swiss_style = apply_thu_style


def save_figure(fig: plt.Figure, out_path: str | Path, dpi: int = 300, facecolor: str = VELLUM) -> tuple[Path, int, int]:
    """Save figure tightly with 300 DPI on pure white canvas and return (path, width_px, height_px)."""
    from PIL import Image

    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        path,
        dpi=dpi,
        bbox_inches="tight",
        pad_inches=0.10,
        facecolor=facecolor,
        edgecolor="none",
    )
    plt.close(fig)
    with Image.open(path) as im:
        w, h = im.size
    return path, w, h
