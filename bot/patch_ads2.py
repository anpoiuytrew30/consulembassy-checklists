# @Consul111bot: убираем маршрутные карты из меню, списка услуг и листа ожидания (закон о рекламе). Оплату (cards.py) не трогаем.
import re, sys, pathlib

root = pathlib.Path(sys.argv[1])
new, errors = {}, []

def sub(name, pattern, repl, label):
    p = root / name
    src = new.get(p, p.read_text(encoding="utf-8"))
    out, n = re.subn(pattern, repl, src)
    print(label, n)
    if n != 1:
        errors.append(label)
    new[p] = out

sub("bot.py", r'\n[ \t]*markup\["inline_keyboard"\]\.append\(\[\{"text": lb\[1\], "url": [^\n]*cards/"\}\]\)', "", "MENU_BUTTON")
sub("catalog.py", r'(\n([ \t]+)if s\.get\("id"\) == )"feedback":', r'\1"route_cards":\n\2    continue  # ads-v1\1"feedback":', "PRICE_LINE")
sub("waitlist.py", "Транзитная виза: чек-лист и маршрутная карта", "Транзитная виза: чек-лист", "WAIT_RU")
sub("waitlist.py", "Transit visa: checklist and route map", "Transit visa: checklist", "WAIT_EN")
sub("waitlist.py", "(تأشيرة العبور: قائمة التحقق) وخريطة المسار", r"\1", "WAIT_AR")
sub("waitlist.py", r'"map": \{[^{}]*\}', '"map": {"ru": "Материалы к статье", "en": "Materials for the article", "ar": "مواد المقال"}', "WAIT_KIND")

if errors:
    print("PATCH_FAIL", ",".join(errors))
    sys.exit(1)
for p, s in new.items():
    compile(s, str(p), "exec")
    p.write_text(s, encoding="utf-8")
print("PATCH_OK")
