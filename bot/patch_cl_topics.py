#!/usr/bin/env python3
"""Патч бота @Consul3_bot (cl-v3): в раздел «Бесплатные чек-листы» добавляются темы из manifest.json, которых там ещё нет
(новые темы ДОПИСЫВАЮТСЯ В КОНЕЦ, чтобы не сдвинуть номера кнопок), и для паспортных тем включается кнопка «Купить маршрутную карту».
Идемпотентен: повторный запуск ничего не меняет. Использование: python3 patch_cl_topics.py <quizbot.py> [<manifest.json>]
Результат пишется в тот же файл только после успешной проверки компиляции."""
import ast, json, os, re, sys

SRC = sys.argv[1]
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manifest.json")
ORDER_NEW = ["priglashenie", "konsulskiy-uchet", "zagranpasport-vzroslyj", "zagranpasport-deti-do14", "zagranpasport-deti-14-18"]
LIVE_NEW = ["zagranpasport-vzroslyj", "zagranpasport-deti-do14", "zagranpasport-deti-14-18"]
man = {e["slug"]: e for e in json.load(open(MAN, encoding="utf-8"))}
cap = lambda s: s[:1].upper() + s[1:]
text = open(SRC, encoding="utf-8").read()
if "(cl-v1)" not in text:
    print("НЕТ cl-v1"); sys.exit(1)

m = list(re.finditer(r"^CL_TOPICS = (.*)$", text, re.M))
if len(m) != 1:
    print("STOP CL_TOPICS", len(m)); sys.exit(1)
topics = ast.literal_eval(m[0].group(1))
have = {t[0] for t in topics}
added = []
for s in ORDER_NEW:
    if s in have or s not in man:
        continue
    topics.append([s, {l: cap(man[s]["title"][l]) for l in ("ru", "en", "ar")}, man[s]["card"]["status"]])
    added.append(s)
text = text[:m[0].start(1)] + json.dumps(topics, ensure_ascii=False) + text[m[0].end(1):]

if "CL_LIVE = {" in text:
    m2 = list(re.finditer(r"^CL_LIVE = (\{.*?\})\n", text, re.M | re.S))
    if len(m2) != 1:
        print("STOP CL_LIVE", len(m2)); sys.exit(1)
    live = ast.literal_eval(m2[0].group(1))
    for s in LIVE_NEW:
        live.setdefault(s, s)
    body = "{" + ",\n           ".join('"%s": "%s"' % (k, v) for k, v in live.items()) + "}"
    text = text[:m2[0].start(1)] + body + text[m2[0].end(1):]
else:
    print("ПРЕДУПРЕЖДЕНИЕ: CL_LIVE нет (нет cl-v2), кнопка покупки не включена")

tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
os.replace(tmp, SRC)
print("ADDED", ",".join(added) if added else "нет (уже есть)")
print("PATCH_OK")
