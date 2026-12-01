import os, re, sys
CE = os.environ["CE"]; SITE = os.environ["SITE"]
PAIRS = [
    (r"3 часов", "5 часов"), (r"3 часа", "5 часов"),
    (r"3 hours", "5 hours"), (r"3 hour\b", "5 hours"),
    (r"3 ساعات", "5 ساعات"),
]
def fix(path):
    text = open(path, encoding="utf-8").read()
    total = 0
    for pat, rep in PAIRS:
        text, n = re.subn(pat, rep, text)
        total += n
    open(path, "w", encoding="utf-8").write(text)
    left = len(re.findall(r"3 час|3 hour|3 ساعات", text))
    print(os.path.basename(path), "замен:", total, "осталось:", left)
    return total, left
t1, l1 = fix(os.path.join(CE, "i18n.py"))
t2, l2 = fix(os.path.join(CE, "services", "__init__.py"))
t3, l3 = fix(os.path.join(SITE, "index.html"))
for p in (os.path.join(CE, "i18n.py"), os.path.join(CE, "services", "__init__.py")):
    compile(open(p, encoding="utf-8").read(), p, "exec")
if t1 < 10 or t2 != 1 or l1 or l2 or l3:
    print("PATCH_FAIL"); sys.exit(0)
print("PATCH_OK")
