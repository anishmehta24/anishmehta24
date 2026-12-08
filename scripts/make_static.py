"""Write the images in the profile README that don't change by themselves: the header, the about card,
section titles, project cards, the toolbox strip and the footer.

    python scripts/make_static.py

The header's counts are hardcoded and must match the resume: change CHIPS when the resume changes.
"""
from html import escape
from pathlib import Path

from theme import MONO, SANS, chips, svg, text, write_pair

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# ---- header ----

CHIPS = [  # (bold part, rest, width)
    ("180+", " merged PRs", 196),
    ("35+", " open-source projects", 262),
    ("SWE Intern", " @ Clootrack", 236),
    ("CSE '27", " · BIT Mesra", 206),
]


def git_graph(c):
    """A small git-graph motif: a main lane with two branches that merge back."""
    main_y, up_y, down_y = 150, 92, 206
    parts = [
        f'<path d="M760 {main_y} H1150" stroke="{c["lane"]}" stroke-width="3" fill="none" stroke-linecap="round"/>',
        f'<path d="M800 {main_y} C830 {main_y} 830 {up_y} 860 {up_y} H940 C970 {up_y} 970 {main_y} 1000 {main_y}" '
        f'stroke="{c["accent"]}" stroke-width="3" fill="none" stroke-linecap="round"/>',
        f'<path d="M1000 {main_y} C1025 {main_y} 1025 {down_y} 1050 {down_y} H1070 C1095 {down_y} 1095 {main_y} 1120 {main_y}" '
        f'stroke="{c["accent2"]}" stroke-width="3" fill="none" stroke-linecap="round"/>',
    ]
    nodes = [(760, main_y, c["lane"]), (880, main_y, c["lane"]), (1150, main_y, c["lane"]),
             (860, up_y, c["accent"]), (900, up_y, c["accent"]), (940, up_y, c["accent"]),
             (1050, down_y, c["accent2"]), (1070, down_y, c["accent2"])]
    for x, y, col in nodes:
        parts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c["bg1"]}" stroke="{col}" stroke-width="3"/>')
    for x, col in ((1000, c["accent"]), (1120, c["accent2"])):  # merge commits
        parts.append(f'<circle cx="{x}" cy="{main_y}" r="9" fill="{col}"/>')
    return "\n  ".join(parts)


def header(c):
    chip_parts, x = [], 64
    for bold, rest, w in CHIPS:
        chip_parts.append(
            f'<rect x="{x}" y="232" width="{w}" height="40" rx="20" fill="{c["chip"]}" stroke="{c["chipline"]}"/>'
            f'<text x="{x + w / 2}" y="258" text-anchor="middle" font-family="{SANS}" font-size="17" fill="{c["chiptext"]}">'
            f'<tspan font-weight="700" fill="{c["accent"]}">{escape(bold)}</tspan>{escape(rest)}</text>')
        x += w + 14
    body = (f'<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="2" cy="2" r="1.6" fill="{c["dot"]}"/></pattern></defs>\n  '
            f'<rect x="744" y="24" width="432" height="196" fill="url(#dots)" opacity="0.9"/>\n  '
            + text(64, 84, "~/anishmehta24", c, 18, "accent", font=MONO) + "\n  "
            + text(62, 150, "Anish Mehta", c, 64, "name", weight=700) + "\n  "
            + text(64, 194, "Backend and systems engineer · open-source contributor", c, 24, "sub") + "\n  "
            + git_graph(c) + "\n  " + "".join(chip_parts))
    return svg(1200, 320, "Anish Mehta, backend and systems engineer, open-source contributor", body, c)


# ---- about: what I do now, and how a fix of mine goes ----

