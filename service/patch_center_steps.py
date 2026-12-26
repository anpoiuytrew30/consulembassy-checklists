#!/usr/bin/env python3
"""Мобильная главная: шаги 1 и 2 раздела «Загранпаспорт» по центру, как шаги 3-5. Идемпотентно."""
import os, re, sys
W = sys.argv[1]; bad = 0
for sub in ("", "en/", "ar/"):
    p = os.path.join(W, sub + "index.html")
    t = open(p, encoding="utf-8").read()
    a = t.find('id="passport-m"'); b = t.find('id="citizenship-m"')
    if not 0 < a < b:
        print("CENTER_FAIL раздел", sub); bad = 1; continue
    sec = t[a:b]
    rx = r'(style="display:contents;color:inherit;text-decoration:none"><div style=")(?:text-align:center;)?(color:#10285c;)'
    new, n = re.subn(rx, r'\1text-align:center;\2', sec)
    if n != 2:
        print("CENTER_FAIL", sub, "найдено", n); bad = 1; continue
    if new != sec:
        open(p, "w", encoding="utf-8").write(t[:a] + new + t[b:])
    print("CENTER_PAGE_OK", sub or "ru")
print("CENTER_FAIL" if bad else "SEC_OK")
