"""Generate the profile README images in the portfolio site's cyberpunk style.

Usage: python make_images.py FONT_DIR OUT_DIR
Fonts are subset per image and embedded as WOFF2. Subsets are renamed (IBM Plex has the
Reserved Font Name "Plex", so a modified copy must not carry it).
"""
import base64, io, sys
from html import escape
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.varLib.instancer import instantiateVariableFont

FONT_DIR, OUT = sys.argv[1], sys.argv[2]
NIGHT, PANEL, MAGENTA, CYAN, AMBER, TEXT, DIM = "#0A0716", "#150D2B", "#FF2E88", "#00F0FF", "#FF9A3D", "#ECE8F7", "#ADA5CB"
LINE = "rgba(0,240,255,0.22)"
W = 830

plex = instantiateVariableFont(TTFont(f"{FONT_DIR}/IBMPlexSans.ttf"), {"wght": 400, "wdth": 100})
FONTS = {
    "pd-bold": (TTFont(f"{FONT_DIR}/ChakraPetch-Bold.ttf"), "Profile Display Bold", 700),
    "pd-semi": (TTFont(f"{FONT_DIR}/ChakraPetch-SemiBold.ttf"), "Profile Display", 600),
    "pt": (plex, "Profile Text", 400),
}


def width(key, text, size):
    f = FONTS[key][0]
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text) * size / upm


def font_face(key, chars):
    src, name, weight = FONTS[key]
    buf = io.BytesIO(); src.save(buf); buf.seek(0)
    f = TTFont(buf)
    opts = Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "liga"]; opts.name_IDs = []
    opts.drop_tables += ["DSIG"]
    s = Subsetter(opts); s.populate(text="".join(sorted(set(chars))) + " "); s.subset(f)
    from fontTools.ttLib.tables._n_a_m_e import table__n_a_m_e
    nm = table__n_a_m_e(); nm.names = []
    for nid, val in ((1, name), (2, "Regular"), (4, name), (6, name.replace(" ", ""))):
        nm.setName(val, nid, 3, 1, 0x409)
    f["name"] = nm
    f.flavor = "woff2"
    out = io.BytesIO(); f.save(out)
    b64 = base64.b64encode(out.getvalue()).decode()
    return f"@font-face{{font-family:'{key}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label, self.body, self.css, self.used = w, h, label, [], [], {}

    def text(self, x, y, s, key, size, fill, extra=""):
        self.used.setdefault(key, set()).update(s)
        fam = {"pd-bold": "'pd-bold'", "pd-semi": "'pd-semi'", "pt": "'pt'"}[key]
        self.body.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam},sans-serif" font-size="{size}" '
                         f'font-weight="{FONTS[key][2]}" fill="{fill}" {extra}>{escape(s)}</text>')

    def raw(self, s):
        self.body.append(s)

    def save(self, name):
        faces = "".join(font_face(k, v) for k, v in self.used.items())
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
               f'role="img" aria-label="{escape(self.label)}">\n<title>{escape(self.label)}</title>\n'
               f'<style>{faces}\n{"".join(self.css)}\n'
               '@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>\n'
               + "\n".join(self.body) + "\n</svg>\n")
        open(f"{OUT}/{name}", "w").write(doc)
        print(f"{name}: {len(doc)//1024} KB")


def cut_path(x, y, w, h, c):
    return f"M{x},{y} H{x+w-c} L{x+w},{y+c} V{y+h} H{x+c} L{x},{y+h-c} Z"


def panel(svg, h, featured=False, glows=True):
    svg.raw('<defs>'
            f'<radialGradient id="gm" cx="0.12" cy="0" r="0.75"><stop offset="0" stop-color="{MAGENTA}" stop-opacity="0.26"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="gc" cx="0.95" cy="1" r="0.7"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.16"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
            '<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity="0.035"/></pattern>'
            f'<clipPath id="shape"><path d="{cut_path(0, 0, svg.w, h, 22)}"/></clipPath>'
            '</defs>')
    svg.raw(f'<g clip-path="url(#shape)"><rect width="{svg.w}" height="{h}" fill="{NIGHT if glows else PANEL}"/>')
    if glows:
        svg.raw(f'<rect width="{svg.w}" height="{h}" fill="url(#gm)"/><rect width="{svg.w}" height="{h}" fill="url(#gc)"/>')
    if featured:
        svg.raw(f'<rect width="3" height="{h}" fill="{MAGENTA}"/>')
    svg.raw(f'<rect width="{svg.w}" height="{h}" fill="url(#scan)"/>')
    svg._close_panel = h


def end_panel(svg):
    h = svg._close_panel
    svg.raw('</g>')
    svg.raw(f'<path d="{cut_path(0.5, 0.5, svg.w-1, h-1, 22)}" fill="none" stroke="{CYAN}" stroke-opacity="0.22"/>')
    svg.raw(f'<rect x="34" y="0" width="64" height="3" fill="{AMBER}"/>')


