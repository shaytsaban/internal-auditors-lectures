#!/usr/bin/env python3
"""Builds the single-file deck from src/parts/*.html, deck.css, deck.js and fonts.css."""
import pathlib, re, sys

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent.parent / "מצגת - הרצאות למבקרי הפנים.html"

SPARK = ('<svg width="0" height="0" style="position:absolute"><defs><symbol id="spark" viewBox="0 0 24 24">'
         '<g fill="#d97757">' + ''.join(
             f'<rect x="11" y="1.5" width="2" height="9" rx="1" transform="rotate({a} 12 12)"/>' for a in range(0, 360, 30))
         + '</g></symbol></defs></svg>')

LINKS = {
    "comp": "https://library.mevaker.gov.il/sites/DigitalLibrary/Pages/Reports/10559-2.aspx",
    "comppdf": "https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/2026/2026-Parallel-Audit-on-AI-Questionnaire.pdf",
    "guide": "https://www.gov.il/BlobFolder/news/ai-guide/he/DL-57390%20AI%20Responsible%20Use%20Manual-hebrew.pdf",
    "marot": "https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/2026/Marot/2026-Marot-110.pdf",
    "iia": "https://www.theiia.org/globalassets/site/standards/globalinternalauditstandards_2024january9_printable.pdf",
    "tender": "https://www.nevo.co.il/law_html/law00/72499.htm",
    "tenderreg": "https://www.nevo.co.il/law_html/law01/242_002.htm",
    "privacy": "https://www.nevo.co.il/law_html/law00/71631.htm",
    "beneish": "https://doi.org/10.2469/faj.v55.n5.2296",
    "isa240": "https://www.iaasb.org/publications/isa-240-revised-auditor-s-responsibilities-relating-fraud-audit-financial-statements",
    "ias7": "https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows/",
    "ias8": "https://www.ifrs.org/issued-standards/list-of-standards/ias-8-accounting-policies-changes-in-accounting-estimates-and-errors/",
    "ias16": "https://www.ifrs.org/issued-standards/list-of-standards/ias-16-property-plant-and-equipment/",
    "ias19": "https://www.ifrs.org/issued-standards/list-of-standards/ias-19-employee-benefits/",
    "ias23": "https://www.ifrs.org/issued-standards/list-of-standards/ias-23-borrowing-costs/",
    "ias24": "https://www.ifrs.org/issued-standards/list-of-standards/ias-24-related-party-disclosures/",
    "ias37": "https://www.ifrs.org/issued-standards/list-of-standards/ias-37-provisions-contingent-liabilities-and-contingent-assets/",
    "ifrs15": "https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/",
    "ifrs9": "https://www.ifrs.org/issued-standards/list-of-standards/ifrs-9-financial-instruments/",
    "tourism": "https://www.nadlancenter.co.il/article/15848",
    "staw": "https://doi.org/10.1016/0030-5073(76)90005-2",
    "arkes": "https://doi.org/10.1016/0749-5978(85)90049-4",
    "evm": "https://www.energy.gov/sites/default/files/maprod/documents/EVMModule6.pdf",
    "deloitte": "https://www.theregister.com/2025/10/06/deloitte_ai_report_australia/",
    "doc": "https://docs.google.com/document/d/1qT50PLmTOxZi0aMjuUBUB6JKc_LWoX-Sf1s1xi1QhsA/edit?usp=sharing",
}

def linkify(html):
    def rep(m):
        key, text = m.group(1), m.group(2)
        if key not in LINKS:
            raise SystemExit(f"unknown link key: {key}")
        return f'<a class="ref" href="{LINKS[key]}" target="_blank" rel="noopener">{text}</a>'
    return re.sub(r"\[\[(\w+)\|([^\]]+)\]\]", rep, html)

def main():
    parts = sorted((SRC / "parts").glob("*.html"))
    slides = linkify("\n".join(p.read_text(encoding="utf-8") for p in parts))
    css = (SRC / "fonts.css").read_text(encoding="utf-8") + "\n" + (SRC / "deck.css").read_text(encoding="utf-8")
    js = (SRC / "deck.js").read_text(encoding="utf-8")
    hooks = (SRC / "hooks.js").read_text(encoding="utf-8") if (SRC / "hooks.js").exists() else ""
    html = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ארבע הרצאות אפשריות למבקרי הפנים בחברות הממשלתיות</title>
<style>
{css}
</style>
</head>
<body>
{SPARK}
<div class="stage">
{slides}
</div>
<div class="toc"><h3>תוכן המצגת</h3><ol></ol></div>
<div class="ui">
  <button id="bnext">הבא ←</button>
  <span class="dots"></span>
  <div class="prog"><i></i></div>
  <span class="cnt"></span>
  <button id="bprev">→ הקודם</button>
  <button id="btoc">תוכן</button>
  <button id="bfs">מסך מלא</button>
</div>
<script>window.HOOKS={{}};
{hooks}
</script>
<script>
{js}
</script>
</body>
</html>
"""
    # house rules: no em or en dashes, no Hebrew maqaf, no ASCII quotes inside Hebrew words
    text = re.sub(r"<style>.*?</style>|<script>.*?</script>", "", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    bad = []
    for ch, name in (("—", "em dash"), ("–", "en dash"), ("־", "maqaf")):
        if ch in text:
            bad.append(f"{name} x{text.count(ch)}")
    for m in re.finditer(r"[א-ת][\"'][א-ת]?", text):
        bad.append("ascii quote in Hebrew: " + text[max(0, m.start() - 12):m.end() + 6])
    for m in re.finditer(r"[א-ת]\s?/\s?[א-ת]", text):
        bad.append("slash: " + text[max(0, m.start() - 12):m.end() + 6])
    OUT.write_text(html, encoding="utf-8")
    (SRC.parent / "index.html").write_text(html, encoding="utf-8")  # copy served by GitHub Pages
    n = len(re.findall(r'<section class="slide', html))
    print(f"built {OUT.name}: {n} slides, {len(html)//1024} KB")
    if bad:
        print("STYLE PROBLEMS:", *bad, sep="\n  ")
        sys.exit(1)

if __name__ == "__main__":
    main()
