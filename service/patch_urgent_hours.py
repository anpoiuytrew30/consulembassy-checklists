import os, re, sys
CE = os.environ["CE"]; SITE = os.environ["SITE"]
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, t): open(p, "w", encoding="utf-8").write(t)
def sub1(t, old, new, label):
    n = t.count(old)
    if n != 1:
        print("STOP: якорь", label, "найден", n, "раз"); print("PATCH_FAIL"); sys.exit(0)
    return t.replace(old, new)

# расчёт: пн-пт 08:00-22:00 МСК
pp = os.path.join(CE, "pricing.py"); t = rd(pp)
t = sub1(t, "URGENT_TO_HOUR = 23", "URGENT_TO_HOUR = 22", "to_hour")
t = sub1(t, "    return URGENT_FROM_HOUR <= moment.hour < URGENT_TO_HOUR",
         "    return moment.weekday() < 5 and URGENT_FROM_HOUR <= moment.hour < URGENT_TO_HOUR", "return")
t = sub1(t, "# Срочные заявки принимаются ежедневно с 08:00 до 23:00 по Москве",
         "# Срочные заявки принимаются с понедельника по пятницу с 08:00 до 22:00 по Москве", "comment")
wr(pp, t)

# сайт: то же правило в анкете
jp = os.path.join(SITE, "anketa.js"); j = rd(jp)
j = sub1(j, "        var hour = (new Date().getUTCHours() + 3) % 24;\n        return hour >= 8 && hour < 23;",
         "        var msk = new Date(Date.now() + 3 * 3600 * 1000);\n        var hour = msk.getUTCHours();\n        var day = msk.getUTCDay();\n        return day >= 1 && day <= 5 && hour >= 8 && hour < 22;", "js")
j = sub1(j, "// Срочные заявки: ежедневно с 08:00 до 23:00 по Москве (UTC+3).",
         "// Срочные заявки: с понедельника по пятницу с 08:00 до 22:00 по Москве (UTC+3).", "jscomment")
wr(jp, j)
hp = os.path.join(SITE, "anketa.html"); h = rd(hp)
m = re.findall(r"anketa\.js\?v=([A-Za-z0-9_]+)", h)
if len(m) != 1:
    print("STOP: версия anketa.js", len(m)); print("PATCH_FAIL"); sys.exit(0)
wr(hp, h.replace("anketa.js?v=" + m[0], "anketa.js?v=" + m[0] + "w1"))

RULES = [
 (r"ежедневно с (0?8):00 до 23:00 по Москве", r"с понедельника по пятницу с \1:00 до 22:00 по Москве"),
 (r"Дождитесь 8:00 по Москве", "Дождитесь начала приёма (понедельник–пятница, 8:00 по Москве)"),
 (r"daily from 8:00 to 23:00 Moscow time", "Monday to Friday from 8:00 to 22:00 Moscow time"),
 (r"every day from (0?8):00 to 23:00 Moscow time", r"Monday to Friday from \1:00 to 22:00 Moscow time"),
 (r"accepted daily 8:00–23:00 Moscow time", "accepted Monday–Friday, 8:00–22:00 Moscow time"),
 (r"daily 8:00–23:00 Moscow time", "Monday–Friday, 8:00–22:00 Moscow time"),
 (r"wait until 8:00 Moscow time", "wait until the next working day, 8:00 Moscow time"),
 (r"يوميًا من (0?8):00 إلى 23:00 بتوقيت موسكو", r"من الاثنين إلى الجمعة من \1:00 إلى 22:00 بتوقيت موسكو"),
 (r"حتى 8:00 بتوقيت موسكو", "حتى يوم العمل التالي الساعة 8:00 بتوقيت موسكو"),
 (r"\(08:00–23:00 МСК\)", "(пн–пт, 08:00–22:00 МСК)"),
]
total = 0
for rel in ("i18n.py", os.path.join("services", "__init__.py"), os.path.join("services", "situation_check.py")):
    p = os.path.join(CE, rel); t = rd(p)
    for pat, rep in RULES:
        t, n = re.subn(pat, rep, t); total += n
    wr(p, t)
    compile(t, p, "exec")
    left = len(re.findall(r"23:00|23\.00|ежедневно с|daily from|يوميًا من", t))
    print(rel, "осталось старых формулировок:", left)
    if left: print("PATCH_FAIL"); sys.exit(0)
print("замен всего:", total)
if total < 14:
    print("PATCH_FAIL"); sys.exit(0)
print("PATCH_OK")
