#!/usr/bin/env python3
"""Genera los SVG estáticos del perfil de CinloDev en assets/.

Uso:  python3 scripts/build_assets.py

Para actualizar proyectos, stack o contacto, edita los datos de este archivo
y vuelve a ejecutarlo. Las estadísticas dinámicas las genera
scripts/github_stats.py desde GitHub Actions en la rama `output`.
"""

import math

from svgkit import (
    C,
    MONO,
    ROOT,
    SANS,
    card_frame,
    chip,
    font_css,
    icon,
    mono_width,
    svg_doc,
    t,
    write,
)

OUT = ROOT / "assets"

# ---------------------------------------------------------------- datos

PROJECTS = [
    {
        "slug": "cinlolabs",
        "glyph": "labs",
        "accent": C["pink"],
        "label": "SAAS B2B · EN PRODUCCIÓN",
        "star": True,
        "title": "CinloLabs",
        "tagline": "Gestión operativa para laboratorios dentales",
        "desc": [
            "Plataforma multi-tenant con órdenes, entregas,",
            "facturación, portales para odontólogos y",
            "arquitectura Feature-Driven con límites por CI.",
        ],
        "chips": ["Next.js", "TypeScript", "Supabase", "RLS"],
    },
    {
        "slug": "aldia",
        "glyph": "finance",
        "accent": C["mint"],
        "label": "SAAS FINTECH",
        "title": "AlDía",
        "tagline": "Finanzas personales y grupos compartidos",
        "desc": [
            "Gastos, presupuestos, metas de ahorro, tarjetas",
            "y calendario financiero en una plataforma cloud",
            "con aislamiento de datos y modo claro/oscuro.",
        ],
        "chips": ["Next.js", "React", "Supabase", "PostgreSQL"],
    },
    {
        "slug": "pi-cinlodev-cute",
        "glyph": "sparkles",
        "accent": C["lavender"],
        "label": "UI AGENTES IA · 40 ESTRELLAS",
        "star": True,
        "title": "pi-cinlodev-cute",
        "tagline": "Suite visual y telemetría para Pi Coding Agent",
        "desc": [
            "Pack de temas cute dark, motor Dracula y barra",
            "lateral de 6 pestañas en vivo: dashboard, git",
            "graph, perfiles, memoria, árbol y YouTube Music.",
        ],
        "chips": ["TypeScript", "Pi SDK", "TUI", "Dracula"],
    },
    {
        "slug": "pi-sdd-profiles",
        "glyph": "layers",
        "accent": C["cyan"],
        "label": "TOOLING AGENTES IA · 26 ESTRELLAS",
        "star": True,
        "title": "pi-sdd-profiles",
        "tagline": "Perfiles SDD y subagentes en caliente para Pi",
        "desc": [
            "Cockpit de 3 columnas keyboard-first para alternar",
            "modelos y niveles de razonamiento sin reiniciar",
            "sesión ni romper tu configuración subagents.json.",
        ],
        "chips": ["TypeScript", "Pi SDK", "SDD", "TUI"],
    },
    {
        "slug": "nekojobs",
        "glyph": "kanban",
        "accent": C["gold"],
        "label": "APP OPEN SOURCE",
        "title": "NekoJobs",
        "tagline": "Tracker local-first para búsqueda laboral",
        "desc": [
            "Pipeline Kanban de postulaciones, analíticas de",
            "tasa de respuesta, metas semanales y diario de",
            "aprendizajes con respaldo completo en JSON.",
        ],
        "chips": ["Next.js", "TypeScript", "Zustand", "Tailwind"],
    },
    {
        "slug": "nekotools",
        "glyph": "tools",
        "accent": "#b07df5",
        "label": "SUITE DE PRODUCTIVIDAD",
        "title": "NekoTools",
        "tagline": "Utilidades web privacy-first en tu navegador",
        "desc": [
            "Conversor WebP, redimensionado, extractor de",
            "paletas y SVG a React ejecutados 100% local",
            "con Web Workers, sin cuentas ni tracking.",
        ],
        "chips": ["Vite", "React 19", "TypeScript", "Workers"],
    },
]

