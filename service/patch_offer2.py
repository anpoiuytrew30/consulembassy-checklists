import os, re, sys
path = os.environ["OFFER"]
t = open(path, encoding="utf-8").read()
if "подаёт исполнитель" in t:
    print("ALREADY_PATCHED"); sys.exit(0)
def fail(m):
    print("STOP:", m); print("PATCH_FAIL"); sys.exit(0)
a = '<li>доверенность или согласие, только текст — 1&nbsp;500&nbsp;₽;</li>'
b = '<li>доверенность в электронной форме с подачей через сайт МИД России — 3&nbsp;000&nbsp;₽;</li>'
if t.count(a) != 1 or t.count(b) != 1:
    fail("price lines")
t = t.replace(a, '<li>доверенность или согласие, только текст (заказчик оформляет и подаёт самостоятельно) — 1&nbsp;500&nbsp;₽;</li>')
t = t.replace(b, '<li>доверенность в электронной форме с подачей через сайт МИД России (форму подаёт исполнитель) — 3&nbsp;000&nbsp;₽;</li>')
pat = re.compile(r'(Исполнитель\s+не\s+подаёт\s+документы\s+за\s+заказчика[^.]*\.)')
m = pat.findall(t)
if len(m) != 1:
    fail("sentence found %d" % len(m))
add = (' Исключение — услуга «доверенность в электронной форме с подачей через сайт МИД России»: '
       'по поручению и на основании данных заказчика исполнитель сам подаёт электронную форму доверенности '
       'через сайт МИД России (форму подаёт исполнитель).')
add = add.replace(' (форму подаёт исполнитель)', '')
t = pat.sub(lambda x: x.group(1) + add, t)
open(path, "w", encoding="utf-8").write(t)
print("OFFER2_OK")
