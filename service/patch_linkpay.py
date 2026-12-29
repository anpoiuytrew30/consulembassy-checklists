#!/usr/bin/env python3
"""Подключает linkpay.py к web_intake.py (метка linkpay-v1): в do_GET и do_POST. Переменная WEB. Идемпотентен."""
import os, re
web = os.environ["WEB"]
text = open(web, encoding="utf-8").read()
for name, method in (("do_GET", "GET"), ("do_POST", "POST")):
    if '_lp.handle(self, "%s")' % method in text:
        continue
    m = list(re.finditer(r"\n([ ]+)def %s\(self[^\n]*\)[^\n]*:[ ]*(?:#[^\n]*)?\n" % name, text))
    if len(m) != 1:
        print("LINKPAY_PATCH_FAIL якорь %s найден %d раз" % (name, len(m))); raise SystemExit
    ind = m[0].group(1) + "    "
    ins = ('%s# linkpay-v1\n%sfrom . import linkpay as _lp\n%sif _lp.handle(self, "%s"):\n%s    return\n'
           % (ind, ind, ind, method, ind))
    text = text[:m[0].end()] + ins + text[m[0].end():]
open(web, "w", encoding="utf-8").write(text)
print("LINKPAY_PATCH_OK")
