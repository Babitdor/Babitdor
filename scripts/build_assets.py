"""Generate the animated deep-space SVGs for the profile README.

    python scripts/build_assets.py

Seeded, so reruns produce identical files. Edit text/colours here, never the SVGs.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'JetBrains Mono', 'Cascadia Mono', 'SF Mono', Menlo, Consolas, monospace"

# palette
VOID, INK = "#04030D", "#0B0824"
VIOLET, PINK, CYAN, GOLD = "#A78BFA", "#F0ABFC", "#67E8F9", "#FDE68A"
DIM, TEXT = "#8B93C9", "#E0E7FF"

STAR_COLORS = ["#FFFFFF", "#FFFFFF", "#FFFFFF", "#DBEAFE", "#C7D2FE", "#FEF3C7", "#FBCFE8"]

BASE_CSS = f"""
      text {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .ss {{ opacity: 0; }}
      @media (prefers-reduced-motion: no-preference) {{
        .tw {{ animation: tw 4s ease-in-out infinite; }}
        .ss {{ animation: ss 9s linear infinite; }}
        .neb {{ animation: neb 14s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
        .spin {{ animation: spin 160s linear infinite; }}
        .spin-r {{ animation: spin 90s linear infinite reverse; }}
        .rise {{ animation: rise 1s cubic-bezier(.2,.75,.2,1) both; }}
        .wipe {{ animation: wipe 2.4s steps(52, end) 1.1s both; transform-box: fill-box; transform-origin: left center; }}
        .caret {{ animation: caret 1.05s steps(1) infinite; }}
        .pulse {{ animation: pulse 3.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
        .drift {{ animation: drift 22s ease-in-out infinite alternate; }}
      }}
      @keyframes tw {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .15; }} }}
      @keyframes ss {{ 0% {{ transform: translateX(0); opacity: 0; }} 2% {{ opacity: 1; }} 11% {{ opacity: 0; transform: translateX(520px); }} 100% {{ opacity: 0; transform: translateX(520px); }} }}
      @keyframes neb {{ 0%, 100% {{ opacity: .75; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.08); }} }}
      @keyframes spin {{ to {{ transform: rotate(-360deg); }} }}
      @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes wipe {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
      @keyframes caret {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes pulse {{ 0%, 100% {{ opacity: .55; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.35); }} }}
      @keyframes drift {{ from {{ transform: translateX(-30px); }} to {{ transform: translateX(30px); }} }}
"""


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def svg(w, h, title, desc, defs, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
  <title id="t">{title}</title>
  <desc id="d">{desc}</desc>
  <defs>
    <style>{BASE_CSS}    </style>
    <radialGradient id="flare"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".25" stop-color="#E0E7FF" stop-opacity=".6"/><stop offset="1" stop-color="#A78BFA" stop-opacity="0"/></radialGradient>
    <linearGradient id="trail"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>
{defs}
  </defs>
{body}
</svg>
"""


def starfield(rng, w, h, n, avoid=None, clear=None):
    """Twinkling stars; a handful get a soft flare. avoid=(cx, cy, r) leaves a gap; clear=(x0, y0, x1, y1) keeps flares off text."""
    out = []
    for i in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if avoid and math.hypot(x - avoid[0], (y - avoid[1]) * 2) < avoid[2]:
            continue
        r = rng.choice([0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5])
        c = rng.choice(STAR_COLORS)
        o = rng.uniform(0.35, 1)
        if rng.random() < 0.55:
            dur, dl = rng.uniform(2.5, 7), rng.uniform(0, 7)
            out.append(f'<circle class="tw" style="animation-duration:{f(dur)}s;animation-delay:-{f(dl)}s" cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{c}" fill-opacity="{f(o)}"/>')
        else:
            out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{c}" fill-opacity="{f(o)}"/>')
    for _ in range(max(3, n // 45)):  # bright flare stars
        x, y = rng.uniform(20, w - 20), rng.uniform(10, h - 10)
        if avoid and math.hypot(x - avoid[0], (y - avoid[1]) * 2) < avoid[2]:
            continue
        if clear and clear[0] < x < clear[2] and clear[1] < y < clear[3]:
            continue
        s = rng.uniform(5, 9)
        out.append(
            f'<g class="tw" style="animation-duration:{f(rng.uniform(3, 6))}s;animation-delay:-{f(rng.uniform(0, 5))}s">'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s)}" fill="url(#flare)"/>'
            f'<path d="M{f(x - s * 1.6)} {f(y)}H{f(x + s * 1.6)}M{f(x)} {f(y - s * 1.6)}V{f(y + s * 1.6)}" stroke="#FFFFFF" stroke-opacity=".55" stroke-width=".6"/></g>'
        )
    return "\n    ".join(out)


def shooting_stars(rng, w, h, n, delay0=1.0):
    out = []
    for i in range(n):
        x, y = rng.uniform(w * 0.25, w * 0.95), rng.uniform(-10, h * 0.35)
        ang = rng.uniform(148, 162)
        dur = rng.uniform(7, 12)
        out.append(
            f'<g transform="translate({f(x)} {f(y)}) rotate({f(ang)})"><g class="ss" style="animation-duration:{f(dur)}s;animation-delay:{f(delay0 + i * dur / n + rng.uniform(0, 2))}s">'
            f'<rect x="-150" y="-.7" width="150" height="1.4" rx=".7" fill="url(#trail)"/><circle r="1.8" fill="#FFFFFF"/><circle r="6" fill="url(#flare)"/></g></g>'
        )
    return "\n    ".join(out)


def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


def galaxy_color(t):
    stops = [(0, "#FFF7E0"), (0.18, "#FDE68A"), (0.4, "#F9A8D4"), (0.65, "#A78BFA"), (1, "#60A5FA")]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return mix(c0, c1, (t - t0) / (t1 - t0))
    return stops[-1][1]


def galaxy(rng, R=200, arms=3, n=1200):  # ponytail: n drives CPU cost of the spin
    """Logarithmic-ish spiral, drawn in local coords centred on 0,0."""
    dots = []
    for _ in range(n):
        if rng.random() < 0.18:  # bulge
            r = abs(rng.gauss(0, R * 0.12))
            th = rng.uniform(0, 2 * math.pi)
        else:
            t = rng.random() ** 0.85
            arm = rng.randrange(arms)
            r = R * (0.08 + 0.92 * t)
            th = arm * 2 * math.pi / arms + t * 4.4 + rng.gauss(0, 0.28 * (1.1 - t) + 0.1)
            r += rng.gauss(0, R * 0.035)
        t = min(r / R, 1)
        size = max(0.35, (1.9 - 1.3 * t) * rng.uniform(0.5, 1.15))
        o = rng.uniform(0.35, 1) * (1 - 0.45 * t)
        dots.append(f'<circle cx="{f(r * math.cos(th))}" cy="{f(r * math.sin(th))}" r="{f(size)}" fill="{galaxy_color(t)}" fill-opacity="{f(o)}"/>')
    return "".join(dots)


NEBULA_DEFS = """    <radialGradient id="nebA"><stop offset="0" stop-color="#7C3AED" stop-opacity=".55"/><stop offset=".5" stop-color="#5B21B6" stop-opacity=".18"/><stop offset="1" stop-color="#1E1B4B" stop-opacity="0"/></radialGradient>
    <radialGradient id="nebB"><stop offset="0" stop-color="#DB2777" stop-opacity=".42"/><stop offset=".55" stop-color="#9D174D" stop-opacity=".12"/><stop offset="1" stop-color="#500724" stop-opacity="0"/></radialGradient>
    <radialGradient id="nebC"><stop offset="0" stop-color="#0891B2" stop-opacity=".4"/><stop offset=".55" stop-color="#155E75" stop-opacity=".12"/><stop offset="1" stop-color="#083344" stop-opacity="0"/></radialGradient>
    <linearGradient id="space" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070420"/><stop offset=".55" stop-color="#04030D"/><stop offset="1" stop-color="#0A0522"/></linearGradient>
    <linearGradient id="aurora" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F0ABFC"/><stop offset=".5" stop-color="#A78BFA"/><stop offset="1" stop-color="#67E8F9"/></linearGradient>"""


# ---------------------------------------------------------------- hero
def hero():
    rng = random.Random(14)
    W, H = 1200, 440
    gx, gy = 920, 222

    defs = NEBULA_DEFS + f"""
    <linearGradient id="name" gradientUnits="userSpaceOnUse" x1="60" y1="0" x2="520" y2="0">
      <stop offset="0" stop-color="{PINK}"/><stop offset=".45" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="-260 0;260 0;-260 0" dur="9s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="core"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".12" stop-color="#FFF7E0" stop-opacity=".95"/><stop offset=".35" stop-color="#FDBA74" stop-opacity=".35"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
    <radialGradient id="halo"><stop offset="0" stop-color="#C4B5FD" stop-opacity=".35"/><stop offset=".6" stop-color="#7C3AED" stop-opacity=".08"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
    <radialGradient id="planet" cx=".35" cy=".3"><stop offset="0" stop-color="#FDE68A"/><stop offset=".5" stop-color="#F472B6"/><stop offset="1" stop-color="#3B0764"/></radialGradient>
    <linearGradient id="hud" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".7"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <mask id="type"><rect class="wipe" x="60" y="262" width="560" height="30" fill="#FFFFFF"/></mask>"""

    chips = [("◉ AI ENGINEER @ SIEMENS DISW", CYAN), ("M.Sc. AI · FAU ERLANGEN", PINK), ("3 MODELS ON OLLAMA", GOLD)]
    chip_svg, cx = [], 60
    for label, col in chips:
        w = len(label) * 7.7 + 26
        chip_svg.append(
            f'<rect x="{f(cx)}" y="318" width="{f(w)}" height="28" rx="14" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".45"/>'
            f'<text class="mono" x="{f(cx + w / 2)}" y="336.5" font-size="11" letter-spacing="1.2" fill="{col}" text-anchor="middle">{label}</text>'
        )
        cx += w + 12

    orbit = f"M{gx} {gy + 112} a265 112 0 1 1 0.1 0"
    body = f"""  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#space)"/>
  <ellipse class="neb" cx="900" cy="210" rx="420" ry="260" fill="url(#nebA)"/>
  <ellipse class="neb" style="animation-delay:-5s;animation-duration:18s" cx="1120" cy="60" rx="300" ry="200" fill="url(#nebB)"/>
  <ellipse class="neb" style="animation-delay:-9s" cx="120" cy="420" rx="380" ry="190" fill="url(#nebC)"/>
  <ellipse class="neb" style="animation-delay:-3s;animation-duration:20s" cx="430" cy="40" rx="260" ry="140" fill="url(#nebB)" opacity=".5"/>
  <g>
    {starfield(rng, W, H, 300, avoid=(gx, gy, 170), clear=(40, 50, 720, 360))}
  </g>
  {shooting_stars(rng, W, H, 4)}

  <!-- spiral galaxy -->
  <g transform="translate({gx} {gy}) rotate(-22) scale(1 .46)">
    <circle r="250" fill="url(#halo)"/>
    <g class="spin">{galaxy(rng)}</g>
    <circle r="70" fill="url(#core)"/>
    <circle class="pulse" r="9" fill="#FFFFFF" fill-opacity=".9"/>
  </g>
  <!-- orbit + ringed planet -->
  <path d="{orbit}" fill="none" stroke="{VIOLET}" stroke-opacity=".18" stroke-dasharray="2 6" transform="rotate(7 {gx} {gy})"/>
  <g transform="rotate(7 {gx} {gy})"><g>
    <animateMotion dur="38s" repeatCount="indefinite" path="{orbit}"/>
    <g transform="rotate(-7)">
      <circle r="13" fill="url(#planet)"/>
      <ellipse rx="24" ry="5.5" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.6" transform="rotate(-18)"/>
      <circle r="30" fill="url(#flare)" opacity=".25"/>
    </g>
  </g></g>
  <text class="mono" x="1140" y="66" font-size="10" letter-spacing="2.4" fill="{DIM}" fill-opacity=".8" text-anchor="end">NGC-BK14 · SPIRAL · 3 ARMS</text>
  <path d="M{gx + 36} {gy - 14}L{gx + 110} 76H1140" fill="none" stroke="{DIM}" stroke-opacity=".35"/>
  <circle cx="{gx + 36}" cy="{gy - 14}" r="2.5" fill="none" stroke="{DIM}" stroke-opacity=".6"/>

  <!-- text -->
  <g class="rise" style="animation-delay:.2s">
    <rect x="60" y="72" width="8" height="8" rx="4" fill="{CYAN}" class="pulse"/>
    <text class="mono" x="78" y="80" font-size="11.5" letter-spacing="3.5" fill="{DIM}">INCOMING TRANSMISSION · ERLANGEN, DE · 49.59°N 11.00°E</text>
  </g>
  <g class="rise" style="animation-delay:.45s">
    <text x="56" y="182" font-size="96" font-weight="800" letter-spacing="-2" fill="url(#name)">Babitdor</text>
  </g>
  <g class="rise" style="animation-delay:.65s">
    <text x="60" y="236" font-size="40" font-weight="300" letter-spacing="1.5" fill="{TEXT}">Kayang Khonglah</text>
  </g>
  <g class="rise" style="animation-delay:.85s">
    <g mask="url(#type)">
      <text class="mono" x="60" y="283" font-size="16" fill="{CYAN}">&gt;</text>
      <text class="mono" x="80" y="283" font-size="16" fill="#C7D2FE">building agent harnesses · fine-tuning LLMs</text>
      <rect class="caret" x="510" y="269" width="9" height="18" fill="{CYAN}"/>
    </g>
  </g>
  <g class="rise" style="animation-delay:1.1s">
    {"".join(chip_svg)}
  </g>
  <text class="mono" x="60" y="410" font-size="10" letter-spacing="2.6" fill="{DIM}" fill-opacity=".6">GITHUB.COM/BABITDOR</text>
  <text class="mono" x="1140" y="410" font-size="10" letter-spacing="2.6" fill="{DIM}" fill-opacity=".6" text-anchor="end">BABITDORKHONGLAH.NETLIFY.APP</text>
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1.5"/>
  <path d="M20 40V20h20M{W - 40} 20h20v20M{W - 20} {H - 40}v20h-20M40 {H - 20}H20v-20" fill="none" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5"/>"""
    return svg(W, H, "Babitdor Kayang Khonglah",
               "Animated deep-space banner: a rotating spiral galaxy, twinkling stars, nebulae and shooting stars. "
               "Babitdor Kayang Khonglah, AI engineer at Siemens DISW in Erlangen, Germany, building agent harnesses and fine-tuning LLMs.",
               defs, body)


# ---------------------------------------------------------------- section headers
SECTIONS = [
    ("01", "WHOAMI", "// signal origin"),
    ("02", "SELECTED WORK", "// charted systems"),
    ("03", "TOOLKIT", "// orbital stack map"),
    ("04", "TELEMETRY", "// deep-space readings"),
    ("05", "ELSEWHERE", "// open frequencies"),
]


def section(i, num, title, note):
    rng = random.Random(100 + i)
    W, H = 1200, 76
    # a tiny constellation trailing the title
    x0 = 120 + len(title) * 19.5 + 40
    xs = [x0]
    for _ in range(4):
        xs.append(xs[-1] + rng.uniform(55, 95))
    pts = [(x, rng.uniform(18, 58)) for x in xs]
    lines = " ".join(f"L{f(x)} {f(y)}" for x, y in pts[1:])
    stars = "".join(
        f'<circle class="tw" style="animation-duration:{f(rng.uniform(2.5, 5))}s;animation-delay:-{f(rng.uniform(0, 4))}s" cx="{f(x)}" cy="{f(y)}" r="{f(rng.uniform(1.6, 2.8))}" fill="#FFFFFF"/>'
        for x, y in pts
    )
    defs = NEBULA_DEFS + f"""
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <linearGradient id="num" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".6"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>"""
    body = f"""  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#space)"/>
  <ellipse class="neb" cx="{rng.choice([200, 600, 1000])}" cy="38" rx="320" ry="90" fill="url(#{rng.choice(['nebA', 'nebB', 'nebC'])})"/>
  {starfield(rng, W, H, 70)}
  <g transform="translate(38 38)">
    <circle r="20" fill="none" stroke="{VIOLET}" stroke-opacity=".35" stroke-dasharray="2 4"/>
    <circle r="6" fill="url(#num)"/>
    <g class="spin-r" style="animation-duration:{6 + i}s"><circle cx="20" r="3" fill="{CYAN}"/></g>
  </g>
  <text class="mono" x="76" y="47" font-size="20" font-weight="700" fill="url(#num)">{num}</text>
  <text x="114" y="48" font-size="26" font-weight="700" letter-spacing="5" fill="{TEXT}">{title}</text>
  <path d="M{f(pts[0][0])} {f(pts[0][1])}{lines}" fill="none" stroke="{VIOLET}" stroke-opacity=".45" stroke-dasharray="3 4"/>
  {stars}
  <text class="mono" x="{W - 16}" y="44" font-size="12" letter-spacing="1.5" fill="{DIM}" text-anchor="end">{note}</text>
  <rect x="0" y="{H - 2}" width="{W}" height="1.5" fill="url(#rule)"/>
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="14" fill="none" stroke="{VIOLET}" stroke-opacity=".25" stroke-width="1.5"/>"""
    return svg(W, H, f"{num} · {title}", f"Section header: {title.title()}", defs, body)


# ---------------------------------------------------------------- orbital toolkit
ORBITS = [  # (rx, ry, period s, colour, labels)
    (170, 58, 34, CYAN, ["Python", "Rust", "TypeScript", "C++"]),
    (330, 112, 60, PINK, ["LangGraph", "Deep Agents", "MCP", "PyTorch", "Ollama", "Hugging Face"]),
    (510, 172, 95, VIOLET, ["Docker", "Qdrant", "PostgreSQL", "React", "Tauri", "LoRA / QLoRA", "n8n", "Google Cloud"]),
]


def toolkit():
    rng = random.Random(7)
    W, H = 1200, 500
    cx, cy = 600, 250
    defs = NEBULA_DEFS + """
    <radialGradient id="sun"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".25" stop-color="#FDE68A"/><stop offset=".55" stop-color="#F472B6" stop-opacity=".55"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
    <clipPath id="frame"><rect width="1200" height="500" rx="18"/></clipPath>"""
    rings, bodies = [], []
    for rx, ry, dur, col, labels in ORBITS:
        path = f"M{cx} {cy + ry}a{rx} {ry} 0 1 1 .1 0"
        rings.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-opacity=".28" stroke-dasharray="1 5"/>')
        for k, label in enumerate(labels):
            begin = -dur * k / len(labels)
            w = len(label) * 7.4 + 24
            # back of the orbit (top) recedes: dimmer and smaller
            bodies.append(f"""<g>
      <animateMotion dur="{dur}s" begin="{f(begin)}s" repeatCount="indefinite" path="{path}"/>
      <animate attributeName="opacity" values="1;.4;1" dur="{dur}s" begin="{f(begin)}s" repeatCount="indefinite"/>
      <g><animateTransform attributeName="transform" type="scale" values="1;.72;1" dur="{dur}s" begin="{f(begin)}s" repeatCount="indefinite"/>
        <circle r="5" fill="{col}"/><circle r="14" fill="url(#flare)" opacity=".5"/>
        <rect x="10" y="-11" width="{f(w)}" height="22" rx="11" fill="#0B0824" fill-opacity=".85" stroke="{col}" stroke-opacity=".55"/>
        <text class="mono" x="{f(10 + w / 2)}" y="4" font-size="11.5" fill="{TEXT}" text-anchor="middle">{label}</text>
      </g></g>""")
    body = f"""  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#space)"/>
  <ellipse class="neb" cx="{cx}" cy="{cy}" rx="520" ry="260" fill="url(#nebA)"/>
  <ellipse class="neb" style="animation-delay:-6s" cx="150" cy="80" rx="260" ry="160" fill="url(#nebC)"/>
  <ellipse class="neb" style="animation-delay:-11s" cx="1080" cy="430" rx="280" ry="170" fill="url(#nebB)"/>
  {starfield(rng, W, H, 220)}
  {shooting_stars(rng, W, H, 2, delay0=3)}
  {"".join(rings)}
  <circle cx="{cx}" cy="{cy}" r="78" fill="url(#sun)" class="pulse" style="animation-duration:6s"/>
  <circle cx="{cx}" cy="{cy}" r="16" fill="#FFF7E0"/>
  <text x="{cx}" y="{cy + 44}" font-size="11" class="mono" letter-spacing="3" fill="{GOLD}" text-anchor="middle">AGENT CORE</text>
  {"".join(bodies)}
  <text class="mono" x="28" y="{H - 24}" font-size="10" letter-spacing="2.4" fill="{DIM}" fill-opacity=".7">INNER: LANGUAGES ✦ MID: AI &amp; MODELS ✦ OUTER: DATA, APPS &amp; INFRA</text>
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1.5"/>"""
    all_labels = ", ".join(l for o in ORBITS for l in o[4])
    return svg(W, H, "Orbital stack map", f"Animated solar system of tools orbiting an agent core: {all_labels}.", defs, body)


# ---------------------------------------------------------------- footer
def footer():
    rng = random.Random(3)
    W, H = 1200, 230
    defs = NEBULA_DEFS + f"""
    <radialGradient id="world" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#1E1B4B"/><stop offset=".08" stop-color="#0B0824"/><stop offset="1" stop-color="#04030D"/></radialGradient>
    <linearGradient id="atmo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".3" stop-color="{CYAN}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset=".8" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>
    <filter id="glow" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="7"/></filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>"""
    horizon = "M-200 230Q600 70 1400 230"
    body = f"""  <g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#space)"/>
  {starfield(rng, W, 170, 160)}
  {shooting_stars(rng, W, 120, 2, delay0=2)}
  <g class="drift"><path d="M-100 120Q300 40 650 100T1300 70" fill="none" stroke="url(#aurora)" stroke-width="26" stroke-opacity=".16" filter="url(#glow)"/></g>
  <path d="{horizon}V260H-200Z" fill="url(#world)"/>
  <path d="{horizon}" fill="none" stroke="url(#atmo)" stroke-width="10" filter="url(#glow)" class="pulse" style="animation-duration:7s"/>
  <path d="{horizon}" fill="none" stroke="url(#atmo)" stroke-width="1.6"/>
  <g>
    <animateMotion dur="26s" repeatCount="indefinite" path="M-40 40Q600 -10 1240 60"/>
    <rect x="-7" y="-2" width="14" height="4" fill="#C7D2FE"/><rect x="-1.5" y="-4" width="3" height="8" fill="#FFFFFF"/>
    <circle r="1.4" cx="9" fill="#F87171" class="caret"/>
  </g>
  <text class="mono" x="600" y="186" font-size="12" letter-spacing="6" fill="{TEXT}" text-anchor="middle">END OF TRANSMISSION</text>
  <text class="mono" x="600" y="210" font-size="10" letter-spacing="3" fill="{DIM}" text-anchor="middle">ML · GENAI · AGENTIC AI · ERLANGEN, GERMANY</text>
  </g>
  <rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="{VIOLET}" stroke-opacity=".28" stroke-width="1.5"/>"""
    return svg(W, H, "End of transmission", "Planet horizon with an aurora and a passing satellite. ML, GenAI, agentic AI, Erlangen, Germany.", defs, body)


if __name__ == "__main__":
    files = {"hero.svg": hero(), "toolkit.svg": toolkit(), "footer.svg": footer()}
    for i, (num, title, note) in enumerate(SECTIONS):
        files[f"section-{num}.svg"] = section(i, num, title, note)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
        print(f"{name:16} {len(text) / 1024:6.1f} KB")
