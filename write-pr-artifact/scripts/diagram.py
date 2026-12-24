"""SVG primitives for a PR guide's diagrams: diagram-design's layout rules in the page's GitHub colours.

Every colour is a CSS variable of assets/page.html, so a figure follows the reader's light or dark theme. A label with
Chinese in it switches to 12px sans, as diagram-design asks. Build a figure by calling the methods of one Diagram and
return `svg()`; example/figures.py shows five."""

import html
import json
import math
import pathlib
import unicodedata

SANS = "'Geist','Noto Sans TC','PingFang TC','Microsoft JhengHei',system-ui,sans-serif"
MONO = "'Geist Mono',ui-monospace,SFMono-Regular,Menlo,monospace"
PAPER, INK, MUTED, SOFT, ACC, TINT, RULE, WASH = (
    "var(--bg)", "var(--ink)", "var(--muted)", "var(--muted)", "var(--acc)", "var(--acc-bg)", "var(--line)",
    "var(--panel)",
)
W = 960


def wide(c):
    return unicodedata.east_asian_width(c) in "WF"


def han(s):
    return any(wide(c) for c in s)


def width(s, size, factor, spacing=0.0):
    return sum(size * (1.0 if wide(c) else factor) + size * spacing for c in s)


def up4(n):
    return int(math.ceil(n / 4.0) * 4)


def esc(s):
    return html.escape(s, quote=False)