# (sección, [(etiqueta, slug de icons.json o !custom, color opcional)])
STACK = [
    ("frontend y ui", [
        ("Next.js", "nextdotjs", C["text"]),
        ("React", "react", None),
        ("TypeScript", "typescript", None),
        ("Tailwind", "tailwindcss", None),
        ("JavaScript", "javascript", None),
        ("Vite", "vite", "#9096ff"),
        ("Angular", "angular", "#ff5c7c"),
        ("Astro", "astro", "#d87cff"),
        ("CSS", "css", "#9f7aea"),
    ]),
    ("backend y datos", [
        ("Node.js", "nodedotjs", None),
        ("Supabase", "supabase", None),
        ("Neon", "neon", "#34D59A"),
        ("PostgreSQL", "postgresql", "#7ca6ff"),
        ("Firebase", "firebase", "#ff9e44"),
        ("Prisma", "prisma", "#7fd4c9"),
    ]),
    ("agentes ia, tooling y entorno", [
        ("Pi SDK", "!pi", C["pink"]),
        ("TUI / CLI", "!tui", C["lavender"]),
        ("Python", "python", "#64a8e8"),
        ("Bash", "gnubash", None),
        ("Docker", "docker", None),
        ("Git", "git", None),
        ("Vitest", "vitest", "#9ae637"),
        ("pnpm", "pnpm", None),
        ("Linux", "linux", None),
    ]),
]

NAV_TABS = [
    ("about", "01", "Sobre mí", C["pink"]),
    ("projects", "02", "Proyectos", C["lavender"]),
    ("stack", "03", "Stack", C["cyan"]),
    ("stats", "04", "Stats", C["mint"]),
    ("contact", "05", "Contacto", C["gold"]),
]

MOTTO = "Ingeniería con propósito. Creatividad sin límites."
SUBTITLE = "CinloDev · TypeScript, arquitectura limpia y estética dark terminal"

CONTACT = [
    ("portfolio", "Portfolio", "portfolio.cinlodev.com", C["pink"]),
    ("email", "Email", "hello@cinlodev.com", C["lavender"]),
    ("linkedin", "LinkedIn", "/in/cinlodev", C["cyan"]),
]


# ---------------------------------------------------------------- glifos

