#!/usr/bin/env python3
"""Builds kit/workbook.xlsx from kit/src/data. Recalculate afterwards (LibreOffice or Excel) so that cached values exist."""
import csv, datetime as dt, json, math, pathlib, re, sys
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.series import DataPoint
from openpyxl.drawing.line import LineProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

SRC = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from kit_data import SOURCES, WORKPAPER
J = lambda n: json.loads((SRC / "data" / f"{n}.json").read_text(encoding="utf-8"))
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else SRC.parent / "workbook.xlsx"

BLUE, YEL, INK, GREY, LINE, PALE, RED = "1E3FE0", "FFDD2E", "12141A", "ECEEF2", "C9CEDA", "FFF8D6", "D3182A"
F = "Arial"
thin = Side(style="thin", color=LINE)
fill = lambda c: PatternFill("solid", fgColor=c)
wb = Workbook()
wb.properties.title, wb.properties.creator = "חוברת עבודה למבקר הפנים", "ד״ר שי צבאן"


def sheet(name, title, sub, widths, tab=BLUE):
    ws = wb.create_sheet(name)
    ws.sheet_view.rightToLeft = True
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w
    ws["A1"] = title
    ws["A1"].font = Font(name=F, size=18, bold=True, color=INK)
    ws.row_dimensions[1].height = 30
    subs = [sub] if isinstance(sub, str) else sub
    for i, s in enumerate(subs, 2):
        ws.cell(i, 1, s).font = Font(name=F, size=11, color="4A5160")
        ws.cell(i, 1).alignment = Alignment(horizontal="right", vertical="center", readingOrder=2)
        ws.row_dimensions[i].height = 18
    ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", 9
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    return ws, len(subs) + 3


def put(ws, r, c, v, bold=False, size=10.5, color=INK, bg=None, wrap=True, h="right", fmt=None, border=True, v_="top"):
    x = ws.cell(r, c, v)
    x.font = Font(name=F, size=size, bold=bold, color=color)
    x.alignment = Alignment(horizontal=h, vertical=v_, wrap_text=wrap, readingOrder=2)
    if bg:
        x.fill = fill(bg)
    if border:
        x.border = Border(bottom=thin)
    if fmt:
        x.number_format = fmt
    return x


def lines(text, width):
    return sum(max(1, math.ceil(len(p) * 1.12 / max(width - 1.5, 1))) for p in str(text).split("\n"))


def grid(ws, top, head, rows, inputs=0, bold=(0,), size=10.5, center=()):
    """Header row at `top`; the last `inputs` columns are for the user (yellow header, pale cells)."""
    n = len(head)
    for c, t in enumerate(head, 1):
        mine = c > n - inputs
        x = put(ws, top, c, t, bold=True, size=10.5, color=INK if mine else "FFFFFF", bg=YEL if mine else INK, v_="center")
        x.border = Border()
    ws.row_dimensions[top].height = 32
    for r, row in enumerate(rows, top + 1):
        for c in range(1, n + 1):
            mine = c > n - inputs
            v = row[c - 1] if c <= len(row) else None
            put(ws, r, c, v, bold=(c - 1) in bold, size=size, bg=PALE if mine else None, h="center" if (c - 1) in center else "right")
        ws.row_dimensions[r].height = min(400, 7 + 14.2 * max(lines(row[c], ws.column_dimensions[L(c + 1)].width) for c in range(len(row)) if row[c] is not None))
    ws.freeze_panes = ws.cell(top + 1, 3)
    ws.print_title_rows = f"{top}:{top}"
    ws.auto_filter.ref = f"A{top}:{L(n)}{top + len(rows)}"
    return top + 1, top + len(rows)


def choose(ws, rng, options):
    d = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
    d.error, d.errorTitle = "יש לבחור מהרשימה", "ערך לא מוכר"
    ws.add_data_validation(d)
    d.add(rng)


def flag(ws, rng, first, value, color):
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{first}="{value}"'], font=Font(color=color, bold=True)))


# ------------------------------------------------------------------ opening
home = wb.active
wb.remove(home)
home, _ = sheet("פתיחה", "חוברת עבודה למבקר הפנים", "מלווה את ההרצאה ״העובד שאף אחד לא גייס״. ד״ר שי צבאן, 29.12.2026.", (30, 70, 44), INK)

# ------------------------------------------------------------------ duties
D = J("duties")
ws, top = sheet("חובות 2.6", "חוזר רשות החברות, סעיף 2.6: 86 חובות שאפשר לבדוק",
                ["הופק מהחוזר בנוסח 2019 ב-23.12.2026. כל שורה הושוותה לסעיף ולעמוד. ״מוצע״ לפני ראיה פירושו שהראיה היא הצעה ואינה כתובה בחוזר.",
                 "״לא נקבע״ פירושו שהחוזר אינו נוקב באחראי או במועד. את אלה אפשר לקבוע בנוהל הביקורת של החברה."],
                (5, 15, 8, 48, 24, 26, 44, 18, 14, 15, 26))
