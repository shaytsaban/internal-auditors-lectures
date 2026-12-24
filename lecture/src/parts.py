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
    return (f'<div class="app{" one" if one else ""}" style="--cw:{cw}"><div class="bar"><b><bdi>Claude</bdi></b><span>{name}</span></div>'
            f'<div class="chat"><div class="ub">{chips}<p>{ask}</p></div>{ans}{comp}</div>{side}</div>')


def app_say(files, ask, answer=""):
    f = f"<p><b>קבצים מצורפים:</b> {', '.join(files)}.</p>" if files else ""
    return f"{f}<p><b>הבקשה:</b> {ask}</p>" + (f"<p><b>מתוך התשובה:</b></p>{answer}" if answer else "")


def take(text, small="", s=None):
    return f'<p class="take"{f" data-s={s}" if s else ""}>{text}{f"<small>{small}</small>" if small else ""}</p>'


def end(text, small="", s=None):
    """The closing line of a slide, without a banner. The yellow banner (take) is kept for the main points."""
    return f'<p class="end"{f" data-s={s}" if s else ""}>{text}{f"<small>{small}</small>" if small else ""}</p>'


def src(text):
    return f'<p class="src">{text}</p>'


def img(name, alt):
    b = base64.b64encode((SRC / "img" / name).read_bytes()).decode()
    return f'<img src="data:image/png;base64,{b}" alt="{alt}">'


def columns(vals, labels, w=800, h=500, hot=(), ymax=None, step=None, show=(), limits=(), fat=.62):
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
            out.append(f'<path d="M{x:.1f} {y(0):.1f}V{y(v) + r:.1f}q0-{r} {r}-{r}h{bw - 2 * r:.1f}q{r} 0 {r} {r}V{y(0):.1f}Z" {fill}/>')
        if i in show:
            at, side, size = (x + bw - 2, "end", 46) if i in hot else (x + bw / 2, "middle", 30)
            out.append(f'<text x="{at:.1f}" y="{y(v) - 14:.1f}" font-size="{size}" font-weight="700" text-anchor="{side}">{v}</text>')
    for i, l in labels:
        out.append(f'<text x="{left + band * i:.1f}" y="{y(0) + 42:.1f}" font-size="27" text-anchor="middle">{l}</text>'
                   f'<line x1="{left + band * i:.1f}" x2="{left + band * i:.1f}" y1="{y(0):.1f}" y2="{y(0) + 12:.1f}" stroke="#12141A" stroke-width="2"/>')
    for at, text, side in limits:
        x = left + band * at
        dx = -14 if side == "end" else 14
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="6" y2="{y(0):.1f}" stroke="#12141A" stroke-width="3" stroke-dasharray="9 7"/>'
                   f'<text x="{x + dx:.1f}" y="30" font-size="29" font-weight="700" text-anchor="{side}">{text}</text>')
    # numbers run left to right on the axis, also on a right to left page
    return f'<svg viewBox="0 0 {w} {h}" direction="ltr" aria-hidden="true">{"".join(out)}</svg>'
