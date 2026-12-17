"""Paleta y helpers comunes para los diagramas de los apuntes de Podman."""

# Paleta institucional (coherente con el estilo de los apuntes existentes)
C = {
    "bg":        "#ffffff",
    "ink":       "#1f2933",   # texto principal
    "muted":     "#52606d",   # texto secundario
    "line":      "#cbd2d9",   # líneas / bordes
    "blue":      "#2b6cb0",   # Docker
    "blue_l":    "#ebf4ff",
    "teal":      "#0d9488",   # Podman
    "teal_l":    "#e6fffb",
    "green":     "#2f855a",
    "green_l":   "#e6fffa",
    "amber":     "#b7791f",
    "amber_l":   "#fffaf0",
    "red":       "#c53030",
    "red_l":     "#fff5f5",
    "purple":    "#6b46c1",
    "purple_l":  "#faf5ff",
    "gray_l":    "#f7fafc",
    "white":     "#ffffff",
}

FONT = "DejaVu Sans"
MONO = "DejaVu Sans Mono"

def esc(s):
    """Escapa caracteres problemáticos en XML."""
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))

def txt(x, y, s, size=15, color=None, weight="normal", anchor="middle",
        family=None, style="normal", opacity=None):
    """Devuelve un elemento <text> centrado por defecto en (x, y)."""
    color = color or C["ink"]
    family = family or FONT
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}" '
            f'font-style="{style}"{op}>{esc(s)}</text>')

def rect(x, y, w, h, fill="#ffffff", stroke=None, sw=1.5, rx=8, dash=None, op=None):
    stroke = stroke if stroke is not None else C["line"]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' fill-opacity="{op}"' if op is not None else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')

def circle(cx, cy, r, fill="#ffffff", stroke=None, sw=1.5, dash=None):
    stroke = stroke if stroke is not None else C["line"]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

def line(x1, y1, x2, y2, stroke=None, sw=1.5, dash=None, marker=None):
    stroke = stroke or C["line"]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}{m}/>')

def path(d, stroke=None, sw=1.5, fill="none", dash=None, marker=None):
    stroke = stroke or C["line"]
    da = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{m}/>')

def label(x, y, s, size=12, color=None, bg=None, anchor="middle", pad=6,
          family=None, weight="normal", rx=5):
    """Etiqueta con fondo opcional (para texto sobre líneas)."""
    color = color or C["muted"]
    family = family or FONT
    w = len(s) * size * 0.56 + pad * 2
    h = size + pad * 1.4
    out = ""
    if bg:
        out += rect(x - w / 2, y - h / 2, w, h, fill=bg, stroke="none", rx=rx)
    out += txt(x, y + size * 0.35, s, size=size, color=color, anchor=anchor,
               family=family, weight=weight)
    return out

def badge(x, y, s, fill, color="#ffffff", size=13, pad=8, rx=12, h=24):
    """Pill-shaped badge."""
    w = len(s) * size * 0.58 + pad * 2
    out = rect(x - w / 2, y - h / 2, w, h, fill=fill, stroke="none", rx=rx)
    out += txt(x, y + size * 0.35, s, size=size, color=color, weight="bold")
    return out

def num_badge(cx, cy, n, fill, r=15):
    """Círculo numerado."""
    out = circle(cx, cy, r, fill=fill, stroke="none")
    out += txt(cx, cy + 5, str(n), size=15, color="#ffffff", weight="bold")
    return out

def defs():
    """Marcadores de flecha."""
    return """<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{line}"/>
  </marker>
  <marker id="arrow-dark" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{muted}"/>
  </marker>
  <marker id="arrow-blue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{blue}"/>
  </marker>
  <marker id="arrow-teal" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{teal}"/>
  </marker>
  <marker id="arrow-green" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{green}"/>
  </marker>
  <marker id="arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
          markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{red}"/>
  </marker>
</defs>""".format(**C)

def svg(w, h, body, title=""):
    """Envoltorio SVG completo."""
    t = f"<title>{esc(title)}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f'{t}{defs()}{body}</svg>')

def write_svg(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path