a, b = grid(ws, top + 1, ["#", "סעיף", "עמ׳", "החובה", "אחראי לפי החוזר", "מועד לפי החוזר", "הראיה", "אחראי אצלנו", "מועד אצלנו", "מצב", "נייר עבודה והערות"],
            [[i, x["sec"], x["page"], x["duty"], x["owner"], x["when"], x["evidence"]] for i, x in enumerate(D, 1)], inputs=4, bold=(1,), center=(0, 2))
ST = ["קוימה", "קוימה חלקית", "לא קוימה", "לא חל", "טרם נבדק"]
choose(ws, f"J{a}:J{b}", ST)
for col in "EF":
    flag(ws, f"{col}{a}:{col}{b}", f"{col}{a}", "לא נקבע", BLUE)
flag(ws, f"J{a}:J{b}", f"J{a}", "לא קוימה", RED)
DUTY = (a, b)

# ------------------------------------------------------------------ calendar
ws, top = sheet("לוח 2027", "לוח המועדים של מערך הביקורת",
                ["לפי סעיף 2.6 בחוזר ותקנה 36 לתקנות חובת המכרזים. התא הצהוב קובע את תחילת שנת הכספים, והתאריכים מתעדכנים לפיו.",
                 "הנחה: רבעונים וחציונים נספרו מתחילת שנת הכספים, והמועד הוא היום האחרון של התקופה. המקורות אינם קובעים זאת."],
                (26, 62, 28, 30, 16, 24))
put(ws, top, 1, "שנת הכספים מתחילה ב:", bold=True, border=False)
put(ws, top, 2, dt.date(2027, 1, 1), bold=True, bg=YEL, fmt="d.m.yyyy", border=False)
S0 = f"$B${top}"
half = [f"=EDATE({S0},6)-1", f"=EDATE({S0},12)-1"]
CAL = [("31.12", "דוח לרשות על תוכנית העבודה, בצירוף התוכנית השנתית והרב שנתית", "יו״ר הדירקטוריון", "2.6.8.7(10), עמ׳ 37", f"=DATE(YEAR({S0}-1),12,31)"),
       ("", "קביעת התוכנית השנתית והרב שנתית, אחרי המלצת ועדת הביקורת", "דירקטוריון החברה", "2.6.9(1), עמ׳ 37", f"={S0}"),
       ("", "דוח ביצוע של תוכנית העבודה לשנה שהסתיימה", "המבקר הפנימי", "2.6.8.8(2), עמ׳ 37", f"={S0}+29")]
for q in range(1, 5):
    CAL.append(("", f"דיווח ועדת המכרזים לוועדת הביקורת על מתן פטור ממכרז, רבעון {q}", "ועדת המכרזים", "תקנה 36 לתקנות חובת המכרזים", f"=EDATE({S0},{3 * q})-1"))
for i, f in enumerate(half, 1):
    CAL += [("", f"דוח על תיקון הליקויים ועל הביצוע מול התוכנית, חציון {i}", "המבקר הפנימי", "2.6.8.7(9), עמ׳ 37", f),
            ("", f"דוח על תיקון הליקויים מדוח מבקר המדינה, עד סיום התיקון, חציון {i}", "המבקר הפנימי", "2.6.8.7(8), עמ׳ 37", f),
            ("", f"רשימת דוחות המבקר ומצב הדיון בהם, לכל הדירקטורים, חציון {i}", "לא נקבע", "2.6.8.7(5), עמ׳ 37", f)]
order = {f"=DATE(YEAR({S0}-1),12,31)": 0, f"={S0}": 1, f"={S0}+29": 2, **{f"=EDATE({S0},{3 * q})-1": 2 + q for q in range(1, 5)}}
CAL = sorted(CAL, key=lambda x: order[x[4]])
UND = [("בלי תאריך", "תוכנית ביקורת מפורטת לכל נושא מבוקר, עם עדכון שוטף", "המבקר הפנימי", "2.6.8.5, עמ׳ 36"),
       ("בלי תאריך", "דיון באפקטיביות מערך הביקורת, לפחות אחת לשנה", "ועדת הביקורת", "2.6.10(3), עמ׳ 38"),
       ("אחת ל-3 שנים", "ביקורת בכל הפעילויות המהותיות שמופו", "לא נקבע", "2.6.8.4(2), עמ׳ 36"),
       ("אחת ל-3 שנים", "בדיקת איכות של מערך הביקורת הפנימית", "הבודק החיצוני", "2.6.13(1), עמ׳ 38"),
       ("שוטף", "מעקב אחר יישום ההמלצות", "מערך הביקורת הפנימית", "2.6.8.8(1), עמ׳ 37")]