def star(x, y, r, color):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.44
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{x + rad * math.cos(a):.1f},{y + rad * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


def project_glyph(kind, x, y, size, color):
    """Íconos vectoriales minimalistas (24x24) para cada tarjeta de proyecto."""
    paths = {
        "labs": (
            f'<rect x="3" y="4" width="18" height="16" rx="3" stroke="{color}" stroke-width="1.8" fill="none"/>'
            f'<path d="M3 9h18M9 9v11" stroke="{color}" stroke-width="1.8"/>'
            f'<circle cx="15" cy="14.5" r="2.2" fill="{color}"/>'
        ),
        "finance": (
            f'<path d="M4 17l5-5 4 3 7-8" stroke="{color}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M16 7h4v4" stroke="{color}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M4 20h16" stroke="{color}" stroke-width="1.6" stroke-opacity=".5" stroke-linecap="round"/>'
        ),
        "sparkles": (
            f'<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z" stroke="{color}" stroke-width="1.8" fill="{color}" fill-opacity=".18" stroke-linejoin="round"/>'
            f'<circle cx="19" cy="18" r="1.6" fill="{color}"/>'
            f'<circle cx="6" cy="5" r="1.2" fill="{color}"/>'
        ),
        "layers": (
            f'<rect x="3" y="4" width="5" height="16" rx="1.5" stroke="{color}" stroke-width="1.7" fill="{color}" fill-opacity=".15"/>'
            f'<rect x="9.5" y="4" width="5" height="16" rx="1.5" stroke="{color}" stroke-width="1.7" fill="none"/>'
            f'<rect x="16" y="4" width="5" height="16" rx="1.5" stroke="{color}" stroke-width="1.7" fill="none"/>'
        ),
        "kanban": (
            f'<rect x="3" y="4" width="18" height="16" rx="3" stroke="{color}" stroke-width="1.7" fill="none"/>'
            f'<rect x="6" y="7" width="3.5" height="9" rx="1" fill="{color}"/>'
            f'<rect x="10.8" y="7" width="3.5" height="6" rx="1" fill="{color}" fill-opacity=".7"/>'
            f'<rect x="15.5" y="7" width="3" height="10" rx="1" fill="{color}" fill-opacity=".45"/>'
        ),
        "tools": (
            f'<rect x="4" y="4" width="7" height="7" rx="1.8" stroke="{color}" stroke-width="1.8" fill="{color}" fill-opacity=".15"/>'
            f'<rect x="13" y="13" width="7" height="7" rx="1.8" stroke="{color}" stroke-width="1.8" fill="none"/>'
            f'<path d="M13 7.5h4.5A2.5 2.5 0 0 1 20 10v0M11 16.5H6.5A2.5 2.5 0 0 1 4 14v0" stroke="{color}" stroke-width="1.8" stroke-linecap="round" fill="none"/>'
        ),
    }
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">{paths[kind]}</svg>'


def custom_glyph(spec, x, y, size, color=None):
    """Íconos propios para herramientas de agentes e interfaz en terminal."""
    if spec == "!pi":
        col = color or C["pink"]
        return (
            f'<rect x="{x + 1}" y="{y + 1}" width="{size - 2}" height="{size - 2}" rx="8" '
            f'fill="{col}" fill-opacity=".14" stroke="{col}" stroke-width="1.8"/>'
            f'<text x="{x + size / 2}" y="{y + size / 2 + 6}" text-anchor="middle" '
            f'font-family="{MONO}" font-weight="700" font-size="18" fill="{col}">π</text>'
        )
    if spec == "!tui":
        col = color or C["lavender"]
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<rect x="2" y="4" width="20" height="16" rx="3" stroke="{col}" stroke-width="1.8" fill="{col}" fill-opacity=".12"/>'
            f'<path d="M7 9l3.5 3L7 15M12.5 15h4.5" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
        )
    if spec == "!linkedin":
        col = color or C["cyan"]
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<rect x="2.5" y="2.5" width="19" height="19" rx="4" stroke="{col}" stroke-width="1.8" fill="none"/>'
            f'<circle cx="7.8" cy="8.2" r="1.35" fill="{col}"/>'
            f'<path d="M7.8 11.2v6M11.6 17.2v-6M11.6 13.6a2.6 2.6 0 0 1 5 1v2.6" '
            f'stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
        )
    if spec == "!portfolio":
        col = color or C["pink"]
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<circle cx="12" cy="12" r="9" stroke="{col}" stroke-width="1.8" fill="none"/>'
            f'<ellipse cx="12" cy="12" rx="4" ry="9" stroke="{col}" stroke-width="1.6" fill="none"/>'
            f'<path d="M3.5 9.5h17M3.5 14.5h17" stroke="{col}" stroke-width="1.6" fill="none"/></svg>'
        )
    if spec == "!email":
        col = color or C["lavender"]
        return (
            f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'<rect x="3" y="5" width="18" height="14" rx="2.5" stroke="{col}" stroke-width="1.8" fill="none"/>'
            f'<path d="M4 7l8 6 8-6" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
        )
    raise ValueError(f"Glifo desconocido: {spec}")


# ---------------------------------------------------------------- SVGs

