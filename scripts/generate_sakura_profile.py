#!/usr/bin/env python3
"""
Procedural ASCII Animated Sakura Tree & Koi Pond Profile Generator for GitHub.

Generates lightweight, zero-JS, CSS-animated SVG murals (dark & light themes)
designed for seamless vertical scrolling on a GitHub Profile README:
  - Top:    Sweeping pink ASCII cherry blossom canopy, moon/stars, & Hero Bio
  - Middle: Gnarled ASCII cherry tree trunk, glowing stone lantern (toro), & Tech Stack cards
  - Bottom: Tranquil ASCII koi pond with swimming multi-color ASCII koi fish, lily pads, & ripples
  - Global: Continuous falling pink sakura petals drifting from canopy to pond across depth layers

No third-party dependencies required (Python 3.9+ standard library only).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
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
        "ripple_colors": ["#ff9ebb", "#7dd3fc", "#38bdf8", "#1e6091"],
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
        "ripple_colors": ["#ec4899", "#ffffff", "#0284c7", "#2a7ca3"],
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
# 2D Colored ASCII Grid Helper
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

    def draw_text(self, c: int, r: int, text: str, color: str, prio: int = 0) -> None:
        for i, ch in enumerate(text):
            if ch != " ":
                self.put(c + i, r, ch, color, prio)

    def render_svg_rows(
        self,
        x_off: float = 2.0,
        y_off: float = 13.0,
        font_size: float = 13.0,
        opacity: float = 1.0,
        row_range: tuple[int, int] | None = None,
    ) -> list[str]:
        """Serialize grid rows into compact SVG <text>/<tspan> elements."""
        r_start, r_end = row_range if row_range else (0, self.rows)
        lines: list[str] = []
        op_attr = f' opacity="{opacity:.2f}"' if opacity < 0.999 else ""

        for r in range(r_start, min(r_end, self.rows)):
            row_chars = self.chars[r]
            row_cols = self.colors[r]

            # Find first and last non-space column
            first = next((i for i, ch in enumerate(row_chars) if ch != " "), None)
            if first is None:
                continue
            last = max(i for i, ch in enumerate(row_chars) if ch != " ")

            spans: list[str] = []
            idx = first
            while idx <= last:
                col_color = row_cols[idx]
                start = idx
                buf = [row_chars[idx]]
                idx += 1
                while idx <= last and row_cols[idx] == col_color:
                    buf.append(row_chars[idx])
                    idx += 1
                chunk = escape("".join(buf))
                if col_color is None:
                    # Spaces carry no color; keep monospace alignment with plain text
                    spans.append(f"<tspan>{chunk}</tspan>")
                else:
                    spans.append(f'<tspan fill="{col_color}">{chunk}</tspan>')

            y = y_off + r * CELL_H
            x = x_off + first * CELL_W
            lines.append(
                f'    <text x="{x:.1f}" y="{y:.1f}" font-size="{font_size:.1f}"'
                f'{op_attr} xml:space="preserve">{"".join(spans)}</text>'
            )
        return lines


# ---------------------------------------------------------------------------
# Procedural Geometry Helpers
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
    """Paint an organic tapered ASCII tree trunk or branch along a cubic Bezier."""
    bark_chars_core = ["#", "|", "H", "M", "W", "|", "#"]
    bark_chars_mid = ["|", ":", ";", "=", "/", "\\", "|"]
    bark_chars_edge = ["(", ")", "/", "\\", ":", ".", ","]

    for i in range(steps + 1):
        t = i / steps
        cx, cy = cubic_bezier(p0, p1, p2, p3, t)
        # Taper smoothly with subtle gnarled organic knot wobble
        wobble = 0.22 * math.sin(t * 17.0) * r_start
        radius = max(0.45, r_start * (1.0 - t) + r_end * t + wobble * (1.0 - t * 0.7))

        # Approximate tangent to pick natural branch characters for thin twigs
        t_next = min(1.0, t + 0.02)
        nx, ny = cubic_bezier(p0, p1, p2, p3, t_next)
        dx, dy = nx - cx, ny - cy

        rx = int(math.ceil(radius * 1.45))
        ry = int(math.ceil(radius * 0.85))
        for dr in range(-ry, ry + 1):
            for dc in range(-rx, rx + 1):
                # Elliptical distance accounting for cell aspect ratio (8x15)
                dist = math.sqrt((dc / (radius * 1.35 + 1e-6)) ** 2 + (dr / (radius * 0.75 + 1e-6)) ** 2)
                if dist <= 1.0:
                    col = int(round(cx + dc))
                    row = int(round(cy + dr))
                    # Lighting from upper-right (moon/sun)
                    shade = (dc / (radius * 1.35 + 0.5)) * 0.65 - (dr / (radius + 0.5)) * 0.25
                    if radius < 1.05:
                        # Thin twig characters follow slope
                        if abs(dx) > abs(dy) * 1.8:
                            ch = rng.choice(["~", "-", "="])
                        elif dx * dy < 0:
                            ch = "/"
                        elif dx * dy > 0:
                            ch = "\\"
                        else:
                            ch = "|"
                        color = bark[2] if shade > 0 else bark[1]
                    elif dist > 0.78:
                        ch = rng.choice(bark_chars_edge)
                        color = bark[3] if shade > 0.15 else bark[0]
                    elif dist > 0.42:
                        ch = rng.choice(bark_chars_mid)
                        color = bark[2] if shade > 0 else bark[1]
                    else:
                        ch = rng.choice(bark_chars_core)
                        color = bark[1] if shade > -0.1 else bark[0]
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
    """Paint a soft, multi-tone ASCII cherry blossom cluster."""
    dense_chars = ["@", "#", "%", "*", "o", "@", "#"]
    mid_chars = ["*", "+", "o", "~", "%", "*"]
    edge_chars = [".", ",", "'", "`", "~", ":", "*"]

    for dr in range(-int(ry) - 1, int(ry) + 2):
        for dc in range(-int(rx) - 1, int(rx) + 2):
            nx = dc / max(rx, 0.5)
            ny = dr / max(ry, 0.5)
            # Soft bumpy cloud silhouette
            angle = math.atan2(ny, nx)
            bump = 0.14 * math.sin(angle * 3.0 + cx) + 0.10 * math.cos(angle * 5.0 - cy)
            dist = math.sqrt(nx * nx + ny * ny) - bump
            if dist <= 1.05:
                prob = density * (1.0 - max(0.0, dist - 0.55) * 1.15)
                if rng.random() > prob:
                    continue
                col = int(round(cx + dc))
                row = int(round(cy + dr))

                # Illumination from top-right gives lush 3D sakura volume
                light = (-ny * 0.55) + (nx * 0.30) + rng.uniform(-0.22, 0.22)
                if dist > 0.82:
                    ch = rng.choice(edge_chars)
                    color_idx = 4 if light > 0.0 else 2
                elif dist > 0.45:
                    ch = rng.choice(mid_chars)
                    if light > 0.35:
                        color_idx = 5
                    elif light > 0.08:
                        color_idx = 4
                    elif light > -0.18:
                        color_idx = 3
                    else:
                        color_idx = 1
                else:
                    ch = rng.choice(dense_chars)
                    if light > 0.30:
                        color_idx = 4
                    elif light > 0.0:
                        color_idx = 3
                    elif light > -0.25:
                        color_idx = 2
                    else:
                        color_idx = 0
                grid.put(col, row, ch, palette[color_idx], prio=prio)


# ---------------------------------------------------------------------------
# Scene Builders
# ---------------------------------------------------------------------------
def build_base_scene(theme: dict, mode: str) -> tuple[AsciiGrid, AsciiGrid, AsciiGrid]:
    """
    Build three AsciiGrid layers:
      1. base_grid: static tree, canopy, shoreline, moon, lantern, water base
      2. sway_a:    foreground blossom clusters that gently sway (phase A)
      3. sway_b:    foreground blossom clusters & reeds that sway (phase B)
    """
    rng = random.Random(777)
    base = AsciiGrid(COLS, ROWS)
    sway_a = AsciiGrid(COLS, ROWS)
    sway_b = AsciiGrid(COLS, ROWS)

    sakura = theme["sakura_palette"]
    bark = theme["bark_palette"]
    moss = theme["moss_palette"]
    stone = theme["stone_palette"]
    water = theme["water_palette"]

    # 1. Celestial Body (Top-Right Sky: Moon in dark mode, Sun/Clouds in light mode)
    if mode == "dark":
        moon_art = [
            "    .:::::.    ",
            "  .:::===:::.  ",
            " .::==###==::. ",
            " ::==#####==:: ",
            " ::==#####==:: ",
            " .::==###==::. ",
            "  ':::===:::'  ",
            "    ':::::'    ",
        ]
        m_col, m_row = 93, 2
        for r_i, line in enumerate(moon_art):
            for c_i, ch in enumerate(line):
                if ch == " ":
                    continue
                if ch == "#":
                    clr = theme["moon_colors"][0]
                elif ch == "=":
                    clr = theme["moon_colors"][1]
                elif ch == ":":
                    clr = theme["moon_colors"][2]
                else:
                    clr = theme["moon_colors"][3]
                base.put(m_col + c_i, m_row + r_i, ch, clr, prio=5)
    else:
        sun_art = [
            "     \\  |  /     ",
            "   .-':::::'-.   ",
            " -' :::===::: '- ",
            "    ::=###=::    ",
            " -' :::===::: '- ",
            "   '-.:::::.-'   ",
            "     /  |  \\     ",
        ]
        s_col, s_row = 91, 2
        for r_i, line in enumerate(sun_art):
            for c_i, ch in enumerate(line):
                if ch == " ":
                    continue
                clr = theme["moon_colors"][0] if ch in "#=" else theme["moon_colors"][1]
                base.put(s_col + c_i, s_row + r_i, ch, clr, prio=5)

    # 2. Gnarled Cherry Blossom Tree Trunk & Sweeping Boughs (Left -> Across Top)
    # Main trunk rising organically from mossy shore roots (row 73) up to crown (row 14)
    draw_branch(base, (18, 74), (21, 56), (13, 38), (19, 17), 5.8, 3.0, bark, rng, steps=160, prio=12)
    # Root flares anchoring into the mossy bank
    draw_branch(base, (16, 68), (11, 72), (6, 74), (1, 75), 3.1, 1.0, bark, rng, steps=55, prio=13)
    draw_branch(base, (21, 67), (25, 71), (28, 73), (33, 75), 2.8, 0.9, bark, rng, steps=55, prio=13)
    draw_branch(base, (18, 70), (17, 73), (14, 75), (12, 76), 2.2, 0.8, bark, rng, steps=40, prio=13)

    # Sweeping main canopy bough arching across the top (stopping cleanly before the moon!)
    draw_branch(base, (18, 22), (32, 13), (52, 7), (78, 8), 2.9, 0.65, bark, rng, steps=135, prio=12)
    # Upper-right sub-branch dipping gently above Diego's banner
    draw_branch(base, (44, 10), (58, 6), (70, 5), (82, 6), 1.5, 0.5, bark, rng, steps=75, prio=12)
    draw_branch(base, (55, 9), (63, 10), (69, 10), (74, 11), 1.1, 0.45, bark, rng, steps=55, prio=12)
    # Crown left-reaching branch
    draw_branch(base, (18, 20), (12, 13), (6, 9), (1, 8), 2.5, 0.7, bark, rng, steps=70, prio=12)
    draw_branch(base, (16, 26), (9, 25), (4, 27), (0, 30), 1.7, 0.55, bark, rng, steps=60, prio=12)
    # Graceful mid-trunk branch reaching slightly toward the tech stack gap
    draw_branch(base, (19, 36), (25, 34), (29, 35), (34, 38), 1.4, 0.48, bark, rng, steps=55, prio=12)
    # Low graceful weeping branch on the far left hanging toward the koi pond!
    draw_branch(base, (15, 48), (8, 51), (4, 57), (3, 64), 1.6, 0.5, bark, rng, steps=70, prio=12)
    draw_branch(base, (20, 56), (26, 54), (30, 56), (33, 59), 1.1, 0.45, bark, rng, steps=45, prio=12)

    # 3. Lush Multi-Layer Sakura Blossom Canopy
    # Back / core canopy clouds (static base) — framed cleanly clear of moon & hero card!
    canopy_clusters = [
        # Huge upper-left crown
        (8, 7, 13.0, 5.5, 0.90),
        (20, 6, 15.0, 6.2, 0.92),
        (12, 14, 14.0, 5.2, 0.88),
        (26, 11, 13.0, 4.4, 0.88),
        (4, 21, 9.5, 4.2, 0.85),
        # Sweeping arch over header (stops cleanly before moon at col 92)
        (38, 6, 14.5, 4.8, 0.90),
        (52, 5, 14.0, 4.4, 0.89),
        (65, 5, 12.5, 4.0, 0.86),
        (76, 6, 9.5, 3.2, 0.80),
        (46, 9, 9.5, 2.4, 0.76),
        (64, 9, 8.5, 2.2, 0.74),
        # Mid-trunk & weeping branch blossom tufts
        (3, 30, 7.5, 3.5, 0.84),
        (31, 36, 6.5, 2.8, 0.85),
        (5, 57, 7.2, 3.6, 0.84),
        (3, 64, 6.0, 3.0, 0.80),
        (31, 57, 5.5, 2.4, 0.80),
    ]
    for cx, cy, rx, ry, dens in canopy_clusters:
        draw_blossom_cloud(base, cx, cy, rx, ry, sakura, rng, density=dens, prio=20)

    # Foreground swaying blossom accents (separate layers for gentle wind breeze!)
    sway_a_clusters = [
        (15, 11, 7.0, 2.8, 0.65),
        (43, 7, 7.0, 2.3, 0.62),
        (72, 7, 6.0, 2.2, 0.60),
        (4, 62, 4.5, 2.2, 0.65),
    ]
    for cx, cy, rx, ry, dens in sway_a_clusters:
        draw_blossom_cloud(sway_a, cx, cy, rx, ry, sakura, rng, density=dens, prio=25)

    sway_b_clusters = [
        (29, 8, 6.5, 2.4, 0.62),
        (59, 6, 6.8, 2.3, 0.60),
        (31, 36, 4.5, 2.0, 0.65),
        (5, 28, 5.0, 2.2, 0.62),
    ]
    for cx, cy, rx, ry, dens in sway_b_clusters:
        draw_blossom_cloud(sway_b, cx, cy, rx, ry, sakura, rng, density=dens, prio=25)

    # 4. Traditional Japanese Stone Lantern (Toro) on the mossy pond bank (cols 36..46, rows 63..71)
    lantern_lines = [
        "    /^\\    ",
        "  _/===\\_  ",
        " /=======\\ ",
        "  | .*. |  ",
        "  |=====|  ",
        "   ||XI|   ",
        "   || ||   ",
        "  _|===|_  ",
        " /=======\\ ",
    ]
    l_col, l_row = 36, 63
    for r_i, line in enumerate(lantern_lines):
        for c_i, ch in enumerate(line):
            if ch == " ":
                continue
            if r_i == 3 and ch in ".*":
                # Flame rendered separately so it can flicker softly!
                continue
            elif r_i == 5 and ch in "XI":
                base.put(l_col + c_i, l_row + r_i, ch, theme["accent_pink"], prio=30)
            elif ch in "/\\_":
                base.put(l_col + c_i, l_row + r_i, ch, stone[2], prio=25)
            elif ch == "=":
                base.put(l_col + c_i, l_row + r_i, ch, stone[1], prio=25)
            else:
                base.put(l_col + c_i, l_row + r_i, ch, stone[0], prio=25)

    # 5. Mossy Shoreline, River Stones & Grass Bank (rows 71..76)
    for c in range(COLS):
        # Organic curved bank dipping slightly deeper across the middle-right
        if c < 38:
            bank_top = 72 + int(round(1.6 * math.sin(c * 0.14)))
            bank_bot = 76 + int(round(1.2 * math.cos(c * 0.18)))
        elif c < 82:
            # Gentle rocky edge separating cards from pond
            bank_top = 73 + int(round(1.0 * math.sin(c * 0.16)))
            bank_bot = 75 + int(round(0.8 * math.cos(c * 0.22)))
        else:
            # Right mossy boulder bank
            bank_top = 71 + int(round(1.5 * math.sin(c * 0.15)))
            bank_bot = 76 + int(round(1.2 * math.cos(c * 0.17)))

        for r in range(bank_top, bank_bot + 1):
            if r == bank_top:
                # Top mossy turf + occasional fallen pink sakura petal!
                if rng.random() < 0.16:
                    ch = rng.choice(["*", ".", ",", "~"])
                    base.put(c, r, ch, rng.choice(sakura[2:5]), prio=18)
                else:
                    ch = rng.choice(["_", ".", ",", "^", "~", "m", "n"])
                    base.put(c, r, ch, rng.choice(moss[1:4]), prio=16)
            elif r == bank_bot:
                # Water's rocky rim
                ch = rng.choice(["~", "_", "=", "-", "."])
                base.put(c, r, ch, stone[3] if rng.random() < 0.5 else water[1], prio=15)
            else:
                # Mossy earth & smooth river stones
                if rng.random() < 0.35:
                    ch = rng.choice(["#", "%", "=", ":", ";"])
                    base.put(c, r, ch, rng.choice(stone[:3]), prio=15)
                else:
                    ch = rng.choice(["w", "v", ",", ".", ":", "~"])
                    base.put(c, r, ch, rng.choice(moss[:3]), prio=15)

    # Swaying lakeside reeds on left and right banks
    reed_spots = [
        (3, 71), (5, 70), (35, 72), (37, 72),
        (86, 70), (89, 69), (93, 70), (103, 69), (106, 70), (108, 70),
    ]
    for rc, rr in reed_spots:
        h = rng.randint(2, 4)
        for k in range(h):
            ch = rng.choice(["|", "/", "\\"]) if k < h - 1 else rng.choice([",", "'", "/"])
            sway_b.put(rc + (1 if k == h - 1 and ch == "/" else 0), rr - k, ch, moss[2 if k > 0 else 1], prio=22)

    # 6. Tranquil Koi Pond Base Water Texture (rows 76..106)
    water_chars = ["~", "-", ".", "~", "~", "=", " ", " ", " ", " "]
    for r in range(77, ROWS - 1):
        depth_t = (r - 77) / max(1, (ROWS - 78))
        for c in range(1, COLS - 1):
            # Keep density light & airy so the colorful koi fish pop with crisp contrast!
            wave_val = math.sin(c * 0.22 + r * 0.65) + math.cos(c * 0.09 - r * 0.35)
            if wave_val > 1.05 and rng.random() < 0.42:
                ch = rng.choice(["~", "~", "-", "="])
                # Subtle moonlight/blossom reflection streaks in upper pond
                if r < 86 and 86 <= c <= 104 and rng.random() < 0.45:
                    clr = theme["water_shimmer"][0]
                elif r < 85 and 8 <= c <= 42 and rng.random() < 0.25:
                    clr = theme["water_shimmer"][1]
                else:
                    w_idx = min(len(water) - 1, max(0, int((1.0 - depth_t) * len(water))))
                    clr = water[w_idx]
                base.put(c, r, ch, clr, prio=4)
            elif rng.random() < 0.045:
                ch = rng.choice(water_chars[:4])
                base.put(c, r, ch, water[0 if depth_t > 0.5 else 1], prio=3)

    return base, sway_a, sway_b


# ---------------------------------------------------------------------------
# Hero Section (DIEGO GARCIA ASCII Banner + Bio Glass Card)
# ---------------------------------------------------------------------------
def render_hero_section(theme: dict) -> list[str]:
    out: list[str] = ['  <g id="hero-identity">']

    # Translucent backdrop behind the ASCII banner for effortless contrast
    out.append(
        f'    <rect x="292" y="176" width="564" height="94" rx="12" '
        f'fill="{theme["card_bg"]}" fill-opacity="{theme["card_bg_opacity"]}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    # Subtle sakura accent bar on left edge of hero banner
    out.append(
        f'    <rect x="292" y="188" width="3" height="70" rx="1.5" '
        f'fill="{theme["accent_pink"]}"/>'
    )

    # DIEGO GARCIA ASCII block art (centered neatly inside x=292..856)
    banner_colors = theme["banner_colors"]
    for i, line in enumerate(DIEGO_BANNER):
        y = 197 + i * 12.2
        clr = banner_colors[i % len(banner_colors)]
        out.append(
            f'    <text x="319" y="{y:.1f}" font-size="10.0" fill="{clr}" '
            f'xml:space="preserve">{escape(line)}</text>'
        )

    # Bio / Terminal Card right beneath banner
    cx, cy, cw, ch = 292, 284, 564, 134
    out.append(
        f'    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="12" '
        f'fill="{theme["card_bg"]}" fill-opacity="{theme["card_bg_opacity"]}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    # Terminal title bar
    out.append(
        f'    <path d="M {cx+12} {cy} H {cx+cw-12} Q {cx+cw} {cy} {cx+cw} {cy+12} '
        f'V {cy+30} H {cx} V {cy+12} Q {cx} {cy} {cx+12} {cy} Z" '
        f'fill="{theme["card_header_bg"]}" fill-opacity="0.92"/>'
    )
    out.append(
        f'    <line x1="{cx}" y1="{cy+30}" x2="{cx+cw}" y2="{cy+30}" '
        f'stroke="{theme["card_border"]}" stroke-width="1"/>'
    )
    # Sakura-toned terminal traffic lights
    out.append(f'    <circle cx="{cx+18}" cy="{cy+15}" r="4.2" fill="#ff5d8f"/>')
    out.append(f'    <circle cx="{cx+33}" cy="{cy+15}" r="4.2" fill="#fcd34d"/>')
    out.append(f'    <circle cx="{cx+48}" cy="{cy+15}" r="4.2" fill="#4ade80"/>')
    out.append(
        f'    <text x="{cx+66}" y="{cy+19}" font-size="11.5" fill="{theme["text_muted"]}" '
        f'xml:space="preserve">diego@langreo:~/profile  —  XI</text>'
    )

    # Bio lines
    out.append(
        f'    <text x="{cx+20}" y="{cy+57}" font-size="13.5" font-weight="700" '
        f'fill="{theme["text_primary"]}" xml:space="preserve">'
        f'<tspan fill="{theme["accent_pink"]}">&gt;</tspan> Software Engineer · M.Sc. in Web Engineering</text>'
    )
    out.append(
        f'    <text x="{cx+20}" y="{cy+82}" font-size="12.5" fill="{theme["text_secondary"]}" '
        f'xml:space="preserve">'
        f'<tspan fill="{theme["accent_cyan"]}">$</tspan> University of Oviedo  '
        f'<tspan fill="{theme["text_muted"]}">|</tspan>  Asturias, Spain  '
        f'<tspan fill="{theme["text_muted"]}">|</tspan>  '
        f'<tspan fill="{theme["accent_gold"]}">XI</tspan></text>'
    )
    out.append(
        f'    <text x="{cx+20}" y="{cy+108}" font-size="12.0" fill="{theme["text_muted"]}" '
        f'xml:space="preserve">'
        f'<tspan fill="{theme["accent_pink"]}">~</tspan> System &amp; network architecture, clean APIs &amp; refined interfaces '
        f'<tspan class="cursor-blink" fill="{theme["accent_pink"]}">█</tspan></text>'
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
        # Card top header strip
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

        # Pre-calculate pill rows so cards wrap & vertically center cleanly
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
# Animated Koi Fish Sprites (Multi-Line Colorful ASCII!)
# ---------------------------------------------------------------------------
def build_koi_svg(
    koi_id: str,
    direction: str,
    size: str,
    colors: dict[str, str],
    tail_dur: float,
) -> list[str]:
    """
    Build an animated ASCII Koi fish centered around (0, 0).
    Uses two alternating ASCII tail frames via CSS opacity step animation
    for a lively swimming tail wiggle!
    """
    body = colors["body"]
    spot = colors["spot"]
    fin = colors["fin"]
    eye = colors["eye"]
    sumi = colors.get("sumi", spot)

    def span(txt: str, clr: str) -> str:
        return f'<tspan fill="{clr}">{escape(txt)}</tspan>'

    lines: list[str] = [f'    <g id="{koi_id}">']

    if size == "large" and direction == "right":
        # 5-line sleek right-facing ASCII Koi (shared x=-78 guarantees 0px gap between tail & body!)
        ox = -78
        body_rows = [
            (ox, -20, span("         __..---.._     ", fin)),
            (ox, -8,  span("      .' ", body) + span("@@@@", spot) + span("  ", body) + span("o", eye) + span(" `-,", body) + span("~", fin)),
            (ox, 4,   span("    ><  ", body) + span("@@", sumi) + span("  ", body) + span("@@@@", spot) + span("  )>", body)),
            (ox, 16,  span("      `. ", body) + span("@@@@", spot) + span(" __.-'", body) + span("~", fin)),
            (ox, 28,  span("         ``---''`       ", fin)),
        ]
        tail_a = [
            (ox, -8, span("  /\\  ", fin)),
            (ox, 4,  span(">((   ", fin)),
            (ox, 16, span("  \\/  ", fin)),
        ]
        tail_b = [
            (ox, -8, span(" /~\\  ", fin)),
            (ox, 4,  span(">))   ", fin)),
            (ox, 16, span(" \\~/  ", fin)),
        ]
        fs = 12.2
    elif size == "large" and direction == "left":
        # 5-line sleek left-facing ASCII Koi (exact shared x=-78 mirror!)
        ox = -78
        body_rows = [
            (ox, -20, span("     _..---..__         ", fin)),
            (ox, -8,  span("~", fin) + span(",-` ", body) + span("o", eye) + span("  ", body) + span("@@@@", spot) + span(" `.      ", body)),
            (ox, 4,   span("<(  ", body) + span("@@@@", spot) + span("  ", body) + span("@@", sumi) + span("  ><    ", body)),
            (ox, 16,  span("~", fin) + span("`-.__ ", body) + span("@@@@", spot) + span(" .'      ", body)),
            (ox, 28,  span("       `''---''         ", fin)),
        ]
        tail_a = [
            (ox, -8, span("                 /\\  ", fin)),
            (ox, 4,  span("                 ))< ", fin)),
            (ox, 16, span("                 \\/  ", fin)),
        ]
        tail_b = [
            (ox, -8, span("                /~\\  ", fin)),
            (ox, 4,  span("                 ((< ", fin)),
            (ox, 16, span("                \\~/  ", fin)),
        ]
        fs = 12.2
    elif direction == "right":
        # Graceful smaller 3-line right-facing Koi (shared x=-44)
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
        # Graceful smaller 3-line left-facing Koi (shared x=-44)
        ox = -44
        body_rows = [
            (ox, -9, span("   .--.     ", fin)),
            (ox, 2,  span("<", body) + span("o", eye) + span(" ", body) + span("@@@", spot) + span(" ><   ", body)),
            (ox, 13, span("   `--'     ", fin)),
        ]
        tail_a = [(ox, 2, span("         ))<", fin))]
        tail_b = [(ox, 2, span("         ((<", fin))]
        fs = 11.4

    # Render body
    for rx, ry, content in body_rows:
        lines.append(
            f'      <text x="{rx}" y="{ry}" font-size="{fs}" font-weight="700" '
            f'xml:space="preserve">{content}</text>'
        )

    # Render animated alternating tail frames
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
# Floating Lily Pads & Lotus Flowers
# ---------------------------------------------------------------------------
def render_lily_pads(theme: dict) -> list[str]:
    lp = theme["lily_palette"]
    pads = [
        # (x, y, class_name, has_lotus)
        (46, 1218, "bob-slow", True),
        (742, 1458, "bob-alt", True),
        (110, 1495, "bob-slow", False),
    ]
    out: list[str] = ['  <g id="lily-pads">']
    for px, py, cls, has_lotus in pads:
        out.append(f'    <g transform="translate({px}, {py})">')
        out.append(f'      <g class="{cls}">')
        if has_lotus:
            out.append(
                f'        <text x="20" y="-12" font-size="11.5" font-weight="700" '
                f'fill="{lp[4]}" xml:space="preserve">  \\|/  </text>'
            )
            out.append(
                f'        <text x="20" y="-1" font-size="11.5" font-weight="700" '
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
                f'        <text x="0" y="{10 + i * 11}" font-size="11.5" fill="{clr}" '
                f'xml:space="preserve">{escape(txt)}</text>'
            )
        out.append("      </g>")
        out.append("    </g>")
    out.append("  </g>")
    return out


# ---------------------------------------------------------------------------
# Expanding Water Ripples (Synchronized Pond Impacts)
# ---------------------------------------------------------------------------
def render_ripples(theme: dict) -> tuple[list[str], list[str]]:
    """Return (css_rules, svg_elements) for expanding ASCII water ripples."""
    rc = theme["ripple_colors"]
    ripple_spots = [
        (165, 1192, 6.2, -1.1),
        (360, 1245, 7.0, -3.4),
        (585, 1185, 5.8, -0.5),
        (760, 1275, 6.8, -4.7),
        (250, 1360, 7.4, -2.3),
        (490, 1390, 6.0, -5.0),
        (680, 1345, 7.2, -1.8),
        (330, 1510, 6.5, -3.9),
        (615, 1525, 6.9, -0.9),
    ]

    css = [
        """
    @keyframes rip-s1 {
      0%, 4%   { opacity: 0; }
      7%, 18%  { opacity: 0.95; }
      26%, 100%{ opacity: 0; }
    }
    @keyframes rip-s2 {
      0%, 16%  { opacity: 0; }
      22%, 38% { opacity: 0.80; }
      48%, 100%{ opacity: 0; }
    }
    @keyframes rip-s3 {
      0%, 34%  { opacity: 0; }
      42%, 62% { opacity: 0.55; }
      74%, 100%{ opacity: 0; }
    }
    @keyframes rip-s4 {
      0%, 56%  { opacity: 0; }
      65%, 82% { opacity: 0.30; }
      96%, 100%{ opacity: 0; }
    }"""
    ]

    svg: list[str] = ['  <g id="water-ripples">']
    for rx, ry, dur, delay in ripple_spots:
        svg.append(f'    <g transform="translate({rx}, {ry})" text-anchor="middle">')
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[0]}" '
            f'style="animation: rip-s1 {dur:.1f}s ease-out {delay:.1f}s infinite;">*</text>'
        )
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[1]}" '
            f'style="animation: rip-s2 {dur:.1f}s ease-out {delay:.1f}s infinite;" '
            f'xml:space="preserve">( · )</text>'
        )
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[2]}" '
            f'style="animation: rip-s3 {dur:.1f}s ease-out {delay:.1f}s infinite;" '
            f'xml:space="preserve">(  ~  )</text>'
        )
        svg.append(
            f'      <text x="0" y="0" font-size="12" fill="{rc[3]}" '
            f'style="animation: rip-s4 {dur:.1f}s ease-out {delay:.1f}s infinite;" '
            f'xml:space="preserve">(   -   )</text>'
        )
        svg.append("    </g>")
    svg.append("  </g>")
    return css, svg


# ---------------------------------------------------------------------------
# Continuous Falling Sakura Petals (Canopy -> Pond Cascade)
# ---------------------------------------------------------------------------
def render_falling_petals(theme: dict, count: int, layer_id: str, seed: int, is_fg: bool) -> tuple[list[str], list[str]]:
    """
    Generate smoothly swaying, rotating ASCII sakura petals that spawn in the
    cherry canopy and cascade all the way down into the koi pond.
    """
    rng = random.Random(seed)
    sakura = theme["sakura_palette"]
    petal_glyphs = ["✿", "❀", "*", "~", "·", ",", "'", "*"] if is_fg else ["*", "~", "·", ",", "'"]

    css: list[str] = []
    svg: list[str] = [f'  <g id="{layer_id}">']

    for i in range(count):
        # Spawn mostly under the sweeping canopy (x=40..830, y=55..220)
        start_x = rng.uniform(35, 835)
        start_y = rng.uniform(55, 215) if start_x < 680 else rng.uniform(60, 155)
        # Fall distance covers the whole vertical journey down into the koi pond!
        end_y = rng.uniform(1160, 1560)
        fall_dy = end_y - start_y

        # Gentle breeze drifting rightward with sinusoidal flutter
        wind_dx = rng.uniform(35, 165)
        sway_amp = rng.uniform(18, 52)
        rot_end = rng.choice([-1, 1]) * rng.uniform(160, 420)
        dur = rng.uniform(11.5, 21.0) if is_fg else rng.uniform(15.0, 26.0)
        delay = -rng.uniform(0, dur)

        kf_name = f"pf_{'fg' if is_fg else 'bg'}_{i}"
        # 5-point smooth sinusoidal flutter keyframes
        pts = []
        for step_pct, frac in [(0, 0.0), (25, 0.25), (50, 0.50), (75, 0.75), (92, 0.92), (100, 1.0)]:
            dx = wind_dx * frac + sway_amp * math.sin(frac * math.pi * 3.0 + i)
            dy = fall_dy * frac
            rot = rot_end * frac
            if step_pct == 0:
                op = 0.0
            elif step_pct == 100:
                op = 0.0
            elif step_pct == 92:
                op = 0.75 if is_fg else 0.45
            else:
                op = 0.92 if is_fg else 0.58
            pts.append(
                f"      {step_pct}% {{ transform: translate({dx:.1f}px, {dy:.1f}px) rotate({rot:.0f}deg); opacity: {op:.2f}; }}"
            )
        css.append(f"    @keyframes {kf_name} {{\n" + "\n".join(pts) + "\n    }")

        glyph = rng.choice(petal_glyphs)
        clr = rng.choice(sakura[2:])
        fs = rng.uniform(11.5, 15.0) if is_fg else rng.uniform(9.5, 12.5)
        svg.append(
            f'    <g transform="translate({start_x:.1f}, {start_y:.1f})">'
            f'<text x="0" y="0" font-size="{fs:.1f}" fill="{clr}" '
            f'style="animation: {kf_name} {dur:.1f}s linear {delay:.1f}s infinite;">'
            f"{escape(glyph)}</text></g>"
        )

    svg.append("  </g>")
    return css, svg


# ---------------------------------------------------------------------------
# Twinkling Stars / Floating Petals on Pond / Lantern Flame
# ---------------------------------------------------------------------------
def render_ambient_details(theme: dict, mode: str) -> list[str]:
    rng = random.Random(42)
    out: list[str] = ['  <g id="ambient-details">']

    # Twinkling stars in dark mode (upper sky)
    if mode == "dark":
        stars = [
            (728, 34, "✦", 3.2, -0.4),
            (758, 22, "·", 4.1, -1.7),
            (862, 32, "+", 3.7, -2.5),
            (876, 86, "✦", 4.5, -0.9),
            (730, 126, "*", 3.9, -3.1),
            (704, 62, "·", 5.0, -2.0),
            (844, 150, "·", 3.4, -1.2),
            (652, 134, "+", 4.3, -2.8),
        ]
        for sx, sy, ch, dur, delay in stars:
            clr = rng.choice(theme["star_colors"])
            out.append(
                f'    <text x="{sx}" y="{sy}" font-size="12" fill="{clr}" '
                f'style="animation: twinkle {dur:.1f}s ease-in-out {delay:.1f}s infinite;">'
                f"{escape(ch)}</text>"
            )

    # Softly flickering lantern flame inside the stone toro (col 36+4=40, row 63+3=66)
    lx = 2.0 + 39 * CELL_W
    ly = 13.0 + 66 * CELL_H
    out.append(
        f'    <circle cx="{lx+20:.1f}" cy="{ly-4:.1f}" r="28" fill="url(#lantern-glow)" class="flame-flicker"/>'
    )
    out.append(
        f'    <text x="{lx+8:.1f}" y="{ly:.1f}" font-size="13" font-weight="700" '
        f'fill="{theme["lantern_flame"][2]}" class="flame-flicker" xml:space="preserve">.*</text>'
    )

    # Drifting floating petals resting on the koi pond surface
    pond_petals = [
        (135, 1168, "✿", 14.0, -2.0),
        (430, 1215, "~", 18.0, -7.5),
        (670, 1298, "❀", 16.5, -4.0),
        (215, 1442, "*", 15.0, -9.2),
        (540, 1475, "✿", 19.0, -1.3),
        (795, 1365, "·", 13.5, -5.8),
    ]
    for px, py, ch, dur, delay in pond_petals:
        clr = rng.choice(theme["sakura_palette"][3:])
        out.append(
            f'    <g transform="translate({px}, {py})">'
            f'<text x="0" y="0" font-size="11.5" fill="{clr}" opacity="0.82" '
            f'style="animation: pond-drift {dur:.1f}s ease-in-out {delay:.1f}s infinite;">'
            f"{escape(ch)}</text></g>"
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
    bg_petals_css, bg_petals_svg = render_falling_petals(theme, count=22, layer_id="petals-bg", seed=101, is_fg=False)
    fg_petals_css, fg_petals_svg = render_falling_petals(theme, count=28, layer_id="petals-fg", seed=202, is_fg=True)

    # Swimming Koi definitions: smooth sinusoidal paths across the pond!
    koi_configs = [
        # (id, direction, size, color_key, kf_name, dur, delay, tail_dur)
        ("koi-kohaku", "right", "large", "koi_kohaku", "swim-r-1", 21.0, -4.0, 0.72),
        ("koi-gold",   "left",  "large", "koi_gold",   "swim-l-1", 24.0, -11.5, 0.78),
        ("koi-showa",  "right", "large", "koi_showa",  "swim-r-2", 26.5, -17.0, 0.84),
        ("koi-sakura", "left",  "small", "koi_sakura", "swim-l-2", 18.0, -2.5, 0.60),
        ("koi-asagi",  "right", "small", "koi_asagi",  "swim-r-3", 19.5, -9.0, 0.64),
    ]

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
      0%   { transform: translate(-110px, 1265px) rotate(3deg); }
      25%  { transform: translate(220px,  1292px) rotate(-4deg); }
      50%  { transform: translate(500px,  1255px) rotate(4deg); }
      75%  { transform: translate(760px,  1288px) rotate(-3deg); }
      100% { transform: translate(1020px, 1262px) rotate(2deg); }
    }
    @keyframes swim-l-1 {
      0%   { transform: translate(1020px, 1365px) rotate(-3deg); }
      25%  { transform: translate(720px,  1338px) rotate(4deg); }
      50%  { transform: translate(430px,  1378px) rotate(-4deg); }
      75%  { transform: translate(160px,  1344px) rotate(3deg); }
      100% { transform: translate(-120px, 1368px) rotate(-2deg); }
    }
    @keyframes swim-r-2 {
      0%   { transform: translate(-120px, 1485px) rotate(-3deg); }
      25%  { transform: translate(200px,  1455px) rotate(4deg); }
      50%  { transform: translate(490px,  1498px) rotate(-3deg); }
      75%  { transform: translate(760px,  1465px) rotate(3deg); }
      100% { transform: translate(1030px, 1488px) rotate(-2deg); }
    }
    @keyframes swim-l-2 {
      0%   { transform: translate(990px,  1208px) rotate(3deg); }
      33%  { transform: translate(620px,  1228px) rotate(-3deg); }
      66%  { transform: translate(270px,  1198px) rotate(3deg); }
      100% { transform: translate(-90px,  1216px) rotate(-2deg); }
    }
    @keyframes swim-r-3 {
      0%   { transform: translate(-95px,  1546px) rotate(2deg); }
      33%  { transform: translate(260px,  1530px) rotate(-3deg); }
      66%  { transform: translate(610px,  1556px) rotate(3deg); }
      100% { transform: translate(995px,  1538px) rotate(-2deg); }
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
    @keyframes bob-slow {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50%      {{ transform: translate(2px, -3px); }}
    }}
    @keyframes bob-alt {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50%      {{ transform: translate(-2.5px, 2.5px); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.25; }}
      50%      {{ opacity: 1.0; }}
    }}
    @keyframes flame-flicker {{
      0%, 100% {{ opacity: 0.78; }}
      35%      {{ opacity: 1.0; }}
      65%      {{ opacity: 0.65; }}
      85%      {{ opacity: 0.95; }}
    }}
    @keyframes cursor-blink {{
      0%, 49%  {{ opacity: 1; }}
      50%, 100%{{ opacity: 0; }}
    }}
    @keyframes pond-drift {{
      0%, 100% {{ transform: translate(0px, 0px); }}
      50%      {{ transform: translate(18px, 3px); }}
    }}
    @keyframes water-shimmer {{
      0%, 100% {{ transform: translateX(0px); }}
      50%      {{ transform: translateX(5px); }}
    }}
    .sway-a {{ animation: sway-a 7.5s ease-in-out infinite; }}
    .sway-b {{ animation: sway-b 9.0s ease-in-out -3.2s infinite; }}
    .bob-slow {{ animation: bob-slow 5.5s ease-in-out infinite; }}
    .bob-alt {{ animation: bob-alt 6.4s ease-in-out -2.1s infinite; }}
    .flame-flicker {{ animation: flame-flicker 2.8s ease-in-out infinite; }}
    .cursor-blink {{ animation: cursor-blink 1.1s steps(1, end) infinite; }}
    .water-wave {{ animation: water-shimmer 8.5s ease-in-out infinite; }}
"""

    bg_stops = "\n".join(
        f'      <stop offset="{off}" stop-color="{clr}"/>'
        for off, clr in theme["bg_stops"]
    )

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" '
        f'aria-label="Diego Garcia — Animated ASCII Sakura Tree and Koi Pond Profile">',
        "  <defs>",
        '    <linearGradient id="sky-pond-bg" x1="0" y1="0" x2="0" y2="1">',
        bg_stops,
        "    </linearGradient>",
        '    <radialGradient id="canopy-glow" cx="30%" cy="10%" r="48%">',
        f'      <stop offset="0%" stop-color="{theme["canopy_glow"]}" stop-opacity="{theme["canopy_glow_opacity"]}"/>',
        f'      <stop offset="100%" stop-color="{theme["canopy_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="moon-glow" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{theme["moon_glow"]}" stop-opacity="0.22"/>',
        f'      <stop offset="100%" stop-color="{theme["moon_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="pond-glow" cx="52%" cy="85%" r="45%">',
        f'      <stop offset="0%" stop-color="{theme["pond_glow"]}" stop-opacity="{theme["pond_glow_opacity"]}"/>',
        f'      <stop offset="100%" stop-color="{theme["pond_glow"]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <radialGradient id="lantern-glow" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{theme["lantern_flame"][1]}" stop-opacity="0.55"/>',
        f'      <stop offset="55%" stop-color="{theme["lantern_flame"][0]}" stop-opacity="0.18"/>',
        f'      <stop offset="100%" stop-color="{theme["lantern_flame"][0]}" stop-opacity="0"/>',
        "    </radialGradient>",
        '    <clipPath id="frame-clip">',
        f'      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" rx="16"/>',
        "    </clipPath>",
        '    <clipPath id="pond-clip">',
        f'      <rect x="4" y="1140" width="{WIDTH - 8}" height="{HEIGHT - 1144}" rx="12"/>',
        "    </clipPath>",
        "  </defs>",
        "  <style>",
        core_css,
        koi_css,
        "\n".join(rip_css),
        "\n".join(bg_petals_css),
        "\n".join(fg_petals_css),
        "  </style>",
        "",
        '  <g clip-path="url(#frame-clip)">',
        # Backdrop & atmospheric radial glows
        f'    <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="url(#sky-pond-bg)"/>',
        f'    <rect x="0" y="0" width="{WIDTH}" height="520" fill="url(#canopy-glow)"/>',
        '    <circle cx="805" cy="78" r="115" fill="url(#moon-glow)"/>',
        f'    <rect x="0" y="1080" width="{WIDTH}" height="540" fill="url(#pond-glow)"/>',
        "",
        # Upper scene: Tree, Canopy, Shoreline (rows 0..76)
        '    <g id="sakura-tree-and-shore">',
        *base_grid.render_svg_rows(row_range=(0, 77)),
        "    </g>",
        # Gentle breeze swaying canopy clusters & reeds
        '    <g id="breeze-a" class="sway-a">',
        *sway_a.render_svg_rows(),
        "    </g>",
        '    <g id="breeze-b" class="sway-b">',
        *sway_b.render_svg_rows(),
        "    </g>",
        "",
        # Background falling petals (behind info cards for depth!)
        *bg_petals_svg,
        "",
        # Pond Base Water (rows 77..108) with subtle horizontal shimmer
        '    <g id="pond-water" class="water-wave">',
        *base_grid.render_svg_rows(row_range=(77, ROWS)),
        "    </g>",
        "",
        # Swimming Colorful ASCII Koi Fish (clipped neatly to the pond)
        '    <g id="koi-fish-school" clip-path="url(#pond-clip)">',
    ]

    for k_id, k_dir, k_size, k_key, kf_name, k_dur, k_delay, t_dur in koi_configs:
        parts.append(
            f'      <g style="animation: {kf_name} {k_dur:.1f}s linear {k_delay:.1f}s infinite;">'
        )
        parts.extend(build_koi_svg(k_id, k_dir, k_size, theme[k_key], t_dur))
        parts.append("      </g>")

    parts.extend([
        "    </g>",
        "",
        # Lily pads & water ripples above the koi
        *render_lily_pads(theme),
        *rip_svg,
        "",
        # Ambient details (stars, glowing lantern flame, floating petals)
        *render_ambient_details(theme, mode),
        "",
        # Hero Identity & Tech Stack Bento Cards
        *render_hero_section(theme),
        *render_tech_cards(theme),
        "",
        # Foreground falling petals (drifting across cards, trunk, and down into the pond!)
        *fg_petals_svg,
        "  </g>",
        "",
        # Clean subtle outer border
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