a, b = grid(ws, top + 2, ["מועד אחרון", "מה כתוב", "אחראי", "מקור", "מצב", "הערות"],
            [[f, w, o, src] for _, w, o, src, f in CAL] + [list(x) for x in UND], inputs=2, bold=(0,))
for r in range(a, b + 1):
    ws.cell(r, 1).number_format = "d.m.yyyy"
choose(ws, f"E{a}:E{b}", ["בוצע", "בטיפול", "לא בוצע", "לא חל"])
flag(ws, f"E{a}:E{b}", f"E{a}", "לא בוצע", RED)

# ------------------------------------------------------------------ audit of AI use
A = J("ai_program")
ws, top = sheet("ביקורת שימוש בבינה", "תוכנית ביקורת: שימוש עובדים בכלי בינה מלאכותית",
                ["הופקה ב-23.12.2026 מהחוזר, מהנחיה 1.1.31 של מערך הדיגיטל ומנספח ד׳ למדריך הממשלתי. כל הציטוטים הושוו למקור. גודל המדגמים ותקופת 90 הימים הם הצעה.",
                 "ההנחיה והמדריך מופנים למשרדי ממשלה ולמגזר הציבורי כהמלצה. בלי נוהל פנימי כותבים ״פער מול אמת מידה״ ולא ״הפרה״. את מעמדם בחברה מבררים עם היועץ המשפטי."],
                (5, 18, 46, 32, 46, 38, 40, 22, 44, 12, 20, 24))
rows = []
for x in A:
    t, _, q = x["test"].partition(":")
    rows.append([x["n"], t, q.strip() or x["test"], x["criterion"], x["quote"], x["binding"], x["evidence"], x["holder"], x["deficiency"]])
a, b = grid(ws, top, ["#", "נושא", "מה בודקים", "הקריטריון", "ציטוט", "מעמד לגבי החברה", "מה מבקשים", "מי מחזיק", "מתי כותבים ליקוי או פער", "התקבל", "תוצאה", "נייר עבודה והערות"], rows, inputs=3, bold=(1,), center=(0,))
RES = ["ליקוי", "פער מול אמת מידה", "תקין", "אין די ראיות", "לא נבדק"]
choose(ws, f"J{a}:J{b}", ["כן", "חלקי", "לא", "לא קיים"])
choose(ws, f"K{a}:K{b}", RES)
flag(ws, f"K{a}:K{b}", f"K{a}", "ליקוי", RED)

# ------------------------------------------------------------------ audit of exempt tenders
P = J("exempt_program")
ws, top = sheet("ביקורת פטור ממכרז", "תוכנית ביקורת: התקשרויות בפטור ממכרז",
                ["הופקה ב-23.12.2026 מתקנות חובת המכרזים (חוברת החשב הכללי, 2022), מתקציר דוח מבקר המדינה מ-2023 ומהחוזר.",
                 "לפני שימוש מאמתים את הנוסח העדכני של התקנות ואת הסכומים. תקרת הפטור לפי סכום תלויה במחזור ההתקשרויות השנתי של החברה: תקנה 34(2)."],
                (5, 40, 50, 44, 48, 38, 12, 20, 24))
a, b = grid(ws, top, ["#", "מה בודקים", "הקריטריון", "הסיכון", "שיטת הבדיקה", "מה נדרש", "התקבל", "תוצאה", "נייר עבודה והערות"],
            [[x["n"], x["test"], x["criterion"], x["risk"], x["method"], x["evidence"]] for x in P], inputs=3, bold=(1,), center=(0,))
choose(ws, f"G{a}:G{b}", ["כן", "חלקי", "לא", "לא קיים"])
choose(ws, f"H{a}:H{b}", ["ליקוי", "תקין", "אין די ראיות", "לא נבדק"])
flag(ws, f"H{a}:H{b}", f"H{a}", "ליקוי", RED)

# ------------------------------------------------------------------ requests
R = J("requests")
ws, top = sheet("בקשת מסמכים", "רשימת מסמכים לבקשה, ושמונה שאלות לריאיון",
                ["נגזר מתוכנית הביקורת על פטור ממכרז. ״לבירור״ פירושו שהמקורות אינם אומרים מי מחזיק במסמך.",
                 "לפני המשלוח למבוקר מוחקים את עמודת הבדיקות, כדי לא לחשוף את תוכנית הביקורת. קבוצת תיק ההתקשרות מבוקשת רק להתקשרויות שנבחרו."],
                (5, 18, 56, 44, 20, 18, 14, 14, 26))