# ---------------------------------------------------------------- header
H = 262
s = Svg(W, H, "Ilham Mahmudov. I build Odoo modules and Android apps. Open to work as an Odoo or Python developer.")
panel(s, H)
s.raw(f'<defs><linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
      f'<stop offset="0.5" stop-color="{CYAN}" stop-opacity="0.07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient></defs>')
s.raw(f'<g clip-path="url(#shape)"><rect class="scanbar" x="0" y="-60" width="{W}" height="56" fill="url(#bar)"/></g>')
s.raw(f'<rect class="pulse" x="40" y="47" width="9" height="9" fill="{CYAN}"/>')
s.text(58, 56, "Open to work as an Odoo or Python developer", "pt", 15, DIM)
name, ny, nsize = "Ilham Mahmudov", 152, 86
s.raw('<g class="name">'); s.text(36, ny, name, "pd-bold", nsize, "#fff"); s.raw('</g>')
SA = [(0.08, 0.78, -11), (0.46, 0.36, 14), (0.72, 0.12, -7), (0.22, 0.60, 10), (0.60, 0.26, -15), (0.00, 0.80, 6)]
SB = [(0.64, 0.20, 13), (0.14, 0.70, -10), (0.80, 0.04, 7), (0.34, 0.50, -14), (0.52, 0.34, 8), (0.40, 0.44, -6)]
_f = FONTS["pd-bold"][0]
_cap = (getattr(_f["OS/2"], "sCapHeight", 0) or 700) / _f["head"].unitsPerEm
gtop, gh = ny - _cap * nsize - 3, _cap * nsize + 6   # glyph band: cap top to just under the baseline
s.used.setdefault("pd-bold", set()).update(name)
s.raw(f'<defs><text id="nm" x="36" y="{ny}" font-family="\'pd-bold\',sans-serif" font-size="{nsize}" font-weight="700">{escape(name)}</text>')
for c, frames in (("a", SA), ("b", SB)):
    for i, (t, b, dx) in enumerate(frames):
        y0 = gtop + t * gh; h = max((1 - t - b) * gh, 9)
        s.raw(f'<clipPath id="c{c}{i}" clipPathUnits="userSpaceOnUse"><rect x="0" y="{y0:.1f}" width="{W}" height="{h:.1f}"/></clipPath>')
s.raw('</defs>')
for c, frames, col in (("a", SA, MAGENTA), ("b", SB, CYAN)):
    for i, (t, b, dx) in enumerate(frames):
        s.raw(f'<g class="g f{i}" clip-path="url(#c{c}{i})"><use href="#nm" fill="{col}" transform="translate({dx} 0)"/></g>')
s.text(40, 204, "I build Odoo modules and Android apps.", "pd-semi", 27, CYAN)
s.text(40, 234, "Odoo 19 & Python developer. Native Android TV apps with Kotlin and Compose.", "pt", 15, DIM)
end_panel(s)

# 8s cycle: a burst of six slice frames after load, then quiet. Only opacity animates, which every browser runs in images.
STEP = 1.4  # percent of the cycle per frame (about 0.11 s)
frames_css = "".join(
    f"@keyframes f{i}{{0%{{opacity:0}}{i*STEP:.1f}%{{opacity:.9}}{(i+1)*STEP:.1f}%,100%{{opacity:0}}}}"
    f".f{i}{{animation:f{i} 8s steps(1) .4s infinite}}" for i in range(6))
s.css.append(
    ".g{opacity:0;mix-blend-mode:screen}" + frames_css +
    ".name{animation:jit 8s steps(1) .4s infinite}"
    "@keyframes jit{0%{transform:translate(-2px,1px)}2.8%{transform:translate(2px,-1px)}5.6%{transform:translate(-1px,0)}8.4%,100%{transform:none}}"
    ".pulse{animation:pulse 2s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}"
    f".scanbar{{animation:scan 7s linear infinite}}@keyframes scan{{to{{transform:translateY({H+70}px)}}}}"
)
s.save("header.svg")

# ---------------------------------------------------------------- buttons
def button(fname, label, primary):
    size, padx, h, c = 16, 22, 44, 10
    w = round(width("pd-semi", label, size) + 2 * padx)
    b = Svg(w, h, label)
    fill, stroke, col = (MAGENTA, MAGENTA, "#fff") if primary else (NIGHT, CYAN, TEXT)
    b.raw(f'<path d="{cut_path(0.5, 0.5, w-1, h-1, c)}" fill="{fill}" stroke="{stroke}" stroke-opacity="{1 if primary else 0.55}"/>')
    b.text(w / 2, 28.5, label, "pd-semi", size, col, 'text-anchor="middle"')
    b.save(fname)

