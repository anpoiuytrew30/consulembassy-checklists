#!/usr/bin/env python3
"""Патч: услуга «Проверка документов для визы в Россию» в основной бот и на сайт.

Работает на КОПИИ (пути берутся из окружения), ничего не ставит сам.
Каждый якорь должен встретиться ровно один раз, иначе СТОП без изменений.

Окружение:
  CE    каталог пакета consulembassy (копия)
  SITE  каталог с копиями index.html, anketa.html, anketa.js
  SRC   каталог service/ из репозитория (там situation_check.py)
  IMG   необязательный путь к картинке карточки (jpg)
"""

from __future__ import annotations

import os
import re
import shutil
import sys

CE = os.environ["CE"]
SITE = os.environ["SITE"]
SRC = os.environ["SRC"]
IMG = os.environ.get("IMG", "")

PRICE_RUB = 1499
PRICE_USD = 17

changed: dict[str, str] = {}


def stop(msg: str):
    print("STOP:", msg)
    print("PATCH_FAIL")
    sys.exit(1)


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sub1(text: str, old: str, new: str, label: str) -> str:
    n = text.count(old)
    if n != 1:
        stop(f"якорь «{label}» найден {n} раз(а), нужно ровно 1")
    return text.replace(old, new)


def keep(path: str, text: str):
    changed[path] = text


# ---------------------------------------------------------------- сервисы
reg_path = os.path.join(CE, "services", "__init__.py")
reg = read(reg_path)
if "situation_check" in reg:
    stop("services/__init__.py уже содержит situation_check (уже установлено?)")
reg = sub1(reg, "    registration,\n    visa,\n)", "    registration,\n    situation_check,\n    visa,\n)", "import")
reg = sub1(reg, "    visa.FLOW,\n    invitation_check.FLOW,", "    visa.FLOW,\n    situation_check.FLOW,\n    invitation_check.FLOW,", "order")
reg = sub1(
    reg,
    "    if not flow.payment or flow.name not in pricing.PRICES:\n        return flow\n",
    "    if not flow.payment or flow.name not in pricing.PRICES:\n        return flow\n"
    "    if \"speed_choice\" in flow.steps:\n        return flow\n",
    "with_speed",
)
keep(reg_path, reg)

# ---------------------------------------------------------------- цена
pr_path = os.path.join(CE, "pricing.py")
pr = read(pr_path)
pr = sub1(
    pr,
    '    "poa": {"RUB": 1500, "USD": 17},\n}',
    '    "poa": {"RUB": 1500, "USD": 17},\n'
    f'    "situation_check": {{"RUB": {PRICE_RUB}, "USD": {PRICE_USD}}},\n}}',
    "prices",
)
keep(pr_path, pr)

# ---------------------------------------------------------------- тексты
i_path = os.path.join(CE, "i18n.py")
tx = read(i_path)