a, b = grid(ws, top, ["#", "קבוצה", "המסמך", "התקופה", "מי מחזיק", "לבדיקות", "נשלח", "התקבל", "הערות"],
            [[int(x[1]), x[0], *x[2:]] for x in R["docs"]], inputs=3, bold=(2,), center=(0,))
choose(ws, f"H{a}:H{b}", ["כן", "חלקי", "לא", "לא קיים"])
for r in range(a, b + 1):
    ws.cell(r, 7).number_format = "d.m.yyyy"
flag(ws, f"E{a}:E{b}", f"E{a}", "לבירור", BLUE)
q0 = b + 3
put(ws, q0 - 1, 3, "ריאיון עם מנהל הרכש", bold=True, size=14, border=False)
for c, t in enumerate(["#", "לבדיקות", "השאלה", "מה מבקשים בעקבות התשובה"], 1):
    put(ws, q0, c, t, bold=True, color="FFFFFF", bg=INK, v_="center")
for r, x in enumerate(R["questions"], q0 + 1):
    for c, v in enumerate((int(x[0]), x[2], x[1], x[3]), 1):
        put(ws, r, c, v, bold=c == 3, h="center" if c == 1 else "right")
    ws.row_dimensions[r].height = 7 + 14.2 * max(lines(x[1], 56), lines(x[3], 44), lines(x[2], 18))

# ------------------------------------------------------------------ working paper
ws, top = sheet("נייר עבודה", "תיעוד שימוש בכלי בינה מלאכותית בנייר העבודה",
                "חוזר הרשות, 2.6.8.6(1): ״מידע מספק המאפשר לאחרים לבדוק את האופן בו בוצעה עבודת הביקורת״. העמודה השנייה היא דוגמה אמיתית מההכנה להרצאה.",
                (24, 62, 40, 40, 40))
grid(ws, top, ["שדה", "דוגמה: בדיקת נתונים, הזמנות בפטור", "משימה 1", "משימה 2", "משימה 3"], [list(x) for x in WORKPAPER], inputs=3, bold=(0,))
for r in range(top + 1, top + 1 + len(WORKPAPER)):
    ws.row_dimensions[r].height = max(ws.row_dimensions[r].height, 54)
ws.auto_filter.ref = None

# ------------------------------------------------------------------ data test: results sheet, then the data
NMAX = 5000
T = "בדיקת הזמנות"
N = "הזמנות"
ws, top = sheet(T, "בדיקת נתונים: צבירה מתחת לתקרה, ופיצול לאותו ספק",
                ["שתי הבדיקות של מבקר המדינה (מאי 2023, תקציר, עמ׳ 22), ובדיקת התקרה השנתית שבתקנה 3(1). הנתונים בגיליון ״הזמנות״.",
                 "הקובץ הטעון: 2,170 שורות בש״ח שפרסם משרד ממשלתי לרבעון 3 של 2025, בלי שמות ספקים. להרצה על קובץ שלכם: מדביקים את הנתונים בגיליון ״הזמנות״ ומעדכנים את התאים הצהובים."],
                (34, 18, 14, 16, 16, 18, 18, 4, 40))
rng = lambda c: f"'{N}'!${c}$2:${c}${NMAX + 1}"
put(ws, top, 1, "הגדרות", bold=True, size=13, border=False)
PARAM = [("p_cap", "תקרת הפטור לפי סכום, ש״ח", 50000, "#,##0", "משרד ממשלתי: תקנה 3(1). בחברה ממשלתית: תקנה 34(2), 200,000 או 600,000 לפי המחזור, בנוסח 2022."),
         ("p_step", "רוחב מדרגה, ש״ח", 1000, "#,##0", "כמו בתרשים של מבקר המדינה, עמ׳ 26."),
         ("p_days", "חלון הפיצול, ימים", 14, "0", "הגדרת הבדיקה של מבקר המדינה. זו אינה הוראה בתקנות."),
         ("p_year", "תקרה לספק ב-12 חודשים, ש״ח", 100000, "#,##0", "תקנה 3(1), חלה על משרד. בחברה ממשלתית: לרוקן, או להזין תקרה שבנוהל."),
         ("p_how", "הערך שנבדק בעמודה ״אופן רכישה״", "פטור ממכרז", "@", "חייב להיות זהה לכתוב בקובץ. עדיף עילת הפטור המדויקת, אם היא רשומה.")]
for i, (nm, lab, v, fmt, note) in enumerate(PARAM, top + 1):
    put(ws, i, 1, lab)
    put(ws, i, 2, v, bold=True, bg=YEL, fmt=fmt, h="center", v_="center")
    put(ws, i, 3, note, wrap=False, color="4A5160", size=10, border=False)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{T}'!$B${i}")
