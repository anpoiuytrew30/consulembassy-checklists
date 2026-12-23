#!/usr/bin/env python3
"""Патч: услуга «Проверка документов на паспорт» (flow passport_check) в бот, каталог и анкету.

Работает на КОПИИ. Каждый якорь строго один раз, иначе PATCH_FAIL без изменений.
Окружение: CE (каталог consulembassy), SITE (копии anketa.js, services.json), SRC (service/).
ЦЕНА (pricing.PRICES) — платёжный код: пакет ставится только по прямой команде Александра.
"""
from __future__ import annotations
import copy, json, os, re, shutil, sys

CE = os.environ["CE"]; SITE = os.environ["SITE"]; SRC = os.environ["SRC"]
PRICE_RUB, PRICE_USD = 1499, 17
changed: dict[str, str] = {}

def stop(m):
    print("STOP:", m); print("PATCH_FAIL"); sys.exit(1)

def read(p):
    with open(p, encoding="utf-8") as f: return f.read()

def sub1(t, old, new, label):
    n = t.count(old)
    if n != 1: stop(f"якорь «{label}» найден {n} раз(а), нужно ровно 1")
    return t.replace(old, new)

# --- реестр услуг
rp = os.path.join(CE, "services", "__init__.py"); reg = read(rp)
if "passport_check" in reg: stop("services/__init__.py уже содержит passport_check")
reg = sub1(reg, "    situation_check,\n", "    situation_check,\n    passport_check,\n", "import")
reg = sub1(reg, "    situation_check.FLOW,\n", "    situation_check.FLOW,\n    passport_check.FLOW,\n", "registry")
changed[rp] = reg

# --- цена (платёжная таблица; срочный x2 добавляется общим циклом)
pp = os.path.join(CE, "pricing.py"); pr = read(pp)
pr = sub1(pr, '    "situation_check": {"RUB": 1499, "USD": 17},\n',
          '    "situation_check": {"RUB": 1499, "USD": 17},\n'
          f'    "passport_check": {{"RUB": {PRICE_RUB}, "USD": {PRICE_USD}}},\n', "prices")
changed[pp] = pr

# --- название в меню бота
ip = os.path.join(CE, "i18n.py"); tx = read(ip)
anchor = 'COMMON["ar"]["payment.client_confirmed_urgent"] = '
block = ('# --- Проверка документов на паспорт (23.12.2026)\n'
 'COMMON["ru"]["menu.passport_check"] = "Проверка документов на паспорт"\n'
 'COMMON["en"]["menu.passport_check"] = "Review of your documents for a foreign passport"\n'
 'COMMON["ar"]["menu.passport_check"] = "\\u0645\\u0631\\u0627\\u062c\\u0639\\u0629 \\u0645\\u0633\\u062a\\u0646\\u062f\\u0627\\u062a\\u0643\\u0645 \\u0644\\u062c\\u0648\\u0627\\u0632 \\u0627\\u0644\\u0633\\u0641\\u0631"\n')
tx = sub1(tx, anchor, block + anchor, "i18n anchor")
changed[ip] = tx

# --- каталог: соответствие id -> flow
cp = os.path.join(CE, "catalog.py"); ct = read(cp)
ct = sub1(ct, '    "visa_check": "situation_check",\n',
          '    "visa_check": "situation_check",\n    "passport_check": "passport_check",\n', "flow_map")
changed[cp] = ct

# --- сайт: срочная подпись «5 часов» и версия скрипта
jp = os.path.join(SITE, "anketa.js"); js = read(jp)
js = sub1(js, 'state.flow.name === "situation_check" ?',
          '(state.flow.name === "situation_check" || state.flow.name === "passport_check") ?', "anketa.js")
changed[jp] = js

# --- каталог услуг services.json: копия записи visa_check
sp = os.path.join(SITE, "services.json"); sj = json.loads(read(sp))
def walk(o):
    if isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, dict) and v.get("id") == "visa_check": return o, i
            r = walk(v)
            if r: return r
    elif isinstance(o, dict):
        for v in o.values():
            r = walk(v)
            if r: return r
    return None
found = walk(sj)
if not found: stop("в services.json нет visa_check")
lst, idx = found
if any(isinstance(x, dict) and x.get("id") == "passport_check" for x in lst): stop("passport_check уже в services.json")
e = copy.deepcopy(lst[idx])
e["id"] = "passport_check"; e["group"] = "passport"; e["kind"] = "check"
e["title"] = {"ru": "Проверка документов на паспорт", "en": "Review of your documents for a foreign passport",
              "ar": "مراجعة مستنداتكم لجواز السفر"}
e["price"] = PRICE_RUB; e["site"] = "/proverka-pasporta/"; e["flow"] = None; e["status"] = "live"
if "note" in e:
    e["note"] = {"ru": "Письменный разбор документов перед подачей на загранпаспорт в консульстве. Срочно: за 5 часов, цена x2.",
                 "en": "A written review of your documents before applying for a foreign passport at the consulate. Urgent: within 5 hours, price x2.",
                 "ar": "مراجعة مكتوبة لمستنداتكم قبل تقديم طلب جواز السفر في القنصلية. عاجل: خلال 5 ساعات، السعر ×2."} if isinstance(e["note"], dict) else "Проверка документов на паспорт"
lst.insert(idx + 1, e)
changed[sp] = json.dumps(sj, ensure_ascii=False, indent=2) + "\n"

# --- файл услуги
svc_src = os.path.join(SRC, "passport_check.py")
if not os.path.isfile(svc_src): stop("нет " + svc_src)
svc_dst = os.path.join(CE, "services", "passport_check.py")

for p, t in changed.items():
    with open(p, "w", encoding="utf-8") as f: f.write(t)
shutil.copyfile(svc_src, svc_dst)
for p in (rp, pp, ip, cp, svc_dst):
    try: compile(read(p), p, "exec")
    except SyntaxError as x: stop(f"синтаксис {p}: {x}")
print("PATCH_OK")
