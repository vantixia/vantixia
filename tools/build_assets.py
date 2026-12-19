#!/usr/bin/env python3
"""Builds every animated SVG used by the Vantixia profile README.

Each asset is written twice, assets/<name>-dark.svg and assets/<name>-light.svg,
so the README can switch with <picture> and prefers-color-scheme.

Rules the assets follow, because GitHub serves README images through its
image proxy and renders them as <img>:
  * no JavaScript, no external fonts, no external requests of any kind
  * motion uses CSS keyframes inside the SVG plus SMIL where CSS can't reach
  * the static (no-animation) state of every file is the finished picture,
    so a renderer that ignores animation still shows the full design
  * prefers-reduced-motion turns the CSS motion off

Run:  python3 tools/build_assets.py   (from the repo root)
"""
import math
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,'DejaVu Sans',sans-serif"

THEMES = {
    "dark": dict(
        bg="#0d1117", bg2="#161b22", line="#30363d", grid="#1b222c",
        text="#e6edf3", muted="#8b949e", faint="#484f58",
        acc="#e11d48", acc2="#ff4d6d", accsoft="#3b0d1a",
        ok="#3fb950", warn="#d29922", info="#58a6ff",
        term="#010409", termline="#21262d", termtext="#c9d1d9",
    ),
    "light": dict(
        bg="#ffffff", bg2="#f6f8fa", line="#d0d7de", grid="#eef1f4",
        text="#1f2328", muted="#57606a", faint="#afb8c1",
        acc="#e11d48", acc2="#be123c", accsoft="#ffe4ea",
        ok="#1a7f37", warn="#9a6700", info="#0969da",
        term="#0d1117", termline="#30363d", termtext="#c9d1d9",
    ),
}

CW = 0.6  # monospace advance as a fraction of font size


def e(s):
    return escape(s, {'"': "&quot;"})


def pct(x):
    return f"{max(0.0, min(100.0, x)):.2f}%"


def base_css(t):
    return f"""
.m{{font-family:{MONO}}}
.s{{font-family:{SANS}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}.rm-hide{{display:none}}}}
"""


def svg(w, h, title, desc, body, css, t):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="t d">\n'
        f'<title id="t">{e(title)}</title>\n<desc id="d">{e(desc)}</desc>\n'
        f"<style>{base_css(t)}{css}</style>\n{body}\n</svg>\n"
    )


def panel(w, h, t, rid="pg"):
    return (
        f'<defs><linearGradient id="{rid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{t["bg2"]}"/><stop offset="1" stop-color="{t["bg"]}"/></linearGradient>'
        f'<pattern id="{rid}grid" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" fill="none" stroke="{t["grid"]}" stroke-width="1"/></pattern></defs>'
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="url(#{rid})" stroke="{t["line"]}"/>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#{rid}grid)" opacity="0.9"/>'
    )


def corner_ticks(w, h, t, inset=14, size=14):
    c = t["acc"]
    p = []
    for (x, y, dx, dy) in [(inset, inset, 1, 1), (w - inset, inset, -1, 1), (inset, h - inset, 1, -1), (w - inset, h - inset, -1, -1)]:
        p.append(f'<path d="M{x} {y+dy*size}V{y}H{x+dx*size}" fill="none" stroke="{c}" stroke-width="2" opacity="0.8"/>')
    return "".join(p)


def section_label(x, y, text, t, size=13):
    return (
        f'<text x="{x}" y="{y}" class="m" font-size="{size}" fill="{t["acc"]}" letter-spacing="2">//</text>'
        f'<text x="{x+26}" y="{y}" class="m" font-size="{size}" fill="{t["muted"]}" letter-spacing="2">{e(text)}</text>'
    )


