"""Building blocks for the slides: every table is written once and used twice,
on the 1920x1080 canvas and in the plain text version for reading mode and screen readers."""
import base64
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parent


def slide(sid, title, canvas, say, tone="", h2=True, **data):
    """One slide. `title` is the claim: it is the heading on the canvas and in the text version."""
    attrs = "".join(f' data-{k}="{v}"' for k, v in data.items())
    head = f"<h2>{title}</h2>\n" if h2 else ""
    plain = re.sub(r"<[^>]+>", "", title)
    return (f'<section class="slide {tone}" id="{sid}" data-title="{plain}"{attrs}>\n<div class="canvas">\n{head}{canvas}\n</div>\n'
            f'<div class="say">{say}</div>\n</section>')


def _clean(cell):
    """Drops step and styling attributes for the text version."""
    cell = re.sub(r'<span class="hw"[^>]*data-t="([^"]*)"[^>]*></span>', r"\1", cell)
    cell = re.sub(r'\s(?:class|data-\w+|style)="[^"]*"', "", cell)
    return re.sub(r"</?span>", "", cell)


def _cells(row, tag, first=None):
    out = []
    for i, c in enumerate(row):
        attr = ""
        if isinstance(c, tuple):
            c, attr = c[0], f' class="{c[1]}"' + (f' data-h="{c[2]}"' if len(c) > 2 else "")
        t = "th" if (first and i == 0) else tag
        scope = ' scope="row"' if t == "th" and tag == "td" else (' scope="col"' if t == "th" else "")
        out.append(f"<{t}{scope}{attr}>{c}</{t}>")
    return "".join(out)


def table(head, rows, cls="", widths=None, rowattr=None, first=True):
    """Table on the canvas. A cell may be (text, class) or (text, class, highlight step)."""
    cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>" if widths else ""
    body = "".join(f"<tr{(rowattr or {}).get(i, '')}>{_cells(r, 'td', first)}</tr>" for i, r in enumerate(rows))
    return f'<table class="tb {cls}">{cols}<thead><tr>{_cells(head, "th")}</tr></thead><tbody>{body}</tbody></table>'


def table_say(caption, head, rows, first=True):
    strip = lambda r: [_clean(c[0] if isinstance(c, tuple) else c) for c in r]
    body = "".join(f"<tr>{_cells(strip(r), 'td', first)}</tr>" for r in rows)
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="{caption}"><table><caption>{caption}</caption>'
            f'<thead><tr>{_cells(strip(head), "th")}</tr></thead><tbody>{body}</tbody></table></div>')


def app(name, files, ask, answer="", art_head="", art="", cw="560px", one=False, box=False):
    """A reconstruction of the Claude window. The texts inside come from the recorded runs."""
    chips = "".join(f'<span class="file"><bdi>{f}</bdi></span>' for f in files)
    chips = f'<div class="files">{chips}</div>' if files else ""
    ans = f'<div class="ab">{answer}</div>' if answer else ""
    side = f'<div class="art">{f"<p class=ah>{art_head}</p>" if art_head else ""}{art}</div>' if art else ""
    comp = '<div class="cmp" aria-hidden="true"><span>+</span><i></i></div>' if box else ""
    return (f'<div class="app{" one" if one else ""}" style="--cw:{cw}"><div class="bar"><b><bdi>Claude</bdi></b><span>{name}</span><span class="rec">שחזור</span></div>'
            f'<div class="chat"><div class="ub">{chips}<p>{ask}</p></div>{ans}{comp}</div>{side}</div>')


def app_say(files, ask, answer=""):
    f = f"<p><b>קבצים מצורפים:</b> {', '.join(files)}.</p>" if files else ""
    return f"{f}<p><b>הבקשה:</b> {ask}</p>" + (f"<p><b>מתוך התשובה:</b></p>{answer}" if answer else "")


def end(text, small="", s=None):
    """The closing line of a slide."""
    return f'<p class="end"{f" data-s={s}" if s else ""}>{text}{f"<small>{small}</small>" if small else ""}</p>'


def tip(n, text, small="", s=None):
    """A numbered tip on a yellow note. The twelve tips are collected again on the board near the end."""
    return (f'<div class="tip"{f' data-s="{s}" data-o="80"' if s else ""}><b class="tn"><small>טיפ</small>{n}</b>'
            f'<p>{text}{f"<small>{small}</small>" if small else ""}</p></div>')


def src(text):
    return f'<p class="src">{text}</p>'


def img(name, alt):
    b = base64.b64encode((SRC / "img" / name).read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b}" alt="{alt}">'


# ---- the hand tools. The drawing itself is done in hand.js and deck.js, at the size of the text ----
_o = lambda o: f' data-o="{o}"' if o is not None else ""


