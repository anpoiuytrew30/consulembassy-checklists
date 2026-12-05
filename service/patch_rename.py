#!/usr/bin/env python3
"""Переименование услуги «Проверка Вашей ситуации» → «Проверка документов для визы в Россию» (ru/en/ar).
Использование: python3 patch_rename.py файл [файл ...]  (правит на месте, печатает число замен). Идемпотентен."""
import re, sys
RU = re.compile(r"([Пп])роверк(а|у|и|е|ой) Вашей ситуации")
PAIRS = [("Review of your situation", "Review of your documents for a Russian visa"),
         ("review of your situation", "review of your documents for a Russian visa"),
         ("مراجعة وضعكم", "مراجعة مستنداتكم لتأشيرة روسيا")]
total = 0
for p in sys.argv[1:]:
    t = open(p, encoding="utf-8").read()
    t2, n = RU.subn(lambda m: m.group(1) + "роверк" + m.group(2) + " документов для визы в Россию", t)
    for a, b in PAIRS:
        n += t2.count(a)
        t2 = t2.replace(a, b)
    if n:
        open(p, "w", encoding="utf-8").write(t2)
    print("RENAME %s: %d" % (p, n))
    total += n
print("RENAME_TOTAL %d" % total)
