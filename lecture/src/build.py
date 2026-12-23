#!/usr/bin/env python3
"""Builds lecture/index.html, one self-contained file, from slides.html, deck.css, deck.js and fonts.css.

    python3 lecture/src/build.py                          public deck
    python3 lecture/src/build.py --notes N.py --out F     private deck with speaker notes (key N); keep F out of the repo
"""
import argparse, json, pathlib, re, runpy, sys

SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from build_style import style_problems
TITLE = "העובד שאף אחד לא גייס"

def face(bg, bar, h=330):
    return (f'<svg class="face" style="background:{bg}" viewBox="0 0 476 {h}" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><rect width="476" height="{h}" fill="{bg}"/>'
            f'<path d="M80 {h}C80 {h-92} 150 {h-126} 238 {h-126}S396 {h-92} 396 {h}Z" fill="#12141A"/>'
            f'<circle cx="238" cy="{h-206}" r="84" fill="#12141A"/><rect x="226" y="{h-250}" width="24" height="84" fill="{bar}"/></svg>')

STRAP = ('<svg class="strap" viewBox="0 0 380 350" aria-hidden="true"><path d="M60 0H140L204 300 162 318Z" fill="{a}"/><path d="M320 0H248L166 318 214 318Z" fill="{b}"/>'
         '<rect x="152" y="284" width="76" height="66" rx="10" fill="#12141A"/></svg>')

def badge(kind):
    f = {"cover": [("שם", "לא נרשם", ""), ("מי אישר את הקליטה", "אין רישום", "")],
         "recap": [("מה הוא יודע לעשות", "רשימת בקרות, תוכנית ביקורת, ניסוח ממצא", "1"),
                  ("מה אסור לתת לו בחשבון פרטי", "מידע אישי, מסווג, מסחרי או חסוי", "2"),
                  ("מי בודק אותו", "המבקר, בארבע שאלות", "3")],
         "close": [("שם", "ברשימת הכלים המאושרים", ""), ("אחראי", "מונה, בכתב", ""), ("התוצרים שלו", "נבדקים לפני חתימה", "")]}[kind]
    dl = "".join(f'<div><dt>{k}</dt><dd>' + (f'<span data-s="{s}">{v}</span>' if s else v) + "</dd></div>" for k, v, s in f)
    strap = {"cover": STRAP.format(a="#FFDD2E", b="#E3BE00"), "close": STRAP.format(a="#1E3FE0", b="#152FB0"), "recap": ""}[kind]
    img = {"cover": face("#FFDD2E", "#FFDD2E"), "recap": face("#FFDD2E", "#FFDD2E").replace("slice", "meet"), "close": face("#1E3FE0", "#FFDD2E")}[kind]
    return f'<div class="badge {kind}">{strap}<div class="card">{img}<dl>{dl}</dl></div></div>'

GRID = '<div class="g100" role="img" aria-label="מאה ריבועים. אחרי הגילוי, 18 מהם מלאים">' + "<i></i>" * 100 + "</div>"
DOTS = ('<div class="dwrap"><div class="dfield" role="img" aria-label="220 עיגולים, עיגול לכל עובד. מספר העיגולים הצבועים משתנה לפי המקור">' + "<i></i>" * 220 + "</div>"
        '<p class="dkey"><span><i></i>220 עובדים</span><span class="ku"><i class="u"></i>השתמשו</span><span class="kn"><i class="n"></i>80 לא ענו</span><span class="kr"><i class="r"></i>הזינו מסמך</span></p></div>')