def hw(text, k, z=44, c="red", o=None, tool="marker"):
    """Handwriting in the line of the text. k: the click that writes it, -1: already there."""
    return f'<span class="hw" data-w="{k}" data-t="{text}" data-z="{z}" data-c="{c}" data-tool="{tool}"{_o(o)}></span>'


def hwg(text, k, x, y, z=40, c="red", a="start", o=None, tool="marker"):
    """Handwriting inside a drawing, at x, y (base line)."""
    return f'<g data-w="{k}" data-t="{text}" data-z="{z}" data-c="{c}" data-x="{x}" data-y="{y}" data-a="{a}" data-tool="{tool}"{_o(o)}></g>'


def path(d, k, c="#12141A", w=5, o=None, tool="pencil", v=None, ruler=False, extra=""):
    """A line drawn by hand."""
    return (f'<path d="{d}" data-p="{k}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" data-tool="{tool}"{_o(o)}'
            f'{f' data-v="{v}"' if v else ""}{" data-ruler" if ruler else ""} {extra}/>')


def bar(x, y, w, h, k, o, fill="#FFDD2E", sides="full"):
    """A bar the way a lecturer draws it: coloured with a marker, then outlined with a pencil."""
    n, s = max(2, round(h / 19)), 22
    pts = []
    for i in range(n):
        yy = y + 11 + (h - 22) * i / (n - 1)
        row = [(x + 12, yy), (x + w - 12, yy)]
        pts += row if i % 2 == 0 else row[::-1]
    z = "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in pts)
    line = {"full": f"M{x} {y + h}V{y}H{x + w}V{y + h}", "top": f"M{x} {y + h}V{y}H{x + w}V{y + h}", "low": f"M{x} {y}V{y + h}M{x + w} {y}V{y + h}"}[sides]
    return path(z, k, fill, s, o, "hl" if fill == "#FFDD2E" else "marker", 5) + path(line, k, "#12141A", 5, o + .1, "pencil", 2.2)


def ring(text, k, o=None, c=None):
    return f'<span class="rg" data-ring="{k}"{_o(o)}{f' data-c="{c}"' if c else ""}>{text}</span>'


def strike(text, k, o=None):
    return f'<span class="sk" data-strike="{k}"{_o(o)}>{text}</span>'


def mark(text, k, o=None):
    """Highlighter behind the text."""
    return f'<span class="hlt" data-hl="{k}"{_o(o)}>{text}</span>'


def lens(text, k):
    return f'<span data-lens="{k}">{text}</span>'


def drop(text, k, r=7, cls="", o=None):
    """Struck out and then falls off the slide."""
    return f'<span class="dr {cls}" data-strike="{k}" data-drop="{k}"{_o(o)} style="--r:{r}deg">{text}</span>'


def show(text, k, o, tag="span", cls="", style=""):
    """Appears inside a click, after the tools have done what comes before it."""
    return f'<{tag} class="{cls}" data-s="{k}" data-o="{o}"{f' style="{style}"' if style else ""}>{text}</{tag}>'


WIG = ('<path class="wg" d="M206 6C96 -14 34 40 40 118C44 172 20 196 26 236C52 262 92 252 104 222C84 170 92 104 122 72C170 78 226 66 262 46C304 60 326 110 322 168C318 214 330 246 356 258C392 262 408 226 392 192C376 156 392 118 380 78C360 20 280 -10 206 6Z"/>'
       '<path class="l" style="stroke-width:9" d="M74 130Q60 -6 210 -8Q360 -6 346 130"/><rect class="hp" x="54" y="112" width="36" height="62" rx="16"/><rect class="hp" x="330" y="112" width="36" height="62" rx="16"/><path class="l" style="stroke-width:8" d="M72 174Q84 214 150 206"/>')


def bust(face="smile", wig=False, h=200, cls=""):
    """Only the head and the shoulders, for a corner of a slide."""
    s = worker(face, "", h).replace('viewBox="0 0 420 620"', 'viewBox="0 -16 420 400"').replace('class="wk"', f'class="wk {cls}"')
    s = re.sub(r'<rect class="bd".*?</text>', "", s)
    return s.replace("</svg>", WIG + "</svg>") if wig else s