def about(c):
    parts = []
    # left: now
    parts.append(f'<rect x="24" y="24" width="560" height="252" rx="14" fill="{c["panel"]}" fill-opacity="0.55" stroke="{c["panelline"]}"/>')
    parts.append(text(52, 66, "~/now", c, 18, "accent", font=MONO))
    parts.append(text(52, 112, "SWE intern @ Clootrack", c, 34, "name", weight=700))
    parts.append(text(52, 146, "Go and Python backends for Clootrack Neo · since Mar 2026", c, 18, "sub"))
    row, _ = chips(["Django → Go", "Spark → Polars", "Azure Blob caching"], 52, 196, c, size=17, h=40, gap=12, per_char=0.56, pad=30)
    parts.append(row)
    # right: how a fix goes
    parts.append(f'<rect x="616" y="24" width="560" height="252" rx="14" fill="{c["panel"]}" fill-opacity="0.55" stroke="{c["panelline"]}"/>')
    parts.append(text(644, 66, "~/how-i-fix-bugs", c, 18, "accent", font=MONO))
    parts.append(f'<defs><linearGradient id="flow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c["accent"]}"/>'
                 f'<stop offset="1" stop-color="{c["accent2"]}"/></linearGradient></defs>')
    xs, cy = [690, 830, 970, 1110], 140
    parts.append(f'<line x1="{xs[0]}" y1="{cy}" x2="{xs[-1]}" y2="{cy}" stroke="url(#flow)" stroke-width="4" stroke-linecap="round"/>')
    steps = [("Reproduce", "the bug"), ("Find the", "root cause"), ("Fix it", "upstream"), ("Add a test", "that fails without it")]
    for i, (x, (a, b)) in enumerate(zip(xs, steps)):
        col = c["accent"] if i < 2 else c["accent2"]
        parts.append(f'<circle cx="{x}" cy="{cy}" r="32" fill="{c["bg1"]}" stroke="{col}" stroke-width="3.5"/>')
        parts.append(f'<g transform="translate({x} {cy})" stroke="{col}" fill="none" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round">'
                     + ['<path d="M-7 -11 L11 0 L-7 11 Z" fill="' + col + '"/>',               # play: run it again
                        '<circle cx="-3" cy="-3" r="9"/><path d="M4 4 L12 12"/>',              # magnifier
                        '<path d="M-6 -9 L-14 0 L-6 9 M6 -9 L14 0 L6 9 M3 -12 L-3 12"/>',     # </>
                        '<path d="M-11 0 L-3 8 L12 -8"/>'][i]                                    # check
                     + '</g>')
        parts.append(text(x, cy + 64, a, c, 18, "name", weight=600, anchor="middle"))
        parts.append(text(x, cy + 88, b, c, 15, "sub", anchor="middle"))
    return svg(1200, 300, "Now: SWE intern at Clootrack. How I fix bugs: reproduce, find the root cause, fix it upstream, add a test that fails without the fix.", "\n  ".join(parts), c)


# ---- section titles ----

SECTIONS = {
    "open-source": ("Open source", "orgs that merged my pull requests · click a logo"),
    "projects": ("Projects", "things I built to learn how they work"),
    "toolbox": ("Toolbox", "what I build with"),
    "stats": ("Activity", "GitHub · LeetCode · Codeforces, refreshed daily"),
}


def section(title, note):
    """A title bar. It has its own background, so it reads the same on any page colour."""
    def make(c):
        body = (f'<rect x="24" y="22" width="6" height="36" rx="3" fill="{c["accent"]}"/>'
                + text(46, 52, title, c, 30, "name", weight=700)
                + text(1172, 50, note, c, 17, "sub", anchor="end", font=MONO))
        return svg(1200, 80, title, body, c)
    return make


# ---- projects ----

PW_, PH_ = 480, 300
PX, PY, PANEL_W, PANEL_H = 20, 104, 440, 140


def term(lines):
    """A terminal window; each line is a list of (text, colour) runs."""
    def draw(c):
        rows = []
        for i, runs in enumerate(lines):
            spans = "".join(f'<tspan fill="{c[k]}">{escape(t)}</tspan>' for t, k in runs)
            rows.append(f'<text x="{PX + 14}" y="{PY + 44 + i * 17}" font-family="{MONO}" font-size="12.5" xml:space="preserve">{spans}</text>')
        return window(c) + "".join(rows)
    return draw


