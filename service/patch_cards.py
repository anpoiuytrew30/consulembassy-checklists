#!/usr/bin/env python3
"""Патч для продажи карт (метка cards-v1). Пути в переменных WEB, SUCCESS, FAILED. Идемпотентен.
Печатает CARDS_PATCH_OK, если все три файла в нужном состоянии, иначе CARDS_PATCH_FAIL <причина>."""
import os, re, sys

def hook(text, name, method):
    if "cards-v1" in text and ("_cards.handle(self, \"%s\")" % method) in text:
        return text, "already"
    rx = re.compile(r"(\n([ ]+)def %s\(self[^\n]*\)[^\n]*:[ ]*(?:#[^\n]*)?\n)" % name)
    m = list(rx.finditer(text))
    if len(m) != 1:
        raise SystemExit("CARDS_PATCH_FAIL якорь %s найден %d раз" % (name, len(m)))
    ind = m[0].group(2) + "    "
    ins = ("%s# cards-v1\n%sfrom . import cards as _cards\n%sif _cards.handle(self, \"%s\"):\n%s    return\n"
           % (ind, ind, ind, method, ind))
    return text[:m[0].end()] + ins + text[m[0].end():], "patched"

def snippet(page):
    return ("<script>/*cards-v1*/(function(){try{var o=JSON.parse(localStorage.getItem('cardOrder')||'{}');"
            "if(o.t&&Date.now()-o.ts<7200000){var p=o.ui==='en'?'/cards/en/':o.ui==='ar'?'/cards/ar/':'/cards/';"
            "location.replace(p+'%s/')}}catch(e){}})();</script>\n" % page)

def static(path, page):
    t = open(path, encoding="utf-8").read()
    if "cards-v1" in t:
        return "already"
    i = t.lower().rfind("</body>")
    if i < 0:
        t = t + "\n" + snippet(page)
    else:
        t = t[:i] + snippet(page) + t[i:]
    open(path, "w", encoding="utf-8").write(t)
    return "patched"

web = os.environ["WEB"]
t = open(web, encoding="utf-8").read()
t, a = hook(t, "do_GET", "GET")
t, b = hook(t, "do_POST", "POST")
open(web, "w", encoding="utf-8").write(t)
c = static(os.environ["SUCCESS"], "order")
d = static(os.environ["FAILED"], "cancel")
print("web_intake GET=%s POST=%s success=%s failed=%s" % (a, b, c, d))
print("CARDS_PATCH_OK")