def worker(face="dots", badge="?", h=620):
    """The worker nobody hired: the head is a chat bubble, the badge is blank until the end."""
    faces = {"dots": '<circle class="dot" cx="165" cy="108" r="13"/><circle class="dot" cx="210" cy="108" r="13"/><circle class="dot" cx="255" cy="108" r="13"/>',
             "smug": '<circle class="dot" cx="176" cy="98" r="12"/><circle class="dot" cx="244" cy="98" r="12"/><path class="l" style="stroke-width:9" d="M222 70Q246 54 268 68"/><path class="l" d="M178 134Q222 148 256 122"/>',
             "smile": '<circle class="dot" cx="176" cy="92" r="12"/><circle class="dot" cx="244" cy="92" r="12"/><path class="l" d="M168 124Q210 160 252 124"/>'}
    return (f'<svg class="wk" viewBox="0 0 420 620" height="{h}" aria-hidden="true">'
            '<path class="l" d="M112 26H308Q352 26 352 70V146Q352 190 308 190H214L168 232V190H112Q68 190 68 146V70Q68 26 112 26Z"/>'
            f'{faces[face]}'
            '<path class="l" d="M36 614V402Q36 300 138 282L210 338L282 282Q384 300 384 402V614"/>'
            '<path class="l" d="M110 470V614M310 470V614"/>'
            '<path class="l" style="stroke-width:7" d="M158 292L204 432M262 292L216 432"/>'
            '<rect class="bd" x="150" y="430" width="120" height="146" rx="12"/>'
            f'<text x="210" y="{530 if len(badge) == 1 else 518}" font-size="{84 if len(badge) == 1 else 38}">{badge}</text></svg>')


def columns(vals, labels, w=800, h=500, hot=(), ymax=None, step=None, show=(), limits=(), fat=.62, move=None):
    """Column chart: one series, one hue, the columns the slide is about in yellow with an ink edge."""
    top, bottom, left, right = 60, 60, 78, 30
    ph, pw = h - top - bottom, w - left - right
    ymax = ymax or max(vals)
    y = lambda v: top + ph * (1 - v / ymax)
    out = []
    for g in range(0, ymax + 1, step):
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{"#12141A" if g == 0 else "#C9CEDA"}" stroke-width="{3 if g == 0 else 1.5}"/>'
                   f'<text x="{left - 14}" y="{y(g) + 9:.1f}" font-size="27" text-anchor="end" fill="#4A5160" style="fill:#4A5160">{g}</text>')
    band = pw / len(vals)
    bw = band * fat
    for i, v in enumerate(vals):
        x = left + band * i + (band - bw) / 2
        hh = ph * v / ymax
        if v:
            fill = 'fill="#FFDD2E" stroke="#12141A" stroke-width="4"' if i in hot else 'fill="#1E3FE0"'
            r = min(5, hh)
            out.append(f'<path d="M{x:.1f} {y(0):.1f}V{y(v) + r:.1f}q0-{r} {r}-{r}h{bw - 2 * r:.1f}q{r} 0 {r} {r}V{y(0):.1f}Z" class="bar" style="--i:{i}" {fill}/>')
        if i in show:
            at, side, size = (x + bw - 2, "end", 46) if i in hot else (x + bw / 2, "middle", 30)
            out.append(f'<text x="{at:.1f}" y="{y(v) - 14:.1f}" font-size="{size}" font-weight="700" text-anchor="{side}" class="bn">{v}</text>')
    for i, l in labels:
        out.append(f'<text x="{left + band * i:.1f}" y="{y(0) + 42:.1f}" font-size="27" text-anchor="middle">{l}</text>'
                   f'<line x1="{left + band * i:.1f}" x2="{left + band * i:.1f}" y1="{y(0):.1f}" y2="{y(0) + 12:.1f}" stroke="#12141A" stroke-width="2"/>')
    for at, text, side in limits:
        x = left + band * at
        dx = -14 if side == "end" else 14
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="6" y2="{y(0):.1f}" stroke="#12141A" stroke-width="3" stroke-dasharray="9 7"/>'
                   f'<text x="{x + dx:.1f}" y="30" font-size="29" font-weight="700" text-anchor="{side}">{text}</text>')
    if move:  # the limit line that slides from the old ceiling to the new one: (from, to, step, old text, new text)
        a, b, k, old, new = move
        x, dx = left + band * a, band * (b - a)
        out.append(f'<g class="mv" data-mv="{k}" style="--mx:{dx:.1f}px"><line x1="{x:.1f}" x2="{x:.1f}" y1="6" y2="{y(0):.1f}" stroke="#D3182A" stroke-width="7"/>'
                   f'<text class="m0" x="{x + 16:.1f}" y="32" font-size="33" font-weight="700" style="fill:#D3182A">{old}</text>'
                   f'<text class="m1" x="{x - 16:.1f}" y="32" font-size="33" font-weight="700" text-anchor="end" style="fill:#D3182A">{new}</text></g>')
    # numbers run left to right on the axis, also on a right to left page
    return f'<svg class="grow" viewBox="0 0 {w} {h}" direction="ltr" aria-hidden="true">{"".join(out)}</svg>'
