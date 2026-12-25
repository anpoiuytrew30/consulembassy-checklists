#!/usr/bin/env python3
"""Паспортные ссылки на главной (RU/EN/AR) и на «Загранпаспорте» открывают паспортный раздел. Идемпотентно."""
import os, re, sys
W = sys.argv[1]


def patch(rel, fn, want):
    p = os.path.join(W, rel)
    if not os.path.isfile(p):
        print("NO_FILE", rel); return
    t = open(p, encoding="utf-8").read()
    new, n = fn(t)
    if n not in (want if isinstance(want, tuple) else (want,)):
        print("LINKS_FAIL", rel, "найдено", n, "ждали", want, "файл не менялся"); return
    if new != t:
        open(p, "w", encoding="utf-8").write(new)
    print("LINKS_OK", rel)


for l in ("", "en", "ar"):
    sub = l + "/" if l else ""
    def home(t, sub=sub):
        k = [0]
        def fix(m):
            even = k[0] % 2 == 0
            k[0] += 1
            url = "/checklists/%szagranpasport/" % sub if even else "/r/%scards/#cards-passport" % sub
            return '<a href="%s" style="display:contents;' % url
        rx = r'<a href="(?:/checklists/|/r/(?:en/|ar/)?cards/)(?:en/|ar/)?(?:zagranpasport/)?(?:#[\w-]+)?" style="display:contents;'
        return re.sub(rx, fix, t), k[0]
    patch(sub + "index.html", home, 4)
PC = "/checklists/zagranpasport/"
patch("zagranpasport/index.html",
      lambda t: re.subn(r'<a href="/checklists/(?:#cl-passport|zagranpasport/)?" style="background:#10285c', '<a href="%s" style="background:#10285c' % PC, t), (2, 4))
patch("navigator/zagranpasport/index.html",
      lambda t: re.subn(r'(<a [^>]*href=")/checklists/(?:zagranpasport/)?("[^>]*>(?:\s|<[^>]+>)*Все чек-листы)', r'\g<1>%s\2' % PC, t), 1)
for l in ("", "en/", "ar/"):
    patch("proverka-pasporta/%sindex.html" % l,
          lambda t, l=l: re.subn(r'(<a class="btn[^"]*" href=")/checklists/(?:en/|ar/)?(?:zagranpasport/)?(")', r'\g<1>/checklists/%szagranpasport/\2' % l, t), 1)