def window(c, title=""):
    dots = "".join(f'<circle cx="{PX + 16 + i * 13}" cy="{PY + 13}" r="4" fill="{c[k]}"/>' for i, k in enumerate(("red", "amber", "green")))
    label = text(PX + PANEL_W / 2, PY + 17, title, c, 11, "dim", anchor="middle", font=MONO) if title else ""
    return (f'<rect x="{PX}" y="{PY}" width="{PANEL_W}" height="{PANEL_H}" rx="10" fill="{c["panel"]}" stroke="{c["panelline"]}"/>'
            f'<line x1="{PX}" y1="{PY + 26}" x2="{PX + PANEL_W}" y2="{PY + 26}" stroke="{c["panelline"]}"/>{dots}{label}')


def isolab_panel(c):
    cols = ["2PL · RR", "MVCC · RR", "MVCC · SER"]
    rows = [("Lost update", ["deadlock", "1st-updater", "1st-updater"]),
            ("Write skew", ["deadlock", "ALLOWED", "SSI abort"]),
            ("Phantom read", ["ALLOWED", "snapshot", "snapshot"])]
    parts = [window(c, "python -m isolab matrix")]
    x0, cw = PX + 118, 104
    for j, col in enumerate(cols):
        parts.append(text(x0 + j * cw + cw / 2, PY + 46, col, c, 11, "sub", weight=600, anchor="middle"))
    for i, (anomaly, cells) in enumerate(rows):
        y = PY + 58 + i * 26
        parts.append(text(PX + 14, y + 14, anomaly, c, 12, "text"))
        for j, val in enumerate(cells):
            k = "red" if val == "ALLOWED" else "green"
            cx = x0 + j * cw + 6
            parts.append(f'<rect x="{cx}" y="{y}" width="{cw - 12}" height="20" rx="10" fill="{c[k]}" fill-opacity="0.14" stroke="{c[k]}" stroke-opacity="0.5"/>'
                         + text(cx + (cw - 12) / 2, y + 14, val, c, 10.5, k, anchor="middle", font=MONO))
    return "".join(parts)


def verse_panel(c):
    parts = [window(c)]
    x = PX + 64
    for i, t in enumerate(["Docs", "Code", "Whiteboard", "Call"]):
        w = 16 + len(t) * 6.6
        on = i == 0
        parts.append(f'<rect x="{x}" y="{PY + 5}" width="{w}" height="17" rx="8.5" fill="{c["accent"]}" fill-opacity="{0.16 if on else 0}" '
                     f'stroke="{c["accent"] if on else c["panelline"]}"/>'
                     + text(x + w / 2, PY + 17.5, t, c, 10.5, "accent" if on else "sub", anchor="middle"))
        x += w + 6
    for i, w in enumerate([250, 300, 210, 280, 170]):  # the document, as bars of text
        parts.append(f'<rect x="{PX + 18}" y="{PY + 40 + i * 18}" width="{w}" height="7" rx="3.5" fill="{c["bar"]}"/>')
    for x, y, k, who in ((PX + 190, PY + 54, "accent", "you"), (PX + 138, PY + 108, "accent2", "teammate")):
        w = 10 + len(who) * 6.4
        parts.append(f'<line x1="{x}" y1="{y - 2}" x2="{x}" y2="{y + 14}" stroke="{c[k]}" stroke-width="2"/>'
                     f'<rect x="{x}" y="{y - 14}" width="{w}" height="13" rx="3" fill="{c[k]}"/>'
                     + text(x + 5, y - 4.5, who, c, 9.5, "panel", weight=600))
    vx, vy = PX + PANEL_W - 106, PY + 40  # a small call window
    parts.append(f'<rect x="{vx}" y="{vy}" width="92" height="88" rx="8" fill="{c["bar"]}"/>')
    for i, k in enumerate(("accent", "accent2")):
        parts.append(f'<circle cx="{vx + 46}" cy="{vy + 24 + i * 40}" r="13" fill="{c[k]}" fill-opacity="0.85"/>')
    parts.append(f'<circle cx="{vx + 80}" cy="{vy + 10}" r="3.5" fill="{c["red"]}"/>')
    return "".join(parts)