r = top + len(PARAM) + 2
put(ws, r, 1, "קודם: תקינות הנתונים", bold=True, size=13, border=False)
CHECK = [("שורות בגיליון", f"=COUNTA({rng('A')})", ""),
         ("שורות שהסכום בהן אינו מספר", f"=COUNTA({rng('D')})-COUNT({rng('D')})", "אם אינו 0, הסכומים נשמרו כטקסט והבדיקה תחסיר."),
         ("שורות שהתאריך בהן אינו תאריך", f"=COUNTA({rng('B')})-COUNT({rng('B')})", "אם אינו 0, בדיקת הפיצול תחסיר."),
         ("שורות בלי קוד ספק", f"=COUNTA({rng('A')})-COUNTA({rng('C')})", "עדיף קוד ספק או ח״פ, ולא שם."),
         ("סכום אפס או שלילי", f"=COUNTIF({rng('D')},\"<=0\")", "זיכויים וביטולים. להחליט אם נכללים, ולתעד."),
         ("הזמנות שנבדקות", f"=SUM({rng('H')})", "אחרי איחוד שורות של אותה הזמנה."),
         ("מהן עד התקרה", f"=SUM({rng('I')})", ""),
         ("מהן מעל התקרה", f"=B{r + 6}-B{r + 7}", "הזמנה מעל התקרה באותו אופן רכישה פירושה שיש עילות נוספות."),
         ("צירופים של ספק, סכום ותאריך שחוזרים", f"=SUM({rng('P')})", "חשד לכפילות. בודקים את המטרה ואת החשבוניות.")]
for i, (lab, f, note) in enumerate(CHECK, r + 1):
    put(ws, i, 1, lab)
    put(ws, i, 2, f, bold=True, fmt="#,##0", h="center")
    put(ws, i, 3, note, wrap=False, color="4A5160", size=10, border=False)
CK = {k: r + 1 + i for i, k in enumerate(("rows", "badsum", "baddate", "nosup", "neg", "tested", "under", "over", "dup"))}
r += len(CHECK) + 2
put(ws, r, 1, "בדיקה 1: צבירה מתחת לתקרה", bold=True, size=13, border=False)
r += 1
for c, t in enumerate(["מדרגה", "מעל", "עד", "הזמנות"], 1):
    put(ws, r, c, t, bold=True, color="FFFFFF", bg=INK, h="right" if c == 1 else "center")
B0 = r + 1
for i in range(15):
    q = B0 + i
    k = i - 10
    put(ws, q, 2, f"=p_cap+({k})*p_step", fmt="#,##0", h="center")
    put(ws, q, 3, f"=B{q}+p_step", fmt="#,##0", h="center")
    put(ws, q, 1, f'=TEXT(B{q},"#,##0")&" עד "&TEXT(C{q},"#,##0")', bold=i == 9, bg=YEL if i == 9 else None)
    put(ws, q, 4, f'=COUNTIFS({rng("G")},">"&B{q},{rng("G")},"<="&C{q},{rng("H")},1)', bold=i == 9, bg=YEL if i == 9 else None, h="center", fmt="0")
B1 = B0 + 14
put(ws, B1 + 1, 1, "חלק המדרגה האחרונה מתוך עשר המדרגות שעד התקרה")
put(ws, B1 + 1, 4, f"=IF(SUM(D{B0}:D{B0 + 9})=0,0,D{B0 + 9}/SUM(D{B0}:D{B0 + 9}))", bold=True, fmt="0%", h="center")
ws.row_dimensions[B1 + 1].height = 32
put(ws, B1 + 2, 1, "אצל מבקר המדינה, תקשוב, 2019 עד 2021")
put(ws, B1 + 2, 4, "=531/1183", fmt="0%", h="center")
put(ws, B1 + 2, 5, "531 מתוך 1,183 הזמנות. תקציר, עמ׳ 26.", wrap=False, border=False, size=10, color="4A5160")
ws.row_dimensions[B1 + 2].height = 32
put(ws, B1 + 3, 1, "מה זה מראה: איפה כדאי לפתוח תיקים. מה זה לא מראה: שסכום הותאם לתקרה. גם הזמנת מסגרת שתוקצבה עד התקרה יוצרת את התבנית.", wrap=False, border=False, color=BLUE, bold=True)
ch = BarChart()
ch.type, ch.style, ch.gapWidth, ch.roundedCorners = "col", 10, 25, False
ch.title, ch.legend = "מספר הזמנות לפי סכום", None
ch.title.overlay = False
ch.add_data(Reference(ws, min_col=4, min_row=B0, max_row=B1), titles_from_data=False)
ch.set_categories(Reference(ws, min_col=2, min_row=B0, max_row=B1))
se = ch.series[0]
se.graphicalProperties.solidFill, se.graphicalProperties.line.solidFill = BLUE, BLUE
pt = DataPoint(idx=9)
pt.graphicalProperties.solidFill, pt.graphicalProperties.line.solidFill = YEL, INK
se.dPt.append(pt)
ch.x_axis.delete = ch.y_axis.delete = False
ch.x_axis.title, ch.y_axis.title = "הגבול התחתון של המדרגה, ש״ח", None
ch.x_axis.title.overlay = False
ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill=LINE))
ch.height, ch.width = 9.2, 21
ws.add_chart(ch, f"E{B0 - 1}")
r = B1 + 6
put(ws, r, 1, "בדיקה 2: הזמנות לאותו ספק בתוך החלון, שיחד עוברות את התקרה", bold=True, size=13, wrap=False, border=False)
put(ws, r + 1, 1, "קבוצות שנמצאו")
put(ws, r + 1, 2, f"=COUNT({rng('M')})", bold=True, bg=YEL, h="center")
G0 = r + 3
for c, t in enumerate(["ההזמנה הראשונה בקבוצה", "ספק", "מתאריך", "הזמנות בחלון", "סכום יחד", "מעל התקרה ב", "שורה בגיליון"], 1):
    put(ws, G0 - 1, c, t, bold=True, color="FFFFFF", bg=INK, h="center" if c > 1 else "right", v_="center")
