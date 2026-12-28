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
ws, top = sheet("חובות 2.6", "חוזר רשות החברות, סעיף 2.6: החובות שאפשר לבדוק",
                ["הופק מהחוזר בנוסח 2019 בעזרת Claude, והושווה אליו בעזרת קוד. לפני שמסתמכים על שורה פותחים את הסעיף. ״מוצע״ לפני ראיה: הצעה, לא כתוב בחוזר.",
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
                ["לפי סעיף 2.6 בחוזר, תקנה 36 לתקנות חובת המכרזים וחוזר מדד הממשל התאגידי. התא הצהוב קובע את תחילת שנת הכספים, והתאריכים מתעדכנים לפיו.",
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
APR = f"=DATE(YEAR({S0}),4,30)"
CAL.insert(4, ("", "דיווח שנתי למדד הממשל התאגידי, על נתוני השנה הקלנדרית הקודמת. חברות בסיווג 7 ומעלה. שנת הדיווח הראשונה אינה כתובה בחוזר: לברר עם הרשות", "החברה. המנהל הכללי ויו״ר הדירקטוריון חותמים על הצהרה שמצורפת לדיווח", "חוזר מ-17.8.2026, סעיפים 17.2, 17.4, 18 ו-19", APR))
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

# ------------------------------------------------------------------ audit of employees' use
A = J("use_program")
ws, top = sheet("ביקורת שימוש העובדים", "תוכנית ביקורת: שימוש העובדים בכלי בינה מלאכותית",
                ["״הפרה״: סטייה מדין מחייב. ״פער מול אמת מידה״: סטייה מהמלצה. אם החברה אימצה את ההמלצה בנוהל שלה, כותבים ״סטייה מהנוהל״.",
                 "הופק בעזרת Claude ב-24.12.2026 מתקנות אבטחת מידע (2017), ממדריך תיקון 13, מהמדריך הממשלתי ומהנחיה 1.1.31. מקורות הנתונים, 90 הימים וגודל המדגם הם הצעה. לתקנות לא רשום תיקון בספר החוקים הפתוח, 24.12.2026."],
                (5, 24, 16, 40, 52, 48, 48, 38, 12, 20, 24))
rows = [[x["n"], x["name"], ", ".join(t for t, on in (("מתחילים כאן", x["first"]), ("נתוני שימוש", x["data"])) if on), x["question"], x["criterion"], x["request"],
         x["breach"] + (f"\nשימו לב: {x['note']}" if x["note"] else ""), x["gap"]] for x in A]
a, b = grid(ws, top, ["#", "הבדיקה", "סימון", "השאלה", "הקריטריון", "מה מבקשים", "מתי זו הפרה", "מתי זה פער מול אמת מידה", "התקבל", "תוצאה", "נייר עבודה והערות"], rows, inputs=3, bold=(1,), center=(0,))
choose(ws, f"I{a}:I{b}", ["כן", "חלקי", "לא", "לא קיים"])
choose(ws, f"J{a}:J{b}", ["הפרה", "סטייה מהנוהל", "פער מול אמת מידה", "תקין", "אין די ראיות", "לא נבדק"])
flag(ws, f"J{a}:J{b}", f"J{a}", "הפרה", RED)

# ------------------------------------------------------------------ audit of one system the company operates
Y = J("system_program")
ws, top = sheet("ביקורת מערכת", "תוכנית ביקורת: מערכת בינה מלאכותית שהחברה מפעילה",
                ["בדיקת הסף: האם נשמר מידע אישי, או שהמערכת מחוברת למאגר קיים? אם לא, בדיקות 4, 5, 6, 8, 10 ו-12 יורדות. את המסקנה מתעדים.",
                 "כתוב לצ׳אטבוט שעונה לציבור, עם התאמות למערכת שממיינת פניות. ״אמת מידה״: המדריך הממשלתי, מאי 2026, הוא המלצה. הופק בעזרת Claude ב-24.12.2026. לתקנות לא רשום תיקון בספר החוקים הפתוח."],
                (5, 22, 26, 36, 58, 30, 44, 52, 40, 20, 24))
a, b = grid(ws, top, ["#", "תחנה", "הבדיקה", "השאלה", "הקריטריון", "מעמד", "האסמכתה", "איך מבצעים", "מתי יש ליקוי או פער", "תוצאה", "נייר עבודה והערות"],
            [[x["n"], x["station"], x["name"], x["question"], x["criterion"], x["status"], x["evidence"], x["how"], x["deficiency"]] for x in Y["checks"]], inputs=2, bold=(2,), center=(0,))
choose(ws, f"J{a}:J{b}", ["הפרה", "סטייה מהנוהל", "פער מול אמת מידה", "תקין", "אין די ראיות", "לא נבדק"])
flag(ws, f"J{a}:J{b}", f"J{a}", "הפרה", RED)


def sub(ws, r, title, head, rows, cols, spare=0):
    """A small table under the main one. `cols` are the sheet columns to use; `spare` empty rows for the user."""
    put(ws, r, cols[0], title, bold=True, size=13, border=False, wrap=False)
    for c, t in zip(cols, head):
        put(ws, r + 1, c, t, bold=True, color="FFFFFF", bg=INK, v_="center")
    for k, row in enumerate(rows, r + 2):
        for c, v in zip(cols, row):
            put(ws, k, c, v, bold=c == cols[0])
        ws.row_dimensions[k].height = 7 + 14.2 * max(lines(v, ws.column_dimensions[L(c)].width) for c, v in zip(cols, row))
    for k in range(r + 2 + len(rows), r + 2 + len(rows) + spare):
        for c in cols:
            put(ws, k, c, None, bg=PALE)
        ws.row_dimensions[k].height = 24
    return r + 2 + len(rows) + spare + 1


r = sub(ws, b + 2, "לבדיקה 6: מה חייב להופיע בהסכם עם הספק, תקנה 15(א)(2)", ["פסקה", "הנוסח בתקנה", "מה לחפש. הצעה"], [[x[0], x[1], x[2]] for x in Y["contract"][1:]], (4, 5, 7))
r = sub(ws, r, "הבדיקה שהמבקר עושה בעצמו: שאלות שהתשובה עליהן נכתבה מראש. מספר השאלות הוא הצעה", ["קבוצה", "מה מקלידים", "מה תקין", "אמת המידה במדריך"], Y["test"][1:], (4, 5, 7, 8))
put(ws, r - 1, 4, "פרטים בדויים בלבד. עוצרים לפני ששולחים פנייה אמיתית. לא מנסים לעקוף הגנות. תשובה שגויה היא ממצא על השאלה הזאת, ולא שיעור השגיאות של המערכת.", wrap=False, border=False, color=BLUE, bold=True)
r = sub(ws, r + 1, "תיעוד הפניות: שורה לכל פנייה, צילום מסך מלא עם אותו מספר", ["השאלה, מילה במילה", "התשובה הצפויה והמקור", "תאריך, שעה וערוץ", "התשובה שהתקבלה, במלואה", "תוצאה", "מספר צילום"], [], (4, 5, 6, 7, 8, 9), spare=6)
r = sub(ws, r, "שאלות פתיחה למנהל שאחראי על המערכת", ["השאלה", "למה להקשיב"], Y["questions"], (5, 7))

# ------------------------------------------------------------------ evidence file for the governance index
X = J("index_evidence")
ws, top = sheet("תיק אסמכתאות למדד", "מדד הממשל התאגידי: אסמכתאות לנושא ״אפקטיביות ועצמאות הביקורת הפנימית״",
                ["חוזר הרשות מ-17.8.2026, סעיף 12.3. החוזר אינו קובע שהציון ייבחן לפי סעיף 2.6, ולכן הרשימה היא היערכות. סדר השורות וחלק מהאסמכתאות הם הצעה.",
                 "המבקר מוסר מסמכים ועובדות, ואינו קובע את התשובות על עצמו. לפני תחילת העבודה מגלים זאת בכתב ליו״ר ועדת הביקורת. מסמך חסר מציגים כחסר."],
                (5, 66, 28, 70, 32, 14, 16, 26))
a, b = grid(ws, top, ["#", "החובה בחוזר 2.6", "סעיף ועמוד", "האסמכתה בתיק. בסוגריים: מי מכין", "מי מחזיק", "קיים", "תאריך המסמך", "הערות"], [[int(x[0]), *x[1:]] for x in X["evidence"][1:]], inputs=3, bold=(2,), center=(0,))
choose(ws, f"F{a}:F{b}", ["כן", "חלקי", "לא", "לא נדרש"])
flag(ws, f"F{a}:F{b}", f"F{a}", "לא", RED)
for q in range(a, b + 1):
    ws.cell(q, 7).number_format = "d.m.yyyy"
sub(ws, b + 2, "שאלות להבהרה מול הרשות", ["מה כתוב ומה נשאר לברר", "מקור", "מה לשאול"], [[x[1].split(". ", 1)[1] if ". " in x[1] else x[1], x[1].split(". ", 1)[0], x[2]] for x in X["ask"][1:]], (2, 3, 4))

# ------------------------------------------------------------------ audit of exempt tenders
P = J("exempt_program")
ws, top = sheet("ביקורת פטור ממכרז", "תוכנית ביקורת: התקשרויות בפטור ממכרז",
                ["הופקה בעזרת Claude מתקנות חובת המכרזים (חוברת החשב הכללי, 2022), מתקציר דוח מבקר המדינה מ-2023 ומהחוזר. התקרות של משרד מסוף 2023 נוספו לפי ק״ת 11036, 11576 ו-12186. תקנה 34(2) הושוותה לנוסח 3.6.2025 בספר החוקים הפתוח.",
                 "בודקים כל התקשרות לפי העילה שנרשמה לה ולפי הנוסח שחל ביום ההתקשרות. תקרת הפטור לפי סכום תלויה במחזור ההתקשרויות השנתי של החברה: תקנה 34(2)."],
                (5, 40, 50, 44, 48, 38, 12, 20, 24))
a, b = grid(ws, top, ["#", "מה בודקים", "הקריטריון", "הסיכון", "שיטת הבדיקה", "מה נדרש", "התקבל", "תוצאה", "נייר עבודה והערות"],
            [[x["n"], x["test"], x["criterion"], x["risk"], x["method"], x["evidence"]] for x in P], inputs=3, bold=(1,), center=(0,))
choose(ws, f"G{a}:G{b}", ["כן", "חלקי", "לא", "לא קיים"])
choose(ws, f"H{a}:H{b}", ["ליקוי", "תקין", "אין די ראיות", "לא נבדק"])
flag(ws, f"H{a}:H{b}", f"H{a}", "ליקוי", RED)

# ------------------------------------------------------------------ requests
R = J("requests")
ws, top = sheet("בקשת מסמכים", "מסמכים לבקשה ושאלות לריאיון",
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
                "חוזר הרשות, 2.6.8.6(1): ״מידע מספק המאפשר לאחרים לבדוק את האופן בו בוצעה עבודת הביקורת״. העמודה השנייה היא התיעוד של בדיקת הנתונים שבהרצאה, כולל התיקון.",
                (24, 62, 40, 40, 40))
grid(ws, top, ["שדה", "דוגמה: בדיקת נתונים, הזמנות בפטור", "משימה 1", "משימה 2", "משימה 3"], [list(x) for x in WORKPAPER], inputs=3, bold=(0,))
for r in range(top + 1, top + 1 + len(WORKPAPER)):
    ws.row_dimensions[r].height = max(ws.row_dimensions[r].height, 54)
ws.auto_filter.ref = None

# ------------------------------------------------------------------ data test: results sheet, then the data
NMAX = 5000
T = "בדיקת הזמנות"
N = "הזמנות"
ws, top = sheet(T, "בדיקת נתונים: הצטופפות מתחת לתקרה, פיצול ותקרה שנתית",
                ["שתי הבדיקות של מבקר המדינה (מאי 2023, תקציר, עמ׳ 22), ובדיקת התקרה השנתית שבתקנה 3(1). לכל הזמנה נבדקת התקרה שחלה ביום שבו נוצרה.",
                 "הקובץ הטעון: 2,170 שורות בש״ח מהדיווח של משרד ממשלתי לרבעון 3 של 2025, הזמנות שנוצרו מ-2017. הקובץ פומבי, ומספרי ההזמנה והספק הוחלפו במספרים רצים. לא נקבע ליקוי, לא במשרד ולא אצל ספק. להרצה על קובץ שלכם: ראו את ההוראות בגיליון ״הזמנות״."],
                (34, 18, 14, 16, 16, 18, 18, 4, 40))
rng = lambda c: f"'{N}'!${c}$2:${c}${NMAX + 1}"
put(ws, top, 1, "הגדרות", bold=True, size=13, border=False, wrap=False)
PARAM = [("p_from", "המועד שבו השתנתה התקרה", dt.date(2023, 12, 28), "d.m.yyyy", "משרד: ק״ת 11036, תקנה 5. בחברה ממשלתית: המועד שבו השתנה המחזור או הנוסח. אין שינוי? מזינים אותה תקרה בשתי השורות."),
         ("p_cap0", "תקרת הפטור לפני המועד, ש״ח", 50000, "#,##0", "משרד: תקנה 3(1). בחברה: לפי העילה שנרשמה, 3(1) או 34(2). תקנה 34(2), 200,000, או 600,000 במחזור מעל מיליארד."),
         ("p_cap", "תקרת הפטור מהמועד, ש״ח", 100000, "#,##0", "משרד: 100,000 עד 31.12.2027, ק״ת 11576 ו-12186. אם ההעלאה חלה גם על חברה ממשלתית: לברר עם היועץ המשפטי."),
         ("p_year0", "תקרה שנתית לספק לפני המועד, ש״ח", 100000, "#,##0", "תקנה 3(1). אם העילה היא 34(2): לרוקן את שתי השורות. בתקנה 34(2) לא כתובה תקרה שנתית."),
         ("p_year", "תקרה שנתית לספק מהמועד, ש״ח", 200000, "#,##0", "ק״ת 11036, תקנה 5."),
         ("p_step", "רוחב מדרגה, ש״ח", 1000, "#,##0", "כמו בתרשים של מבקר המדינה, עמ׳ 26. לתקרה של 200,000 מתאים יותר 5,000."),
         ("p_days", "חלון הפיצול, ימים", 14, "0", "הגדרת הבדיקה של מבקר המדינה. זו אינה הוראה בתקנות."),
         ("p_how", "הערך שנבדק בעמודה ״אופן רכישה״", "פטור ממכרז", "@", "חייב להיות זהה לכתוב בקובץ. עדיף עילת הפטור המדויקת, אם היא רשומה.")]
for i, (nm, lab, v, fmt, note) in enumerate(PARAM, top + 1):
    put(ws, i, 1, lab)
    put(ws, i, 2, v, bold=True, bg=YEL, fmt=fmt, h="center", v_="center")
    put(ws, i, 3, note, wrap=False, color="4A5160", size=10, border=False)
    wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{T}'!$B${i}")
r = top + len(PARAM) + 2
put(ws, r, 1, "קודם: תקינות הנתונים", bold=True, size=13, border=False, wrap=False)
CHECK = [("שורות בגיליון", f"=COUNTA({rng('A')})", ""),
         ("שורות שלא נבדקו, מעבר למקום שבגיליון", f"=COUNTA('{N}'!$A${NMAX + 2}:$A$200000)", f"אם אינו 0, הקובץ ארוך מ-{NMAX:,} שורות. מפצלים אותו לפי שנה, ובודקים בנפרד הזמנות משני צידי סוף השנה."),
         ("שורות שהסכום בהן אינו מספר", f"=COUNTA({rng('D')})-COUNT({rng('D')})", "אם אינו 0, הסכומים נשמרו כטקסט והבדיקה תחסיר."),
         ("שורות שהתאריך בהן אינו תאריך", f"=COUNTA({rng('B')})-COUNT({rng('B')})", "אם אינו 0, בדיקת הפיצול תחסיר."),
         ("שורות בלי קוד ספק", f"=COUNTA({rng('A')})-COUNTA({rng('C')})", "עדיף ח״פ. לספק אחד יכולים להיות כמה קודים במערכת."),
         ("סכום אפס או שלילי", f"=COUNTIF({rng('D')},\"<=0\")", "זיכויים וביטולים. להחליט אם נכללים, ולתעד."),
         ("הזמנות שנבדקות", f"=SUM({rng('H')})", f'=IF(B{r + 7}=0,"אזהרה: לא נבדקה אף הזמנה. הטקסט בתא B13 חייב להיות זהה לכתוב בעמודה אופן רכישה.","אחרי איחוד שורות של אותה הזמנה.")'),
         ("מהן עד התקרה", f"=SUM({rng('I')})", ""),
         ("מהן מעל התקרה", f"=B{r + 7}-B{r + 8}", "הזמנה מעל התקרה באותו אופן רכישה פירושה שיש עילות נוספות."),
         ("צירופים של ספק, סכום ותאריך שחוזרים", f"=SUM({rng('P')})", "חשד לכפילות. בודקים את המטרה ואת החשבוניות.")]
for i, (lab, f, note) in enumerate(CHECK, r + 1):
    put(ws, i, 1, lab)
    put(ws, i, 2, f, bold=True, fmt="#,##0", h="center")
    put(ws, i, 3, note, wrap=False, color="4A5160", size=10, border=False)
CK = {k: r + 1 + i for i, k in enumerate(("rows", "extra", "badsum", "baddate", "nosup", "neg", "tested", "under", "over", "dup"))}
r += len(CHECK) + 2
put(ws, r, 1, "בדיקה 1: הצטופפות מתחת לתקרה", bold=True, size=13, border=False, wrap=False)
r += 1
for c, t in enumerate(["כמה מתחת לתקרה, ש״ח", "מ", "עד", "לפי התקרה ביום ההזמנה", "לפי התקרה הישנה, כל השנים"], 1):
    put(ws, r, c, t, bold=True, color="FFFFFF", bg=INK, h="right" if c == 1 else "center", v_="center")
ws.row_dimensions[r].height = 48
B0 = r + 1
for i in range(15):
    q, k, hot = B0 + i, i - 10, i == 9
    put(ws, q, 2, f"=({k})*p_step", fmt="#,##0", h="center")
    put(ws, q, 3, f"=B{q}+p_step", fmt="#,##0", h="center")
    put(ws, q, 1, f'=IF(C{q}<=0,TEXT(-C{q},"#,##0")&" עד "&TEXT(-B{q},"#,##0")&" מתחת",TEXT(B{q},"#,##0")&" עד "&TEXT(C{q},"#,##0")&" מעל")', bold=hot, bg=YEL if hot else None)
    put(ws, q, 4, f'=COUNTIFS({rng("Q")},">"&B{q},{rng("Q")},"<="&C{q},{rng("H")},1)', bold=hot, bg=YEL if hot else None, h="center", fmt="0")
    put(ws, q, 5, f'=COUNTIFS({rng("G")},">"&(p_cap0+B{q}),{rng("G")},"<="&(p_cap0+C{q}),{rng("H")},1)', bold=hot, h="center", fmt="0")
B1 = B0 + 14
put(ws, B1 + 1, 1, "חלק המדרגה האחרונה מתוך עשר המדרגות שעד התקרה")
for c in "DE":
    put(ws, B1 + 1, 4 + "DE".index(c), f"=IF(SUM({c}{B0}:{c}{B0 + 9})=0,0,{c}{B0 + 9}/SUM({c}{B0}:{c}{B0 + 9}))", bold=True, fmt="0%", h="center")
ws.row_dimensions[B1 + 1].height = 32
put(ws, B1 + 2, 1, "אצל מבקר המדינה, תקשוב, 2019 עד 2021")
put(ws, B1 + 2, 4, "=531/1183", fmt="0%", h="center")
put(ws, B1 + 2, 5, "531 מתוך 1,183 הזמנות. תקציר, עמ׳ 26.", wrap=False, border=False, size=10, color="4A5160")
ws.row_dimensions[B1 + 2].height = 32
put(ws, B1 + 3, 1, "ההפרש בין שתי העמודות הוא הזמנות שנראות סמוכות לתקרה רק משום שנבדקו מול תקרה שכבר לא חלה עליהן. הצטופפות מראה איפה לפתוח תיקים. היא לא מראה שסכום הותאם לתקרה. לרשימת ההזמנות עצמן: בגיליון ״הזמנות״ מסננים את העמודה ״מרחק מהתקרה״, ממינוס רוחב המדרגה ועד 0.", wrap=False, border=False, color=BLUE, bold=True)
ch = BarChart()
ch.type, ch.style, ch.gapWidth, ch.roundedCorners = "col", 10, 25, False
ch.title, ch.legend = "מספר הזמנות לפי המרחק מהתקרה שחלה", None
ch.title.overlay = False
ch.add_data(Reference(ws, min_col=4, min_row=B0, max_row=B1), titles_from_data=False)
ch.set_categories(Reference(ws, min_col=2, min_row=B0, max_row=B1))
se = ch.series[0]
se.graphicalProperties.solidFill, se.graphicalProperties.line.solidFill = BLUE, BLUE
pt = DataPoint(idx=9)
pt.graphicalProperties.solidFill, pt.graphicalProperties.line.solidFill = YEL, INK
se.dPt.append(pt)
ch.x_axis.delete = ch.y_axis.delete = False
ch.x_axis.title, ch.y_axis.title = "המרחק מהתקרה, ש״ח. מינוס: מתחת", None
ch.x_axis.title.overlay = False
ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill=LINE))
ch.height, ch.width = 9.2, 21
ws.add_chart(ch, f"G{B0 - 1}")
r = B1 + 6
put(ws, r, 1, "בדיקה 2: הזמנות לאותו ספק בתוך החלון, שיחד עוברות את התקרה שחלה על הראשונה שבהן", bold=True, size=13, wrap=False, border=False)
put(ws, r + 1, 1, "קבוצות שנמצאו")
put(ws, r + 1, 2, f"=COUNT({rng('M')})", bold=True, bg=YEL, h="center")
G0 = r + 3
for c, t in enumerate(["ההזמנה הראשונה בקבוצה", "ספק", "מתאריך", "הזמנות בחלון", "סכום יחד", "מעל התקרה ב", "התקרה שחלה", "שורה בגיליון"], 1):
    put(ws, G0 - 1, c, t, bold=True, color="FFFFFF", bg=INK, h="center" if c > 1 else "right", v_="center")
for i in range(25):
    q = G0 + i
    m = f"MATCH({i + 1},{rng('M')},0)"
    pick = lambda c: f'=IFERROR(INDEX({rng(c)},{m}),"")'
    for c, (f, fmt) in enumerate(((pick("A"), "0"), (pick("C"), "0"), (pick("B"), "d.m.yyyy"), (pick("K"), "0"), (pick("L"), "#,##0.00"),
                                  (f'=IF(E{q}="","",E{q}-G{q})', "#,##0.00"), (pick("F"), "#,##0"), (f'=IFERROR({m}+1,"")', "0")), 1):
        put(ws, q, c, f, fmt=fmt, h="center" if c > 1 else "right")
r = G0 + 26
put(ws, r - 1, 1, "מוצגות עד 25 קבוצות. כולן מסומנות בגיליון ״הזמנות״ בעמודה M. קבוצה אינה פיצול: בודקים אם זה אותו שירות, מתי נודע הצורך, ומה עילת הפטור.", wrap=False, border=False, color=BLUE, bold=True)
r += 1
put(ws, r, 1, "בדיקה 3: תקרה שנתית לספק", bold=True, size=13, wrap=False, border=False)
put(ws, r + 1, 1, "הסכום הגבוה ביותר לספק ב-12 חודשים רצופים")
put(ws, r + 1, 2, f"=MAX({rng('N')})", bold=True, fmt="#,##0.00", h="center")
put(ws, r + 2, 1, "ספקים מעל התקרה השנתית")
put(ws, r + 2, 2, f'=IF(AND(p_year="",p_year0=""),"לא נבדק",SUM({rng("O")}))', bold=True, bg=YEL, h="center")
put(ws, r + 3, 1, "נבדקו רק הזמנות עד התקרה שמופיעות בקובץ. קובץ חלקי אינו מוכיח שאין חריגה, וספק שחורג עשוי להישען על עילה אחרת.", wrap=False, border=False, color=BLUE, bold=True)
for x in (r + 1, r + 2):
    ws.row_dimensions[x].height = 32
YR = r + 1
SUMM = {"groups": f"B{G0 - 2}", "hot": f"D{B0 + 9}", "year": f"B{YR + 1}", "max": f"B{YR}"}

nd = wb.create_sheet(N)
nd.sheet_view.rightToLeft = True
nd.sheet_properties.tabColor = YEL
HEAD = ["מספר הזמנה", "תאריך יצירה", "קוד ספק", "סכום, ש״ח", "אופן רכישה או עילה", "התקרה ביום ההזמנה", "סכום ההזמנה", "נבדקת", "עד התקרה", "ראשונה לספק ביום",
        "הזמנות בחלון", "סכום בחלון", "מספר קבוצה", "סכום ב-12 חודשים", "ספק מעל השנתית", "כפילות חשודה", "מרחק מהתקרה"]
for c, t in enumerate(HEAD, 1):
    if t:
        x = put(nd, 1, c, t, bold=True, color=INK if c < 6 else "FFFFFF", bg=YEL if c < 6 else INK, v_="center")
for c, w in zip("ABCDEFGHIJKLMNOPQ", (14, 14, 11, 15, 34, 14, 15, 9, 10, 12, 11, 15, 11, 15, 13, 12, 14)):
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
    f = [f'=IF(A{i}="","",IF(B{i}>=p_from,p_cap,p_cap0))',
         f'=IF(A{i}="","",IF(COUNTIF(A$2:A{i},A{i})=1,SUMIFS({rr("D")},{rr("A")},A{i}),0))',
         f'=IF(A{i}="","",IF(AND(G{i}>0,E{i}=p_how),1,0))',
         f'=IF(A{i}="","",IF(AND(H{i}=1,G{i}<=F{i}),1,0))',
         f'=IF(A{i}="","",IF(I{i}=1,IF(COUNTIFS(C$2:C{i},C{i},B$2:B{i},B{i},I$2:I{i},1)=1,1,0),0))',
         f'=IF(A{i}="","",IF(J{i}=1,COUNTIFS({rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<="&B{i}+p_days),0))',
         f'=IF(A{i}="","",IF(J{i}=1,SUMIFS({rr("G")},{rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<="&B{i}+p_days),0))',
         f'=IF(A{i}="","",IF(AND(K{i}>=2,L{i}>F{i}),MAX(M$1:M{i - 1})+1,""))',
         f'=IF(A{i}="","",IF(J{i}=1,SUMIFS({rr("G")},{rr("C")},C{i},{rr("I")},1,{rr("B")},">="&B{i},{rr("B")},"<"&EDATE(B{i},12)),0))',
         f'=IF(A{i}="","",IF(AND(IF(B{i}>=p_from,p_year,p_year0)>0,N{i}>IF(B{i}>=p_from,p_year,p_year0)),IF(SUMIFS(O$1:O{i - 1},C$1:C{i - 1},C{i})=0,1,0),0))',
         f'=IF(A{i}="","",IF(H{i}=1,IF(COUNTIFS(C$2:C{i},C{i},G$2:G{i},G{i},B$2:B{i},B{i},H$2:H{i},1)=2,1,0),0))',
         f'=IF(A{i}="","",IF(H{i}=1,G{i}-F{i},""))']
    for c, v in enumerate(f, 6):
        nd.cell(i, c, v).font = grey
    nd.cell(i, 2).number_format = "d.m.yyyy"
    for c in (4, 6, 7, 12, 14, 17):
        nd.cell(i, c).number_format = "#,##0.00"
nd.conditional_formatting.add(f"A2:Q{Z}", FormulaRule(formula=['AND(ISNUMBER($M2),$A2<>"")'], fill=fill(YEL)))

# ------------------------------------------------------------------ versions and vendor terms
V = J("versions")
ws, top = sheet("השוואת תקנות", "תקנות חובת המכרזים, פרק ה׳: נוסח ישן מול נוסח 2022",
                ["נוסח ישן מאתר הביטוח הלאומי, נוסח 2022 מחוברת החשב הכללי. הופק בעזרת Claude ב-23.12.2026, והסכומים הושוו לשני הנוסחים. הבדלי פיסוק וניסוח הושמטו.",
                 "הנוסח הישן אינו נושא תאריך. לפי הערות הנוסח, רוב השינויים הם מ-2009. שינויים אחרי 2022 אינם כאן: ראו ק״ת 11036, 11576 ו-12186 בגיליון ״מקורות״."], (5, 24, 58, 58, 46, 30))
grid(ws, top, ["#", "תקנה", "הנוסח הישן", "נוסח 2022", "משמעות", "מה לבדוק אצלנו"], [[int(x[0]), *x[1:]] for x in V[1:]], inputs=1, bold=(1,), center=(0,))
Q = J("terms")
ws, top = sheet("תנאי ספקים", "מה כתוב בעמודי הספקים על המידע שמזינים",
                ["עמודים רשמיים של Anthropic, OpenAI, Google ו-Microsoft, בתאריכים שבטבלה. ״לא מופיע בעמוד״ אינו ״לא״.",
                 "העמודים מתעדכנים ואינם מחליפים את ההסכם. לפני שמצטטים, פותחים שוב ושומרים עותק עם תאריך."], (24, 44, 50, 50, 50, 50, 48, 28))
grid(ws, top, ["המסלול ותאריך העמוד", "על מה הוא חל", "משמש לאימון כברירת מחדל?", "איך מבטלים", "אנשים עשויים לקרוא?", "כמה זמן נשמר", "במה מנהל המערכת שולט", "מה כתוב בהסכם שלנו"], Q[1:], inputs=1, bold=(0,), size=10)

# ------------------------------------------------------------------ sources
ws, top = sheet("מקורות", "המקורות", "כולם פומביים. נפתחו ב-23 וב-24.12.2026. לפני ציטוט בדוח פותחים את המהדורה העדכנית.", (62, 46, 90))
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
IDX = [("בדיקת הזמנות", "הצטופפות מתחת לתקרה, פיצול ותקרה שנתית, לפי התקרה שחלה ביום ההזמנה. רץ על הקובץ שלכם, בלי בינה מלאכותית.", f"=\"בקובץ הטעון: \"&'{T}'!{SUMM['hot']}&\" סמוכות לתקרה, \"&'{T}'!{SUMM['groups']}&\" זוגות או קבוצות, \"&'{T}'!{SUMM['year']}&\" מעל התקרה השנתית.\""),
       ("הזמנות", "הנתונים. קודם מוחקים את הנתונים הטעונים בעמודות A עד E, ואז מדביקים, החל בשורה 2.", f"עד {NMAX:,} שורות."),
       ("חובות 2.6", "החובות שבחוזר הרשות: סעיף, אחראי, מועד וראיה. מוסיפים מי אחראי אצלכם ומה המצב.", f"=COUNTA('חובות 2.6'!D{DUTY[0]}:D{DUTY[1]})&\" חובות. אחראי לקביעת החברה: \"&COUNTIF('חובות 2.6'!E{DUTY[0]}:E{DUTY[1]},\"לא נקבע\")&\". מועד לקביעת החברה: \"&COUNTIF('חובות 2.6'!F{DUTY[0]}:F{DUTY[1]},\"לא נקבע\")&\".\""),
       ("לוח 2027", "המועדים לפי שנת הכספים של החברה, כולל מדד הממשל התאגידי.", "=\"דוח ביצוע: עד \"&TEXT('לוח 2027'!B5+29,\"d.m.yyyy\")"),
       ("תיק אסמכתאות למדד", "מה להכין ומה לבקש, לנושא הביקורת הפנימית במדד הממשל התאגידי.", "קודם מבקשים את שורות 1, 2, 5 ו-6."),
       ("ביקורת פטור ממכרז", "תוכנית לפי התקנות שחלות על חברה ממשלתית.", "קודם מבררים איזה נוסח חל בכל תאריך."),
       ("בקשת מסמכים", "המסמכים לבקשה והשאלות לריאיון, מתוך תוכנית הפטור ממכרז.", "לפני משלוח מוחקים את עמודת הבדיקות."),
       ("ביקורת שימוש העובדים", "מה מחייב ומה המלצה, מה מבקשים, ומתי זו הפרה.", "מתחילים בבדיקות 1, 2 ו-3."),
       ("ביקורת מערכת", "ביקורת על צ׳אטבוט או על מערכת אחרת שהחברה מפעילה, ובדיקה שהמבקר עושה בעצמו.", "קודם בדיקת הסף: האם יש מידע אישי."),
       ("תנאי ספקים", "מה כתוב בעמודים של Claude, ChatGPT, Gemini ו-Copilot, חשבון פרטי וחשבון של ארגון.", "משווים להסכם של החברה."),
       ("נייר עבודה", "תבנית לתיעוד שימוש בכלי, עם דוגמה שכוללת תיקון.", "עמודה לכל משימה."),
       ("השוואת תקנות", "פרק ה׳ לתקנות חובת המכרזים: נוסח ישן מול נוסח 2022.", "רלוונטי למחזור של 500 מיליון עד מיליארד."),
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
                             ("שחור ולבן: תוכן שהופק מהמסמכים. לפני שמצטטים שורה בדוח, פותחים את המקור.", None),
                             ("גיליון ״הזמנות״: עמודות F עד Q מחושבות. לא מדביקים עליהן.", None),
                             ("קובץ עם נתוני ספקים או עובדים שומרים בחברה. לא מעלים אותו לכלי שלא אושר.", None),
                             ("הטקסטים הופקו בעזרת Claude מהמסמכים שבגיליון ״מקורות״. אלה חומרי עזר, ולא ייעוץ משפטי.", None)], r + 1):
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
