"""One palette and a few drawing helpers shared by every image in the profile README.

Every image comes as a pair, <name>-dark.svg and <name>-light.svg, picked by the README's
<picture> elements to match the reader's GitHub theme.
"""
from html import escape
from pathlib import Path

THEMES = {
    "dark": dict(bg0="#0b1220", bg1="#13203b", border="#1e2a44", name="#f1f5f9", sub="#94a3b8",
                 accent="#38bdf8", accent2="#a78bfa", panel="#070d19", panelline="#1e2a44",
                 text="#cbd5e1", dim="#64748b", chip="#0f1a30", chipline="#24324f", chiptext="#cbd5e1",
                 red="#f87171", amber="#fbbf24", green="#4ade80", bar="#1e293b", lane="#475569", dot="#1e293b",
                 heat=["#141e33", "#0c3a5c", "#0b6a9e", "#1a9bd7", "#38bdf8"]),
    "light": dict(bg0="#f8fafc", bg1="#e8eefc", border="#d0d7de", name="#1f2328", sub="#57606a",
                  accent="#0969da", accent2="#8250df", panel="#ffffff", panelline="#d0d7de",
                  text="#24292f", dim="#8c959f", chip="#ffffff", chipline="#d0d7de", chiptext="#24292f",
                  red="#cf222e", amber="#9a6700", green="#1a7f37", bar="#e6ebf1", lane="#94a3b8", dot="#dbe3ef",
                  heat=["#e9eef5", "#c6dcfb", "#8cb9f4", "#4a90e2", "#0969da"]),
}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, 'Liberation Mono', monospace"


def svg(w, h, label, body, c, frame=True):
    """A whole image. With frame, it sits on the card background every big image shares."""
    bg = ""
    if frame:
        bg = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["bg0"]}"/>'
              f'<stop offset="1" stop-color="{c["bg1"]}"/></linearGradient></defs>\n  '
              f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#bg)" stroke="{c["border"]}" stroke-width="1.5"/>\n  ')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label, quote=True)}">\n  {bg}{body}\n</svg>\n')


def text(x, y, s, c, size=14, color="text", weight=None, anchor=None, font=SANS, extra=""):
    attrs = f' font-weight="{weight}"' if weight else ""
    attrs += f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{font}" font-size="{size}" fill="{c[color]}"{attrs}{extra}>'
            f'{escape(s)}</text>')


def chips(items, x, y, c, size=11.5, h=24, gap=8, per_char=0.55, pad=18):
    """A row of rounded chips starting at (x, y); returns the markup and the x where the row ends."""
    parts = []
    for t in items:
        w = pad + len(t) * size * per_char
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{c["chip"]}" stroke="{c["chipline"]}"/>'
                     + text(x + w / 2, y + h / 2 + size * 0.36, t, c, size, "chiptext", anchor="middle"))
        x += w + gap
    return "".join(parts), x


def pill(x, y, s, c, color="accent", size=12, anchor="start"):
    """A small tinted label, e.g. a rank. With anchor="end", x is its right edge."""
    w = 20 + len(s) * size * 0.6
    if anchor == "end":
        x -= w
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{size + 12}" rx="{(size + 12) / 2}" fill="{c[color]}" '
            f'fill-opacity="0.14" stroke="{c[color]}" stroke-opacity="0.55"/>'
            + text(x + w / 2, y + size + 2.5, s, c, size, color, weight=600, anchor="middle"))


def line_chart(points, x, y, w, h, c, gid, bands=()):
    """Draw (t, value) points as a line with a soft fill, inside the box (x, y, w, h).

    bands: (low, high, label) value ranges to shade, e.g. a rating tier.
    """
    if len(points) < 2:
        return ""
    ts = [p[0] for p in points]
    vs = [p[1] for p in points]
    lo, hi = min(vs), max(vs)
    pad = max((hi - lo) * 0.15, 10)
    lo, hi = lo - pad, hi + pad
    t0, t1 = min(ts), max(ts)
    sx = lambda t: x + (t - t0) / ((t1 - t0) or 1) * w
    sy = lambda v: y + h - (v - lo) / ((hi - lo) or 1) * h
    parts = [f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["accent"]}" stop-opacity="0.35"/>'
             f'<stop offset="1" stop-color="{c["accent"]}" stop-opacity="0"/></linearGradient></defs>']
    for i, (b_lo, b_hi, label) in enumerate(bands):
        top, bot = sy(min(b_hi + 1, hi)), sy(max(b_lo, lo))
        if bot - top > 2:
            col = c["accent2"] if i % 2 else c["accent"]
            parts.append(f'<rect x="{x}" y="{top:.1f}" width="{w}" height="{bot - top:.1f}" fill="{col}" fill-opacity="0.07"/>'
                         f'<line x1="{x}" y1="{bot:.1f}" x2="{x + w}" y2="{bot:.1f}" stroke="{col}" stroke-opacity="0.35" stroke-dasharray="3 4"/>'
                         + text(x + 4, bot - 4, label, c, 10, "dim"))
    pts = " ".join(f"{sx(t):.1f},{sy(v):.1f}" for t, v in points)
    parts.append(f'<polygon points="{x:.1f},{y + h:.1f} {pts} {x + w:.1f},{y + h:.1f}" fill="url(#{gid})"/>')
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{c["accent"]}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
    lx, ly = sx(ts[-1]), sy(vs[-1])
    parts.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4.5" fill="{c["accent"]}" stroke="{c["panel"]}" stroke-width="2"/>')
    return "".join(parts)


def write_pair(folder, name, make):
    """Write folder/name-dark.svg and folder/name-light.svg from make(colours)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for theme, c in THEMES.items():
        (folder / f"{name}-{theme}.svg").write_text(make(c), encoding="utf-8", newline="\n")


def picture(path, alt, width=None, height=None, link=None):
    """README markup for one image pair."""
    size = (f' width="{width}"' if width else "") + (f' height="{height}"' if height else "")
    html = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path}-dark.svg" />'
            f'<img src="{path}-light.svg"{size} alt="{escape(alt, quote=True)}" /></picture>')
    return f'<a href="{link}">{html}</a>' if link else html