for i in range(25):
    q = G0 + i
    m = f"MATCH({i + 1},{rng('M')},0)"
    pick = lambda c: f'=IFERROR(INDEX({rng(c)},{m}),"")'
    for c, (f, fmt) in enumerate(((pick("A"), "0"), (pick("C"), "0"), (pick("B"), "d.m.yyyy"), (pick("K"), "0"), (pick("L"), "#,##0.00"),
                                  (f'=IF(E{q}="","",E{q}-p_cap)', "#,##0.00"), (f'=IFERROR({m}+1,"")', "0")), 1):
        put(ws, q, c, f, fmt=fmt, h="center" if c > 1 else "right")
r = G0 + 26
put(ws, r - 1, 1, "מוצגות עד 25 קבוצות. כולן מסומנות בגיליון ״הזמנות״ בעמודה M. קבוצה אינה פיצול: בודקים אם זה אותו שירות, מתי נודע הצורך, ומה עילת הפטור.", wrap=False, border=False, color=BLUE, bold=True)
r += 1
put(ws, r, 1, "בדיקה 3: תקרה שנתית לספק", bold=True, size=13, wrap=False, border=False)
put(ws, r + 1, 1, "הסכום הגבוה ביותר לספק ב-12 חודשים רצופים")
put(ws, r + 1, 2, f"=MAX({rng('N')})", bold=True, fmt="#,##0.00", h="center")
put(ws, r + 2, 1, "ספקים מעל התקרה השנתית")
put(ws, r + 2, 2, f'=IF(p_year="","לא נבדק",SUM({rng("O")}))', bold=True, bg=YEL, h="center")
put(ws, r + 3, 1, "נבדקו רק הזמנות עד התקרה שמופיעות בקובץ. קובץ חלקי אינו מוכיח שאין חריגה.", wrap=False, border=False, color=BLUE, bold=True)
for x in (r + 1, r + 2):
    ws.row_dimensions[x].height = 32
YR = r + 1
SUMM = {"groups": f"B{G0 - 2}", "hot": f"D{B0 + 9}", "year": f"B{YR + 1}", "max": f"B{YR}"}

nd = wb.create_sheet(N)
nd.sheet_view.rightToLeft = True
nd.sheet_properties.tabColor = YEL
HEAD = ["מספר הזמנה", "תאריך יצירה", "קוד ספק", "סכום, ש״ח", "אופן רכישה או עילה", None, "סכום ההזמנה", "נבדקת", "עד התקרה", "ראשונה לספק ביום",
        "הזמנות בחלון", "סכום בחלון", "מספר קבוצה", "סכום ב-12 חודשים", "ספק מעל השנתית", "כפילות חשודה"]
for c, t in enumerate(HEAD, 1):
    if t:
        x = put(nd, 1, c, t, bold=True, color=INK if c < 6 else "FFFFFF", bg=YEL if c < 6 else INK, v_="center")
for c, w in zip("ABCDEFGHIJKLMNOP", (14, 14, 11, 15, 34, 3, 15, 9, 10, 12, 11, 15, 11, 15, 13, 12)):
    nd.column_dimensions[c].width = w
