#!/usr/bin/env python3
"""Builds kit/index.html from kit_data.py."""
import html as H, pathlib, sys
SRC = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(SRC), str(SRC.parent.parent / "lecture" / "src")]
from kit_data import *
from build_style import style_problems

e = H.escape
def copy(idn, text, label):
    return f'<div class="box"><pre id="{idn}">{e(text)}</pre><button type="button" data-copy="{idn}" aria-label="העתקה: {e(label)}">העתקה</button></div>'

checks = "".join(f'<h3>{e(g)}</h3>' + "".join(
    f'<article class="card"><h4><span>{n}</span>{e(name)}</h4><p class="q">{e(q)}</p><dl><dt>המסמך, וממי</dt><dd>{e(doc)}</dd><dt>מה נחשב ליקוי</dt><dd>{e(bad)}</dd><dt>המקור</dt><dd>{e(src)}</dd></dl></article>'
    for n, name, q, src, doc, bad in cs) for g, cs in GROUPS)
i, prompts = 0, ""
for stage, ps in PROMPTS:
    prompts += f"<h3>בשלב ה{stage}</h3>"
    for t, x, c in ps:
        i += 1
        prompts += f'<article class="card"><h4><span>{i}</span>{e(t)}</h4>{copy(f"p{i}", x, t)}<p class="mine"><b>הבדיקה שלך:</b> {e(c)}</p></article>'
letter = "\n".join(LETTER_HEAD) + "\n\n" + LETTER_SUBJECT + "\n\n" + LETTER_OPEN + "\n" + "\n".join(f"{k}. {t}" for k, t in enumerate(LETTER_ITEMS, 1)) + "\n\n" + "\n\n".join(LETTER_CLOSE)
survey = SURVEY_OPEN + "\n\n" + "\n\n".join(f"{k}. {q}\n{a}" for k, (q, a) in enumerate(SURVEY, 1))
ul = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
dl = lambda xs: '<dl class="wide">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in xs) + "</dl>"
four = "".join(f'<article class="card"><h4>{e(a)}</h4><p class="q">{e(q)}</p><p>{e(h)}. כך מתגלה: {e(w)}.</p></article>' for a, q, h, w in FOUR)
sources = "<ul>" + "".join(f'<li><a href="{u}">{e(t)}</a>. {e(s)}.</li>' for t, s, u in SOURCES) + "</ul>"
fonts = (SRC.parent.parent / "lecture/src/fonts.css").read_text()
page = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ערכת כלים למבקר הפנים</title>
<meta name="description" content="עשר בדיקות, עשר בקשות מוכנות ל-Claude, מכתב דרישת מידע וסקר עובדים.">
<style>
{fonts}
{(SRC / "kit.css").read_text()}
</style>
</head>
<body>
<a class="skip" href="#main">דילוג לתוכן</a>
<header><div class="in"><h1>ערכת כלים למבקר הפנים</h1><p>מלווה את ההרצאה ״העובד שאף אחד לא גייס״, ד״ר שי צבאן.</p>
<nav aria-label="תוכן הערכה"><a href="#checks">עשר בדיקות</a><a href="#prompts">עשר בקשות</a><a href="#letter">מכתב</a><a href="#survey">סקר</a><a href="#rules">כללים</a><a href="#sample">ממצא לדוגמה</a></nav>
<p class="dl"><a href="toolkit.docx" download="ערכת כלים למבקר הפנים.docx">הורדת הערכה כקובץ Word לעריכה</a></p></div></header>
<main id="main" class="in" tabindex="-1">
<section id="checks"><h2>תוכנית ביקורת: עשר בדיקות</h2><p>בכל בדיקה שואלים אם יש כלל, ואם מקיימים אותו. לא צריך להבין איך הכלי פועל.</p><p>{e(VERDICTS)}</p>{checks}<p class="note">{e(STATUS)}</p></section>
<section id="prompts"><h2>עשר בקשות מוכנות <span class="nw">ל-Claude</span></h2><p>מעתיקים, מצרפים את המסמך, ומחליפים את מה שבסוגריים המרובעים. הבקשות מתאימות גם לכלי דומה שהחברה אישרה. בחשבון פרטי לא מזינים מסמכים של החברה.</p>{prompts}</section>
<section id="letter"><h2>מכתב דרישת מידע</h2>{copy("lt", letter, "מכתב דרישת מידע")}<p class="note">{e(LETTER_NOTE)}</p></section>
<section id="survey"><h2>סקר עובדים אנונימי</h2>{copy("sv", survey, "סקר עובדים")}<p class="note">{e(SURVEY_NOTE)}</p></section>
<section id="rules"><h2>דף כללים</h2><h3>אסור להזין לכלי שהחברה לא אישרה</h3>{ul(FORBID)}<h3>אינו מוגבל, כל עוד החברה לא אסרה את הכלי</h3>{ul(FREE)}<h3>הבקשה: חמש מ׳</h3>{dl(FIVE)}<h3>התשובה: ארבע שאלות</h3>{four}</section>
<section id="sample"><h2>ממצא לדוגמה</h2><p>מתוך המקרה שהוצג בהרצאה. החברה והמספרים בדויים.</p>{dl(SAMPLE)}</section>
<section id="sources"><h2>מקורות</h2>{sources}<p>לפני שמצטטים בממצא, פותחים את המקור במהדורה העדכנית.</p><p><a href="../lecture/?read">ההרצאה, עם הסבר בכתב לכל שקופית</a></p></section>
</main>
<div id="live" class="vh" aria-live="polite"></div>
<script>
document.querySelectorAll('[data-copy]').forEach(function(b){{b.addEventListener('click',function(){{
var el=document.getElementById(b.dataset.copy),t=el.textContent,done=function(){{b.textContent='הועתק';document.getElementById('live').textContent='הטקסט הועתק';setTimeout(function(){{b.textContent='העתקה';document.getElementById('live').textContent='';}},2500);}},
sel=function(){{var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);if(document.execCommand('copy'))done();}};
if(navigator.clipboard&&isSecureContext)navigator.clipboard.writeText(t).then(done,sel);else sel();}});}});
</script>
</body>
</html>
"""
(SRC.parent / "index.html").write_text(page, encoding="utf-8")
print("built kit/index.html", len(page.encode()) // 1024, "KB")
bad = style_problems(page)
if bad:
    print("STYLE PROBLEMS:", *bad, sep="\n  "); sys.exit(1)