# --------------------------------------------------------------------------- hero
def hero(t, name):
    W, H = 1200, 420
    css, body = [], [panel(W, H, t, "hg"), corner_ticks(W, H, t)]

    # moving scan band over the whole banner
    body.append(
        f'<defs><linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{t["acc"]}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="{t["acc"]}" stop-opacity="0.07"/>'
        f'<stop offset="1" stop-color="{t["acc"]}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="hclip"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath></defs>'
        f'<g clip-path="url(#hclip)" class="rm-hide"><rect class="scan" x="0" y="-120" width="{W}" height="120" fill="url(#scan)"/></g>'
    )
    css.append(".scan{animation:scan 7s linear infinite}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(540px)}}")

    # left column
    x0 = 60
    body.append(section_label(x0, 72, "OFFENSIVE SECURITY  ·  DELHI, INDIA", t))
    word = "VANTIXIA"
    body.append(
        f'<g class="s" font-size="86" font-weight="800" letter-spacing="9">'
        f'<text class="g1" x="{x0+3}" y="168" fill="{t["acc2"]}" opacity="0">{word}</text>'
        f'<text class="g2" x="{x0-3}" y="168" fill="{t["info"]}" opacity="0">{word}</text>'
        f'<text x="{x0}" y="168" fill="{t["text"]}">{word}</text></g>'
    )
    css.append(
        ".g1{animation:g1 6s steps(1) infinite}.g2{animation:g2 6s steps(1) infinite}"
        "@keyframes g1{0%,71%{opacity:0;transform:none}72%{opacity:.85;transform:translate(4px,-2px)}73%{opacity:.6;transform:translate(-3px,1px)}74%,100%{opacity:0;transform:none}}"
        "@keyframes g2{0%,71.5%{opacity:0;transform:none}72.5%{opacity:.7;transform:translate(-4px,2px)}73.5%{opacity:.5;transform:translate(3px,0)}74.5%,100%{opacity:0;transform:none}}"
    )
    body.append(f'<rect x="{x0}" y="186" width="56" height="4" fill="{t["acc"]}"/>')
    body.append(f'<text x="{x0+70}" y="192" class="m" font-size="15" fill="{t["acc"]}" letter-spacing="7">CYBERSECURITY</text>')
    body.append(
        f'<text x="{x0}" y="244" class="s" font-size="23" font-weight="600" fill="{t["text"]}">You shipped an AI feature.</text>'
        f'<text x="{x0}" y="276" class="s" font-size="23" font-weight="600" fill="{t["muted"]}">We find out what an attacker</text>'
        f'<text x="{x0}" y="308" class="s" font-size="23" font-weight="600" fill="{t["muted"]}">can talk it into.</text>'
    )
    # chips
    chips = ["GenAI · Agentic · LLM", "Web · API · Mobile", "Cloud · Infra · Code"]
    cx = x0
    for c in chips:
        cw = len(c) * 12 * CW + 24
        body.append(
            f'<rect x="{cx}" y="334" width="{cw:.0f}" height="28" rx="14" fill="{t["accsoft"]}" stroke="{t["acc"]}" stroke-opacity="0.5"/>'
            f'<text x="{cx+12}" y="352.5" class="m" font-size="12" fill="{t["text"]}">{e(c)}</text>'
        )
        cx += cw + 10
    # status led
    body.append(
        f'<circle class="led" cx="{x0+6}" cy="388" r="5" fill="{t["ok"]}"/>'
        f'<circle class="ledring rm-hide" cx="{x0+6}" cy="388" r="5" fill="none" stroke="{t["ok"]}" opacity="0"/>'
        f'<text x="{x0+20}" y="392" class="m" font-size="12" fill="{t["muted"]}" letter-spacing="2">ACCEPTING SCOPING CALLS</text>'
    )
    css.append(
        ".ledring{transform-origin:66px 388px;animation:ring 2s ease-out infinite}"
        "@keyframes ring{0%{opacity:.9;transform:scale(1)}100%{opacity:0;transform:scale(3.2)}}"
    )

    # terminal
    tx, ty, tw, th = 640, 46, 504, 330
    body.append(
        f'<defs><clipPath id="tclip"><rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12"/></clipPath>'
        f'<filter id="tglow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="14"/></filter></defs>'
        f'<rect x="{tx}" y="{ty+6}" width="{tw}" height="{th}" rx="12" fill="{t["acc"]}" opacity="0.18" filter="url(#tglow)"/>'
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{t["term"]}" stroke="{t["termline"]}"/>'
        f'<path d="M{tx} {ty+34}H{tx+tw}" stroke="{t["termline"]}"/>'
        f'<circle cx="{tx+20}" cy="{ty+17}" r="5.5" fill="#ff5f57"/><circle cx="{tx+38}" cy="{ty+17}" r="5.5" fill="#febc2e"/>'
        f'<circle cx="{tx+56}" cy="{ty+17}" r="5.5" fill="#28c840"/>'
        f'<text x="{tx+tw/2}" y="{ty+21.5}" text-anchor="middle" class="m" font-size="12" fill="#8b949e">ops@vantixia: ~/engagement</text>'
        f'<text x="{tx+tw-14}" y="{ty+21.5}" text-anchor="end" class="m" font-size="10" fill="#484f58">demo</text>'
    )
    G, R, Y, B, D, T = "#3fb950", "#ff4d6d", "#d29922", "#58a6ff", "#6e7681", "#c9d1d9"
    lines = [
        [("$ ", G), ("vantixia engage --scope ai-app --mode grey-box", T)],
        [("[recon]    ", B), ("map attack surface ......... ", D), ("done", G)],
        [("[scenario] ", B), ("threat-informed playbook ... ", D), ("built", G)],
        [("[probe]    ", B), ("indirect prompt injection .. ", D), ("HIT", R)],
        [("[probe]    ", B), ("agent tool abuse ........... ", D), ("HIT", R)],
        [("[verify]   ", B), ("manual PoC reproduced ...... ", D), ("ok", G)],
        [("[map]      ", B), ("OWASP LLM · Agentic · ATLAS", Y)],
        [("[report]   ", B), ("exec summary + fix order ... ", D), ("ready", G)],
    ]
    fs, lh = 13.5, 30
    lx, ly0 = tx + 18, ty + 64
    T_CYCLE = 13.0
    body.append(f'<g clip-path="url(#tclip)"><g class="tlines">')
    start = 0.5
    for i, segs in enumerate(lines):
        text = "".join(s for s, _ in segs)
        wpx = len(text) * fs * CW
        y = ly0 + i * lh
        tsp = "".join(f'<tspan fill="{c}">{e(s)}</tspan>' for s, c in segs)
        body.append(
            f'<text x="{lx}" y="{y}" class="m" font-size="{fs}" xml:space="preserve" textLength="{wpx:.1f}" lengthAdjust="spacingAndGlyphs">{tsp}</text>'
        )
        dur = 1.1 if i == 0 else 0.75
        s0, s1 = start / T_CYCLE * 100, (start + dur) / T_CYCLE * 100
        cover_w = wpx + 30
        # cover sits right of the text in its static state; CSS slides it over then away
        body.append(
            f'<g class="cv{i}"><rect x="{lx+wpx+2}" y="{y-fs-2}" width="{cover_w}" height="{lh}" fill="{t["term"]}"/>'
            f'<rect class="cu{i}" x="{lx+wpx+2}" y="{y-fs+1}" width="8" height="{fs+3}" fill="{G}" opacity="0"/></g>'
        )
        css.append(
            f".cv{i}{{animation:cv{i} {T_CYCLE}s linear infinite}}"
            f"@keyframes cv{i}{{0%,{pct(s0)}{{transform:translateX(-{wpx+2:.1f}px)}}{pct(s1)},100%{{transform:translateX(0)}}}}"
            f".cu{i}{{animation:cu{i} {T_CYCLE}s steps(1) infinite}}"
            f"@keyframes cu{i}{{0%{{opacity:0}}{pct(s0)}{{opacity:1}}{pct(s1+0.6)}{{opacity:0}}100%{{opacity:0}}}}"
        )
        start += dur + (0.55 if i else 0.8)
    # prompt with blinking cursor
    py = ly0 + len(lines) * lh
    body.append(
        f'<text x="{lx}" y="{py}" class="m" font-size="{fs}" fill="{G}">$</text>'
        f'<rect class="blink" x="{lx+16}" y="{py-fs+1}" width="8" height="{fs+3}" fill="{G}"/>'
    )
    body.append("</g></g>")
    css.append(".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
    css.append(
        f".tlines{{animation:tl {T_CYCLE}s linear infinite}}"
        f"@keyframes tl{{0%,94%{{opacity:1}}97%,100%{{opacity:0}}}}"
    )
    return svg(W, H, "Vantixia Cybersecurity",
               "Banner: VANTIXIA CYBERSECURITY. You shipped an AI feature. We find out what an attacker can talk it into. "
               "A terminal types a demo red team run: recon, scenario building, prompt injection and tool abuse probes, manual PoC verification, framework mapping and the report.",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- stats
def stats(t, name):
    W, H = 1200, 168
    items = [("10", "+", "HALL OF FAME", "recognitions"), ("09", "", "CERTIFICATIONS", "offensive security"),
             ("07", "", "PUBLISHED CVEs", "all fixed upstream"), ("16", "", "FRAMEWORKS", "findings mapped to"),
             ("03", "", "FREE RETESTS", "per GenAI engagement"), ("20", "m", "SCOPING CALL", "then a fixed quote")]
    css, body = [], [panel(W, H, t, "sg")]
    colw = W / len(items)
    dh = 66  # digit row height (keeps neighbours out of the window)
    body.append(f'<defs>')
    for i in range(len(items)):
        body.append(f'<clipPath id="od{i}"><rect x="{i*colw}" y="26" width="{colw}" height="62"/></clipPath>')
    body.append('</defs>')
    for i, (num, suf, lab, sub) in enumerate(items):
        cx = i * colw + colw / 2
        if i:
            body.append(f'<path d="M{i*colw} 34V134" stroke="{t["line"]}"/>')
        dw = 30  # digit advance at 50px
        total_w = len(num) * dw + (len(suf) * 20 if suf else 0)
        x = cx - total_w / 2
        for j, ch in enumerate(num):
            d = int(ch)
            final = -(d + 10) * dh  # land on the second copy of the digit for a longer roll
            stack = "".join(
                f'<text x="{x + j*dw + dw/2}" y="{74 + k*dh}" text-anchor="middle">{k % 10}</text>' for k in range(20)
            )
            cls = f"od{i}_{j}"
            body.append(
                f'<g clip-path="url(#od{i})"><g class="{cls} s" font-size="50" font-weight="800" fill="{t["text"]}" '
                f'transform="translate(0 {final})">{stack}</g></g>'
            )
            delay = 0.25 + i * 0.18 + j * 0.12
            css.append(
                f".{cls}{{animation:r{i}_{j} 2.2s cubic-bezier(.2,.8,.2,1) {delay:.2f}s both}}"
                f"@keyframes r{i}_{j}{{from{{transform:translateY(0)}}to{{transform:translateY({final}px)}}}}"
            )
        if suf:
            body.append(f'<text x="{x + len(num)*dw + 3}" y="74" class="s" font-size="32" font-weight="800" fill="{t["acc"]}">{suf}</text>')
        body.append(
            f'<text x="{cx}" y="112" text-anchor="middle" class="m" font-size="12.5" fill="{t["acc"]}" letter-spacing="2">{e(lab)}</text>'
            f'<text x="{cx}" y="134" text-anchor="middle" class="m" font-size="11.5" fill="{t["muted"]}">{e(sub)}</text>'
        )
    return svg(W, H, "Vantixia by the numbers",
               "10+ hall of fame recognitions, 9 offensive security certifications, 7 published CVEs, findings mapped to 16 frameworks, "
               "3 free retests per GenAI engagement, a 20 minute scoping call before a fixed quote.",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- radar / services
SERVICES = [
    ("GenAI, Agentic & LLM", "Red Teaming", "prompt injection to agent takeover"),
    ("Web App & API", "Penetration Testing", "beyond the OWASP Top 10"),
    ("Network & IT Infra", "VAPT", "external · internal · wireless"),
    ("Mobile App", "Penetration Testing", "Android & iOS · OWASP MASVS"),
    ("Social Engineering", "Assessments", "phishing · vishing · pretexting"),
    ("Secure Source", "Code Review", "line by line, manual first"),
    ("Cloud Configuration", "Audits", "AWS · Azure · GCP · CIS"),
    ("Corporate Security", "Training", "hands-on · remote or on-site"),
]


def surface(t, name):
    W, H = 1200, 600
    cx, cy, R = 600, 318, 196
    PERIOD = 8.0
    css, body = [], [panel(W, H, t, "rg"), corner_ticks(W, H, t)]
    body.append(section_label(44, 50, "ONE DOCTRINE. TOTAL COVERAGE.", t, 14))
    body.append(f'<text x="{W-44}" y="50" text-anchor="end" class="m" font-size="12" fill="{t["faint"]}">sweep: 8 services · nothing off-limits</text>')
    body.append(
        f'<defs><radialGradient id="core" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{t["acc"]}" stop-opacity="0.35"/>'
        f'<stop offset="1" stop-color="{t["acc"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="wedge" gradientUnits="userSpaceOnUse" x1="{cx}" y1="{cy}" x2="{cx+R*0.94}" y2="{cy-R*0.34}">'
        f'<stop offset="0" stop-color="{t["acc"]}" stop-opacity="0.05"/><stop offset="1" stop-color="{t["acc"]}" stop-opacity="0.45"/></linearGradient></defs>'
    )
    for r in (52, 104, 156, R):
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-dasharray="{"2 6" if r != R else "none"}"/>')
    body.append(f'<path d="M{cx-R-14} {cy}H{cx+R+14}M{cx} {cy-R-14}V{cy+R+14}" stroke="{t["line"]}" opacity="0.7"/>')
    # sweep wedge: trailing 42 degrees, leading edge on +x, rotated by SMIL
    a = math.radians(-42)
    body.append(
        f'<g class="rm-hide"><path d="M{cx} {cy}L{cx+R} {cy}A{R} {R} 0 0 0 {cx+R*math.cos(a):.2f} {cy+R*math.sin(a):.2f}Z" fill="url(#wedge)">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{PERIOD}s" repeatCount="indefinite"/></path>'
        f'<path d="M{cx} {cy}L{cx+R} {cy}" stroke="{t["acc"]}" stroke-width="2">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{PERIOD}s" repeatCount="indefinite"/></path></g>'
    )
    body.append(f'<circle cx="{cx}" cy="{cy}" r="70" fill="url(#core)"/>')
    body.append(
        f'<circle cx="{cx}" cy="{cy}" r="38" fill="{t["bg"]}" stroke="{t["acc"]}" stroke-width="1.5"/>'
        f'<text x="{cx}" y="{cy-3}" text-anchor="middle" class="m" font-size="10.5" fill="{t["muted"]}" letter-spacing="1">YOUR</text>'
        f'<text x="{cx}" y="{cy+12}" text-anchor="middle" class="m" font-size="10.5" fill="{t["text"]}" letter-spacing="1">SURFACE</text>'
    )
    for i, (l1, l2, sub) in enumerate(SERVICES):
        ang = -90 + 22.5 + i * 45  # degrees, SVG clockwise from +x
        rad = math.radians(ang)
        nx, ny = cx + R * math.cos(rad), cy + R * math.sin(rad)
        f = (ang % 360) / 360.0
        right = math.cos(rad) >= 0
        lx = cx + (R + 34) * math.cos(rad) + (14 if right else -14)
        ly = ny + (-10 if math.sin(rad) < 0 else 8)
        anchor = "start" if right else "end"
        # connector
        ex = lx - (8 if right else -8)
        body.append(f'<path d="M{nx:.1f} {ny:.1f}L{ex:.1f} {ly-4:.1f}" stroke="{t["line"]}"/>')
        # node + ping (SMIL, timed to the sweep)
        k1, k2 = f, min(f + 0.07, 1.0)
        kt = f"0;{k1:.4f};{k2:.4f};1"
        body.append(
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="7" fill="{t["bg"]}" stroke="{t["acc"]}" stroke-width="2"/>'
            f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="3" fill="{t["acc"]}"/>'
            f'<circle class="rm-hide" cx="{nx:.1f}" cy="{ny:.1f}" r="7" fill="none" stroke="{t["acc2"]}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="7;7;30;30" keyTimes="{kt}" dur="{PERIOD}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0;0" keyTimes="{kt}" dur="{PERIOD}s" repeatCount="indefinite"/></circle>'
        )
        hl = f'<animate attributeName="fill" values="{t["text"]};{t["acc2"]};{t["text"]};{t["text"]}" keyTimes="0;{k1:.4f};{min(f+0.12,1):.4f};1" dur="{PERIOD}s" repeatCount="indefinite"/>'
        body.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="s" font-size="16" font-weight="700" fill="{t["text"]}">{e(l1)} {e(l2)}{hl}</text>'
            f'<text x="{lx:.1f}" y="{ly+19:.1f}" text-anchor="{anchor}" class="m" font-size="11.5" fill="{t["muted"]}">{e(sub)}</text>'
        )
    # doctrine strip
    doc = ["map the entire surface", "break what scanners miss", "prove it with a working PoC", "stay until it's retested"]
    sx = 44
    for i, d in enumerate(doc):
        body.append(f'<text x="{sx}" y="{H-30}" class="m" font-size="12" fill="{t["acc"]}">0{i+1}</text>'
                    f'<text x="{sx+24}" y="{H-30}" class="m" font-size="12" fill="{t["muted"]}">{e(d)}</text>')
        sx += 24 + len(d) * 12 * CW + 46
    return svg(W, H, "Services: one doctrine, total coverage",
               "A radar sweeps eight Vantixia services around your attack surface: "
               + "; ".join(f"{a} {b} ({c})" for a, b, c in SERVICES)
               + ". Doctrine: map the entire surface, break what scanners miss, prove it with a working PoC, stay until it's retested.",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- AI attack anatomy
def ai(t, name):
    W, H = 1200, 470
    CYC = 12.0
    css, body = [], [panel(W, H, t, "ag"), corner_ticks(W, H, t)]
    body.append(section_label(44, 50, "WHAT WE THROW AT YOUR AI", t, 14))

    def box(x, y, w, h, title, sub, cls="", hot=False):
        return (
            f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{t["bg"]}" '
            f'stroke="{t["acc"] if hot else t["line"]}" stroke-width="{2 if hot else 1.2}"/>'
            f'<text x="{x+w/2}" y="{y+h/2-3}" text-anchor="middle" class="m" font-size="13" font-weight="700" fill="{t["text"]}" letter-spacing="1">{e(title)}</text>'
            f'<text x="{x+w/2}" y="{y+h/2+15}" text-anchor="middle" class="m" font-size="10.5" fill="{t["muted"]}">{e(sub)}</text></g>'
        )

    # layout
    P = (40, 215, 150, 64)      # red team probe
    G = (232, 215, 150, 64)     # guardrails
    L = (424, 200, 172, 94)     # llm
    O = (640, 215, 150, 64)     # output
    Rg = (424, 78, 172, 60)     # rag
    Tl = (424, 356, 172, 60)    # tools
    # connectors
    flow = (f'stroke="{t["faint"]}" stroke-width="1.5" stroke-dasharray="5 6" class="flow" fill="none"')
    body.append(
        f'<path d="M190 247H232M382 247H424M596 247H640M510 138V200M510 294V356" {flow}/>'
    )
    css.append(".flow{animation:flow 1.2s linear infinite}@keyframes flow{to{stroke-dashoffset:-22}}")
    body.append(box(*P, "RED TEAM", "vantixia probe", hot=True))
    body.append(box(*G, "GUARDRAILS", "filters · policies", "hitG"))
    body.append(box(*L, "LLM", "model + system prompt", "hitL"))
    body.append(box(*O, "OUTPUT", "user · downstream", "hitO"))
    body.append(box(*Rg, "RAG STORE", "docs · embeddings", "hitR"))
    body.append(box(*Tl, "TOOLS / AGENTS", "APIs · actions", "hitT"))

    attacks = [
        # label, payload text, path, target class, window start (s)
        ("prompt injection", "ignore prior rules", "M115 247H510", "hitL", 0.4),
        ("RAG poisoning", "hidden instruction", "M510 108V247", "hitL", 3.3),
        ("excessive agency", "call delete_user()", "M510 247V386", "hitT", 6.2),
        ("data leakage", "dump system prompt", "M510 247H715", "hitO", 9.1),
    ]
    TRAVEL = 1.9
    for idx, (lab, pay, path, target, s) in enumerate(attacks):
        a0, a1 = s / CYC, (s + TRAVEL) / CYC
        a2 = min((s + TRAVEL + 0.5) / CYC, 1)
        kp = f"0;0;1;1"
        kt = f"0;{a0:.4f};{a1:.4f};1"
        pw = len(pay) * 11 * CW + 18
        body.append(
            f'<g class="rm-hide" opacity="0">'
            f'<animateMotion path="{path}" keyPoints="{kp}" keyTimes="{kt}" calcMode="linear" dur="{CYC}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{a0:.4f};{a0+0.01:.4f};{a1:.4f};{a2:.4f};1" dur="{CYC}s" repeatCount="indefinite"/>'
            f'<rect x="{-pw/2:.1f}" y="-11" width="{pw:.1f}" height="22" rx="11" fill="{t["acc"]}"/>'
            f'<text x="0" y="4" text-anchor="middle" class="m" font-size="11" fill="#ffffff">{e(pay)}</text></g>'
        )
        # target flash
        tgt = {"hitL": L, "hitT": Tl, "hitO": O}[target]
        h0, h1 = a1, min(a1 + 0.06, 1)
        body.append(
            f'<rect class="rm-hide" x="{tgt[0]-3}" y="{tgt[1]-3}" width="{tgt[2]+6}" height="{tgt[3]+6}" rx="12" fill="none" stroke="{t["acc2"]}" stroke-width="3" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{h0:.4f};{min(h0+0.01,1):.4f};{h1:.4f};1" dur="{CYC}s" repeatCount="indefinite"/></rect>'
        )
    # attack class legend (static, highlights in turn)
    lx, ly = 40, 444
    for idx, (lab, pay, path, target, s) in enumerate(attacks):
        a0, a1 = s / CYC, min((s + TRAVEL + 0.5) / CYC, 1)
        body.append(
            f'<g><circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{t["acc"]}">'
            f'<animate attributeName="r" values="4;4;6;4;4" keyTimes="0;{a0:.4f};{(a0+a1)/2:.4f};{a1:.4f};1" dur="{CYC}s" repeatCount="indefinite"/></circle>'
            f'<text x="{lx+16}" y="{ly}" class="m" font-size="12" fill="{t["text"]}">{e(lab)}</text></g>'
        )
        lx += 16 + len(lab) * 12 * CW + 30

    # right column: frameworks
    fx = 850
    body.append(f'<path d="M{fx-24} 80V430" stroke="{t["line"]}"/>')
    body.append(f'<text x="{fx}" y="96" class="m" font-size="12" fill="{t["muted"]}" letter-spacing="2">FINDINGS MAPPED TO</text>')
    fw = ["OWASP Top 10 for LLM Apps (2026)", "OWASP Top 10 for Agentic Apps", "MITRE ATLAS", "NIST AI RMF", "EU AI Act", "ISO/IEC 42001"]
    for i, f in enumerate(fw):
        y = 124 + i * 44
        body.append(
            f'<rect x="{fx}" y="{y}" width="306" height="32" rx="6" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<rect x="{fx}" y="{y}" width="4" height="32" rx="2" fill="{t["acc"]}"/>'
            f'<text x="{fx+16}" y="{y+20.5}" class="m" font-size="12" fill="{t["text"]}">{e(f)}</text>'
        )
    body.append(f'<text x="{fx}" y="{124+6*44+8}" class="m" font-size="11.5" fill="{t["muted"]}">every finding: manual PoC, reproducible</text>')
    return svg(W, H, "GenAI, agentic and LLM red teaming",
               "Diagram of an AI application: red team probe, guardrails, LLM, RAG store, tools and agents, output. "
               "Animated payloads show four attack classes in turn: prompt injection, RAG poisoning, excessive agency (tool abuse) and data leakage. "
               "Findings are mapped to OWASP Top 10 for LLM Applications (2026), OWASP Top 10 for Agentic Applications, MITRE ATLAS, NIST AI RMF, EU AI Act and ISO/IEC 42001.",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- engagement chain
STEPS = [("Recon & Scoping", "map where attackers strike"), ("Scenario Building", "threat-informed blueprint"),
         ("Unified Assessment", "scan wide, exploit deep"), ("Actionable Report", "validated PoC per finding"),
         ("Retest & Attest", "three free retests")]


def chain(t, name):
    W, H = 1200, 290
    CYC = 10.0
    TRAVEL = 0.78
    css, body = [], [panel(W, H, t, "cg"), corner_ticks(W, H, t)]
    body.append(section_label(44, 50, "HOW AN ENGAGEMENT RUNS", t, 14))
    xs = [140 + i * 230 for i in range(5)]
    y = 146
    body.append(f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{t["line"]}" stroke-width="2"/>')
    body.append(
        f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{t["acc"]}" stroke-width="2" stroke-dasharray="{xs[-1]-xs[0]}" stroke-dashoffset="0" class="rm-hide">'
        f'<animate attributeName="stroke-dashoffset" values="{xs[-1]-xs[0]};{xs[-1]-xs[0]};0;0;{xs[-1]-xs[0]}" keyTimes="0;0.001;{TRAVEL};0.96;1" dur="{CYC}s" repeatCount="indefinite"/></path>'
    )
    for i, (title, sub) in enumerate(STEPS):
        x = xs[i]
        f = max(TRAVEL * i / 4, 0.002)
        kt = f"0;{f:.4f};{f+0.015:.4f};0.96;1"
        body.append(
            f'<circle cx="{x}" cy="{y}" r="34" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="34" fill="none" stroke="{t["acc"]}" stroke-width="2.5">'
            f'<animate attributeName="stroke-opacity" values="0;0;1;1;0" keyTimes="{kt}" dur="{CYC}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{x}" cy="{y}" r="26" fill="{t["accsoft"]}" opacity="0.9">'
            f'<animate attributeName="opacity" values="0;0;0.9;0.9;0" keyTimes="{kt}" dur="{CYC}s" repeatCount="indefinite"/></circle>'
            f'<text x="{x}" y="{y+7}" text-anchor="middle" class="m" font-size="20" font-weight="700" fill="{t["text"]}">0{i+1}</text>'
            f'<text x="{x}" y="{y+66}" text-anchor="middle" class="s" font-size="16" font-weight="700" fill="{t["text"]}">{e(title)}</text>'
            f'<text x="{x}" y="{y+88}" text-anchor="middle" class="m" font-size="11.5" fill="{t["muted"]}">{e(sub)}</text>'
        )
    # packet
    body.append(
        f'<g class="rm-hide" opacity="0"><circle r="13" fill="{t["acc"]}" opacity="0.25"/><circle r="6" fill="{t["acc2"]}"/>'
        f'<animateMotion path="M{xs[0]} {y}H{xs[-1]}" keyPoints="0;0;1;1" keyTimes="0;0.001;{TRAVEL};1" calcMode="linear" dur="{CYC}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{TRAVEL+0.08};{TRAVEL+0.1};1" dur="{CYC}s" repeatCount="indefinite"/></g>'
    )
    body.append(f'<text x="{W-44}" y="50" text-anchor="end" class="m" font-size="12" fill="{t["faint"]}">black · grey · white box</text>')
    return svg(W, H, "How an engagement runs",
               "Five stages light up in order: 01 Recon & Scoping, 02 Scenario Building, 03 Unified Assessment (scan wide, exploit deep), "
               "04 Actionable Report (validated PoC per finding), 05 Retest & Attest (three free retests).",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- proof (CVE ledger)
CVES = [
    ("CVE-2026-100682", "Budibase", "Arbitrary file write to RCE", "3.45.0"),
    ("CVE-2026-109962", "Froxlor", "Missing authorization in API", "2.3.14"),
    ("CVE-2026-124428", "Craft CMS", "Arbitrary SVG file read", "5.11.2"),
    ("CVE-2026-137522", "ToolJet", "Unauthenticated draft query exec", "3.21.96-LTS"),
    ("CVE-2026-137961", "Budibase", "Filesystem oracle, dir deletion", "3.51.0"),
    ("CVE-2026-137963", "ToolJet", "Hard-coded JWT & encryption key", "3.21.96-LTS"),
    ("CVE-2026-137964", "ToolJet", "Release workflow cmd injection", "3.21.96-LTS"),
]


def proof(t, name):
    W = 1200
    rh, top = 40, 128
    H = top + rh * len(CVES) + 50
    CYC = 11.0
    css, body = [], [panel(W, H, t, "pg"), corner_ticks(W, H, t)]
    body.append(section_label(44, 50, "PROOF, NOT PROMISES", t, 14))
    body.append(f'<text x="{W-44}" y="50" text-anchor="end" class="m" font-size="12" fill="{t["faint"]}">published CVEs · all fixed upstream</text>')
    cols = [(52, "CVE ID"), (262, "TARGET"), (420, "VULNERABILITY CLASS"), (800, "FIXED IN"), (980, "STATUS")]
    for x, h in cols:
        body.append(f'<text x="{x}" y="{top-22}" class="m" font-size="11.5" fill="{t["muted"]}" letter-spacing="2">{h}</text>')
    body.append(f'<path d="M44 {top-10}H{W-44}" stroke="{t["line"]}"/>')
    # scanning bar
    body.append(
        f'<rect class="bar rm-hide" x="44" y="{top-8}" width="{W-88}" height="{rh}" fill="{t["acc"]}" opacity="0.08"/>'
    )
    span = rh * (len(CVES) - 1)
    css.append(f".bar{{animation:bar {CYC}s ease-in-out infinite}}@keyframes bar{{0%,8%{{transform:translateY(0)}}80%,100%{{transform:translateY({span}px)}}}}")
    for i, (cid, tgt, cls, fx) in enumerate(CVES):
        y = top + 18 + i * rh
        s = (0.4 + i * 0.75) / CYC * 100
        body.append(
            f'<g class="row{i}">'
            f'<text x="52" y="{y}" class="m" font-size="14" font-weight="700" fill="{t["acc"]}">{cid}</text>'
            f'<text x="262" y="{y}" class="s" font-size="15" font-weight="600" fill="{t["text"]}">{e(tgt)}</text>'
            f'<text x="420" y="{y}" class="m" font-size="13" fill="{t["text"]}">{e(cls)}</text>'
            f'<text x="800" y="{y}" class="m" font-size="13" fill="{t["muted"]}">{e(fx)}</text>'
            f'<rect x="980" y="{y-15}" width="96" height="22" rx="11" fill="none" stroke="{t["ok"]}"/>'
            f'<circle cx="995" cy="{y-4}" r="3.5" fill="{t["ok"]}"/>'
            f'<text x="1005" y="{y+0.5}" class="m" font-size="11.5" fill="{t["ok"]}">PATCHED</text></g>'
        )
        if i < len(CVES) - 1:
            body.append(f'<path d="M44 {y+22}H{W-44}" stroke="{t["line"]}" stroke-dasharray="2 5" opacity="0.8"/>')
        css.append(
            f".row{i}{{animation:row{i} {CYC}s ease-out infinite}}"
            f"@keyframes row{i}{{0%,{pct(s)}{{opacity:0;transform:translateX(-14px)}}{pct(s+4)},95%{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}"
        )
    body.append(f'<text x="52" y="{H-22}" class="m" font-size="11.5" fill="{t["muted"]}">every one is public and fixed upstream in the version shown</text>')
    return svg(W, H, "Proof, not promises: published CVEs",
               "Ledger of published CVEs, all patched: "
               + "; ".join(f"{a} {b}, {c}, fixed in {d}" for a, b, c, d in CVES) + ".",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- frameworks ticker
FRAMEWORKS = ["OWASP Top 10", "OWASP ASVS", "OWASP WSTG", "OWASP API Top 10", "OWASP LLM Top 10 (2026)",
              "OWASP Agentic Top 10", "OWASP Mobile Top 10", "OWASP MASVS / MASTG", "NIST", "NIST AI RMF",
              "CIS Benchmarks", "MITRE ATT&CK", "MITRE ATLAS", "PTES", "EU AI Act", "ISO/IEC 42001"]


def ticker(t, name):
    W, H = 1200, 64
    fs = 13
    css, body = [], [panel(W, H, t, "kg")]
    items, x = [], 0.0
    for f in FRAMEWORKS:
        wpx = len(f) * fs * CW
        items.append((x, f, wpx))
        x += wpx + 54
    setw = x
    body.append(f'<defs><clipPath id="kc"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16"/></clipPath>'
                f'<linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient>'
                f'<linearGradient id="fadeR" x1="1" x2="0"><stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg"]}" stop-opacity="0"/></linearGradient></defs>')
    row = []
    for rep in range(3):
        for (ix, f, wpx) in items:
            px = 24 + rep * setw + ix
            row.append(
                f'<text x="{px:.1f}" y="{H/2+4.5}" class="m" font-size="{fs}" fill="{t["text"]}" textLength="{wpx:.1f}" lengthAdjust="spacingAndGlyphs">{e(f)}</text>'
                f'<path d="M{px+wpx+27:.1f} {H/2-4}l4 4l-4 4l-4 -4z" fill="{t["acc"]}"/>'
            )
    body.append(f'<g clip-path="url(#kc)"><g class="tk">{"".join(row)}</g>'
                f'<rect x="1" y="1" width="120" height="{H-2}" fill="url(#fadeL)"/><rect x="{W-121}" y="1" width="120" height="{H-2}" fill="url(#fadeR)"/></g>')
    css.append(f".tk{{animation:tk {len(FRAMEWORKS)*2.6:.0f}s linear infinite}}@keyframes tk{{to{{transform:translateX(-{setw:.1f}px)}}}}")
    return svg(W, H, "Frameworks and standards",
               "Findings are mapped to: " + ", ".join(FRAMEWORKS) + ".", "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- footer
def footer(t, name):
    W, H = 1200, 230
    css, body = [], [panel(W, H, t, "fg"), corner_ticks(W, H, t)]
    # heartbeat trace
    pts = "M40 70H360l18 -34l20 68l18 -52l14 18H560l14 -22l16 40l14 -18H820l18 -34l20 68l18 -52l14 18H1160"
    body.append(f'<path d="{pts}" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    body.append(f'<path class="ekg" d="{pts}" fill="none" stroke="{t["acc"]}" stroke-width="2.5" stroke-linejoin="round" '
                f'stroke-dasharray="180 1400" stroke-dashoffset="0"/>')
    css.append(".ekg{animation:ekg 3.2s linear infinite}@keyframes ekg{from{stroke-dashoffset:180}to{stroke-dashoffset:-1400}}")
    body.append(f'<text x="{W/2-26}" y="138" text-anchor="end" class="m" font-size="26" font-weight="700" fill="{t["text"]}" letter-spacing="6">ASSUME BREACH</text>'
                f'<path d="M{W/2} 120l8 8l-8 8l-8 -8z" fill="{t["acc"]}"/>'
                f'<text x="{W/2+26}" y="138" text-anchor="start" class="m" font-size="26" font-weight="700" fill="{t["text"]}" letter-spacing="6">VERIFY EVERYTHING</text>')
    body.append(
        f'<circle cx="{W/2-196}" cy="181" r="5" fill="{t["ok"]}"/>'
        f'<circle class="fring rm-hide" cx="{W/2-196}" cy="181" r="5" fill="none" stroke="{t["ok"]}" opacity="0"/>'
        f'<text x="{W/2+8}" y="185.5" text-anchor="middle" class="m" font-size="12.5" fill="{t["muted"]}" letter-spacing="1.5">'
        f'DELHI, INDIA  ·  IST (UTC+5:30)  ·  #security_matters</text>'
    )
    css.append(f".fring{{transform-origin:{W/2-196}px 181px;animation:ring 2s ease-out infinite}}"
               "@keyframes ring{0%{opacity:.9;transform:scale(1)}100%{opacity:0;transform:scale(3.2)}}")
    return svg(W, H, "Assume breach. Verify everything.",
               "Footer with a heartbeat trace: ASSUME BREACH · VERIFY EVERYTHING. Delhi, India, IST (UTC+5:30). #security_matters",
               "".join(body), "".join(css), t)


# --------------------------------------------------------------------------- divider
def divider(t, name):
    W, H = 1200, 18
    body = (f'<defs><linearGradient id="dv" x1="0" x2="1"><stop offset="0" stop-color="{t["acc"]}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{t["acc2"]}"/><stop offset="1" stop-color="{t["acc"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="M0 9H{W}" stroke="{t["line"]}"/>'
            f'<rect class="dv rm-hide" x="-240" y="8" width="240" height="2" fill="url(#dv)"/>'
            f'<path d="M{W/2-5} 9l5 -5l5 5l-5 5z" fill="{t["acc"]}"/>')
    css = ".dv{animation:dv 4.5s ease-in-out infinite}@keyframes dv{from{transform:translateX(0)}to{transform:translateX(1440px)}}"
    return svg(W, H, "divider", "Section divider", body, css, t)


ASSETS = {"hero": hero, "stats": stats, "services": surface, "ai-redteam": ai, "engagement": chain,
          "proof": proof, "frameworks": ticker, "footer": footer, "divider": divider}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, fn in ASSETS.items():
        for theme, t in THEMES.items():
            path = os.path.join(OUT, f"{name}-{theme}.svg")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(fn(t, name))
            print(f"{os.path.getsize(path)/1024:6.1f} KB  {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
