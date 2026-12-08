"""Draw the open-source wall in README.md: one tile per organization where a PR of mine was merged.

Each tile is a pair of SVGs (assets/orgs/<owner>-dark.svg and -light.svg) with the org's logo
embedded, its name and the merged count. Runs daily from .github/workflows/update-profile.yml.
"""
import base64
import json
import os
import re
import urllib.request
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote

from theme import SANS, THEMES

USER = "anishmehta24"
ROOT = Path(__file__).resolve().parent.parent
TILES = ROOT / "assets" / "orgs"
START, END = "<!-- ORGS:START -->", "<!-- ORGS:END -->"

# Owners whose repos are left out: my own, plus friends' repos where I helped out
# (same list as anishmehta24/oss-contributions).
EXCLUDE_OWNERS = {USER, "saquibjawedbit", "Harshkumar76", "krrishrastogi05", "shreya0517"}

# One tile for orgs that belong together.
ALIASES = {"NVIDIA-NeMo": "NVIDIA"}

NAMES = {
    "NVIDIA": "NVIDIA", "comet-ml": "Comet Opik", "microsoft": "Microsoft", "apache": "Apache",
    "arviz-devs": "ArviZ", "tobymao": "sqlglot", "aws-powertools": "AWS Powertools",
    "mlflow": "MLflow", "kubeflow": "Kubeflow", "goharbor": "Harbor", "galaxy-io": "Galaxy",
    "feast-dev": "Feast", "pymc-devs": "PyMC", "huggingface": "Hugging Face",
    "PrefectHQ": "Prefect", "jaegertracing": "Jaeger", "agentscope-ai": "AgentScope",
    "WasmEdge": "WasmEdge", "zarr-developers": "Zarr", "vitessio": "Vitess",
    "openvinotoolkit": "OpenVINO", "openkruise": "OpenKruise", "keras-team": "Keras",
    "generalaction": "Emdash", "data-privacy-stack": "Presidio", "StingraySoftware": "Stingray",
    "CGAL": "CGAL", "pytorch": "PyTorch", "google": "Google", "meta-llama": "Meta Llama",
}

# Owners that are people rather than orgs: use the project's logo instead of their photo.
ICONS = {"tobymao": "https://raw.githubusercontent.com/tobymao/sqlglot/main/sqlglot.png"}

W, H, LOGO = 112, 128, 48


def get(url, accept="application/vnd.github+json"):
    headers = {"Accept": accept, "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
        return resp.read(), resp.headers.get_content_type()


def merged_prs():
    """Count merged PRs per owner (after aliases), and the repos behind each count."""
    q = quote(f"is:pr is:merged author:{USER}")
    counts, repos, page = Counter(), defaultdict(Counter), 1
    while True:
        body, _ = get(f"https://api.github.com/search/issues?q={q}&per_page=100&page={page}")
        items = json.loads(body)["items"]
        for it in items:
            owner, repo = it["repository_url"].split("/repos/")[1].split("/")
            if owner in EXCLUDE_OWNERS:
                continue
            owner = ALIASES.get(owner, owner)
            counts[owner] += 1
            repos[owner][repo] += 1
        if len(items) < 100 or page == 10:
            return counts, repos
        page += 1


def rounded(n):
    """Exact below 10, else floored to a multiple of 5 with a plus: 23 -> 20+."""
    return str(n) if n < 10 else f"{n // 5 * 5}+"


def logo(owner):
    url = ICONS.get(owner, f"https://github.com/{owner}.png?size=96")
    data, ctype = get(url, accept="image/*")
    if not ctype.startswith("image/"):
        raise ValueError(f"{url} is not an image ({ctype})")
    return f"data:{ctype};base64,{base64.b64encode(data).decode()}"


def tile(owner, name, n, image, c):
    label = escape(name if len(name) <= 15 else name[:14] + "…")
    x = (W - LOGO) / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(name)}: {n} merged pull requests">
  <defs><clipPath id="r"><rect x="{x}" y="16" width="{LOGO}" height="{LOGO}" rx="12"/></clipPath></defs>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{c["chip"]}" stroke="{c["chipline"]}" stroke-width="1.5"/>
  <rect x="{x}" y="16" width="{LOGO}" height="{LOGO}" rx="12" fill="#ffffff"/>
  <image x="{x}" y="16" width="{LOGO}" height="{LOGO}" clip-path="url(#r)" preserveAspectRatio="xMidYMid meet" href="{image}" xlink:href="{image}"/>
  <rect x="{x}" y="16" width="{LOGO}" height="{LOGO}" rx="12" fill="none" stroke="{c["chipline"]}"/>
  <text x="{W / 2}" y="86" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{c["name"]}">{label}</text>
  <text x="{W / 2}" y="106" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{c["sub"]}"><tspan font-weight="700" fill="{c["accent"]}">{rounded(n)}</tspan> merged</text>
</svg>
'''


def main():
    counts, repos = merged_prs()
    order = sorted(counts, key=lambda o: (-counts[o], NAMES.get(o, o).lower()))
    TILES.mkdir(parents=True, exist_ok=True)
    cells = []
    for owner in order:
        name = NAMES.get(owner, owner)
        try:
            image = logo(owner)
        except Exception as e:  # keep yesterday's tile if the logo can't be fetched today
            print(f"logo for {owner} failed: {e}")
            if not (TILES / f"{owner}-dark.svg").exists():
                continue
        else:
            for theme, c in THEMES.items():
                (TILES / f"{owner}-{theme}.svg").write_text(tile(owner, name, counts[owner], image, c),
                                                            encoding="utf-8", newline="\n")
        users = [owner] + [a for a, o in ALIASES.items() if o == owner]
        q = quote(f"is:pr is:merged author:{USER} " + " ".join(f"user:{u}" for u in users))
        title = escape(f"{name}: " + ", ".join(r for r, _ in repos[owner].most_common()), quote=True)
        cells.append(
            f'<a href="https://github.com/search?q={q}&type=pullrequests" title="{title}">'
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/orgs/{owner}-dark.svg" />'
            f'<img src="assets/orgs/{owner}-light.svg" width="{W}" alt="{escape(name, quote=True)}" /></picture></a>'
        )
    for f in TILES.glob("*.svg"):  # tiles of orgs that dropped off the list
        if f.stem.rsplit("-", 1)[0] not in order:
            f.unlink()
    block = '<p align="center">\n' + "\n".join(cells) + "\n</p>"
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    new = re.sub(f"{re.escape(START)}.*?{re.escape(END)}", lambda _: f"{START}\n{block}\n{END}", readme, flags=re.S)
    if new != readme:
        readme_path.write_text(new, encoding="utf-8", newline="\n")
    print(f"{len(cells)} orgs, {sum(counts.values())} merged PRs")


if __name__ == "__main__":
    main()