def divider():
    w, h = 1200, 16
    defs = (
        f'<linearGradient id="line" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{C["violet"]}" stop-opacity="0"/>'
        f'<stop offset=".24" stop-color="{C["violet"]}" stop-opacity=".75"/>'
        f'<stop offset=".5" stop-color="{C["pink"]}"/>'
        f'<stop offset=".76" stop-color="{C["lavender"]}" stop-opacity=".75"/>'
        f'<stop offset="1" stop-color="{C["lavender"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<rect y="7" width="{w}" height="2" rx="1" fill="url(#line)"/>'
        f'<rect class="shine" y="6" width="180" height="4" rx="2" fill="url(#shine)"/>'
        f'<rect x="{w / 2 - 5.5}" y="2.5" width="11" height="11" rx="2.2" fill="{C["bg0"]}" '
        f'stroke="{C["pink"]}" stroke-width="1.6" transform="rotate(45 {w / 2} 8)"/>'
        f'<circle cx="{w / 2}" cy="8" r="2" fill="{C["pink"]}"/>'
    )
    css = (
        ".shine{animation:sweep 5.5s ease-in-out infinite}"
        f"@keyframes sweep{{from{{transform:translateX(-200px)}}to{{transform:translateX({w + 20}px)}}}}"
    )
    write(OUT / "divider.svg", svg_doc(w, h, "separador", body, css, defs))


def project_card(p):
    w, h = 500, 265
    accent = p["accent"]
    defs, frame = card_frame(w, h, accent, uid=p["slug"])
    defs += (
        f'<radialGradient id="iconGlow"><stop offset="0" stop-color="{accent}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
    )

    lx = 100
    label = ""
    if p.get("star"):
        label += star(lx + 5.5, 40.5, 6, accent)
        lx += 17
    label += (
        f'<text x="{lx}" y="44.5" font-family="{MONO}" font-weight="700" font-size="11" '
        f'letter-spacing="1.4" fill="{accent}">{t(p["label"])}</text>'
    )

    desc = "".join(
        f'<text x="28" y="{146 + i * 21}" font-family="{SANS}" font-weight="500" font-size="14" '
        f'fill="{C["muted"]}">{t(line)}</text>'
        for i, line in enumerate(p["desc"])
    )

    chips, cx = [], 28
    for text in p["chips"]:
        svg, cw = chip(cx, h - 50, text, accent)
        chips.append(svg)
        cx += cw + 8

    arrow = (
        f'<g transform="translate({w - 54} 26)" stroke="{C["muted"]}" stroke-width="1.6" fill="none" stroke-linecap="round">'
        f'<circle cx="14" cy="14" r="14" stroke="{C["line"]}"/>'
        f'<path d="M10 18 18 10M12 10h6v6"/></g>'
    )

    body = (
        frame
        + f'<circle class="pulse" cx="56" cy="56" r="44" fill="url(#iconGlow)"/>'
        + f'<rect x="28" y="28" width="56" height="56" rx="16" fill="{C["tile"]}" stroke="{accent}" stroke-opacity=".5"/>'
        + project_glyph(p["glyph"], 41, 41, 30, accent)
        + label
        + f'<text x="100" y="76" font-family="{SANS}" font-weight="700" font-size="25" fill="{C["text"]}">{t(p["title"])}</text>'
        + f'<text x="28" y="116" font-family="{SANS}" font-weight="500" font-size="15" fill="{C["soft"]}">{t(p["tagline"])}</text>'
        + desc
        + "".join(chips)
        + arrow
    )
    css = font_css("sg500", "sg700", "jb400", "jb700") + (
        ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 4.2s ease-in-out infinite}"
        "@keyframes pulse{50%{opacity:.6;transform:scale(1.08)}}"
    )
    write(OUT / "cards" / f'{p["slug"]}.svg', svg_doc(w, h, f'{p["title"]} — {p["tagline"]}', body, css, defs))


