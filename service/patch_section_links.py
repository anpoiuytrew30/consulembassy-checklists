#!/usr/bin/env python3
"""Разделы «Визы» и «Загранпаспорт» на главной открывают свои страницы (заголовок-ссылка и нажатие по фону). Идемпотентно."""
import os, re, sys
W = sys.argv[1]
PAGES = {"": {"visa": "/visa/", "passport": "/zagranpasport/"},
         "en/": {"visa": "/en/visa/"}, "ar/": {"visa": "/ar/visa/"}}
MARK = 'data-sec="1" '
bad = 0
for sub, secs in PAGES.items():
    p = os.path.join(W, sub + "index.html")
    if not os.path.isfile(p):
        print("SEC_FAIL нет файла", p); bad = 1; continue
    t = open(p, encoding="utf-8").read(); new = t; ok = True
    arrow = "\u2190" if sub == "ar/" else "\u2192"
    for sec, url in secs.items():
        if not os.path.isfile(os.path.join(W, url.strip("/"), "index.html")):
            print("SEC_FAIL нет страницы", url); ok = False; continue
        for sid in (sec, sec + "-m"):
            if '<div %sid="%s"' % (MARK, sid) in new:
                continue
            rx = re.compile(r'<div id="%s" style="([^"]*)"><div style="([^"]*)">(<h2 style="[^"]*">)([^<]*<br>[^<]*)</h2>(<span class="hand"[^>]*>[^<]*</span>)</div>' % sid)
            def fix(m, sid=sid, url=url):
                size = 40 if not sid.endswith("-m") else 32
                circ = ('<span aria-hidden="true" style="display:inline-flex;align-items:center;justify-content:center;width:%dpx;height:%dpx;'
                        'border-radius:50%%;background:#10285c;color:#ffffff;font-size:%dpx;line-height:1;vertical-align:middle;margin-inline-start:12px">%s</span>'
                        % (size, size, size // 2, arrow))
                click = "if(!event.target.closest('a,button')&&!String(getSelection()))location.href='%s'" % url
                return ('<div %sid="%s" onclick="%s" style="%s;cursor:pointer"><a href="%s" style="%s;color:inherit;text-decoration:none">%s%s%s</h2>%s</a>'
                        % (MARK, sid, click, m[1], url, m[2], m[3], m[4], circ, m[5]))
            new, n = rx.subn(fix, new)
            if n != 1:
                print("SEC_FAIL", sub, sid, "найдено", n); ok = False
    if not ok:
        bad = 1; continue
    if new != t:
        open(p, "w", encoding="utf-8").write(new)
    print("SEC_PAGE_OK", sub or "ru")
print("SEC_FAIL" if bad else "SEC_OK")
