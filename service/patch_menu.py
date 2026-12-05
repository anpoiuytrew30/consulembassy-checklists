#!/usr/bin/env python3
"""Добавляет пункт «Маршрутные карты» в меню главной (после «Какая виза нужна?»), поднимает версию nvlink.js."""
import os, re
p = os.environ["INDEX"]
t = open(p, encoding="utf-8").read()
if 'data-nvlink="rc"' in t:
    print("MENU_ALREADY"); raise SystemExit
m = re.findall(r'\n([ ]*)(<a href="/navigator/" data-nvlink="nv">[^\n]*</a>)\n', t)
if len(m) != 1 or t.count('nvlink.js?v=nl1') != 1:
    print("MENU_FAIL якоря: %d, %d" % (len(m), t.count('nvlink.js?v=nl1'))); raise SystemExit
ind, anchor = m[0]
t = t.replace(ind + anchor + "\n", ind + anchor + "\n" + ind + '<a href="/r/cards/" data-nvlink="rc">Маршрутные карты</a>\n', 1)
t = t.replace('nvlink.js?v=nl1', 'nvlink.js?v=nl2', 1)
open(p, "w", encoding="utf-8").write(t)
print("MENU_OK")