def stack():
    w, tile, step, per_row = 960, 64, 88, 9
    body, y, n = [], 48, 0
    for section, items in STACK:
        body.append(
            f'<text x="44" y="{y}" font-family="{MONO}" font-weight="700" font-size="13" fill="{C["pink"]}">// {t(section)}</text>'
            f'<line x1="{44 + mono_width("// " + section, 13) + 14:.1f}" y1="{y - 4.5}" x2="{w - 44}" y2="{y - 4.5}" '
            f'stroke="{C["line"]}"/>'
        )
        y += 22
        rows = [items[i:i + per_row] for i in range(0, len(items), per_row)]
        for row in rows:
            x0 = (w - (len(row) * step - (step - tile))) / 2
            for i, (label, spec, color) in enumerate(row):
                x = x0 + i * step
                inner = 32
                ix, iy = x + (tile - inner) / 2, y + (tile - inner) / 2
                glyph = custom_glyph(spec, ix, iy, inner, color) if spec.startswith("!") else icon(spec, ix, iy, inner, color)
                body.append(
                    f'<g class="tile" style="animation-delay:{n * 0.035:.2f}s">'
                    f'<rect x="{x:.1f}" y="{y}" width="{tile}" height="{tile}" rx="16" fill="{C["tile"]}" stroke="{C["line"]}"/>'
                    f'{glyph}<text x="{x + tile / 2:.1f}" y="{y + tile + 19}" text-anchor="middle" font-family="{MONO}" '
                    f'font-size="11" fill="{C["muted"]}">{t(label)}</text></g>'
                )
                n += 1
            y += tile + 40
        y += 20

    h = y - 10
    defs, frame = card_frame(w, h, C["lavender"], uid="stack")
    css = font_css("sg700", "jb400", "jb700") + (
        ".tile{animation:rise .55s cubic-bezier(.2,.7,.2,1) backwards}"
        "@keyframes rise{from{opacity:0;transform:translateY(8px)}}"
    )
    labels = ", ".join(label for _, items in STACK for label, _, _ in items)
    write(OUT / "stack.svg", svg_doc(w, h, f"Stack tecnológico: {labels}", frame + "".join(body), css, defs))


def contact_button(slug, label, value, color):
    size, h = 14.5, 58
    w = round(64 + max(mono_width(value, size), mono_width(label.upper(), 10.5)) + 26)
    defs = (
        f'<linearGradient id="stroke" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{C["line"]}"/></linearGradient>'
    )
    glyph = custom_glyph(f"!{slug}", 20, h / 2 - 11, 22, color)
    body = (
        f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{(h - 1.5) / 2}" fill="{C["panel"]}" '
        f'stroke="url(#stroke)" stroke-width="1.5"/>'
        f'<circle cx="31" cy="{h / 2}" r="18" fill="{color}" fill-opacity=".14"/>'
        + glyph
        + f'<text x="62" y="24" font-family="{MONO}" font-weight="700" font-size="10.5" letter-spacing="1.4" fill="{color}">'
        f'{t(label.upper())}</text>'
        f'<text x="62" y="43" font-family="{MONO}" font-size="{size}" fill="{C["text"]}">{t(value)}</text>'
    )
    write(OUT / f"contact-{slug}.svg", svg_doc(w, h, f"{label}: {value}", body, font_css("jb400", "jb700"), defs))


def footer():
    w, h = 1200, 146
    defs = (
        f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{C["bg1"]}"/><stop offset="1" stop-color="{C["bg0"]}"/></linearGradient>'
        f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{C["violet"]}" stop-opacity="0"/>'
        f'<stop offset=".3" stop-color="{C["violet"]}"/>'
        f'<stop offset=".55" stop-color="{C["pink"]}"/>'
        f'<stop offset="1" stop-color="{C["lavender"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="motto" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{C["pink"]}"/><stop offset=".55" stop-color="{C["text"]}"/>'
        f'<stop offset="1" stop-color="{C["lavender"]}"/></linearGradient>'
        f'<radialGradient id="orbA"><stop offset="0" stop-color="{C["pink"]}" stop-opacity=".18"/><stop offset="1" stop-color="{C["pink"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="orbB"><stop offset="0" stop-color="{C["violet"]}" stop-opacity=".22"/><stop offset="1" stop-color="{C["violet"]}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="round"><rect width="{w}" height="{h}" rx="20"/></clipPath>'
    )
    body = (
        f'<rect width="{w}" height="{h}" rx="20" fill="url(#bg)" stroke="{C["line"]}" stroke-width="1"/>'
        f'<g clip-path="url(#round)">'
        f'<circle cx="240" cy="146" r="240" fill="url(#orbA)"/>'
        f'<circle cx="960" cy="0" r="240" fill="url(#orbB)"/></g>'
        f'<rect x="80" y="0" width="{w - 160}" height="2" fill="url(#edge)"/>'
        f'<text x="{w / 2}" y="68" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="27" '
        f'fill="url(#motto)">{t(MOTTO)}</text>'
        f'<text x="{w / 2}" y="106" text-anchor="middle" font-family="{MONO}" font-size="13.5" fill="{C["muted"]}">'
        f'{t(SUBTITLE)}</text>'
    )
    write(OUT / "footer.svg", svg_doc(w, h, MOTTO, body, font_css("sg700", "jb400"), defs))


