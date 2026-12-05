#!/usr/bin/env python3
"""Подключает feedback.py к web_intake.py (метка feedback-v1): две строки в do_GET и do_POST. Переменная WEB. Идемпотентен.
Печатает FEEDBACK_PATCH_OK или FEEDBACK_PATCH_FAIL <причина>."""
import os, re
web = os.environ["WEB"]
text = open(web, encoding="utf-8").read()

def hook(text, name, method):
    if "feedback-v1" in text and ("_fb.handle(self, \"%s\")" % method) in text:
        return text, "already"
    rx = re.compile(r"(\n([ ]+)def %s\(self[^\n]*\)[^\n]*:[ ]*(?:#[^\n]*)?\n)" % name)
    m = list(rx.finditer(text))
    if len(m) != 1:
        print("FEEDBACK_PATCH_FAIL якорь %s найден %d раз" % (name, len(m))); raise SystemExit
    ind = m[0].group(2) + "    "
    ins = ("%s# feedback-v1\n%sfrom . import feedback as _fb\n%sif _fb.handle(self, \"%s\"):\n%s    return\n"
           % (ind, ind, ind, method, ind))
    return text[:m[0].end()] + ins + text[m[0].end():], "patched"

text, a = hook(text, "do_GET", "GET")
text, b = hook(text, "do_POST", "POST")
open(web, "w", encoding="utf-8").write(text)
print("web_intake GET=%s POST=%s" % (a, b))
print("FEEDBACK_PATCH_OK")