class Diagram:
    def __init__(self, slug, labels, height):
        """`labels` holds `<slug>.title`, `<slug>.desc` and `legend`; `height` is the viewBox height, legend included."""
        self.slug, self.t, self.h = slug, labels, height
        self.zones, self.lines, self.masks, self.nodes, self.top = [], [], [], [], []

    # text roles -------------------------------------------------------------------------------------------------
    def name(self, x, y, s, anchor="middle", fill=INK, size=12):
        return f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size}" font-weight="600" font-family="{SANS}" text-anchor="{anchor}">{esc(s)}</text>'

    def sub(self, x, y, s, anchor="middle"):
        if han(s):
            return f'<text x="{x:g}" y="{y + 2:g}" fill="{MUTED}" font-size="12" font-weight="500" font-family="{SANS}" text-anchor="{anchor}">{esc(s)}</text>'
        return f'<text x="{x}" y="{y}" fill="{MUTED}" font-size="9" font-family="{MONO}" text-anchor="{anchor}">{esc(s)}</text>'

    def small(self, x, y, s, anchor="start", fill=SOFT, spacing=0.06, size=8):
        """An arrow label, eyebrow or legend text: mono caps, or 12px sans for Chinese."""
        if han(s):
            return f'<text x="{x:g}" y="{y + 2:g}" fill="{fill}" font-size="12" font-weight="500" font-family="{SANS}" text-anchor="{anchor}">{esc(s)}</text>'
        return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-family="{MONO}" text-anchor="{anchor}" letter-spacing="{spacing}em">{esc(s)}</text>'

    def small_width(self, s, spacing=0.06, size=8):
        return width(s, 12, 0.60) if han(s) else width(s, size, 0.62, spacing)

    # primitives -------------------------------------------------------------------------------------------------
    def label(self, cx, cy, s, fill=SOFT):
        """A masked arrow label centred on (cx, cy)."""
        tall = 16 if han(s) else 12
        w = up4(self.small_width(s) + 8)
        x = cx - w / 2
        self.masks.append(f'<rect x="{x:g}" y="{cy - tall / 2:g}" width="{w}" height="{tall}" rx="2" fill="{PAPER}"/>')
        self.masks.append(self.small(cx, cy + 3, s, "middle", fill))
        return w

    def above(self, cx, y, s, fill=SOFT):
        tall = 16 if han(s) else 12
        self.label(cx, y - 6 - tall / 2, s, fill)

    def beside(self, x, cy, s, fill=SOFT, side=1):
        w = up4(self.small_width(s) + 8)
        self.label(x + side * (8 + w / 2), cy, s, fill)

    def line(self, d, kind="muted", dash=False, marker="arrow", width_=1.2):
        stroke = {"muted": MUTED, "accent": ACC}[kind]
        mk = {"arrow": "arrow", "open": "arrow-open"}[marker] + ("-accent" if kind == "accent" and marker == "arrow" else "")
        dashed = ' stroke-dasharray="5,4"' if dash else ""
        self.lines.append(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width_}"{dashed} marker-end="url(#{self.slug}-{mk})"/>'
        )

    def tag(self, x, y, s, stroke):
        if han(s):
            w = up4(width(s, 12, 0.60) + 8)
            return (
                f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="2" fill="{PAPER}" stroke="{stroke}" stroke-width="0.8"/>'
                f'<text x="{x + w / 2:g}" y="{y + 12}" fill="{stroke}" font-size="12" font-weight="500" font-family="{SANS}" text-anchor="middle">{esc(s)}</text>'
            )
        w = up4(width(s, 7, 0.62, 0.08) + 8)
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="12" rx="2" fill="{PAPER}" stroke="{stroke}" stroke-width="0.8"/>'
            f'<text x="{x + w / 2:g}" y="{y + 9}" fill="{stroke}" font-size="7" font-family="{MONO}" text-anchor="middle" letter-spacing="0.08em">{esc(s)}</text>'
        )

    def node(self, x, y, w, h, name, subs=(), kind="plain", tag=None, rx=6, into=None):
        out = self.nodes if into is None else into
        fill, stroke, extra = PAPER, INK, ""
        if kind == "focal":
            fill, stroke = TINT, ACC
        if kind == "ext":
            stroke, extra = MUTED, ' stroke-dasharray="5,4"'
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{PAPER}"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1"{extra}/>')
        cx, cy = x + w / 2, y + h / 2
        shift = (8 if han(tag) else 4) if tag else 0
        if tag:
            out.append(self.tag(x + 8, y + 6, tag, ACC if kind == "focal" else MUTED))
        top = cy + 4 - 8 * len(subs) + shift
        out.append(self.name(cx, top, name))
        for i, s in enumerate(subs):
            out.append(self.sub(cx, top + 15 + 14 * i, s))

    def zone(self, x, y, w, h, label):
        """A labelled region behind a group of nodes, such as one system or one menu."""
        self.zones.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{WASH}" stroke="{RULE}" stroke-width="0.8"/>')
        self.zones.append(self.small(x + 16, y + 20, label, spacing=0.14, fill=MUTED))

    def diamond(self, cx, cy, hw, hh, name, kind="plain"):
        fill, stroke = (TINT, ACC) if kind == "focal" else (PAPER, INK)
        pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
        self.nodes.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
        self.nodes.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
        self.nodes.append(self.name(cx, cy + 4, name))

    def legend(self, items):
        y = self.h - 28
        out = [f'<line x1="24" y1="{y - 12}" x2="{W - 24}" y2="{y - 12}" stroke="{RULE}" stroke-width="0.8"/>']
        out.append(self.small(24, y + 7, self.t["legend"], spacing=0.14, fill=MUTED))
        x = 24 + up4(self.small_width(self.t["legend"], 0.14)) + 24
        for kind, text in items:
            if kind in ("focal", "plain", "ext"):
                fill, stroke = (TINT, ACC) if kind == "focal" else (PAPER, INK if kind == "plain" else MUTED)
                dash = ' stroke-dasharray="3,2"' if kind == "ext" else ""
                out.append(f'<rect x="{x}" y="{y - 2}" width="16" height="12" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>')
            elif kind == "tag":
                out.append(f'<rect x="{x}" y="{y - 1}" width="16" height="10" rx="2" fill="{PAPER}" stroke="{MUTED}" stroke-width="0.8"/>')
            elif kind == "oval":
                out.append(f'<rect x="{x}" y="{y - 2}" width="16" height="12" rx="6" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
            elif kind == "diamond":
                out.append(f'<polygon points="{x + 8},{y - 4} {x + 16},{y + 4} {x + 8},{y + 12} {x},{y + 4}" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
            else:
                stroke = ACC if "accent" in kind else MUTED
                dash = ' stroke-dasharray="4,3"' if "dash" in kind else ""
                mk = "arrow-open" if "open" in kind else ("arrow-accent" if "accent" in kind else "arrow")
                out.append(f'<path d="M{x},{y + 4} H{x + 22}" fill="none" stroke="{stroke}" stroke-width="1.2"{dash} marker-end="url(#{self.slug}-{mk})"/>')
                x += 8
            out.append(self.small(x + 24, y + 7, text, fill=MUTED, spacing=0.04))
            x += 24 + up4(self.small_width(text, 0.04)) + 28
        assert x - 28 <= W - 24, (self.slug, "legend too wide", x)
        self.top += out

    def svg(self):
        s, t = self.slug, self.t
        defs = (
            f'<marker id="{s}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>'
            f'<marker id="{s}-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACC}"/></marker>'
            f'<marker id="{s}-arrow-open" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polyline points="0 0, 8 3, 0 6" fill="none" stroke="{MUTED}" stroke-width="1.2"/></marker>'
        )
        body = "\n  ".join(self.zones + self.lines + self.masks + self.nodes + self.top)
        return (
            f'<div class="diagram-container"><svg viewBox="0 0 {W} {self.h}" role="img" aria-labelledby="{s}-title {s}-desc">\n'
            f'  <title id="{s}-title">{esc(t[s + ".title"])}</title>\n  <desc id="{s}-desc">{esc(t[s + ".desc"])}</desc>\n'
            f"  <defs>{defs}</defs>\n"
            f'  <rect width="100%" height="100%" fill="{PAPER}"/>\n  {body}\n</svg></div>'
        )


def wrap(s, size, limit):
    """Greedy wrap: by word for Latin, by character for Chinese."""
    tokens, cur = [], ""
    for c in s:
        if wide(c):
            if cur:
                tokens.append(cur)
                cur = ""
            tokens.append(c)
        elif c == " ":
            if cur:
                tokens.append(cur)
            tokens.append(" ")
            cur = ""
        else:
            cur += c
    if cur:
        tokens.append(cur)
    lines, line = [], ""
    for tok in tokens:
        if width((line + tok).strip(), size, 0.60) > limit and line.strip() and tok not in '。，、；：）」':
            lines.append(line.strip())
            line = "" if tok == " " else tok
        else:
            line += tok
    if line.strip():
        lines.append(line.strip())
    return lines
