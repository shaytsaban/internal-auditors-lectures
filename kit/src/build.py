#!/usr/bin/env python3
"""Builds kit/index.html and kit/finding-check.zip from kit_data.py and data/. The workbook has its own builder, workbook.py."""
import html as H, json, pathlib, sys, zipfile
SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
sys.path[:0] = [str(SRC), str(OUT.parent / "lecture" / "src")]
from kit_data import *
from build_style import style_problems

e = H.escape
F = json.loads((SRC / "data" / "finding.json").read_text(encoding="utf-8"))
size = lambda n: f"{(OUT / n).stat().st_size / 1024:,.0f} KB"
ul = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
ol = lambda xs: "<ol>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ol>"


def copy(idn, text, label):
    return f'<div class="box"><button type="button" data-copy="{idn}" aria-label="העתקה: {e(label)}">העתקה</button><pre id="{idn}">{e(text)}</pre></div>'


def table(rows, caption, head=None):
    head, body = (rows[0], rows[1:]) if head is None else (head, rows)
    return (f'<div class="tw" tabindex="0" role="region" aria-label="{e(caption)}"><table><caption>{e(caption)}</caption><thead><tr>' + "".join(f'<th scope="col">{e(c)}</th>' for c in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join((f'<th scope="row">{e(c)}</th>' if i == 0 else f"<td>{e(c)}</td>") for i, c in enumerate(r)) + "</tr>" for r in body) + "</tbody></table></div>")


# a zip with one folder whose name equals the skill name; fixed dates keep the file identical between builds
with zipfile.ZipFile(OUT / "finding-check.zip", "w", zipfile.ZIP_DEFLATED) as z:
    i = zipfile.ZipInfo("finding-check/SKILL.md", (2026, 12, 24, 0, 0, 0))
    i.external_attr, i.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
    z.writestr(i, (SRC / "finding-check" / "SKILL.md").read_bytes())

FILES = [("workbook.xlsx", "חוברת עבודה למבקר הפנים.xlsx", "חוברת אקסל",
          "בדיקת הזמנות בנוסחאות, במחשב שלכם ובלי בינה מלאכותית. לצידה: החובות בחוזר הרשות, לוח 2027, תיק אסמכתאות למדד הממשל התאגידי, תבנית לנייר עבודה ותוכניות ביקורת: פטור ממכרז, שימוש העובדים בבינה מלאכותית, ומערכת שהחברה מפעילה."),
         ("finding-check.zip", "finding-check.zip", "קובץ לבדיקת ממצא (Skill)", "קובץ להעלאה ל-Claude. בודק טיוטה לפני חתימה: ראיה לכל משפט, קריטריון, חישוב והסבר חלופי. רק בחשבון שאושר למידע של החברה."),
         ("toolkit.docx", "ערכת עבודה למבקר הפנים.docx", "קובץ וורד", "מכתב למנהל אבטחת המידע, סקר עובדים, דף כללים, הבקשות ותרגיל הניסוח, לעריכה.")]
files = "".join(f'<li><a href="{f}" download="{e(n)}"><b>{e(t)}</b><span>{e(d)}</span><small>{f.rsplit(".", 1)[1].upper()}, {size(f)}</small></a></li>' for f, n, t, d in FILES)

prompts, g0 = "", None
for i, (g, t, fs, x, res, chk, ad) in enumerate(PROMPTS, 1):
    if g != g0:
        prompts += f"<h3>{e(g)}</h3>"
        g0 = g
    prompts += (f'<article class="card"><h4><span>{i}</span>{e(t)}</h4><p class="meta">מצרפים: {e(", ".join(fs))}.</p>'
                f'<dl><dt>מה התקבל</dt><dd>{e(res)}</dd><dt>מה נבדק</dt><dd>{e(chk)}</dd><dt>איך מתאימים</dt><dd>{e(ad)}</dd></dl>'
                f'<details><summary>הבקשה המלאה<span class="vh">: {e(t)}</span></summary>{copy(f"p{i}", x, t)}</details></article>')
