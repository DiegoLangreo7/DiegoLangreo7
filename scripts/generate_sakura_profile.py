#!/usr/bin/env python3
"""
Procedural ASCII Animated Sakura Tree & Koi Pond Profile Generator for GitHub.

Performance-optimized zero-JS, CSS-animated SVG murals (dark & light themes):
  - Zero <clipPath> offscreen mask allocations
  - Zero rotate() on <text> elements (prevents Skia/WebKit glyph-cache RAM bloat)
  - Spatially coherent color runs + space-merged <tspan>s (~85% fewer DOM nodes)
  - Grouped petal-cascade <g> sheets instead of 50 individual animated nodes
  - Pure GPU/CPU-friendly translate() & opacity animations for smooth mobile 60fps

No third-party dependencies required (Python 3.9+ standard library only).
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape


# ---------------------------------------------------------------------------
# Canvas & Grid Configuration
# ---------------------------------------------------------------------------
WIDTH = 900
HEIGHT = 1620

CELL_W = 8.0
CELL_H = 15.0
COLS = int(WIDTH // CELL_W)       # 112 cols
ROWS = int(HEIGHT // CELL_H)      # 108 rows

FONT_STACK = (
    "'Cascadia Mono', 'Fira Code', 'JetBrains Mono', 'SFMono-Regular', "
    "Consolas, 'Liberation Mono', Menlo, Courier, monospace"
)


# ---------------------------------------------------------------------------
# Color Themes (Dark: Moonlit Yozakura  |  Light: Spring Morning Haru)
# ---------------------------------------------------------------------------
THEMES: dict[str, dict] = {
    "dark": {
        "bg_stops": [
            ("0%", "#090d16"),
            ("24%", "#0f1525"),
            ("58%", "#101728"),
            ("67%", "#0d1a2c"),
            ("76%", "#081a2e"),
            ("100%", "#040d1a"),
        ],
        "border": "#27324a",
        "canopy_glow": "#ff6b9d",
        "canopy_glow_opacity": "0.14",
        "pond_glow": "#38bdf8",
        "pond_glow_opacity": "0.10",
        "moon_glow": "#fde68a",
        "moon_colors": ["#fef3c7", "#fde68a", "#fcd34d", "#cbd5e1"],
        "star_colors": ["#fef9c3", "#e2e8f0", "#fbcfe8", "#bae6fd"],
        "sakura_palette": [
            "#b81d5c",  # deep shadow rose
            "#e63973",  # rich sakura crimson-pink
            "#ff6b9d",  # vibrant blossom pink
            "#ff9ebb",  # soft cherry pink
            "#ffc8dd",  # pastel petal pink
            "#ffe5f0",  # moonlit highlight
        ],
        "bark_palette": [
            "#2d1b1c",  # deep bark crevice
            "#46292a",  # dark cherry bark
            "#613b3a",  # warm cedar bark
            "#7a4e4b",  # highlight bark edge
        ],
        "moss_palette": ["#1b4332", "#2d6a4f", "#40916c", "#52b788"],
        "stone_palette": ["#475569", "#64748b", "#94a3b8", "#334155"],
        "lantern_flame": ["#fb923c", "#fbbf24", "#fef08a"],
        "water_palette": ["#0f3454", "#154c79", "#1e6091", "#2c7da0", "#4ea8de"],
        "water_shimmer": ["#7dd3fc", "#f9a8d4", "#bae6fd"],
        "lily_palette": ["#1b4332", "#2d6a4f", "#40916c", "#ff8fab", "#ffc8dd"],
        "ripple_colors": ["#ff9ebb", "#7dd3fc", "#38bdf8"],
        "card_bg": "#0c1322",
        "card_bg_opacity": "0.80",
        "card_border": "#26334d",
        "card_header_bg": "#131e35",
        "pill_bg": "#152238",
        "pill_border": "#2a3b5c",
        "text_primary": "#f1f5f9",
        "text_secondary": "#cbd5e1",
        "text_muted": "#94a3b8",
        "accent_pink": "#ff8fab",
        "accent_cyan": "#7dd3fc",
        "accent_gold": "#fcd34d",
        "banner_colors": ["#ffe5f0", "#ffc8dd", "#ff9ebb", "#ff8fab", "#f472b6", "#c084fc"],
        "koi_kohaku": {"body": "#f8fafc", "spot": "#ef4444", "fin": "#fecdd3", "eye": "#0f172a"},
        "koi_gold": {"body": "#fde047", "spot": "#f59e0b", "fin": "#fef9c3", "eye": "#1e293b"},
        "koi_showa": {"body": "#f97316", "spot": "#f8fafc", "sumi": "#1e293b", "fin": "#fed7aa", "eye": "#020617"},
        "koi_sakura": {"body": "#fbcfe8", "spot": "#f43f5e", "fin": "#fff1f2", "eye": "#1e293b"},
        "koi_asagi": {"body": "#38bdf8", "spot": "#fb7185", "fin": "#bae6fd", "eye": "#0f172a"},
    },
    "light": {
        "bg_stops": [
            ("0%", "#fff7fa"),
            ("24%", "#fdf1f6"),
            ("58%", "#f8eef4"),
            ("67%", "#dff1f7"),
            ("76%", "#c2e4f0"),
            ("100%", "#9ed0e3"),
        ],
        "border": "#e6c7d6",
        "canopy_glow": "#ff8fab",
        "canopy_glow_opacity": "0.18",
        "pond_glow": "#38bdf8",
        "pond_glow_opacity": "0.14",
        "moon_glow": "#fbbf24",
        "moon_colors": ["#f59e0b", "#fbbf24", "#fcd34d", "#fde68a"],
        "star_colors": ["#f472b6", "#fb7185", "#f59e0b", "#60a5fa"],
        "sakura_palette": [
            "#9d174d",  # deep shadow rose
            "#db2777",  # rich sakura pink
            "#ec4899",  # vibrant cherry pink
            "#f472b6",  # medium sakura
            "#f9a8d4",  # soft pastel pink
            "#fbcfe8",  # sunlit highlight
        ],
        "bark_palette": [
            "#3e2524",  # deep crevice
            "#5a3735",  # dark bark
            "#734945",  # warm bark
            "#8f5f59",  # sunlit edge
        ],
        "moss_palette": ["#2d6a4f", "#40916c", "#52b788", "#74c69d"],
        "stone_palette": ["#475569", "#64748b", "#94a3b8", "#334155"],
        "lantern_flame": ["#ea580c", "#f59e0b", "#fde047"],
        "water_palette": ["#2a7ca3", "#3891ba", "#4ba3cc", "#64b6db", "#89c9e8"],
        "water_shimmer": ["#ffffff", "#fbcfe8", "#e0f2fe"],
        "lily_palette": ["#1b4332", "#2d6a4f", "#40916c", "#ec4899", "#f9a8d4"],
        "ripple_colors": ["#ec4899", "#ffffff", "#0284c7"],
        "card_bg": "#ffffff",
        "card_bg_opacity": "0.84",
        "card_border": "#e8c5d6",
        "card_header_bg": "#fdf2f8",
        "pill_bg": "#fff7fb",
        "pill_border": "#ebc8da",
        "text_primary": "#23192d",
        "text_secondary": "#43344f",
        "text_muted": "#6e5c7a",
        "accent_pink": "#db2777",
        "accent_cyan": "#0284c7",
        "accent_gold": "#d97706",
        "banner_colors": ["#9d174d", "#be185d", "#db2777", "#e11d48", "#c026d3", "#7e22ce"],
        "koi_kohaku": {"body": "#ffffff", "spot": "#dc2626", "fin": "#ffe4e6", "eye": "#0f172a"},
        "koi_gold": {"body": "#f59e0b", "spot": "#d97706", "fin": "#fef08a", "eye": "#1e293b"},
        "koi_showa": {"body": "#ea580c", "spot": "#ffffff", "sumi": "#1e293b", "fin": "#ffedd5", "eye": "#020617"},
        "koi_sakura": {"body": "#f472b6", "spot": "#be123c", "fin": "#fce7f3", "eye": "#1e293b"},
        "koi_asagi": {"body": "#0284c7", "spot": "#e11d48", "fin": "#e0f2fe", "eye": "#0f172a"},
    },
}


# ---------------------------------------------------------------------------
# Profile Content (Diego Garcia)
# ---------------------------------------------------------------------------
DIEGO_BANNER = [
    "██████╗ ██╗███████╗ ██████╗  ██████╗      ██████╗  █████╗ ██████╗  ██████╗██╗ █████╗ ",
    "██╔══██╗██║██╔════╝██╔════╝ ██╔═══██╗    ██╔════╝ ██╔══██╗██╔══██╗██╔════╝██║██╔══██╗",
    "██║  ██║██║█████╗  ██║  ███╗██║   ██║    ██║  ███╗███████║██████╔╝██║     ██║███████║",
    "██║  ██║██║██╔══╝  ██║   ██║██║   ██║    ██║   ██║██╔══██║██╔══██╗██║     ██║██╔══██║",
    "██████╔╝██║███████╗╚██████╔╝╚██████╔╝    ╚██████╔╝██║  ██║██║  ██║╚██████╗██║██║  ██║",
    "╚═════╝ ╚═╝╚══════╝ ╚═════╝  ╚═════╝      ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝╚═╝  ╚═╝",
]

TECH_CARDS = [
    {
        "num": "01",
        "title": "PROGRAMMING LANGUAGES",
        "x": 292,
        "y": 434,
        "w": 564,
        "h": 86,
        "items": [
            ("Python", "#a3e635"),
            ("TypeScript", "#38bdf8"),
            ("C#", "#a78bfa"),
            ("Java", "#f97316"),
            ("JavaScript", "#facc15"),
            ("C++", "#3b82f6"),
            ("C", "#60a5fa"),
            ("Kotlin", "#c084fc"),
        ],
    },
    {
        "num": "02",
        "title": "UI, WEB & MOBILE",
        "x": 292,
        "y": 536,
        "w": 274,
        "h": 114,
        "items": [
            ("React", "#38bdf8"),
            ("Astro", "#f472b6"),
            ("Next.js", "#e2e8f0"),
            ("Tailwind", "#22d3ee"),
            ("Android", "#4ade80"),
            ("HTML/CSS", "#fb923c"),
        ],
    },
    {
        "num": "03",
        "title": "BACK-END & APIS",
        "x": 582,
        "y": 536,
        "w": 274,
        "h": 114,
        "items": [
            ("FastAPI", "#2dd4bf"),
            (".NET", "#a78bfa"),
            ("Spring", "#4ade80"),
            ("Node.js", "#86efac"),
            ("Express", "#94a3b8"),
            ("REST", "#ff8fab"),
        ],
    },
    {
        "num": "04",
        "title": "DATABASES",
        "x": 292,
        "y": 666,
        "w": 274,
        "h": 114,
        "items": [
            ("PostgreSQL", "#60a5fa"),
            ("SQL Server", "#f87171"),
            ("MySQL", "#38bdf8"),
            ("MongoDB", "#4ade80"),
        ],
    },
    {
        "num": "05",
        "title": "CLOUD & INFRASTRUCTURE",
        "x": 582,
        "y": 666,
        "w": 274,
        "h": 114,
        "items": [
            ("AWS", "#fbbf24"),
            ("Azure", "#38bdf8"),
            ("Google Cloud", "#60a5fa"),
            ("Terraform", "#a78bfa"),
            ("Ansible", "#f87171"),
            ("Docker", "#22d3ee"),
        ],
    },
    {
        "num": "06",
        "title": "ARCHITECTURE, NETWORKS & ML",
        "x": 292,
        "y": 796,
        "w": 564,
        "h": 114,
        "break_after": 4,
        "items": [
            ("Microservices", "#ff8fab"),
            ("API Gateways", "#f472b6"),
            ("IP & Routing", "#38bdf8"),
            ("Firewalls & DMZ", "#fb7185"),
            ("Linux", "#facc15"),
            ("Git", "#fb923c"),
            ("TensorFlow", "#f59e0b"),
            ("scikit-learn", "#60a5fa"),
        ],
    },
]


# ---------------------------------------------------------------------------
# 2D Colored ASCII Grid Helper (Optimized for Minimal <tspan> DOM Nodes)
# ---------------------------------------------------------------------------
class AsciiGrid:
    """2D character buffer with per-cell color and z-priority."""

    def __init__(self, cols: int, rows: int) -> None:
        self.cols = cols
        self.rows = rows
        self.chars: list[list[str]] = [[" "] * cols for _ in range(rows)]
        self.colors: list[list[str | None]] = [[None] * cols for _ in range(rows)]
        self.priority: list[list[int]] = [[-1] * cols for _ in range(rows)]

    def put(self, c: int, r: int, ch: str, color: str, prio: int = 0) -> None:
        if 0 <= c < self.cols and 0 <= r < self.rows and ch != " ":
            if prio >= self.priority[r][c]:
                self.chars[r][c] = ch
                self.colors[r][c] = color
                self.priority[r][c] = prio

    def render_svg_rows(
        self,
        x_off: float = 2.0,
        y_off: float = 13.0,
        font_size: float = 13.0,
        row_range: tuple[int, int] | None = None,
    ) -> list[str]:
        """
        Serialize grid rows into compact SVG <text>/<tspan> elements.
        Spaces absorb into the active color run (spaces have no fill!) to cut
        <tspan> DOM node count dramatically with zero visual difference.
        """
        r_start, r_end = row_range if row_range else (0, self.rows)
        lines: list[str] = []

        for r in range(r_start, min(r_end, self.rows)):
            row_chars = self.chars[r]
            row_cols = self.colors[r]

            first = next((i for i, ch in enumerate(row_chars) if ch != " "), None)
            if first is None:
                continue
            last = max(i for i, ch in enumerate(row_chars) if ch != " ")

            spans: list[tuple[str, str]] = []
            cur_color = row_cols[first] or "#ffffff"
            buf: list[str] = []

            for idx in range(first, last + 1):
                ch = row_chars[idx]
                clr = row_cols[idx]
                if ch == " " or clr == cur_color:
                    buf.append(ch)
                else:
                    if buf:
                        spans.append((cur_color, "".join(buf)))
                    cur_color = clr or cur_color
                    buf = [ch]
            if buf:
                spans.append((cur_color, "".join(buf)))

            y = y_off + r * CELL_H
            x = x_off + first * CELL_W
            if len(spans) == 1:
                clr, txt = spans[0]
                lines.append(
                    f'    <text x="{x:.1f}" y="{y:.1f}" font-size="{font_size:.1f}" '
                    f'fill="{clr}" xml:space="preserve">{escape(txt)}</text>'
                )
            else:
                inner = "".join(
                    f'<tspan fill="{clr}">{escape(txt)}</tspan>' for clr, txt in spans
                )
                lines.append(
                    f'    <text x="{x:.1f}" y="{y:.1f}" font-size="{font_size:.1f}" '
                    f'xml:space="preserve">{inner}</text>'
                )
        return lines


# ---------------------------------------------------------------------------
# Procedural Geometry Helpers (Spatially Coherent Shading for Lean SVG)
# ---------------------------------------------------------------------------
def cubic_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return x, y


def draw_branch(
    grid: AsciiGrid,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    r_start: float,
    r_end: float,
    bark: list[str],
    rng: random.Random,
    steps: int = 120,
    prio: int = 10,
) -> None:
    """Paint an organic tapered ASCII tree trunk or branch with smooth bark shading."""
    bark_chars_core = ["#", "|", "H", "M", "W", "|", "#"]
    bark_chars_mid = ["|", ":", ";", "=", "/", "\\", "|"]
    bark_chars_edge = ["(", ")", "/", "\\", ":", ".", ","]

    for i in range(steps + 1):
        t = i / steps
        cx, cy = cubic_bezier(p0, p1, p2, p3, t)
        wobble = 0.22 * math.sin(t * 17.0) * r_start
        radius = max(0.45, r_start * (1.0 - t) + r_end * t + wobble * (1.0 - t * 0.7))

        t_next = min(1.0, t + 0.02)
        nx, ny = cubic_bezier(p0, p1, p2, p3, t_next)
        dx, dy = nx - cx, ny - cy

        rx = int(math.ceil(radius * 1.45))
        ry = int(math.ceil(radius * 0.85))
        for dr in range(-ry, ry + 1):
            for dc in range(-rx, rx + 1):
                dist = math.sqrt((dc / (radius * 1.35 + 1e-6)) ** 2 + (dr / (radius * 0.75 + 1e-6)) ** 2)
                if dist <= 1.0:
                    col = int(round(cx + dc))
                    row = int(round(cy + dr))
                    # Smooth directional lighting from upper-right (creates wide coherent color runs)
                    shade = dc / (radius * 1.35 + 0.5)
                    if radius < 1.05:
                        if abs(dx) > abs(dy) * 1.8:
                            ch = rng.choice(["~", "-", "="])
                        elif dx * dy < 0:
                            ch = "/"
                        elif dx * dy > 0:
                            ch = "\\"
                        else:
                            ch = "|"
                        color = bark[2]
                    elif dist > 0.78:
                        ch = rng.choice(bark_chars_edge)
                        color = bark[3] if shade > 0.20 else bark[0]
                    elif dist > 0.42:
                        ch = rng.choice(bark_chars_mid)
                        color = bark[2] if shade > -0.10 else bark[1]
                    else:
                        ch = rng.choice(bark_chars_core)
                        color = bark[1] if shade > -0.25 else bark[0]
                    grid.put(col, row, ch, color, prio=prio)


def draw_blossom_cloud(
    grid: AsciiGrid,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    palette: list[str],
    rng: random.Random,
    density: float = 0.88,
    prio: int = 20,
) -> None:
    """Paint a painterly multi-tone ASCII cherry blossom cluster with smooth color zones."""
    dense_chars = ["@", "#", "%", "*", "o", "@", "#"]
    mid_chars = ["*", "+", "o", "~", "%", "*"]
    edge_chars = [".", ",", "'", "`", "~", ":", "*"]

    for dr in range(-int(ry) - 1, int(ry) + 2):
        for dc in range(-int(rx) - 1, int(rx) + 2):
            nx = dc / max(rx, 0.5)
            ny = dr / max(ry, 0.5)
            angle = math.atan2(ny, nx)
            bump = 0.14 * math.sin(angle * 3.0 + cx) + 0.10 * math.cos(angle * 5.0 - cy)
            dist = math.sqrt(nx * nx + ny * ny) - bump
            if dist <= 1.05:
                prob = density * (1.0 - max(0.0, dist - 0.55) * 1.15)
                if rng.random() > prob:
                    continue
                col = int(round(cx + dc))
                row = int(round(cy + dr))

                # Smooth painterly 2D wave lighting (wide coherent <tspan> runs)
                wave = 0.14 * math.sin(col * 0.10 + row * 0.25)
                light = (-ny * 0.58) + (nx * 0.30) + wave
                if dist > 0.82:
                    ch = rng.choice(edge_chars)
                elif dist > 0.45:
                    ch = rng.choice(mid_chars)
                else:
                    ch = rng.choice(dense_chars)

                if light > 0.42:
                    color_idx = 5
                elif light > 0.18:
                    color_idx = 4
                elif light > -0.06:
                    color_idx = 3
                elif light > -0.28:
                    color_idx = 2
                elif light > -0.48:
                    color_idx = 1
                else:
                    color_idx = 0
                grid.put(col, row, ch, palette[color_idx], prio=prio)


# ---------------------------------------------------------------------------
# Scene Builder (Static Base Grid + Compact Localized Canopy Breeze Layers)
# ---------------------------------------------------------------------------
def build_base_scene(theme: dict, mode: str) -> tuple[AsciiGrid, AsciiGrid, AsciiGrid]:
    rng = random.Random(777)
    base = AsciiGrid(COLS, ROWS)
    sway_a = AsciiGrid(COLS, 16)  # Compact canopy-only grid (rows 0..15 -> tiny GPU box!)
    sway_b = AsciiGrid(COLS, 16)  # Compact canopy-only grid (rows 0..15 -> tiny GPU box!)

    sakura = theme["sakura_palette"]
    bark = theme["bark_palette"]
    moss = theme["moss_palette"]
    stone = theme["stone_palette"]
    water = theme["water_palette"]

    # 1. Gnarled Cherry Blossom Tree Trunk & Sweeping Boughs
    draw_branch(base, (18, 74), (21, 56), (13, 38), (19, 17), 5.8, 3.0, bark, rng, steps=150, prio=12)
    draw_branch(base, (16, 68), (11, 72), (6, 74), (1, 75), 3.1, 1.0, bark, rng, steps=50, prio=13)
    draw_branch(base, (21, 67), (25, 71), (28, 73), (33, 75), 2.8, 0.9, bark, rng, steps=50, prio=13)
    draw_branch(base, (18, 70), (17, 73), (14, 75), (12, 76), 2.2, 0.8, bark, rng, steps=40, prio=13)

    draw_branch(base, (18, 22), (32, 13), (52, 7), (78, 8), 2.9, 0.65, bark, rng, steps=130, prio=12)
    draw_branch(base, (44, 10), (58, 6), (70, 5), (82, 6), 1.5, 0.5, bark, rng, steps=70, prio=12)
    draw_branch(base, (55, 9), (63, 10), (69, 10), (74, 11), 1.1, 0.45, bark, rng, steps=50, prio=12)
    draw_branch(base, (18, 20), (12, 13), (6, 9), (1, 8), 2.5, 0.7, bark, rng, steps=65, prio=12)
    draw_branch(base, (16, 26), (9, 25), (4, 27), (0, 30), 1.7, 0.55, bark, rng, steps=55, prio=12)
    draw_branch(base, (19, 36), (25, 34), (29, 35), (34, 38), 1.4, 0.48, bark, rng, steps=50, prio=12)
    draw_branch(base, (15, 48), (8, 51), (4, 57), (3, 64), 1.6, 0.5, bark, rng, steps=65, prio=12)
    draw_branch(base, (20, 56), (26, 54), (30, 56), (33, 59), 1.1, 0.45, bark, rng, steps=45, prio=12)

    # 2. Lush Multi-Tone Sakura Blossom Canopy (static base)
    canopy_clusters = [
        (8, 7, 13.0, 5.5, 0.90),
        (20, 6, 15.0, 6.2, 0.92),
        (12, 14, 14.0, 5.2, 0.88),
        (26, 11, 13.0, 4.4, 0.88),
        (4, 21, 9.5, 4.2, 0.85),
        (38, 6, 14.5, 4.8, 0.90),
        (52, 5, 14.0, 4.4, 0.89),
        (65, 5, 12.5, 4.0, 0.86),
        (76, 6, 9.5, 3.2, 0.80),
        (46, 9, 9.5, 2.4, 0.76),
        (64, 9, 8.5, 2.2, 0.74),
        (3, 30, 7.5, 3.5, 0.84),
        (31, 36, 6.5, 2.8, 0.85),
        (5, 57, 7.2, 3.6, 0.84),
        (3, 64, 6.0, 3.0, 0.80),
        (31, 57, 5.5, 2.4, 0.80),
    ]
    for cx, cy, rx, ry, dens in canopy_clusters:
        draw_blossom_cloud(base, cx, cy, rx, ry, sakura, rng, density=dens, prio=20)

    # Compact localized swaying foliage tufts (strictly top canopy rows 2..13 for lightweight mobile perf!)
    for cx, cy, rx, ry, dens in [(15, 10, 6.5, 2.4, 0.58), (44, 7, 6.5, 2.2, 0.55), (72, 7, 5.5, 2.0, 0.52)]:
        draw_blossom_cloud(sway_a, cx, cy, rx, ry, sakura, rng, density=dens, prio=25)
    for cx, cy, rx, ry, dens in [(29, 8, 6.0, 2.2, 0.55), (59, 6, 6.5, 2.1, 0.54)]:
        draw_blossom_cloud(sway_b, cx, cy, rx, ry, sakura, rng, density=dens, prio=25)

    # 3. Mossy Shoreline, River Stones & Lakeside Reeds (smooth color bands)
    for c in range(COLS):
        if c < 38:
            bank_top = 72 + int(round(1.6 * math.sin(c * 0.14)))
            bank_bot = 76 + int(round(1.2 * math.cos(c * 0.18)))
        elif c < 82:
            bank_top = 73 + int(round(1.0 * math.sin(c * 0.16)))
            bank_bot = 75 + int(round(0.8 * math.cos(c * 0.22)))
        else:
            bank_top = 71 + int(round(1.5 * math.sin(c * 0.15)))
            bank_bot = 76 + int(round(1.2 * math.cos(c * 0.17)))

        band = 1 if math.sin(c * 0.18) > 0 else 2
        for r in range(bank_top, bank_bot + 1):
            if r == bank_top:
                if rng.random() < 0.12:
                    base.put(c, r, rng.choice(["*", ".", ",", "~"]), sakura[3], prio=18)
                else:
                    base.put(c, r, rng.choice(["_", ".", ",", "^", "~", "m", "n"]), moss[band], prio=16)
            elif r == bank_bot:
                base.put(c, r, rng.choice(["~", "_", "=", "-", "."]), water[1], prio=15)
            else:
                if (c // 5 + r) % 3 == 0:
                    base.put(c, r, rng.choice(["#", "%", "=", ":", ";"]), stone[1], prio=15)
                else:
                    base.put(c, r, rng.choice(["w", "v", ",", ".", ":", "~"]), moss[1], prio=15)

    reed_spots = [
        (3, 71), (5, 70), (35, 72), (37, 72),
        (86, 70), (89, 69), (93, 70), (103, 69), (106, 70), (108, 70),
    ]
    for rc, rr in reed_spots:
        h = rng.randint(2, 4)
        for k in range(h):
            ch = rng.choice(["|", "/", "\\"]) if k < h - 1 else rng.choice([",", "'", "/"])
            base.put(rc + (1 if k == h - 1 and ch == "/" else 0), rr - k, ch, moss[2], prio=22)

    # 6. Tranquil Koi Pond Base Water Texture (smooth depth bands)
    for r in range(77, ROWS - 1):
        depth_t = (r - 77) / max(1, (ROWS - 78))
        w_idx = min(len(water) - 1, max(0, int((1.0 - depth_t) * len(water))))
        row_water_clr = water[w_idx]
        for c in range(2, COLS - 2):
            wave_val = math.sin(c * 0.22 + r * 0.65) + math.cos(c * 0.09 - r * 0.35)
            if wave_val > 1.08 and rng.random() < 0.42:
                ch = rng.choice(["~", "~", "-", "="])
                if r < 86 and 86 <= c <= 104:
                    clr = theme["water_shimmer"][0]
                elif r < 84 and 10 <= c <= 38:
                    clr = theme["water_shimmer"][1]
                else:
                    clr = row_water_clr
                base.put(c, r, ch, clr, prio=4)

    return base, sway_a, sway_b


# ---------------------------------------------------------------------------
# Self-Centered Celestial Body (Moon/Sun) & Stone Lantern (Exact Glow Alignment!)
# ---------------------------------------------------------------------------
def render_celestial_body(theme: dict, mode: str) -> list[str]:
    """
    Render Moon (dark) or Sun (light) centered at (805, 86) with text-anchor='middle'
    so the radial glow circle and ASCII disc are mathematically locked together
    regardless of OS monospace font width!
    """
    cx, cy = 805.0, 86.0
    mc = theme["moon_colors"]
    out: list[str] = [f'  <g id="celestial-body" transform="translate({cx:.0f}, {cy:.0f})">']
    out.append('    <circle cx="0" cy="0" r="105" fill="url(#moon-glow)"/>')

    if mode == "dark":
        rows = [
            (".:::::.", mc[3]),
            (".:::===:::.", mc[2]),
            (".::==###==::.", mc[1]),
            ("::==#####==::", mc[0]),
            ("::==#####==::", mc[0]),
            (".::==###==::.", mc[1]),
            ("':::===:::'", mc[2]),
            ("':::::'", mc[3]),
        ]
        y0 = -47.0
    else:
        rows = [
            ("\\  |  /", mc[1]),
            (".-':::::'-.", mc[1]),
            ("-' :::===::: '-", mc[0]),
            ("::=###=::", mc[0]),
            ("-' :::===::: '-", mc[0]),
            ("'-.:::::.-'", mc[1]),
            ("/  |  \\", mc[1]),
        ]
        y0 = -40.0

    for i, (txt, clr) in enumerate(rows):
        out.append(
            f'    <text x="0" y="{y0 + i * 14.5:.1f}" font-size="13.0" text-anchor="middle" '
            f'fill="{clr}" xml:space="preserve">{escape(txt)}</text>'
        )
    out.append("  </g>")
    return out


def render_stone_lantern(theme: dict) -> list[str]:
    """
    Render the Japanese stone lantern (toro) + flickering flame + warm glow circle
    all centered at x=0 inside ONE group so the light stays dead-center inside the
    lantern window across iOS, Android, Windows, macOS, and Linux!
    """
    stone = theme["stone_palette"]
    flame = theme["lantern_flame"]
    lx, ly = 338.0, 984.0

    out: list[str] = [f'  <g id="stone-lantern" transform="translate({lx:.0f}, {ly:.0f})">']
    # Warm lantern glow centered exactly on row 3 (y = 45 - 4 = 41)
    out.append(
        '    <circle cx="0" cy="41" r="32" fill="url(#lantern-glow)" class="flame-flicker"/>'
    )

    # Lantern body rows (centered at x=0)
    out.append(f'    <text x="0" y="0" font-size="13.0" text-anchor="middle" fill="{stone[2]}" xml:space="preserve">/^\\</text>')
    out.append(f'    <text x="0" y="15" font-size="13.0" text-anchor="middle" fill="{stone[2]}" xml:space="preserve">_/===\\_</text>')
    out.append(f'    <text x="0" y="30" font-size="13.0" text-anchor="middle" fill="{stone[1]}" xml:space="preserve">/=======\\</text>')
    # Window walls with centered flickering flame
    out.append(
        f'    <text x="0" y="45" font-size="13.0" text-anchor="middle" xml:space="preserve">'
        f'<tspan fill="{stone[0]}">| </tspan>'
        f'<tspan fill="{flame[2]}" font-weight="700" class="flame-flicker">.*.</tspan>'
        f'<tspan fill="{stone[0]}"> |</tspan></text>'
    )
    out.append(f'    <text x="0" y="60" font-size="13.0" text-anchor="middle" fill="{stone[1]}" xml:space="preserve">|=====|</text>')
    out.append(
        f'    <text x="0" y="75" font-size="13.0" text-anchor="middle" xml:space="preserve">'
        f'<tspan fill="{stone[0]}">||</tspan>'
        f'<tspan fill="{theme["accent_pink"]}" font-weight="700">XI</tspan>'
        f'<tspan fill="{stone[0]}">|</tspan></text>'
    )
    out.append(f'    <text x="0" y="90" font-size="13.0" text-anchor="middle" fill="{stone[0]}" xml:space="preserve">|| ||</text>')
    out.append(f'    <text x="0" y="105" font-size="13.0" text-anchor="middle" fill="{stone[2]}" xml:space="preserve">_|===|_</text>')
    out.append(f'    <text x="0" y="120" font-size="13.0" text-anchor="middle" fill="{stone[1]}" xml:space="preserve">/=======\\</text>')
    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Hero Section (DIEGO GARCIA ASCII Banner + Bio Glass Card)
# ---------------------------------------------------------------------------
def render_vector_banner(
    lines: list[str],
    x0: float,
    y0: float,
    cw: float,
    ch: float,
    row_colors: list[str],
) -> list[str]:
    """
    Render Unicode block/box-drawing banner ('█ ╔ ╗ ╚ ╝ ═ ║') as pure SVG <path>
    vectors so it looks 100% identical on Android, iOS, Windows, macOS, and Linux
    with zero font-fallback alignment bugs.
    """
    out: list[str] = ['    <g id="diego-banner-vector">']

    for r, line in enumerate(lines):
        y = y0 + r * ch
        clr = row_colors[r % len(row_colors)]
        fill_cmds: list[str] = []
        stroke_cmds: list[str] = []

        c = 0
        n = len(line)
        while c < n:
            ch_val = line[c]
            if ch_val == "█":
                # Merge consecutive solid blocks into a single crisp rectangle
                start = c
                while c < n and line[c] == "█":
                    c += 1
                rx = x0 + start * cw
                rw = (c - start) * cw
                fill_cmds.append(f"M{rx:.2f},{y:.2f}h{rw:.2f}v{ch + 0.35:.2f}h{-rw:.2f}z")
                continue

            x = x0 + c * cw
            x3 = x + cw
            xm1 = x + 0.30 * cw
            xm2 = x + 0.70 * cw
            y3 = y + ch
            ym1 = y + 0.37 * ch
            ym2 = y + 0.63 * ch

            if ch_val == "═":
                stroke_cmds.append(f"M{x:.2f},{ym1:.2f}H{x3:.2f}M{x:.2f},{ym2:.2f}H{x3:.2f}")
            elif ch_val == "║":
                stroke_cmds.append(f"M{xm1:.2f},{y:.2f}V{y3:.2f}M{xm2:.2f},{y:.2f}V{y3:.2f}")
            elif ch_val == "╔":
                stroke_cmds.append(
                    f"M{x3:.2f},{ym1:.2f}H{xm1:.2f}V{y3:.2f}"
                    f"M{x3:.2f},{ym2:.2f}H{xm2:.2f}V{y3:.2f}"
                )
            elif ch_val == "╗":
                stroke_cmds.append(
                    f"M{x:.2f},{ym1:.2f}H{xm2:.2f}V{y3:.2f}"
                    f"M{x:.2f},{ym2:.2f}H{xm1:.2f}V{y3:.2f}"
                )
            elif ch_val == "╚":
                stroke_cmds.append(
                    f"M{xm1:.2f},{y:.2f}V{ym2:.2f}H{x3:.2f}"
                    f"M{xm2:.2f},{y:.2f}V{ym1:.2f}H{x3:.2f}"
                )
            elif ch_val == "╝":
                stroke_cmds.append(
                    f"M{xm2:.2f},{y:.2f}V{ym2:.2f}H{x:.2f}"
                    f"M{xm1:.2f},{y:.2f}V{ym1:.2f}H{x:.2f}"
                )
            c += 1

        if fill_cmds:
            out.append(f'      <path d="{"".join(fill_cmds)}" fill="{clr}"/>')
        if stroke_cmds:
            out.append(
                f'      <path d="{"".join(stroke_cmds)}" fill="none" stroke="{clr}" '
                f'stroke-width="1.05" stroke-linecap="square" stroke-linejoin="miter" opacity="0.88"/>'
            )

    out.append("    </g>")
    return out


def render_hero_section(theme: dict) -> list[str]:
    out: list[str] = ['  <g id="hero-identity">']

    out.append(
        f'    <rect x="292" y="176" width="564" height="94" rx="12" '
        f'fill="{theme["card_bg"]}" fill-opacity="{theme["card_bg_opacity"]}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    out.append(
        f'    <rect x="292" y="188" width="3" height="70" rx="1.5" '
        f'fill="{theme["accent_pink"]}"/>'
    )

    # Pure vector SVG <path> banner (zero font-metric drift across Android/iOS/Desktop!)
    out.extend(
        render_vector_banner(
            DIEGO_BANNER,
            x0=316.0,
            y0=188.0,
            cw=6.12,
            ch=11.6,
            row_colors=theme["banner_colors"],
        )
    )

    cx, cy, cw, ch = 292, 284, 564, 134
    out.append(
        f'    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" '
        f'fill="{theme["card_bg"]}" fill-opacity="{theme["card_bg_opacity"]}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    out.append(
        f'    <path d="M {cx+12} {cy} H {cx+cw-12} Q {cx+cw} {cy} {cx+cw} {cy+12} '
        f'V {cy+30} H {cx} V {cy+12} Q {cx} {cy} {cx+12} {cy} Z" '
        f'fill="{theme["card_header_bg"]}" fill-opacity="0.92"/>'
    )
    out.append(
        f'    <line x1="{cx}" y1="{cy+30}" x2="{cx+cw}" y2="{cy+30}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    out.append(f'    <circle cx="{cx+18}" cy="{cy+15}" r="4.2" fill="#ff5d8f"/>')
    out.append(f'    <circle cx="{cx+33}" cy="{cy+15}" r="4.2" fill="#fcd34d"/>')
    out.append(f'    <circle cx="{cx+48}" cy="{cy+15}" r="4.2" fill="#4ade80"/>')
    out.append(
        f'    <text x="{cx+66}" y="{cy+19}" font-size="11.5" fill="{theme["text_muted"]}" '
        f'xml:space="preserve">diego@langreo:~/profile</text>'
    )

    out.append(
        f'    <text x="{cx+20}" y="{cy+57}" font-size="13.5" font-weight="700" '
        f'fill="{theme["text_primary"]}" xml:space="preserve">'
        f'<tspan fill="{theme["accent_pink"]}">&gt;</tspan> Software Engineer · M.Sc. in Web Engineering</text>'
    )
    out.append(
        f'    <text x="{cx+20}" y="{cy+82}" font-size="12.5" fill="{theme["text_secondary"]}" '
        f'xml:space="preserve">'
        f'<tspan fill="{theme["accent_cyan"]}">$</tspan> University of Oviedo  '
        f'<tspan fill="{theme["text_muted"]}">|</tspan>  Asturias, Spain</text>'
    )
    out.append(
        f'    <text x="{cx+20}" y="{cy+108}" font-size="12.0" fill="{theme["text_muted"]}" '
        f'xml:space="preserve">'
        f'<tspan fill="{theme["accent_pink"]}">~</tspan> System &amp; network architecture, clean APIs &amp; refined interfaces '
        f'<tspan class="cursor-blink" font-weight="700" fill="{theme["accent_pink"]}">_</tspan></text>'
    )

    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Tech Stack Bento Cards
# ---------------------------------------------------------------------------
def render_tech_cards(theme: dict) -> list[str]:
    out: list[str] = ['  <g id="tech-stack-cards">']

    for card in TECH_CARDS:
        x, y, w, h = card["x"], card["y"], card["w"], card["h"]
        out.append(
            f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
            f'fill="{theme["card_bg"]}" fill-opacity="{theme["card_bg_opacity"]}" '
            f'stroke="{theme["card_border"]}" stroke-width="1"/>'
        )
        out.append(
            f'    <path d="M {x+12} {y} H {x+w-12} Q {x+w} {y} {x+w} {y+12} '
            f'V {y+29} H {x} V {y+12} Q {x} {y} {x+12} {y} Z" '
            f'fill="{theme["card_header_bg"]}" fill-opacity="0.90"/>'
        )
        out.append(
            f'    <line x1="{x}" y1="{y+29}" x2="{x+w}" y2="{y+29}" '
            f'stroke="{theme["card_border"]}" stroke-width="1"/>'
        )
        out.append(
            f'    <text x="{x+14}" y="{y+19}" font-size="11.5" font-weight="700" '
            f'xml:space="preserve">'
            f'<tspan fill="{theme["accent_pink"]}">// {card["num"]}</tspan>  '
            f'<tspan fill="{theme["text_primary"]}">{escape(card["title"])}</tspan></text>'
        )

        pill_h = 26
        gap_x = 6
        gap_y = 9
        max_w = w - 28
        break_after = card.get("break_after")
        rows_pills: list[list[tuple[str, str, int]]] = [[]]
        cur_w = 0
        for idx_item, (label, dot_color) in enumerate(card["items"]):
            pill_w = max(40, int(len(label) * 6.8 + 23))
            needed = pill_w if not rows_pills[-1] else cur_w + gap_x + pill_w
            force_break = break_after is not None and idx_item == break_after
            if (needed > max_w or force_break) and rows_pills[-1]:
                rows_pills.append([])
                cur_w = 0
            rows_pills[-1].append((label, dot_color, pill_w))
            cur_w = pill_w if len(rows_pills[-1]) == 1 else cur_w + gap_x + pill_w

        content_h = len(rows_pills) * pill_h + (len(rows_pills) - 1) * gap_y
        avail_h = h - 30
        start_y = y + 30 + max(10, int((avail_h - content_h) / 2))

        for r_idx, row_items in enumerate(rows_pills):
            px = x + 14
            py = start_y + r_idx * (pill_h + gap_y)
            for label, dot_color, pill_w in row_items:
                out.append(
                    f'    <rect x="{px}" y="{py}" width="{pill_w}" height="{pill_h}" rx="6" '
                    f'fill="{theme["pill_bg"]}" stroke="{theme["pill_border"]}" stroke-width="1"/>'
                )
                out.append(
                    f'    <circle cx="{px+10}" cy="{py+13}" r="3.0" fill="{dot_color}"/>'
                )
                out.append(
                    f'    <text x="{px+18}" y="{py+17}" font-size="11.2" '
                    f'fill="{theme["text_primary"]}" xml:space="preserve">{escape(label)}</text>'
                )
                px += pill_w + gap_x

    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Animated Koi Fish Sprites (Pure translate(), ZERO rotate() on <text>!)
# ---------------------------------------------------------------------------
def build_koi_svg(
    koi_id: str,
    direction: str,
    size: str,
    colors: dict[str, str],
    tail_dur: float,
) -> list[str]:
    body = colors["body"]
    spot = colors["spot"]
    fin = colors["fin"]
    eye = colors["eye"]
    sumi = colors.get("sumi", spot)

    def span(txt: str, clr: str) -> str:
        return f'<tspan fill="{clr}">{escape(txt)}</tspan>'

    lines: list[str] = [f'    <g id="{koi_id}">']

    if size == "large" and direction == "right":
        ox = -78
        body_rows = [
            (ox, -20, span("         __..---.._     ", fin)),
            (ox, -8,  span("      .' ", body) + span("@@@@", spot) + span("  ", body) + span("o", eye) + span(" `-,", body) + span("~", fin)),
            (ox, 4,   span("    ><  ", body) + span("@@", sumi) + span("  ", body) + span("@@@@", spot) + span("  )>", body)),
            (ox, 16,  span("      `. ", body) + span("@@@@", spot) + span(" __.-'", body) + span("~", fin)),
            (ox, 28,  span("         ``---''`       ", fin)),
        ]
        tail_a = [(ox, -8, span("  /\\  ", fin)), (ox, 4, span(">((   ", fin)), (ox, 16, span("  \\/  ", fin))]
        tail_b = [(ox, -8, span(" /~\\  ", fin)), (ox, 4, span(">))   ", fin)), (ox, 16, span(" \\~/  ", fin))]
        fs = 12.2
    elif size == "large" and direction == "left":
        ox = -78
        body_rows = [
            (ox, -20, span("     _..---..__         ", fin)),
            (ox, -8,  span("~", fin) + span(",-` ", body) + span("o", eye) + span("  ", body) + span("@@@@", spot) + span(" `.      ", body)),
            (ox, 4,   span("<(  ", body) + span("@@@@", spot) + span("  ", body) + span("@@", sumi) + span("  ><    ", body)),
            (ox, 16,  span("~", fin) + span("`-.__ ", body) + span("@@@@", spot) + span(" .'      ", body)),
            (ox, 28,  span("       `''---''         ", fin)),
        ]
        tail_a = [(ox, -8, span("                 /\\  ", fin)), (ox, 4, span("                 ))< ", fin)), (ox, 16, span("                 \\/  ", fin))]
        tail_b = [(ox, -8, span("                /~\\  ", fin)), (ox, 4, span("                 ((< ", fin)), (ox, 16, span("                \\~/  ", fin))]
        fs = 12.2
    elif direction == "right":
        ox = -44
        body_rows = [
            (ox, -9, span("     .--.", fin)),
            (ox, 2,  span("   >< ", body) + span("@@@", spot) + span(" ", body) + span("o", eye) + span(">", body)),
            (ox, 13, span("     `--'", fin)),
        ]
        tail_a = [(ox, 2, span(">((", fin))]
        tail_b = [(ox, 2, span(">))", fin))]
        fs = 11.4
    else:
        ox = -44
        body_rows = [
            (ox, -9, span("   .--.     ", fin)),
            (ox, 2,  span("<", body) + span("o", eye) + span(" ", body) + span("@@@", spot) + span(" ><   ", body)),
            (ox, 13, span("   `--'     ", fin)),
        ]
        tail_a = [(ox, 2, span("         ))<", fin))]
        tail_b = [(ox, 2, span("         ((<", fin))]
        fs = 11.4

    for rx, ry, content in body_rows:
        lines.append(
            f'      <text x="{rx}" y="{ry}" font-size="{fs}" font-weight="700" '
            f'xml:space="preserve">{content}</text>'
        )

    lines.append(f'      <g style="animation: tail-a {tail_dur:.2f}s steps(1, end) infinite;">')
    for rx, ry, content in tail_a:
        lines.append(
            f'        <text x="{rx}" y="{ry}" font-size="{fs}" font-weight="700" '
            f'xml:space="preserve">{content}</text>'
        )
    lines.append("      </g>")

    lines.append(f'      <g style="animation: tail-b {tail_dur:.2f}s steps(1, end) infinite;">')
    for rx, ry, content in tail_b:
        lines.append(
            f'        <text x="{rx}" y="{ry}" font-size="{fs}" font-weight="700" '
            f'xml:space="preserve">{content}</text>'
        )
    lines.append("      </g>")

    lines.append("    </g>")
    return lines


# ---------------------------------------------------------------------------
# Serene Static Lily Pads & Lotus Flowers (Zero Extra Animation Overhead)
# ---------------------------------------------------------------------------
def render_lily_pads(theme: dict) -> list[str]:
    lp = theme["lily_palette"]
    pads = [
        (46, 1218, True),
        (742, 1458, True),
        (110, 1495, False),
    ]
    out: list[str] = ['  <g id="lily-pads">']
    for px, py, has_lotus in pads:
        out.append(f'    <g transform="translate({px}, {py})">')
        if has_lotus:
            out.append(
                f'      <text x="20" y="-12" font-size="11.5" font-weight="700" '
                f'fill="{lp[4]}" xml:space="preserve">  \\|/  </text>'
            )
            out.append(
                f'      <text x="20" y="-1" font-size="11.5" font-weight="700" '
                f'fill="{lp[3]}" xml:space="preserve"> (*@*) </text>'
            )
        pad_rows = [
            ("   .-------.   ", lp[2]),
            (" .\'  ~~~~~  `. ", lp[1]),
            ("(   ~~~~~~~  < ", lp[0]),
            (" `.  ~~~~~  .\' ", lp[1]),
            ("   `-------\'   ", lp[2]),
        ]
        for i, (txt, clr) in enumerate(pad_rows):
            out.append(
                f'      <text x="0" y="{10 + i * 11}" font-size="11.5" fill="{clr}" '
                f'xml:space="preserve">{escape(txt)}</text>'
            )
        out.append("    </g>")
    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Lightweight Expanding Water Ripples (5 spots x 2 rings = 10 tiny animations)
# ---------------------------------------------------------------------------
def render_ripples(theme: dict) -> tuple[list[str], list[str]]:
    rc = theme["ripple_colors"]
    ripple_spots = [
        (180, 1196, 6.2, -1.1),
        (420, 1250, 7.0, -3.5),
        (690, 1220, 6.4, -0.6),
        (295, 1385, 7.2, -2.4),
        (580, 1510, 6.8, -4.8),
    ]

    css = [
        """
    @keyframes rip-inner {
      0%, 8%   { opacity: 0; }
      18%, 36% { opacity: 0.90; }
      52%, 100%{ opacity: 0; }
    }
    @keyframes rip-outer {
      0%, 30%  { opacity: 0; }
      45%, 72% { opacity: 0.55; }
      94%, 100%{ opacity: 0; }
    }"""
    ]

    svg: list[str] = ['  <g id="water-ripples">']
    for rx, ry, dur, delay in ripple_spots:
        svg.append(f'    <g transform="translate({rx}, {ry})" text-anchor="middle">')
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[1]}" '
            f'style="animation: rip-inner {dur:.1f}s ease-out {delay:.1f}s infinite;" '
            f'xml:space="preserve">( · )</text>'
        )
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[2]}" '
            f'style="animation: rip-outer {dur:.1f}s ease-out {delay:.1f}s infinite;" '
            f'xml:space="preserve">(  ~  )</text>'
        )
        svg.append("    </g>")
    svg.append("  </g>")
    return css, svg


# ---------------------------------------------------------------------------
# Grouped Falling Sakura Petal Sheets (ONLY 6 <g> transforms for 42 petals!)
# Zero rotate() on <text> -> 100% glyph-cache hit rate -> ultra-low RAM!
# ---------------------------------------------------------------------------
def render_petal_sheets(theme: dict, is_fg: bool) -> list[str]:
    rng = random.Random(202 if is_fg else 101)
    sakura = theme["sakura_palette"]
    glyphs = ["✿", "*", "~", "·", ",", "'"] if is_fg else ["*", "~", "·", ","]
    layer_id = "petals-fg" if is_fg else "petals-bg"

    # 3 staggered cascading sheets per plane -> lush continuous rainfall with only 3 CSS animations!
    sheets = [
        # (kf, dur, delay, y_min, y_max, count, opacity)
        ("petal-drift-a", 15.0 if is_fg else 19.0, -2.0,  75,  760, 8, 0.90 if is_fg else 0.55),
        ("petal-drift-b", 17.5 if is_fg else 22.0, -9.5,  90,  820, 7, 0.88 if is_fg else 0.52),
        ("petal-drift-c", 13.5 if is_fg else 17.0, -5.5, 110,  790, 6, 0.85 if is_fg else 0.50),
    ]

    out: list[str] = [f'  <g id="{layer_id}">']
    for kf, dur, delay, y_min, y_max, count, op in sheets:
        out.append(
            f'    <g opacity="{op:.2f}" style="animation: {kf} {dur:.1f}s linear {delay:.1f}s infinite;">'
        )
        for _ in range(count):
            px = rng.uniform(35, 760)
            py = rng.uniform(y_min, y_max)
            ch = rng.choice(glyphs)
            clr = rng.choice(sakura[2:])
            fs = rng.uniform(11.5, 14.2) if is_fg else rng.uniform(9.5, 11.8)
            out.append(
                f'      <text x="{px:.1f}" y="{py:.1f}" font-size="{fs:.1f}" fill="{clr}">{escape(ch)}</text>'
            )
        out.append("    </g>")
    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Ambient Details (Static Stars, Flickering Lantern Flame, Resting Pond Petals)
# ---------------------------------------------------------------------------
def render_ambient_details(theme: dict, mode: str) -> list[str]:
    rng = random.Random(42)
    out: list[str] = ['  <g id="ambient-details">']

    if mode == "dark":
        stars = [
            (720, 32, "✦", 0.90),
            (754, 22, "·", 0.65),
            (866, 34, "+", 0.80),
            (876, 90, "✦", 0.85),
            (722, 134, "*", 0.70),
            (698, 66, "·", 0.55),
            (852, 152, "·", 0.60),
            (660, 138, "+", 0.72),
        ]
        for sx, sy, ch, op in stars:
            clr = rng.choice(theme["star_colors"])
            out.append(
                f'    <text x="{sx}" y="{sy}" font-size="12" fill="{clr}" opacity="{op:.2f}">{escape(ch)}</text>'
            )

    # Resting petals floating quietly on the pond surface
    pond_petals = [
        (135, 1168, "✿"), (430, 1215, "~"), (670, 1298, "*"),
        (215, 1442, "*"), (540, 1475, "✿"), (795, 1365, "·"),
    ]
    for px, py, ch in pond_petals:
        clr = rng.choice(theme["sakura_palette"][3:])
        out.append(
            f'    <text x="{px}" y="{py}" font-size="11.5" fill="{clr}" opacity="0.80">{escape(ch)}</text>'
        )

    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Master SVG Assembly
# ---------------------------------------------------------------------------
def generate_svg(mode: str) -> str:
    theme = THEMES[mode]
    base_grid, sway_a, sway_b = build_base_scene(theme, mode)
    rip_css, rip_svg = render_ripples(theme)

    koi_configs = [
        ("koi-kohaku", "right", "large", "koi_kohaku", "swim-r-1", 22.0, -4.5, 0.85),
        ("koi-gold",   "left",  "large", "koi_gold",   "swim-l-1", 25.0, -12.0, 0.92),
        ("koi-showa",  "right", "large", "koi_showa",  "swim-r-2", 27.0, -17.5, 0.96),
        ("koi-sakura", "left",  "small", "koi_sakura", "swim-l-2", 19.0, -3.0, 0.72),
        ("koi-asagi",  "right", "small", "koi_asagi",  "swim-r-3", 20.5, -9.5, 0.76),
    ]

    # Pure translate() + smooth edge fade (ZERO rotate(), ZERO clipPath!)
    koi_css = """
    @keyframes tail-a {
      0%, 49.9% { opacity: 1; }
      50%, 100% { opacity: 0; }
    }
    @keyframes tail-b {
      0%, 49.9% { opacity: 0; }
      50%, 100% { opacity: 1; }
    }
    @keyframes swim-r-1 {
      0%   { transform: translate(75px,  1266px); opacity: 0; }
      10%  { transform: translate(155px, 1280px); opacity: 1; }
      35%  { transform: translate(355px, 1294px); opacity: 1; }
      65%  { transform: translate(595px, 1256px); opacity: 1; }
      90%  { transform: translate(780px, 1278px); opacity: 1; }
      100% { transform: translate(835px, 1268px); opacity: 0; }
    }
    @keyframes swim-l-1 {
      0%   { transform: translate(830px, 1364px); opacity: 0; }
      10%  { transform: translate(755px, 1350px); opacity: 1; }
      38%  { transform: translate(540px, 1338px); opacity: 1; }
      68%  { transform: translate(310px, 1380px); opacity: 1; }
      90%  { transform: translate(145px, 1356px); opacity: 1; }
      100% { transform: translate(80px,  1366px); opacity: 0; }
    }
    @keyframes swim-r-2 {
      0%   { transform: translate(75px,  1484px); opacity: 0; }
      10%  { transform: translate(155px, 1468px); opacity: 1; }
      38%  { transform: translate(380px, 1456px); opacity: 1; }
      68%  { transform: translate(610px, 1496px); opacity: 1; }
      90%  { transform: translate(775px, 1474px); opacity: 1; }
      100% { transform: translate(835px, 1484px); opacity: 0; }
    }
    @keyframes swim-l-2 {
      0%   { transform: translate(840px, 1210px); opacity: 0; }
      10%  { transform: translate(770px, 1220px); opacity: 1; }
      50%  { transform: translate(450px, 1200px); opacity: 1; }
      90%  { transform: translate(135px, 1222px); opacity: 1; }
      100% { transform: translate(65px,  1212px); opacity: 0; }
    }
    @keyframes swim-r-3 {
      0%   { transform: translate(65px,  1546px); opacity: 0; }
      10%  { transform: translate(140px, 1534px); opacity: 1; }
      50%  { transform: translate(460px, 1556px); opacity: 1; }
      90%  { transform: translate(775px, 1536px); opacity: 1; }
      100% { transform: translate(845px, 1546px); opacity: 0; }
    }"""

    # Grouped petal-sheet drift (pure translate + opacity, ZERO rotate!)
    petal_css = """
    @keyframes petal-drift-a {
      0%   { transform: translate(0px, 0px); opacity: 0; }
      10%  { transform: translate(22px, 72px); opacity: 0.90; }
      35%  { transform: translate(48px, 255px); opacity: 0.90; }
      65%  { transform: translate(34px, 475px); opacity: 0.88; }
      88%  { transform: translate(76px, 645px); opacity: 0.72; }
      100% { transform: translate(92px, 730px); opacity: 0; }
    }
    @keyframes petal-drift-b {
      0%   { transform: translate(0px, 0px); opacity: 0; }
      10%  { transform: translate(-12px, 70px); opacity: 0.88; }
      38%  { transform: translate(28px, 268px); opacity: 0.88; }
      68%  { transform: translate(6px, 480px); opacity: 0.85; }
      88%  { transform: translate(46px, 622px); opacity: 0.68; }
      100% { transform: translate(62px, 705px); opacity: 0; }
    }
    @keyframes petal-drift-c {
      0%   { transform: translate(0px, 0px); opacity: 0; }
      10%  { transform: translate(18px, 74px); opacity: 0.85; }
      40%  { transform: translate(4px, 295px); opacity: 0.85; }
      70%  { transform: translate(52px, 515px); opacity: 0.82; }
      90%  { transform: translate(72px, 665px); opacity: 0.65; }
      100% { transform: translate(88px, 740px); opacity: 0; }
    }"""

    core_css = f"""
    text {{
      font-family: {FONT_STACK};
      user-select: none;
    }}
    @keyframes sway-a {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50%      {{ transform: translate(4px, 1.5px); }}
    }}
    @keyframes sway-b {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50%      {{ transform: translate(-3.5px, 2px); }}
    }}
    @keyframes flame-flicker {{
      0%, 100% {{ opacity: 0.78; }}
      40%      {{ opacity: 1.0; }}
      70%      {{ opacity: 0.68; }}
    }}
    @keyframes cursor-blink {{
      0%, 49%  {{ opacity: 1; }}
      50%, 100%{{ opacity: 0; }}
    }}
    .sway-a {{ animation: sway-a 7.5s ease-in-out infinite; }}
    .sway-b {{ animation: sway-b 9.0s ease-in-out -3.2s infinite; }}
    .flame-flicker {{ animation: flame-flicker 3.2s ease-in-out infinite; }}
    .cursor-blink {{ animation: cursor-blink 1.1s steps(1, end) infinite; }}