nd.row_dimensions[1].height = 34
nd.freeze_panes = "A2"
Z = NMAX + 1
rr = lambda c: f"${c}$2:${c}${Z}"
rows = list(csv.DictReader(open(SRC / "data" / "orders.csv", encoding="utf-8")))
base, grey = Font(name=F, size=10, color="0000FF"), Font(name=F, size=10, color="4A5160")
for i in range(2, Z + 1):
    if i - 2 < len(rows):
        x = rows[i - 2]
        for c, v in enumerate((int(x["order"]), dt.date.fromisoformat(x["date"]), int(x["supplier"]), float(x["amount"]), x["method"]), 1):
            nd.cell(i, c, v).font = base
    f = [f'=IF(A{i}="","",IF(COUNTIF(A$2:A{i},A{i})=1,SUMIFS({rr("D")},{rr("A")},A{i}),0))',
         f'=IF(A{i}="","",IF(AND(G{i}>0,E{i}=p_how),1,0))',
         f'=IF(A{i}="","",IF(AND(H{i}=1,G{i}<=p_cap),1,0))',
         f'=IF(A{i}="","",IF(I{i}=1,IF(COUNTIFS(C$2:C{i},C{i},B$2:B{i},B{i},I$2:I{i},1)=1,1,0),0))',
         f'=IF(A{i}="","",IF(J{i}=1,COUNTIFS({rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<="&B{i}+p_days),0))',
         f'=IF(A{i}="","",IF(J{i}=1,SUMIFS({rr("G")},{rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<="&B{i}+p_days),0))',
         f'=IF(A{i}="","",IF(AND(K{i}>=2,L{i}>p_cap),MAX(M$1:M{i - 1})+1,""))',
         f'=IF(A{i}="","",IF(J{i}=1,SUMIFS({rr("G")},{rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<"&EDATE(B{i},12)),0))',
         f'=IF(A{i}="","",IF(AND(p_year<>"",N{i}>p_year),IF(SUMIFS(O$1:O{i - 1},C$1:C{i - 1},C{i})=0,1,0),0))',
         f'=IF(A{i}="","",IF(H{i}=1,IF(COUNTIFS(C$2:C{i},C{i},G$2:G{i},G{i},B$2:B{i},B{i},H$2:H{i},1)=2,1,0),0))']
    for c, v in enumerate(f, 7):
        nd.cell(i, c, v).font = grey
    nd.cell(i, 2).number_format = "d.m.yyyy"
    for c in (4, 7, 12, 14):
        nd.cell(i, c).number_format = "#,##0.00"
nd.conditional_formatting.add(f"A2:P{Z}", FormulaRule(formula=['AND(ISNUMBER($M2),$A2<>"")'], fill=fill(YEL)))

# ------------------------------------------------------------------ versions and vendor terms
V = J("versions")
ws, top = sheet("השוואת תקנות", "תקנות חובת המכרזים, פרק ה׳: נוסח ישן מול נוסח 2022",
                ["נוסח ישן מאתר הביטוח הלאומי, נוסח 2022 מחוברת החשב הכללי. 17 הבדלים. הופק ב-23.12.2026, והסכומים נבדקו מול שני הנוסחים.",
                 "הנוסח הישן אינו נושא תאריך. לפי הערות הנוסח, רוב השינויים הם מ-2009. לפני שמצטטים מאמתים את הנוסח העדכני."], (5, 24, 58, 58, 46, 30))
grid(ws, top, ["#", "תקנה", "הנוסח הישן", "נוסח 2022", "משמעות", "מה לבדוק אצלנו"], [[int(x[0]), *x[1:]] for x in V[1:]], inputs=1, bold=(1,), center=(0,))
Q = J("terms")
ws, top = sheet("תנאי ספקים", "מה כתוב בעמודי הספקים על המידע שמזינים",
                ["חמישה עמודים רשמיים של Anthropic, OpenAI ו-Google, בתאריכים שבטבלה. 54 הציטוטים הושוו למקור. ״לא מופיע בעמוד״ אינו ״לא״.",
                 "העמודים מתעדכנים ואינם מחליפים את ההסכם. חשבון Google של ארגון כפוף לעמוד אחר, שלא נבדק. לפני שמצטטים, פותחים שוב ושומרים עותק עם תאריך."], (24, 44, 50, 50, 50, 50, 48, 28))
grid(ws, top, ["המסלול ותאריך העמוד", "על מה הוא חל", "משמש לאימון כברירת מחדל?", "איך מבטלים", "אנשים עשויים לקרוא?", "כמה זמן נשמר", "במה מנהל המערכת שולט", "מה כתוב בהסכם שלנו"], Q[1:], inputs=1, bold=(0,), size=10)

# ------------------------------------------------------------------ sources
ws, top = sheet("מקורות", "המקורות", "כולם פומביים. נבדקו ב-23.12.2026. לפני ציטוט בדוח פותחים את המהדורה העדכנית.", (62, 46, 90))
grid(ws, top, ["המקור", "למה שימש", "קישור"], [[t, u, l] for t, u, l in SOURCES], bold=(0,))
for q in range(top + 1, top + 1 + len(SOURCES)):
    x = ws.cell(q, 3)
    x.hyperlink = x.value
    x.font = Font(name=F, size=10, color=BLUE, underline="single")
    x.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True, readingOrder=1)
    ws.row_dimensions[q].height = max(ws.row_dimensions[q].height, 7 + 14.2 * math.ceil(len(x.value) / 80))