button("btn-portfolio.svg", "Portfolio", True)
button("btn-linkedin.svg", "LinkedIn", False)
button("btn-email.svg", "Email", False)

# ---------------------------------------------------------------- skills
GROUPS = [
    ("Odoo & backend", ["Python", "Odoo 19 ORM", "Security & record rules", "QWeb reports", "Accounting integration", "PostgreSQL", "Automated tests"]),
    ("Frontend", ["Odoo views", "OWL", "JavaScript", "HTML & CSS"]),
    ("Android", ["Kotlin", "Jetpack Compose", "Compose for TV", "DataStore", "Gradle"]),
    ("Tools", ["Git", "Linux", "PyCharm", "Android Studio", "AI coding agents"]),
]

def flow(items, maxw, size):
    """Lay items out on lines joined by ' / ', returns list of lists of items."""
    lines, cur, cw, sep = [], [], 0, width("pt", " / ", size)
    for it in items:
        iw = width("pt", it, size)
        if cur and cw + sep + iw > maxw:
            lines.append(cur); cur, cw = [], 0
        cw += (sep if cur else 0) + iw; cur.append(it)
    lines.append(cur)
    return lines

def stack_line(svg, x, y, items, size, col=TEXT):
    for i, it in enumerate(items):
        if i:
            sp = width("pt", " ", size)
            svg.text(x + sp, y, "/", "pt", size, MAGENTA); x += width("pt", " / ", size)
        svg.text(x, y, it, "pt", size, col); x += width("pt", it, size)

colw, size = (W - 36 * 2 - 40) / 2, 15
layout = [(g, flow(items, colw, size)) for g, items in GROUPS]
rowh = [max(len(layout[i][1]), len(layout[i + 1][1])) for i in (0, 2)]
H = 34 + sum(30 + r * 24 + 26 for r in rowh) + 6
s = Svg(W, H, "Skills. " + " ".join(f"{g}: {', '.join(i)}." for g, i in GROUPS))
panel(s, H, glows=False)
y = 34
for r, base in zip(rowh, (0, 2)):
    for col in (0, 1):
        g, lines = layout[base + col]
        x = 36 + col * (colw + 40)
        s.text(x, y + 18, g, "pd-semi", 19, "#fff")
        for li, items in enumerate(lines):
            stack_line(s, x, y + 46 + li * 24, items, size, DIM)
    y += 30 + r * 24 + 26
end_panel(s)
s.save("skills.svg")

# ---------------------------------------------------------------- project card
desc = ("A clean, ad-free home screen for Google TV. Apps are sorted by how often you use them, "
        "with four themes (Clean, Cyberpunk, Pixel World, I fruit) and full remote-control navigation. "
        "No internet permission and no analytics.")
words, lines, cur = desc.split(), [], ""
for wd in words:
    t = (cur + " " + wd).strip()
    if width("pt", t, 16) > W - 80 and cur:
        lines.append(cur); cur = wd
    else:
        cur = t
lines.append(cur)
H = 136 + len(lines) * 25 + 14 + 34 + 30
s = Svg(W, H, "Featured project: tv-launcher. " + desc + " Built with Kotlin, Jetpack Compose for TV and DataStore.")
panel(s, H, featured=True, glows=False)
tag = "Featured"; tw = width("pd-semi", tag, 13) + 20
s.raw(f'<rect x="{W-40-tw:.1f}" y="36" width="{tw:.1f}" height="24" fill="none" stroke="{AMBER}"/>')
s.text(W - 40 - tw / 2, 53, tag, "pd-semi", 13, AMBER, 'text-anchor="middle"')
s.text(38, 70, "tv-launcher", "pd-bold", 32, "#fff")
s.text(38, 98, "Android TV launcher", "pd-semi", 17, CYAN)
for i, ln in enumerate(lines):
    s.text(38, 136 + i * 25, ln, "pt", 16, TEXT)
yb = 136 + len(lines) * 25 + 14
stack_line(s, 38, yb, ["Kotlin", "Jetpack Compose for TV", "DataStore"], 15, DIM)
s.text(38, yb + 34, "View source on GitHub", "pd-semi", 16, CYAN)
end_panel(s)
s.save("project-tv-launcher.svg")

# ---------------------------------------------------------------- footer
H = 64
s = Svg(W, H, "ilham, ilhamahmudov.github.io")
s.raw(f'<defs><linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0.2"/></linearGradient></defs>')
s.raw(f'<rect x="0" y="8" width="{W}" height="2" fill="url(#rule)"/>')
s.text(0, 46, "ilham", "pd-bold", 22, TEXT)
s.text(width("pd-bold", "ilham", 22) + 1, 46, "_", "pd-bold", 22, MAGENTA, 'class="caret"')
s.text(W, 45, "ilhamahmudov.github.io", "pt", 15, DIM, 'text-anchor="end"')
s.css.append(".caret{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}")
s.save("footer.svg")
