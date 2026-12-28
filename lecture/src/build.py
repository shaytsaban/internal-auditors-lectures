#!/usr/bin/env python3
"""Builds lecture/index.html, one self-contained file, from slides.py, parts.py, deck.css, hand.js, deck.js and fonts.css.

    python3 lecture/src/build.py                          public deck
    python3 lecture/src/build.py --notes N.py --out F     private deck with speaker notes (key N); keep F out of the repo
"""
import argparse, json, pathlib, re, runpy, sys

SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from build_style import style_problems
from slides import HTML
TITLE = "העובד שאף אחד לא גייס"

def page(notes=None):
    h = HTML.replace("{{qr}}", (SRC / "qr.svg").read_text())
    h = re.sub(r'(<div class="canvas.*?)\n(<div class="say">)', r'<div class="pic">\1</div>\n\2', h, flags=re.S)
    h = re.sub(r'(data-title="([^"]*)".*?<div class="say">)', r'\1<h2>\2</h2>', h, flags=re.S)
    assert "{{" not in h, re.findall(r"\{\{[^}]{0,40}", h)
    css = (SRC / "fonts.css").read_text() + "\n/*ENDFONTS*/\n" + (SRC / "deck.css").read_text(encoding="utf-8")
    js = (SRC / "hand.js").read_text(encoding="utf-8") + "\n" + (SRC / "deck.js").read_text(encoding="utf-8")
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
<button class="opt" data-do="redo">לכתוב שוב</button>
<button class="opt pace" data-do="pace">קצב הכתיבה: רגיל</button>
<button class="opt" data-do="toc">תוכן</button>
<button data-do="read">תצוגת קריאה</button>
<button class="priv" data-do="notes">הערות</button>
<button class="opt" data-do="full">מסך מלא</button>
<button class="opt" data-do="help">מקשים</button>
</nav>
<div id="live" class="vh" aria-live="polite"></div>
<dialog id="toc" aria-labelledby="toch"><h2 id="toch">תוכן ההרצאה</h2><ol></ol><button class="x">סגירה</button></dialog>
<dialog id="help" aria-labelledby="helph"><h2 id="helph">מקשים</h2><dl>
<dt>חץ שמאלה, רווח</dt><dd>השלב הבא. לחיצה בזמן הכתיבה משלימה אותה</dd><dt>חץ ימינה</dt><dd>השלב הקודם</dd><dt>F</dt><dd>מסך מלא</dd><dt>T</dt><dd>תוכן ההרצאה</dd><dt>R</dt><dd>תצוגת קריאה, עם הסבר בכתב לכל שקופית</dd><dt>P</dt><dd>קצב הכתיבה: רגיל, איטי, מהיר</dd><dt>W</dt><dd>השלב האחרון נכתב שוב</dd><dt>B</dt><dd>מסך שחור</dd><dt>1, 2, 3</dt><dd>התשובה שקיבלה רוב, בשקופית ההצבעה</dd><dt class="priv">N</dt><dd class="priv">הערות מרצה ושעון, בחלון נפרד</dd></dl><button class="x">סגירה</button></dialog>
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