LIGHT = ('<svg class="art" viewBox="0 0 1920 1080" aria-hidden="true"><rect width="1920" height="1080" fill="#1E3FE0"/>'
         '<path class="beam" d="M300 228 1920 60V700L300 300Z" fill="#FFDD2E"/><rect y="800" width="1920" height="280" fill="#12226E"/>'
         '<g fill="none" stroke-width="6"><path stroke="#3E5CF0" d="M0 846q160-20 320 0t320 0 320 0 320 0 320 0 320 0"/><path stroke="#2A44B8" d="M0 1010q160-20 320 0t320 0 320 0 320 0 320 0 320 0"/></g>'
         '<path d="M0 860Q120 770 280 776 470 784 560 880V900H0Z" fill="#12141A"/><path d="M210 790 246 330H354L390 790Z" fill="#FDFDFC"/><path d="M300 330H354L390 790H300Z" fill="#D9DDEA"/>'
         '<path d="M238 430H362L370 530H230ZM222 630H378L386 730H214Z" fill="#D3182A"/><rect x="226" y="306" width="148" height="26" fill="#12141A"/>'
         '<rect x="252" y="222" width="96" height="84" fill="#FFDD2E"/><path d="M238 224 300 160 362 224Z" fill="#12141A"/><rect x="280" y="744" width="40" height="46" fill="#12141A"/></svg>')

HAND = {
    "bad": '<svg viewBox="0 0 84 84" aria-hidden="true"><path fill="currentColor" d="M30 10h30c6 0 10 4 11 9l5 22c1 6-3 11-9 11H52v18c0 5-4 8-8 8-3 0-5-2-6-5L28 46V18c0-4 1-8 2-8zM8 10h13v38H8z"/></svg>',
    "good": '<svg viewBox="0 0 84 84" aria-hidden="true"><path fill="currentColor" d="M30 74h30c6 0 10-4 11-9l5-22c1-6-3-11-9-11H52V14c0-5-4-8-8-8-3 0-5 2-6 5L28 38v28c0 4 1 8 2 8zM8 36h13v38H8z"/></svg>',
    "na": '<svg viewBox="0 0 84 84" aria-hidden="true"><g fill="currentColor"><rect x="20" y="16" width="10" height="42" rx="5"/><rect x="32" y="8" width="10" height="48" rx="5"/><rect x="44" y="10" width="10" height="46" rx="5"/><rect x="56" y="18" width="10" height="40" rx="5"/><path d="M20 42h46v16c0 12-9 20-22 20-10 0-16-4-21-12L8 46c-2-4 4-9 8-5l8 8z"/></g></svg>'}

def case(m):
    i, no, name, ev, win, why, say1, say2 = m.group(1).split("|")
    votes = "".join(f'<div class="vote {c}{" win" if n == win else ""}">{HAND[c]}<p><b>{n}</b><span>{g}</span></p></div>'
                    for n, c, g in (("ליקוי", "bad", "אגודל למטה"), ("תקין", "good", "אגודל למעלה"), ("אין די ראיות", "na", "יד פתוחה")))
    return (f'<section class="slide grey case" id="case{i}" data-title="בדיקה {no}: {name}. מה ההכרעה?">\n<div class="canvas">\n<div class="top"><h2>{name}</h2><p>בדיקה {no} · מקרה {i} מתוך 3</p></div>\n'
            f'<div class="paper"><p>{ev}</p></div>\n<div class="votes">{votes}</div>\n<p class="why" data-s="1"><span class="vh">ההכרעה: {win}. </span>{why}</p>\n</div>\n'
            f'<div class="say"><p>{say1}</p><p>{say2}</p></div>\n</section>')

