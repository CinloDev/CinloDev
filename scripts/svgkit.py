"""Piezas compartidas por los generadores de SVG del perfil de CinloDev.

Los SVG dentro de un <img> en GitHub no pueden cargar recursos externos, así que
las fuentes (OFL) y los íconos se embeben en base64 / path inline.
Solo usa la biblioteca estándar de Python.
"""

import base64
import json
import pathlib
from functools import lru_cache
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"

# Paleta CinloDev: estética terminal oscura (ciruela/Dracula) + acentos cute rosa/violeta.
C = {
    "bg0": "#0d0a14",
    "bg1": "#151022",
    "panel": "#181226",
    "tile": "#1e1730",
    "line": "#2f244a",
    "text": "#f8f4ff",
    "soft": "#dcd0f0",
    "muted": "#9c8cb8",
    "pink": "#F095C8",
    "lavender": "#c060d5",
    "violet": "#8e44ad",
    "plum": "#5c2c74",
    "gold": "#f1c47b",
    "mint": "#7ce3b5",
    "cyan": "#8be9fd",
}

SANS = "'Space Grotesk', 'Segoe UI', Ubuntu, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, monospace"
# JetBrains Mono mide 600/1000 em por carácter.
MONO_ADVANCE = 0.6

FONTS = {
    "sg500": ("Space Grotesk", 500, "space-grotesk-latin-500-normal.woff2"),
    "sg700": ("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2"),
    "jb400": ("JetBrains Mono", 400, "jetbrains-mono-latin-400-normal.woff2"),
    "jb700": ("JetBrains Mono", 700, "jetbrains-mono-latin-700-normal.woff2"),
}

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def t(text):
    return escape(str(text))


def b64(path):
    return base64.b64encode(pathlib.Path(path).read_bytes()).decode()


def font_css(*keys):
    rules = []
    for key in keys:
        family, weight, file = FONTS[key]
        rules.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64(SRC / 'fonts' / file)}) format('woff2')}}"
        )
    return "".join(rules)


@lru_cache(maxsize=None)
def icons():
    return json.loads((SRC / "icons.json").read_text())


def mono_width(text, size):
    return len(text) * MONO_ADVANCE * size


def _lum(hex_color):
    r, g, b = (int(hex_color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def readable(hex_color, floor=0.20):
    """Aclara colores de marca oscuros para mantener contraste sobre fondo ciruela."""
    hex_color = "#" + hex_color.lstrip("#")
    if _lum(hex_color) < 0.025:
        return C["text"]
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    while _lum(f"#{r:02x}{g:02x}{b:02x}") < floor:
        r, g, b = (round(c + (255 - c) * 0.14) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def icon(slug, x, y, size, color=None):
    data = icons()[slug]
    fill = color or readable(data["hex"])
    return (
        f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
        f'<path fill="{fill}" d="{data["path"]}"/></svg>'
    )


def chip(x, y, text, color, size=11.5, height=25, pad=11):
    width = mono_width(text, size) + pad * 2
    svg = (
        f'<g transform="translate({x:.1f} {y:.1f})">'
        f'<rect width="{width:.1f}" height="{height}" rx="{height / 2}" fill="{color}" fill-opacity=".10" '
        f'stroke="{color}" stroke-opacity=".42"/>'
        f'<text x="{pad}" y="{height / 2 + size * 0.36:.1f}" font-family="{MONO}" font-size="{size}" '
        f'fill="{C["soft"]}">{t(text)}</text></g>'
    )
    return svg, width


def card_frame(w, h, accent, title="", subtitle="", uid=""):
    """Marco base oscuro con borde degradado sutil para tarjetas."""
    bg_id = f"bg{uid}"
    stroke_id = f"stroke{uid}"
    glow_id = f"corner{uid}"
    defs = (
        f'<linearGradient id="{bg_id}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{C["bg1"]}"/><stop offset="1" stop-color="{C["bg0"]}"/></linearGradient>'
        f'<linearGradient id="{stroke_id}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity=".85"/>'
        f'<stop offset=".5" stop-color="{C["line"]}"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity=".35"/></linearGradient>'
        f'<radialGradient id="{glow_id}" cx="1" cy="1" r=".95">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity=".11"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
    )
    body = (
        f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="20" '
        f'fill="url(#{bg_id})" stroke="url(#{stroke_id})" stroke-width="1.5"/>'
        f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="20" fill="url(#{glow_id})"/>'
    )
    if title:
        body += f'<text x="30" y="48" font-family="{SANS}" font-weight="700" font-size="22" fill="{C["text"]}">{t(title)}</text>'
    if subtitle:
        body += f'<text x="30" y="70" font-family="{MONO}" font-size="11.5" fill="{C["muted"]}">{t(subtitle)}</text>'
    return defs, body


def svg_doc(width, height, title, body, css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{t(title)}">'
        f"<title>{t(title)}</title><style>{css}{REDUCED_MOTION}</style><defs>{defs}</defs>{body}</svg>\n"
    )


def write(path, content):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"  {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}  {len(content) / 1024:.0f} KB")
