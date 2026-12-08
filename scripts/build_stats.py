"""Render assets/telemetry.svg from live GitHub data (replaces the paused github-readme-stats).

    GITHUB_TOKEN=... python scripts/build_stats.py [username]

Run daily by .github/workflows/telemetry.yml.
"""
import json
import os
import random
import sys
import urllib.request

from build_assets import CYAN, DIM, GOLD, NEBULA_DEFS, OUT, PINK, TEXT, VIOLET, f, shooting_stars, starfield, svg

QUERY = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  pullRequests { totalCount }
  contributionsCollection { totalCommitContributions restrictedContributionsCount }
  repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
    totalCount
    nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
  }
} }"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]


def summarise(u):
    repos = u["repositories"]["nodes"]
    langs = {}
    for repo in repos:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            size, color = langs.get(name, (0, e["node"]["color"] or VIOLET))
            langs[name] = (size + e["size"], color)
    cc = u["contributionsCollection"]
    stats = [
        ("STARS EARNED", sum(r["stargazerCount"] for r in repos)),
        ("COMMITS · LAST 12 MONTHS", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
        ("PULL REQUESTS", u["pullRequests"]["totalCount"]),
        ("PUBLIC REPOSITORIES", u["repositories"]["totalCount"]),
        ("FOLLOWERS", u["followers"]["totalCount"]),
    ]
    total = sum(s for s, _ in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    return stats, [(n, c, s / total) for n, (s, c) in top]


def render(stats, langs):
    rng = random.Random(4)
    W, H = 1200, 300
    accents = [GOLD, CYAN, PINK, VIOLET, CYAN]
    rows = []
    for i, ((label, value), col) in enumerate(zip(stats, accents)):
        y = 62 + i * 46
        rows.append(
            f'<g class="rise" style="animation-delay:{f(0.15 * i)}s">'
            f'<circle cx="50" cy="{y - 5}" r="4" fill="{col}" class="pulse" style="animation-delay:-{i}s"/>'
            f'<text class="mono" x="68" y="{y}" font-size="11.5" letter-spacing="2.2" fill="{DIM}">{label}</text>'
            f'<text x="520" y="{y + 1}" font-size="24" font-weight="700" fill="{TEXT}" text-anchor="end">{value:,}</text>'
            f'<path d="M68 {y + 15}H520" stroke="{VIOLET}" stroke-opacity=".12"/></g>'
        )
    bars, x = [], 640
    for i, (name, col, share) in enumerate(langs):
        y = 72 + i * 36
        w = max(4, 400 * share / langs[0][2])
        bars.append(
            f'<g class="rise" style="animation-delay:{f(0.3 + 0.12 * i)}s">'
            f'<text class="mono" x="{x}" y="{y}" font-size="12.5" fill="{TEXT}">{name}</text>'
            f'<text class="mono" x="1150" y="{y}" font-size="12" fill="{DIM}" text-anchor="end">{share:.1%}</text>'
            f'<rect x="{x}" y="{y + 8}" width="510" height="5" rx="2.5" fill="{VIOLET}" fill-opacity=".1"/>'
            f'<rect class="grow" style="animation-delay:{f(0.5 + 0.12 * i)}s" x="{x}" y="{y + 8}" width="{f(w)}" height="5" rx="2.5" fill="{col}"/>'
            f'<circle cx="{f(x + w)}" cy="{y + 10.5}" r="7" fill="url(#flare)"/></g>'
        )
    defs = NEBULA_DEFS + f"""
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <style>
      @media (prefers-reduced-motion: no-preference) {{ .grow {{ animation: grow 1.6s cubic-bezier(.2,.75,.2,1) both; transform-box: fill-box; transform-origin: left center; }} }}
      @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
    </style>"""
    body = f"""  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#space)"/>
  <ellipse class="neb" cx="260" cy="150" rx="360" ry="200" fill="url(#nebA)"/>
  <ellipse class="neb" style="animation-delay:-7s" cx="1050" cy="280" rx="320" ry="160" fill="url(#nebB)"/>
  {starfield(rng, W, H, 140)}
  {shooting_stars(rng, W, H, 2, delay0=2)}
  <path d="M590 36V264" stroke="{VIOLET}" stroke-opacity=".25" stroke-dasharray="2 5"/>
  {"".join(rows)}
  <text class="mono" x="640" y="40" font-size="11" letter-spacing="2.4" fill="{DIM}">SPECTRAL ANALYSIS · LANGUAGES BY BYTES</text>
  {"".join(bars)}
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1.5"/>"""
    desc = "GitHub stats: " + ", ".join(f"{l.title()} {v:,}" for l, v in stats) + ". Top languages: " + ", ".join(f"{n} {s:.1%}" for n, _, s in langs) + "."
    return svg(W, H, "GitHub telemetry", desc, defs, body)


if __name__ == "__main__":
    login = sys.argv[1] if len(sys.argv) > 1 else "Babitdor"
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("set GITHUB_TOKEN")
    (OUT / "telemetry.svg").write_text(render(*summarise(fetch(login, token))), encoding="utf-8")
    print("wrote telemetry.svg")