def page(notes=None):
    h = (SRC / "slides.html").read_text(encoding="utf-8")
    h = re.sub(r"\{\{case:([^}]*)\}\}", case, h)
    h = re.sub(r"\{\{badge:(\w+)\}\}", lambda m: badge(m.group(1)), h)
    for k, v in {"grid100": GRID, "dots": DOTS, "lighthouse": LIGHT, "qr": (SRC / "qr.svg").read_text()}.items():
        h = h.replace("{{%s}}" % k, v)
    h = re.sub(r'<ol start="(\d+)">(.*?)</ol>', lambda m: f'<ol start="{m.group(1)}">' + "".join(
        f'<li data-n="{int(m.group(1)) + i}">{t}</li>' for i, t in enumerate(re.findall(r"<li>(.*?)</li>", m.group(2)))) + "</ol>", h)
    h = re.sub(r'(<div class="canvas.*?)\n(<div class="say">)', r'<div class="pic">\1</div>\n\2', h, flags=re.S)
    h = re.sub(r'(data-title="([^"]*)".*?<div class="say">)', r'\1<h2>\2</h2>', h, flags=re.S)
    assert "{{" not in h, re.findall(r"\{\{[^}]{0,40}", h)
    css = (SRC / "fonts.css").read_text() + "\n/*ENDFONTS*/\n" + (SRC / "deck.css").read_text(encoding="utf-8")
    js = (SRC / "deck.js").read_text(encoding="utf-8")
    n = f"<script>window.NOTES={json.dumps(notes, ensure_ascii=False)}</script>" if notes else ""
    return h, f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="הרצאה של ד״ר שי צבאן למבקרי הפנים בחברות הממשלתיות: איך נותנים עבודה לבינה מלאכותית, ואיך מבקרים אותה.">
<style>
{css}
</style>
</head>
<body data-title="{TITLE}">
<a class="skip" href="#deck">דילוג לתוכן</a>
<header class="readhead"><h1>{TITLE}</h1><p>הרצאה של ד״ר שי צבאן ביום העיון למבקרי הפנים בחברות הממשלתיות. בעמוד הזה כל שקופית מופיעה עם הסבר בכתב, שמתאים לקריאה בטלפון ולקורא מסך.</p><button class="go" data-do="play">מעבר למצגת במסך מלא</button></header>
<main class="stage" id="deck" tabindex="-1">
<div class="deck">
{h}
</div>
</main>
<nav class="ui" aria-label="ניווט במצגת">
<button data-do="prev">הקודם</button>
<button class="next" data-do="next">הבא</button>
<span class="prog" aria-hidden="true"><i></i></span>
<span class="cnt"></span>
<button class="opt" data-do="toc">תוכן</button>
<button data-do="read">תצוגת קריאה</button>
<button class="priv" data-do="notes">הערות</button>
<button class="opt" data-do="full">מסך מלא</button>
<button class="opt" data-do="help">מקשים</button>
</nav>
<div id="live" class="vh" aria-live="polite"></div>
<dialog id="toc" aria-labelledby="toch"><h2 id="toch">תוכן ההרצאה</h2><ol></ol><button class="x">סגירה</button></dialog>
<dialog id="help" aria-labelledby="helph"><h2 id="helph">מקשים</h2><dl>
<dt>חץ שמאלה, רווח</dt><dd>השלב הבא</dd><dt>חץ ימינה</dt><dd>השלב הקודם</dd><dt>F</dt><dd>מסך מלא</dd><dt>T</dt><dd>תוכן ההרצאה</dd><dt>R</dt><dd>תצוגת קריאה, עם הסבר בכתב לכל שקופית</dd><dt>B</dt><dd>מסך שחור</dd><dt class="priv">N</dt><dd class="priv">הערות מרצה ושעון, בחלון נפרד</dd></dl><button class="x">סגירה</button></dialog>
{n}
<script>
{js}
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes"); ap.add_argument("--out", default=str(SRC.parent / "index.html"))
    a = ap.parse_args()
    notes = runpy.run_path(a.notes)["NOTES"] if a.notes else None
    body, html = page(notes)
    ids = re.findall(r'<section class="slide[^"]*" id="(\w+)"', body)
    if notes:
        assert set(ids) == set(notes), set(ids) ^ set(notes)
    pathlib.Path(a.out).write_text(html, encoding="utf-8")
    print(f"built {pathlib.Path(a.out).name}: {len(ids)} slides, {len(html.encode()) // 1024} KB")
    bad = style_problems(html)
    if bad:
        print("STYLE PROBLEMS:", *bad, sep="\n  "); sys.exit(1)

if __name__ == "__main__":
    main()
