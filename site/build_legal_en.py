#!/usr/bin/env python3
"""Английские версии terms/privacy/refund в «старом» виде (как offer-en): их затем оформляет service/legal_new.py."""
import html as H, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_offer_en as BO
import legal_en_terms, legal_en_privacy, legal_en_refund
E = H.escape
MODS = {m.NAME: m for m in (legal_en_terms, legal_en_privacy, legal_en_refund)}
SITE = "https://consulembassy.ru"
RU = {"terms-en": "terms", "privacy-en": "privacy", "refund-en": "refund"}

def render(name):
    m = MODS[name]
    toc = "".join('                <li><a href="#s%d">%s</a></li>\n' % (i, E(t)) for i, (t, _) in enumerate(m.SECTIONS, 1))
    secs = ""
    for i, (t, blocks) in enumerate(m.SECTIONS, 1):
        secs += '        <section id="s%d">\n            <h2>%d. %s</h2>\n%s        </section>\n' % (
            i, i, E(t), "".join(BO.render_block(b) for b in blocks))
    note = ('This is a translation provided for convenience. The Russian version at <a href="/%s.html?lang=ru">consulembassy.ru/%s.html</a> '
            'is the legally binding one; in case of any discrepancy the Russian version prevails.') % (RU[name], RU[name])
    return f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
    <meta charset="utf-8">
    <title>{E(m.TITLE)} — Konsul-Bot</title>
    <meta name="description" content="{E(m.DESC)}">
    <link rel="canonical" href="{SITE}/{name}.html">
</head>
<body>
    <main class="doc" id="doc">
        <p class="label">{E(m.LABEL)}</p>
        <h1>{E(m.TITLE)}</h1>
        <p class="doc__meta">{E(m.META)}</p>
        <p class="doc__note">{note}</p>
        <nav class="doc__toc" aria-label="Contents">
            <ol>
{toc}            </ol>
        </nav>
{secs}    </main>
</body>
</html>
"""

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for n in MODS:
        open(os.path.join(out, n + ".html"), "w", encoding="utf-8").write(render(n))
        print("BUILT", n)
