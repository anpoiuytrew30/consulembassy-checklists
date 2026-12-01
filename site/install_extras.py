#!/usr/bin/env python3
"""Добавки к сайту после build_site.py: карта сайта и пункт «Чек-листы» в меню страниц блога. Идемпотентен."""
import datetime, json, os, re
OUT = os.environ.get("OUT", "/var/www/consulembassy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
today = datetime.date.today().isoformat()

# 1. sitemap.xml
p = OUT + "/sitemap.xml"
s = open(p, encoding="utf-8").read()
slugs = [e["slug"] for e in json.load(open(ROOT + "/manifest.json", encoding="utf-8"))]
urls = []
for pref in ("/checklists/", "/checklists/en/", "/checklists/ar/"):
    urls.append(pref)
    urls += [pref + x + "/" for x in slugs]
add = ""
for u in urls:
    loc = "https://consulembassy.ru" + u
    if "<loc>%s</loc>" % loc not in s:
        add += "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (loc, today)
if add:
    s = s.replace("</urlset>", add + "</urlset>")
    open(p, "w", encoding="utf-8").write(s)
print("SITEMAP_ADDED", add.count("<url>"))

# 2. меню страниц блога (только русские с site-nav)
LINK = '<a href="/checklists/">Чек-листы</a>'
ANCHOR = '<a href="/blog/">Блог</a>'
n = 0
for dp, dn, fn in os.walk(OUT + "/blog"):
    for f in fn:
        if f != "index.html":
            continue
        fp = os.path.join(dp, f)
        t = open(fp, encoding="utf-8").read()
        if '<nav class="site-nav">' in t and 'href="/checklists/"' not in t and ANCHOR in t:
            t = t.replace(ANCHOR, ANCHOR + "\n    " + LINK, 1)
            open(fp, "w", encoding="utf-8").write(t)
            n += 1
print("NAV_PATCHED", n)
