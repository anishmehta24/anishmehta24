"""Draw the activity cards from live data: GitHub contributions, LeetCode and Codeforces.

Runs daily from .github/workflows/update-profile.yml. A card whose data can't be fetched today
keeps yesterday's image.
"""
import datetime as dt
import json
import os
import traceback
import urllib.request
from pathlib import Path

from theme import MONO, line_chart, pill, svg, text, write_pair

GITHUB_USER = "anishmehta24"
LEETCODE_USER = "anishmehta_24"
CODEFORCES_USER = "Anish_2407"
OUT = Path(__file__).resolve().parent.parent / "assets" / "stats"


def fetch(url, data=None, headers=None):
    h = {"User-Agent": "Mozilla/5.0 (profile-readme)", **(headers or {})}
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=h)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


# ---- GitHub: a year of contributions ----

def github_data():
    q = """query($u:String!){ user(login:$u){ contributionsCollection{ contributionCalendar{
             totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"""
    body = fetch("https://api.github.com/graphql", {"query": q, "variables": {"u": GITHUB_USER}},
                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    # current streak: today may not have a contribution yet, so it may end yesterday
    streak, i = 0, len(days) - 1
    if days[i][1] == 0:
        i -= 1
    while i >= 0 and days[i][1] > 0:
        streak, i = streak + 1, i - 1
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    return dict(total=cal["totalContributions"], weeks=weeks, streak=streak, longest=longest,
                active=sum(1 for _, n in days if n))


def github_card(d):
    counts = sorted(n for w in d["weeks"] for _, n in w if n)
    # five shades: none, then quartiles of the days that had any contributions
    cuts = [counts[int(len(counts) * q)] for q in (0.25, 0.5, 0.75)] if counts else [1, 2, 3]

    def level(n):
        return 0 if n == 0 else 1 + sum(n > cut for cut in cuts)

    def make(c):
        parts = [text(40, 58, "~/github", c, 17, "accent", font=MONO),
                 text(40, 98, f'{d["total"]:,}', c, 40, "name", weight=700),
                 text(40, 122, "contributions in the last year", c, 15, "sub")]
        for x, value, label in ((470, f'{d["streak"]} days', "current streak"), (690, f'{d["longest"]} days', "longest streak"),
                                (910, f'{d["active"]}', "active days")):
            parts.append(text(x, 98, value, c, 30, "accent", weight=700) + text(x, 122, label, c, 15, "sub"))
        cell, gap, y0 = 17, 4, 160
        x0 = (1200 - (len(d["weeks"]) * (cell + gap) - gap)) / 2
        months = []
        for wi, week in enumerate(d["weeks"]):
            for date, n in week:
                wd = (dt.date.fromisoformat(date).weekday() + 1) % 7  # Sunday first, as on GitHub
                parts.append(f'<rect x="{x0 + wi * (cell + gap)}" y="{y0 + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="3.5" '
                             f'fill="{c["heat"][level(n)]}"/>')
            first = dt.date.fromisoformat(week[0][0])
            if first.day <= 7 and wi < len(d["weeks"]) - 2:
                months.append(text(x0 + wi * (cell + gap), y0 - 10, first.strftime("%b"), c, 13, "sub"))
        parts += months
        lx = 1200 - x0 - 5 * (cell + gap) - 36
        parts.append(text(lx - 10, 332, "less", c, 13, "sub", anchor="end"))
        for i in range(5):
            parts.append(f'<rect x="{lx + i * (cell + gap)}" y="{319}" width="{cell}" height="{cell}" rx="3.5" fill="{c["heat"][i]}"/>')
        parts.append(text(lx + 5 * (cell + gap) + 6, 332, "more", c, 13, "sub"))
        return svg(1200, 356, f'GitHub: {d["total"]} contributions in the last year, current streak {d["streak"]} days', "\n  ".join(parts), c)
    return make


# ---- LeetCode ----

def leetcode_data():
    q = """query($u:String!){ allQuestionsCount{ difficulty count }
             matchedUser(username:$u){ submitStatsGlobal{ acSubmissionNum{ difficulty count } } }
             userContestRanking(username:$u){ rating attendedContestsCount topPercentage badge{ name } }
             userContestRankingHistory(username:$u){ attended rating contest{ startTime } } }"""
    body = fetch("https://leetcode.com/graphql", {"query": q, "variables": {"u": LEETCODE_USER}},
                 {"Content-Type": "application/json", "Referer": f"https://leetcode.com/u/{LEETCODE_USER}/"})["data"]
    solved = {x["difficulty"]: x["count"] for x in body["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]}
    total = {x["difficulty"]: x["count"] for x in body["allQuestionsCount"]}
    r = body["userContestRanking"]
    history = [(h["contest"]["startTime"], h["rating"]) for h in body["userContestRankingHistory"] if h["attended"]]
    return dict(solved=solved, total=total, rating=round(r["rating"]), contests=r["attendedContestsCount"],
                top=r["topPercentage"], badge=(r.get("badge") or {}).get("name"), history=history)


def leetcode_card(d):
    def make(c):
        parts = [text(20, 50, "LeetCode", c, 26, "name", weight=700)]
        if d["badge"]:
            parts.append(pill(460, 30, d["badge"], c, anchor="end"))
        parts.append(text(20, 112, str(d["rating"]), c, 42, "accent", weight=700))
        parts.append(text(20, 136, f'contest rating · top {d["top"]:g}%', c, 13, "sub"))
        parts.append(text(250, 84, f'{d["solved"]["All"]} solved', c, 16, "name", weight=700))
        for i, (k, col) in enumerate((("Easy", "green"), ("Medium", "amber"), ("Hard", "red"))):
            y = 98 + i * 15
            frac = d["solved"].get(k, 0) / max(d["total"].get(k, 1), 1)
            parts.append(text(250, y + 8, k, c, 10.5, "sub")
                         + f'<rect x="300" y="{y}" width="120" height="7" rx="3.5" fill="{c["bar"]}"/>'
                         + f'<rect x="300" y="{y}" width="{max(120 * frac, 4):.1f}" height="7" rx="3.5" fill="{c[col]}"/>'
                         + text(460, y + 8, str(d["solved"].get(k, 0)), c, 10.5, "text", anchor="end", font=MONO))
        parts.append(f'<rect x="20" y="160" width="440" height="122" rx="10" fill="{c["panel"]}" stroke="{c["panelline"]}"/>')
        parts.append(text(34, 180, f'rating over {d["contests"]} contests', c, 11, "dim", font=MONO))
        parts.append(line_chart(d["history"], 34, 190, 412, 80, c, "lc"))
        return svg(480, 300, f'LeetCode: {d["badge"] or ""} rating {d["rating"]}, {d["solved"]["All"]} problems solved', "\n  ".join(parts), c)
    return make


# ---- Codeforces ----

CF_TIERS = [(1400, 1599, "specialist")]


def codeforces_data():
    info = fetch(f"https://codeforces.com/api/user.info?handles={CODEFORCES_USER}")["result"][0]
    rating = fetch(f"https://codeforces.com/api/user.rating?handle={CODEFORCES_USER}")["result"]
    return dict(rating=info.get("rating", 0), max=info.get("maxRating", 0), rank=info.get("rank", ""),
                max_rank=info.get("maxRank", ""), contests=len(rating),
                history=[(r["ratingUpdateTimeSeconds"], r["newRating"]) for r in rating])


def codeforces_card(d):
    def make(c):
        parts = [text(20, 50, "Codeforces", c, 26, "name", weight=700)]
        if d["max_rank"]:
            parts.append(pill(460, 30, "max: " + d["max_rank"], c, anchor="end"))
        parts.append(text(20, 112, str(d["max"]), c, 42, "accent", weight=700))
        parts.append(text(20, 136, "max rating", c, 13, "sub"))
        for i, (value, label) in enumerate(((str(d["rating"]), f'rating now · {d["rank"]}'), (str(d["contests"]), "rated contests"))):
            parts.append(text(250, 88 + i * 34, value, c, 20, "name", weight=700) + text(310, 88 + i * 34, label, c, 13, "sub"))
        parts.append(f'<rect x="20" y="160" width="440" height="122" rx="10" fill="{c["panel"]}" stroke="{c["panelline"]}"/>')
        parts.append(text(34, 180, f'rating over {d["contests"]} contests', c, 11, "dim", font=MONO))
        parts.append(line_chart(d["history"], 34, 190, 412, 80, c, "cf", bands=CF_TIERS))
        return svg(480, 300, f'Codeforces: max rating {d["max"]} ({d["max_rank"]}), {d["contests"]} rated contests', "\n  ".join(parts), c)
    return make


def main():
    for name, data, card in (("github", github_data, github_card), ("leetcode", leetcode_data, leetcode_card),
                             ("codeforces", codeforces_data, codeforces_card)):
        try:
            write_pair(OUT, name, card(data()))
            print("drew", name)
        except Exception:  # keep yesterday's card
            print(f"{name} failed, keeping the old card:")
            traceback.print_exc()


if __name__ == "__main__":
    main()