def neko_icon_badge(name, accent, inner_svg, title):
    """Ícono SVG 32×32 con estética neko para encabezados de sección."""
    w = h = 32
    defs = (
        f'<linearGradient id="bg-{name}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{C["tile"]}"/><stop offset="1" stop-color="{C["bg0"]}"/></linearGradient>'
    )
    body = (
        f'<rect x="1" y="1" width="30" height="30" rx="9" fill="url(#bg-{name})" '
        f'stroke="{accent}" stroke-opacity=".65" stroke-width="1.4"/>'
        + inner_svg
    )
    write(OUT / "icons" / f"{name}.svg", svg_doc(w, h, title, body, defs=defs))


def neko_icons():
    # 1. Sobre mí: carita neko cute con orejitas y bigotes
    neko_icon_badge(
        "neko-about",
        C["pink"],
        f'<path d="M8.5 14.5 9.5 8.5l4.2 3.2a8.2 8.2 0 0 1 4.6 0l4.2-3.2 1 6a7.3 7.3 0 0 1-1.5 6.8c-1.4 1.5-3.5 2.2-6 2.2s-4.6-.7-6-2.2a7.3 7.3 0 0 1-1.5-6.8Z" '
        f'fill="{C["pink"]}" fill-opacity=".16" stroke="{C["pink"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<circle cx="12.8" cy="15.8" r="1.2" fill="{C["text"]}"/>'
        f'<circle cx="19.2" cy="15.8" r="1.2" fill="{C["text"]}"/>'
        f'<ellipse cx="16" cy="18.1" rx="1.1" ry=".75" fill="{C["pink"]}"/>'
        f'<path d="M13.6 19.7q1.2 1.2 2.4 0q1.2 1.2 2.4 0" stroke="{C["pink"]}" stroke-width="1.25" stroke-linecap="round" fill="none"/>'
        f'<path d="M6.2 16.5h2.2M6.5 19h2M23.6 16.5h2.2M23.5 19h2" stroke="{C["pink"]}" stroke-opacity=".7" stroke-width="1.2" stroke-linecap="round"/>',
        "Neko Sobre mí",
    )

    # 2. Proyectos: ventana terminal con orejitas neko y destello
    neko_icon_badge(
        "neko-projects",
        C["lavender"],
        f'<path d="M7.5 12.5 9 7.8l3.6 2.7h6.8L23 7.8l1.5 4.7v9.3a2.2 2.2 0 0 1-2.2 2.2H9.7a2.2 2.2 0 0 1-2.2-2.2Z" '
        f'fill="{C["lavender"]}" fill-opacity=".16" stroke="{C["lavender"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M11.5 15.2l2.5 2-2.5 2M15.8 19.5h4.2" stroke="{C["text"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
        "Neko Proyectos",
    )

    # 3. Stack: patita neko (paw) cute en cyan y rosa
    neko_icon_badge(
        "neko-stack",
        C["cyan"],
        f'<ellipse cx="10" cy="12" rx="1.7" ry="2.2" transform="rotate(-15 10 12)" fill="{C["cyan"]}"/>'
        f'<ellipse cx="14" cy="9.5" rx="1.6" ry="2.2" fill="{C["cyan"]}"/>'
        f'<ellipse cx="18" cy="9.5" rx="1.6" ry="2.2" fill="{C["cyan"]}"/>'
        f'<ellipse cx="22" cy="12" rx="1.7" ry="2.2" transform="rotate(15 22 12)" fill="{C["cyan"]}"/>'
        f'<path d="M16 14.2c2.8 0 5.2 2.4 5.2 4.8 0 1.8-1.3 3-3 3-.9 0-1.5-.3-2.2-.3s-1.3.3-2.2.3c-1.7 0-3-1.2-3-3 0-2.4 2.4-4.8 5.2-4.8Z" '
        f'fill="{C["pink"]}" fill-opacity=".85"/>',
        "Neko Stack",
    )

    # 4. Stats: cabecita neko con barras de progreso dentro
    neko_icon_badge(
        "neko-stats",
        C["mint"],
        f'<path d="M8 12.5 9.2 7.8l3.8 2.7h6l3.8-2.7 1.2 4.7v9.3a2.2 2.2 0 0 1-2.2 2.2H10.2A2.2 2.2 0 0 1 8 21.8Z" '
        f'fill="{C["mint"]}" fill-opacity=".14" stroke="{C["mint"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<rect x="11" y="17.2" width="2.4" height="4" rx="1" fill="{C["pink"]}"/>'
        f'<rect x="14.8" y="14.6" width="2.4" height="6.6" rx="1" fill="{C["lavender"]}"/>'
        f'<rect x="18.6" y="12.8" width="2.4" height="8.4" rx="1" fill="{C["mint"]}"/>',
        "Neko Estadísticas",
    )

    # 5. Contacto: sobre neko con orejitas y corazón
    neko_icon_badge(
        "neko-contact",
        C["gold"],
        f'<path d="M7.5 13 9 8.2l3.8 2.8h6.4L23 8.2l1.5 4.8v8.8a2 2 0 0 1-2 2h-13a2 2 0 0 1-2-2Z" '
        f'fill="{C["gold"]}" fill-opacity=".14" stroke="{C["gold"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M8.2 13.5 16 18.6l7.8-5.1" stroke="{C["gold"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        f'<circle cx="16" cy="18.3" r="1.6" fill="{C["pink"]}"/>',
        "Neko Contacto",
    )