anchor = 'COMMON["ar"]["payment.client_confirmed_urgent"] = '
block = '''# --- Проверка документов для визы в Россию (01.12.2026)
COMMON["ru"]["menu.situation_check"] = "Проверка документов для визы в Россию"
COMMON["en"]["menu.situation_check"] = "Review of your documents for a Russian visa"
COMMON["ar"]["menu.situation_check"] = "\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629 \\u0648\\u0636\\u0639\\u0643\\u0645"
COMMON["ru"]["situation.closing"] = "Спасибо, заявка принята. После оплаты мы проверим Ваши документы и пришлём письменный разбор в течение суток. Мы отвечаем за качество разбора и его соответствие нормам, а решение по документам принимает консульство."
COMMON["en"]["situation.closing"] = "Thank you, your request has been received. After payment we will review your documents and send you a written report within 24 hours. We are responsible for the quality of the review and its compliance with the rules; the decision on the documents is made by the consulate."
COMMON["ar"]["situation.closing"] = "\\u0634\\u0643\\u0631\\u064b\\u0627 \\u0644\\u0643\\u0645\\u060c \\u062a\\u0645 \\u0627\\u0633\\u062a\\u0644\\u0627\\u0645 \\u0637\\u0644\\u0628\\u0643\\u0645. \\u0628\\u0639\\u062f \\u0627\\u0644\\u062f\\u0641\\u0639 \\u0633\\u0646\\u0631\\u0627\\u062c\\u0639 \\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a\\u0643\\u0645 \\u0648\\u0646\\u0631\\u0633\\u0644 \\u0644\\u0643\\u0645 \\u062a\\u0642\\u0631\\u064a\\u0631\\u064b\\u0627 \\u0645\\u0643\\u062a\\u0648\\u0628\\u064b\\u0627 \\u062e\\u0644\\u0627\\u0644 24 \\u0633\\u0627\\u0639\\u0629. \\u0646\\u062d\\u0646 \\u0645\\u0633\\u0624\\u0648\\u0644\\u0648\\u0646 \\u0639\\u0646 \\u062c\\u0648\\u062f\\u0629 \\u0627\\u0644\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629 \\u0648\\u0645\\u0637\\u0627\\u0628\\u0642\\u062a\\u0647\\u0627 \\u0644\\u0644\\u0623\\u0646\\u0638\\u0645\\u0629\\u060c \\u0623\\u0645\\u0627 \\u0627\\u0644\\u0642\\u0631\\u0627\\u0631 \\u0628\\u0634\\u0623\\u0646 \\u0627\\u0644\\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a \\u0641\\u064a\\u0635\\u062f\\u0631\\u0647 \\u0627\\u0644\\u0642\\u0646\\u0635\\u0644\\u064a\\u0629."
COMMON["ru"]["situation.closing_urgent"] = "Спасибо, заявка принята. Заявка срочная: после оплаты мы проверим Ваши документы и пришлём письменный разбор в течение 5 часов. Мы отвечаем за качество разбора и его соответствие нормам, а решение по документам принимает консульство."
COMMON["en"]["situation.closing_urgent"] = "Thank you, your request has been received. It is urgent: after payment we will review your documents and send you a written report within 5 hours. We are responsible for the quality of the review and its compliance with the rules; the decision on the documents is made by the consulate."
COMMON["ar"]["situation.closing_urgent"] = "\\u0634\\u0643\\u0631\\u064b\\u0627 \\u0644\\u0643\\u0645\\u060c \\u062a\\u0645 \\u0627\\u0633\\u062a\\u0644\\u0627\\u0645 \\u0637\\u0644\\u0628\\u0643\\u0645. \\u0627\\u0644\\u0637\\u0644\\u0628 \\u0639\\u0627\\u062c\\u0644: \\u0628\\u0639\\u062f \\u0627\\u0644\\u062f\\u0641\\u0639 \\u0633\\u0646\\u0631\\u0627\\u062c\\u0639 \\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a\\u0643\\u0645 \\u0648\\u0646\\u0631\\u0633\\u0644 \\u0644\\u0643\\u0645 \\u062a\\u0642\\u0631\\u064a\\u0631\\u064b\\u0627 \\u0645\\u0643\\u062a\\u0648\\u0628\\u064b\\u0627 \\u062e\\u0644\\u0627\\u0644 5 \\u0633\\u0627\\u0639\\u0627\\u062a. \\u0646\\u062d\\u0646 \\u0645\\u0633\\u0624\\u0648\\u0644\\u0648\\u0646 \\u0639\\u0646 \\u062c\\u0648\\u062f\\u0629 \\u0627\\u0644\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629 \\u0648\\u0645\\u0637\\u0627\\u0628\\u0642\\u062a\\u0647\\u0627 \\u0644\\u0644\\u0623\\u0646\\u0638\\u0645\\u0629\\u060c \\u0623\\u0645\\u0627 \\u0627\\u0644\\u0642\\u0631\\u0627\\u0631 \\u0628\\u0634\\u0623\\u0646 \\u0627\\u0644\\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a \\u0641\\u064a\\u0635\\u062f\\u0631\\u0647 \\u0627\\u0644\\u0642\\u0646\\u0635\\u0644\\u064a\\u0629."
SITE["ru"]["card.situation_check.desc"] = "Письменный разбор Ваших документов: что верно, что не так и как исправить, до визита в консульство."
SITE["en"]["card.situation_check.desc"] = "A written review of your documents before you visit the consulate: what is correct, what is not and how to fix it."
SITE["ar"]["card.situation_check.desc"] = "\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629 \\u0645\\u0643\\u062a\\u0648\\u0628\\u0629 \\u0644\\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a\\u0643\\u0645 \\u0642\\u0628\\u0644 \\u0632\\u064a\\u0627\\u0631\\u0629 \\u0627\\u0644\\u0642\\u0646\\u0635\\u0644\\u064a\\u0629: \\u0645\\u0627 \\u0647\\u0648 \\u0635\\u062d\\u064a\\u062d \\u0648\\u0645\\u0627 \\u0644\\u0627 \\u0648\\u0643\\u064a\\u0641 \\u064a\\u064f\\u0635\\u062d\\u0651\\u064e\\u062d."
SITE["ru"]["card.situation_check.link"] = "Заказать проверку"
SITE["en"]["card.situation_check.link"] = "Order a review"
SITE["ar"]["card.situation_check.link"] = "\\u0627\\u0637\\u0644\\u0628\\u0648\\u0627 \\u0627\\u0644\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629"
SITE["ru"]["done.subtitle_urgent_5h"] = "Заявка принята как срочная. Чтобы мы начали работу, оплатите её кнопками ниже. Результат пришлём на указанный Вами контакт в течение 5 часов после оплаты."
SITE["en"]["done.subtitle_urgent_5h"] = "Your request has been received as urgent. To get started, please pay using the buttons below. We will send the result to the contact you provided within 5 hours after payment."
SITE["ar"]["done.subtitle_urgent_5h"] = "\\u062a\\u0645 \\u0627\\u0633\\u062a\\u0644\\u0627\\u0645 \\u0637\\u0644\\u0628\\u0643 \\u0643\\u0637\\u0644\\u0628 \\u0639\\u0627\\u062c\\u0644. \\u0644\\u0646\\u0628\\u062f\\u0623 \\u0627\\u0644\\u0639\\u0645\\u0644\\u060c \\u064a\\u0631\\u062c\\u0649 \\u0627\\u0644\\u062f\\u0641\\u0639 \\u0639\\u0628\\u0631 \\u0627\\u0644\\u0623\\u0632\\u0631\\u0627\\u0631 \\u0623\\u062f\\u0646\\u0627\\u0647. \\u0633\\u0646\\u0631\\u0633\\u0644 \\u0627\\u0644\\u0646\\u062a\\u064a\\u062c\\u0629 \\u0625\\u0644\\u0649 \\u0648\\u0633\\u064a\\u0644\\u0629 \\u0627\\u0644\\u0627\\u062a\\u0635\\u0627\\u0644 \\u0627\\u0644\\u062a\\u064a \\u0642\\u062f\\u0645\\u062a\\u0647\\u0627 \\u062e\\u0644\\u0627\\u0644 5 \\u0633\\u0627\\u0639\\u0627\\u062a \\u0628\\u0639\\u062f \\u0627\\u0644\\u062f\\u0641\\u0639."
'''
# в блоке \\uXXXX остаются как текст \uXXXX внутри строк python-файла сервера
tx = sub1(tx, anchor, block + anchor, "i18n anchor")
tx = sub1(tx, '"services.title": "Шесть услуг с фиксированной ценой"', '"services.title": "Семь услуг с фиксированной ценой"', "title ru")
tx = sub1(tx, '"services.title": "Six services with a fixed price"', '"services.title": "Seven services with a fixed price"', "title en")
tx = sub1(tx, '"services.title": "ست خدمات بسعر ثابت"', '"services.title": "سبع خدمات بسعر ثابت"', "title ar")
keep(i_path, tx)