letter = "\n".join(LETTER_HEAD) + "\n\n" + LETTER_SUBJECT + "\n\n" + LETTER_OPEN + "\n\n" + "\n".join(f"{k}. {t}" for k, t in enumerate(LETTER_ITEMS, 1)) + "\n\nרשימת האתרים לסעיף 1: " + ", ".join(DOMAINS) + "\n\n" + "\n\n".join(LETTER_CLOSE)
survey = SURVEY_OPEN + "\n\n" + "\n\n".join(f"{k}. {q}\n{a}" for k, (q, a) in enumerate(SURVEY, 1))
draft = "".join(f"<h3>{e(t)}</h3><ol start=\"{ss[0][0]}\">" + "".join(f"<li>{e(x)}</li>" for _, x in ss) + "</ol>" for t, ss in F["draft"])
sources = "<ul>" + "".join(f'<li><a href="{e(u)}">{e(t)}</a>. {e(s)}.</li>' for t, s, u in SOURCES) + "</ul>"
fonts = (OUT.parent / "lecture/src/fonts.css").read_text()
page = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ערכת עבודה למבקר הפנים</title>
<meta name="description" content="חוברת אקסל, מכתב למנהל אבטחת המידע, סקר, דף כללים, קובץ לבדיקת ממצא ובקשות עם התוצאות שלהן. ממסמכים פומביים.">
<style>
{fonts}
{(SRC / "kit.css").read_text()}
</style>
</head>
<body>
<a class="skip" href="#main">דילוג לתוכן</a>
<header><div class="in"><h1>ערכת עבודה למבקר הפנים</h1><p>מלווה את ההרצאה ״העובד שאף אחד לא גייס״, ד״ר שי צבאן. הכול נבנה ממסמכים שפורסמו לציבור, ומהרצות של Claude עליהם ב-23 וב-24.12.2026.</p>
<nav aria-label="תוכן הערכה"><a href="#letter">מכתב</a><a href="#survey">סקר</a><a href="#rules">כללים</a><a href="#project">הוראות לפרויקט</a><a href="#prompts">בקשות</a><a href="#finding">תרגיל ניסוח</a><a href="#sources">מקורות</a></nav></div></header>
<main id="main" class="in" tabindex="-1">
<section id="files"><h2>קבצים להורדה</h2><ul class="files">{files}</ul>
<details><summary>איך מעלים את הקובץ לבדיקת ממצא</summary>{ol(SKILL_HOW)}</details></section>
<section id="letter"><h2>מכתב למנהל אבטחת המידע</h2>{copy("lt", letter, "מכתב למנהל אבטחת המידע")}<p class="note">{e(LETTER_NOTE)}</p><h3>בזמן ההפקה</h3>{ol(LETTER_DO)}</section>
<section id="survey"><h2>סקר עובדים אנונימי</h2>{copy("sv", survey, "סקר עובדים")}<p class="note">{e(SURVEY_NOTE)}</p></section>
<section id="rules"><h2>דף כללים</h2><h3>מה לא מזינים</h3>{table([list(x) for x in NOGO], "מה לא מזינים לכלי", ["הכלל", "המקור"])}<h3>מה אפשר להזין, אם החברה לא אסרה את הכלי</h3>{ul(FREE)}<h3>חמש בדיקות לפני שתוצר נכנס לנייר העבודה</h3>{table([list(x) for x in CHECKS], "חמש הבדיקות", ["הבדיקה", "השאלה", "מה היא העלתה כאן"])}<p class="note">המדריך הממשלתי מנוסח כהמלצה למגזר הציבורי. נוהל של החברה, אם קיים, גובר עליו.</p></section>
<section id="project"><h2>הוראות לפרויקט ב-Claude</h2>{ol(PROJECT_HOW)}{copy("pj", PROJECT, "הוראות לפרויקט")}<p class="note">כלי אחר שמאפשר הוראות קבועות יקבל את אותו טקסט. הנוסח נכתב ל-Claude, ולא נבדק בכלים אחרים.</p></section>
<section id="prompts"><h2>בקשות, והתוצאה שכל אחת החזירה</h2><p>זה הנוסח שהורץ, בלי נתיבי הקבצים והוראות השמירה. ההרצות נעשו ב-Claude Code, גרסת Claude לעבודה עם קבצים וקוד, פעם אחת לכל בקשה. בשיחה רגילה או בכלי אחר התוצאה עשויה להיות אחרת.</p>{prompts}</section>
<section id="finding"><h2>תרגיל ניסוח: ראיה לכל משפט</h2><p><b>זו אינה טיוטה לשימוש.</b> היא נכתבה על קובץ פומבי של משרד ממשלתי, לפני שהתברר שב-28.12.2023 הוכפלה התקרה של משרדי הממשלה. היא לא הוצגה למשרד, ותגובתו לא התבקשה. היא נשארה כאן כדי להראות שתי שיטות: ראיה לכל משפט, והכרעה שהחומר מספיק לתצפית ולא לממצא. מה שהשתנה אחרי התיקון כתוב ליד הראיה.</p>
<details><summary>הטיוטה</summary>{draft}</details>
<details><summary>הראיה לכל משפט, ומה השתנה אחרי התיקון</summary>{table(F["evidence"], "הראיה לכל משפט")}</details>
<details><summary>ההכרעה לפי רכיבי הממצא, ושאלות לבירור</summary>{table(F["verdict"], "ההכרעה לפי רכיבי הממצא")}{table(F["questions"], "שאלות לבירור הסיבה")}</details>
<details><summary>מה החזירה הבדיקה לפני חתימה, ומה השתנה כשהתקרה תוקנה</summary><p><b>עדיין לא ממצא.</b> {e(CRITIC)}</p>{ol(CRITIC_FIX)}{table(F["sensitivity"], "התוצאה תלויה בהגדרה ובנוסח שחל")}</details></section>
<section id="sources"><h2>מקורות</h2>{sources}<p>נפתחו ב-23 וב-24.12.2026, ועמוד Copilot הפרטי ב-28.12.2026. לפני שמצטטים בדוח, פותחים את המהדורה העדכנית. הערכה היא חומר עזר, ואינה ייעוץ משפטי. לא ביררתי אם הוראת השעה על התקרות חלה גם על חברה ממשלתית, וזו שאלה ליועץ המשפטי.</p><p><a href="../lecture/?read">ההרצאה, עם הסבר בכתב לכל שקופית</a></p></section>
</main>
<div id="live" class="vh" aria-live="polite"></div>
<script>
document.querySelectorAll('[data-copy]').forEach(function(b){{b.addEventListener('click',function(){{
var el=document.getElementById(b.dataset.copy),t=el.textContent,done=function(){{b.textContent='הועתק';document.getElementById('live').textContent='הטקסט הועתק';setTimeout(function(){{b.textContent='העתקה';document.getElementById('live').textContent='';}},2500);}},
sel=function(){{var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);if(document.execCommand('copy'))done();}};
if(navigator.clipboard&&isSecureContext)navigator.clipboard.writeText(t).then(done,sel);else sel();}});}});
addEventListener('beforeprint',function(){{document.querySelectorAll('details').forEach(function(d){{d.open=true;}});}});
</script>
</body>
</html>
"""
(OUT / "index.html").write_text(page, encoding="utf-8")
print("built kit/index.html", len(page.encode()) // 1024, "KB")
bad = style_problems(page)
if bad:
    print("STYLE PROBLEMS:", *bad, sep="\n  "); sys.exit(1)