ws.auto_filter.ref = None

# ------------------------------------------------------------------ index on the opening sheet
ws = home
IDX = [("חובות 2.6", "86 החובות שבחוזר הרשות: סעיף, אחראי, מועד וראיה. מוסיפים מי אחראי אצלכם ומה המצב.", f"=COUNTA('חובות 2.6'!D{DUTY[0]}:D{DUTY[1]})&\" חובות. בלי אחראי כתוב: \"&COUNTIF('חובות 2.6'!E{DUTY[0]}:E{DUTY[1]},\"לא נקבע\")&\". בלי מועד כתוב: \"&COUNTIF('חובות 2.6'!F{DUTY[0]}:F{DUTY[1]},\"לא נקבע\")&\".\""),
       ("לוח 2027", "המועדים לפי שנת הכספים של החברה.", "=\"דוח ביצוע: עד \"&TEXT('לוח 2027'!B5+29,\"d.m.yyyy\")"),
       ("ביקורת שימוש בבינה", "עשר בדיקות על שימוש עובדים בכלים: קריטריון, ציטוט, מעמד, מסמך ומחזיק.", "מתחילים בבדיקות 3, 2 ו-5."),
       ("ביקורת פטור ממכרז", "12 בדיקות לפי התקנות שחלות על חברה ממשלתית.", "קודם מאמתים את נוסח התקנות."),
       ("בקשת מסמכים", "34 מסמכים ושמונה שאלות לריאיון.", "לפני משלוח מוחקים את עמודת הבדיקות."),
       ("נייר עבודה", "תבנית לתיעוד שימוש בכלי, עם דוגמה אמיתית.", "שדות, אחד לכל משימה."),
       ("בדיקת הזמנות", "צבירה מתחת לתקרה, פיצול ותקרה שנתית. רץ על הקובץ שלכם.", f"=\"בקובץ הטעון: \"&'{T}'!{SUMM['hot']}&\" במדרגה האחרונה, \"&'{T}'!{SUMM['groups']}&\" קבוצות, \"&'{T}'!{SUMM['year']}&\" מעל התקרה השנתית.\""),
       ("הזמנות", "הנתונים. מדביקים בעמודות A עד E, החל בשורה 2.", f"עד {NMAX:,} שורות."),
       ("השוואת תקנות", "17 הבדלים בפרק ה׳, ישן מול 2022.", "רלוונטי למחזור של 500 מיליון עד מיליארד."),
       ("תנאי ספקים", "שבעה מסלולים של Claude, ChatGPT ו-Gemini, עם ציטוט מכל עמוד.", "משווים להסכם של החברה."),
       ("מקורות", "קישור לכל מסמך.", "")]
for c, t in enumerate(["גיליון", "מה יש בו", "בקצרה"], 1):
    put(ws, 4, c, t, bold=True, color="FFFFFF", bg=INK, v_="center")
for i, (n, d, k) in enumerate(IDX, 5):
    x = put(ws, i, 1, n, bold=True, color=BLUE, v_="center")
    x.hyperlink = f"#'{n}'!A1"
    x.font = Font(name=F, size=11, bold=True, color=BLUE, underline="single")
    put(ws, i, 2, d, v_="center")
    put(ws, i, 3, k, v_="center")
    ws.row_dimensions[i].height = 34
r = 5 + len(IDX) + 1
put(ws, r, 1, "איך עובדים", bold=True, size=13, border=False)
for i, (t, bg) in enumerate([("צהוב: ממלאים. כותרת צהובה פירושה עמודה שלכם.", YEL),
                             ("שחור ולבן: תוכן שהופק מהמסמכים ונבדק. אפשר לשנות לפי הצורך.", None),
                             ("גיליון ״הזמנות״: עמודות G עד P מחושבות. לא מדביקים עליהן.", None),
                             ("קובץ עם נתוני ספקים או עובדים שומרים בחברה. לא מעלים אותו לכלי שלא אושר.", None),
                             ("התוכן הופק בעזרת Claude מהמסמכים שבגיליון ״מקורות״. הוא חומר עזר, ואינו ייעוץ משפטי.", None)], r + 1):
    put(ws, i, 1, t, wrap=False, border=False, bg=bg)
    if bg:
        for c in (2,):
            ws.cell(i, c).fill = fill(bg)
ws.freeze_panes = None

want = [x[0] for x in IDX]
wb._sheets = [home] + [wb[n] for n in want]
wb.active = 0
for w in wb.worksheets:
    w.sheet_view.tabSelected = w is home
wb.save(OUT)
print("built", OUT.name, len(wb.sheetnames), "sheets")