# ---------------------------------------------------------------- сайт: anketa.js
js_path = os.path.join(SITE, "anketa.js")
js = read(js_path)
js = sub1(
    js,
    '(urgent ? ui("done.subtitle_urgent") : ui("done.subtitle"))',
    '(urgent ? ui(state.flow && state.flow.name === "situation_check" ? "done.subtitle_urgent_5h" : "done.subtitle_urgent") : ui("done.subtitle"))',
    "anketa.js subtitle",
)
keep(js_path, js)

# ---------------------------------------------------------------- сайт: anketa.html (версия js + футер)
ah_path = os.path.join(SITE, "anketa.html")
ah = read(ah_path)
m = re.findall(r"anketa\.js\?v=([A-Za-z0-9_]+)", ah)
if len(m) != 1:
    stop(f"версия anketa.js в anketa.html найдена {len(m)} раз(а)")
ah = ah.replace(f"anketa.js?v={m[0]}", f"anketa.js?v={m[0]}sc1")

FOOT_RE = re.compile(r'<li><a href="([^"]*)" data-flow="invitation_check">[^<]*</a></li>')


def add_footer(html: str, name: str) -> str:
    found = FOOT_RE.findall(html)
    if len(found) != 1:
        stop(f"футер invitation_check в {name}: найдено {len(found)}, нужно 1")
    mo = FOOT_RE.search(html)
    old = mo.group(0)
    new = old.replace("invitation_check", "situation_check")
    new = re.sub(r">[^<]*</a></li>$", ">Проверка документов для визы в Россию</a></li>", new)
    return html.replace(old, old + "\n                    " + new, 1)