"""

    bg_stops = "\n".join(
        f'      <stop offset="{off}" stop-color="{clr}"/>'
        for off, clr in theme["bg_stops"]
    )

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" text-rendering="optimizeSpeed" role="img" '
        f'aria-label="Diego Garcia — Animated ASCII Sakura Tree and Koi Pond Profile">',
        "  <defs>",
        '    <linearGradient id="sky-pond-bg" x1="0" y1="0" x2="0" y2="1">',
        bg_stops,
        "    </linearGradient>",
        '    <radialGradient id="canopy-glow" cx="34%" cy="24%" r="48%">',
        f'      <stop offset="0%" stop-color="{theme["canopy_glow"]}" stop-opacity="{theme["canopy_glow_opacity"]}"/>',
        f'      <stop offset="100%" stop-color="{theme["canopy_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="moon-glow" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{theme["moon_glow"]}" stop-opacity="0.22"/>',
        f'      <stop offset="100%" stop-color="{theme["moon_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="pond-glow" cx="50%" cy="52%" r="48%">',
        f'      <stop offset="0%" stop-color="{theme["pond_glow"]}" stop-opacity="{theme["pond_glow_opacity"]}"/>',
        f'      <stop offset="100%" stop-color="{theme["pond_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="lantern-glow" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{theme["lantern_flame"][1]}" stop-opacity="0.55"/>',
        f'      <stop offset="55%" stop-color="{theme["lantern_flame"][0]}" stop-opacity="0.18"/>',
        f'      <stop offset="100%" stop-color="{theme["lantern_flame"][0]}" stop-opacity="0"/>',
        "    </radialGradient>",
        "  </defs>",
        "  <style>",
        core_css,
        koi_css,
        petal_css,
        "\n".join(rip_css),
        "  </style>",
        "",
        # Rounded backdrop & atmospheric glows (no root clipPath needed!)
        f'  <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="16" fill="url(#sky-pond-bg)"/>',
        f'  <rect x="0" y="0" width="{WIDTH}" height="520" rx="16" fill="url(#canopy-glow)"/>',
        f'  <rect x="0" y="1080" width="{WIDTH}" height="540" rx="16" fill="url(#pond-glow)"/>',
        "",
        # Self-centered Moon/Sun with mathematically locked halo
        *render_celestial_body(theme, mode),
        "",
        # Complete static ASCII scene: Tree, Canopy, Shoreline, & Pond Water
        '  <g id="sakura-scene-base">',
        *base_grid.render_svg_rows(),
        "  </g>",
        # Compact localized canopy foliage breeze (strictly rows 0..15, pure translate!)
        '  <g id="canopy-sway-a" class="sway-a">',
        *sway_a.render_svg_rows(),
        "  </g>",
        '  <g id="canopy-sway-b" class="sway-b">',
        *sway_b.render_svg_rows(),
        "  </g>",
        "",
        # Self-centered Japanese Stone Lantern (toro) with mathematically locked flame & glow
        *render_stone_lantern(theme),
        "",
        # Background falling petal sheets (3 <g> layers behind cards)
        *render_petal_sheets(theme, is_fg=False),
        "",
        # Swimming Colorful ASCII Koi Fish
        '  <g id="koi-fish-school">',
    ]

    for k_id, k_dir, k_size, k_key, kf_name, k_dur, k_delay, t_dur in koi_configs:
        parts.append(
            f'    <g style="animation: {kf_name} {k_dur:.1f}s linear {k_delay:.1f}s infinite;">'
        )
        parts.extend(build_koi_svg(k_id, k_dir, k_size, theme[k_key], t_dur))
        parts.append("    </g>")

    parts.extend([
        "  </g>",
        "",
        *render_lily_pads(theme),
        *rip_svg,
        *render_ambient_details(theme, mode),
        "",
        *render_hero_section(theme),
        *render_tech_cards(theme),
        "",
        # Foreground falling petal sheets (3 <g> layers across cards & down to pond)
        *render_petal_sheets(theme, is_fg=True),
        "",
        f'  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="16" '
        f'fill="none" stroke="{theme["border"]}" stroke-width="1"/>',
        "</svg>",
    ])

    return "\n".join(parts)


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    out_dir = repo_root / "Multimedia"
    out_dir.mkdir(parents=True, exist_ok=True)

    for mode in ("dark", "light"):
        svg_text = generate_svg(mode)
        out_path = out_dir / f"sakura-profile-{mode}.svg"
        out_path.write_text(svg_text, encoding="utf-8")
        size_kb = out_path.stat().st_size / 1024
        print(f"Generated {out_path.relative_to(repo_root)} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
