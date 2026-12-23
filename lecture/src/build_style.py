import re

def style_problems(html):
    """House rules: no dashes, no maqaf, no ASCII quotes inside Hebrew."""
    text = re.sub(r"<style>.*?</style>|<script>.*?</script>", "", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text) + " ".join(re.findall(r'(?:data-title|aria-label|content)="([^"]*)"', html))
    bad = [f"{n} x{text.count(c)}" for c, n in (("—", "em dash"), ("–", "en dash"), ("־", "maqaf")) if c in text]
    bad += ["ascii quote: " + text[max(0, m.start() - 12):m.end() + 8] for m in re.finditer(r"[א-ת][\"'][א-ת]?", text)]
    bad += ["slash: " + text[max(0, m.start() - 12):m.end() + 8] for m in re.finditer(r"[א-ת]\s?/\s?[א-ת]", text)]
    return bad