ah = add_footer(ah, "anketa.html")
keep(ah_path, ah)

# ---------------------------------------------------------------- сайт: index.html (карточка + футер)
ix_path = os.path.join(SITE, "index.html")
ix = read(ix_path)
CARD_RE = re.compile(
    r'([ \t]*)<a class="card rise" href="anketa\.html\?service=invitation_check">.*?</a>\n',
    re.S,
)
cards = CARD_RE.findall(ix)
if len(cards) != 1:
    stop(f"карточка invitation_check найдена {len(cards)} раз(а), нужно 1")
mo = CARD_RE.search(ix)
card = mo.group(0)
new = card.replace("invitation_check", "situation_check")
new = re.sub(r'alt="[^"]*"', 'alt="Проверка ситуации"', new, count=1)
new = re.sub(r'(<h3 data-flow="situation_check">)[^<]*(</h3>)', r"\1Проверка документов для визы в Россию\2", new, count=1)
new = re.sub(
    r'(<p data-i18n="card\.situation_check\.desc">)[^<]*(</p>)',
    r"\1Письменный разбор Ваших документов: что верно, что не так и как исправить, до визита в консульство.\2",
    new,
    count=1,
)
new = re.sub(r'(data-price="situation_check">)[^<]*(</span>)', rf"\g<1>{PRICE_RUB}&nbsp;₽\2", new, count=1)
if IMG and os.path.isfile(IMG):
    pass  # картинка остаётся в карточке
else:
    new = re.sub(r"[ \t]*<img class=\"card__image\"[^>]*>\n", "", new, count=1)
if "situation_check" not in new or "invitation" in new:
    stop("карточка склеилась неверно")
ix = ix.replace(card, new + "\n" + card, 1)
ix = add_footer(ix, "index.html")
if "Шесть услуг с фиксированной ценой" in ix:
    ix = ix.replace("Шесть услуг с фиксированной ценой", "Семь услуг с фиксированной ценой")
keep(ix_path, ix)

# ---------------------------------------------------------------- файл услуги и картинка
svc_src = os.path.join(SRC, "situation_check.py")
if not os.path.isfile(svc_src):
    stop("нет файла услуги " + svc_src)
svc_dst = os.path.join(CE, "services", "situation_check.py")

# ---------------------------------------------------------------- запись
for path, text in changed.items():
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
shutil.copyfile(svc_src, svc_dst)
if IMG and os.path.isfile(IMG):
    img_dir = os.path.join(SITE, "images", "services")
    os.makedirs(img_dir, exist_ok=True)
    shutil.copyfile(IMG, os.path.join(img_dir, "situation_check.jpg"))
    print("IMG_COPIED")

# синтаксис питоновских файлов
for path in (reg_path, pr_path, i_path, svc_dst):
    try:
        compile(read(path), path, "exec")
    except SyntaxError as exc:
        stop(f"синтаксис {path}: {exc}")
print("PATCH_OK")