PROJECTS = [
    dict(slug="pcapdoctor", title="pcapdoctor", lang="Rust", langcolor="#dea584",
         tagline="Explains a packet capture in plain English: what broke and why.",
         panel=term([
             [("$ ", "dim"), ("pcapdoctor demo.pcap", "text")],
             [("✗ DNS   ", "red"), ("api.internal: name does not exist", "text")],
             [("✗ TLS   ", "red"), ("pay.example.com: handshake rejected", "text")],
             [("⚠ SLOW  ", "amber"), ("server took 2.10 s, RTT 40 ms", "text")],
             [("        → the server is slow, not the network", "dim")],
             [("✓ ", "green"), ("11 other connections look healthy", "text")],
         ]),
         chips=["TCP/IP · DNS · TLS parsers", "Wireshark filters", "v0.1.0"]),
    dict(slug="microbox", title="MicroBox", lang="Go", langcolor="#00add8",
         tagline="A small Linux container runtime, to learn what's under Docker.",
         panel=term([
             [("$ ", "dim"), ("sudo microbox run --rm alpine:3.20 /bin/sh", "text")],
             [("/ # ", "accent"), ("hostname", "text")],
             [("4f1c9a0b2e7d", "dim")],
             [("/ # ", "accent"), ("ip -4 addr show eth0 | grep inet", "text")],
             [("    inet 10.88.0.2/16 scope global eth0", "dim")],
             [("/ # ", "accent"), ("▍", "text")],
         ]),
         chips=["namespaces", "cgroups v2", "veth networking", "OCI images"]),
    dict(slug="isolab", title="IsoLab", lang="Python", langcolor="#3572a5",
         tagline="Watch concurrency go wrong under 2PL and MVCC, step by step.",
         panel=isolab_panel, chips=["two-phase locking", "MVCC + SSI", "fuzz-tested", "visualizer"]),
    dict(slug="verse", title="Verse", lang="TypeScript", langcolor="#3178c6",
         tagline="Docs, code, whiteboard and calls in one real-time workspace.",
         panel=verse_panel, chips=["Yjs CRDTs", "WebSockets", "WebRTC calls", "Socket.IO"]),
]


def project(p):
    def make(c):
        row, _ = chips(p["chips"], 20, 258, c)
        body = (text(20, 50, p["title"], c, 26, "name", weight=700)
                + f'<circle cx="{PW_ - 20 - len(p["lang"]) * 7.2 - 12}" cy="41" r="5.5" fill="{p["langcolor"]}"/>'
                + text(PW_ - 20, 46, p["lang"], c, 13, "sub", anchor="end")
                + text(20, 82, p["tagline"], c, 14.5, "sub")
                + "\n  " + p["panel"](c) + "\n  " + row)
        return svg(PW_, PH_, f'{p["title"]}: {p["tagline"]}', body, c)
    return make


# ---- toolbox strip and footer ----

ALSO = ["Spark", "Polars", "DuckDB", "Apache Beam", "Dapr", "Celery", "pgvector"]


def toolbox_also(c):
    row, end = chips(ALSO, 0, 0, c, size=17, h=38, gap=10, per_char=0.56, pad=28)
    shift = (1200 - (end - 10)) / 2
    return svg(1200, 44, "Also: " + ", ".join(ALSO), f'<g transform="translate({shift:.1f} 3)">{row}</g>', c, frame=False)


def footer(c):
    items = [("🎸", "guitar"), ("🎤", "singing"), ("🏏", "cricket")]
    parts = [text(600, 46, "~/off-the-keyboard", c, 18, "accent", anchor="middle", font=MONO)]
    for i, (emoji, word) in enumerate(items):
        x = 600 + (i - 1) * 220
        parts.append(text(x - 30, 98, emoji, c, 34, "name", anchor="middle")
                     + text(x + 2, 96, word, c, 22, "name", weight=600))
    return svg(1200, 130, "Off the keyboard: guitar, singing, cricket", "\n  ".join(parts), c)


def main():
    write_pair(ASSETS, "header", header)
    write_pair(ASSETS, "about", about)
    for slug, (title, note) in SECTIONS.items():
        write_pair(ASSETS / "sections", slug, section(title, note))
    for p in PROJECTS:
        write_pair(ASSETS / "projects", p["slug"], project(p))
    write_pair(ASSETS, "toolbox-also", toolbox_also)
    write_pair(ASSETS, "footer", footer)
    print("static images written to", ASSETS)


if __name__ == "__main__":
    main()