def nav_pills():
    """Píldoras de navegación estilo tabs de terminal CinloDev."""
    h, size, pad = 36, 12.5, 14
    for slug, num, label, color in NAV_TABS:
        num_txt = f"{num}:"
        num_w = mono_width(num_txt + " ", size)
        full_w = mono_width(f"{num_txt} {label}", size)
        w = round(pad * 2 + 12 + full_w)
        defs = (
            f'<linearGradient id="bg-nav-{slug}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{C["tile"]}"/><stop offset="1" stop-color="{C["bg0"]}"/></linearGradient>'
            f'<linearGradient id="st-nav-{slug}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{color}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{C["line"]}"/></linearGradient>'
        )
        y_txt = h / 2 + size * 0.35
        x_num = pad + 12
        body = (
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="10" '
            f'fill="url(#bg-nav-{slug})" stroke="url(#st-nav-{slug})" stroke-width="1.3"/>'
            f'<circle cx="{pad + 3}" cy="{h / 2}" r="3" fill="{color}"/>'
            f'<text x="{x_num}" y="{y_txt:.1f}" font-family="{MONO}" font-weight="700" font-size="{size}" fill="{color}">{t(num_txt)}</text>'
            f'<text x="{x_num + num_w:.1f}" y="{y_txt:.1f}" font-family="{MONO}" font-size="{size}" fill="{C["text"]}">{t(label)}</text>'
        )
        write(OUT / "nav" / f"{slug}.svg", svg_doc(w, h, f"{num} {label}", body, font_css("jb400", "jb700"), defs))


def main():
    print("Generando SVG en assets/:")
    divider()
    nav_pills()
    neko_icons()
    for p in PROJECTS:
        project_card(p)
    stack()
    for c in CONTACT:
        contact_button(*c)
    footer()


if __name__ == "__main__":
    main()
