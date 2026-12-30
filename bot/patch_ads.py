#!/usr/bin/env python3
"""@Consul3_bot (ads-v1): убираем всё о маршрутных картах (кнопки, цену, тексты). Чек-листы остаются."""
import os, re, sys
SRC = sys.argv[1]
t = open(SRC, encoding="utf-8").read()
if "ads-v1" in t:
    print("ALREADY_PATCHED"); sys.exit(0)

def sub(t, old, new, label, n=1):
    if t.count(old) != n:
        print("STOP anchor", label, t.count(old)); sys.exit(1)
    return t.replace(old, new)

FILTER = '''# ads-v1: ни одна кнопка про маршрутные карты из бота не уходит
ADS_RE = re_ads.compile(u"аршрутн|выйдет карта|[Rr]oute (card|map)|card is out|بطاقة المسار|بطاقات المسار|خريطة المسار|خرائط المسار|صدور البطاقة")


def ads_clean(params):
    if not isinstance(params, dict):
        return params
    m = params.get("reply_markup")
    if not isinstance(m, dict) or not m.get("inline_keyboard"):
        return params
    kb = []
    for row in m["inline_keyboard"]:
        keep = [b for b in row if not (ADS_RE.search(b.get("text", "")) or "/cards/" in b.get("url", "")
                                       or b.get("callback_data", "").startswith("nt:"))]
        if keep:
            kb.append(keep)
    return dict(params, reply_markup=dict(m, inline_keyboard=kb))


'''
CALL = "def call(method, params=None, *a, **k):\n"
t = sub(t, CALL, "import re as re_ads\n" + FILTER + CALL + "    params = ads_clean(params)\n", "call")
t = sub(t, 'if _cat_on("route_cards"):', 'if False:  # ads-v1 (route cards button)', "menu")
t = sub(t, "if CL_TOPICS[idx][0] in CL_LIVE:", "if False:  # ads-v1 (on sale text)", "live")
t = sub(t, "основной чек-лист, маршрутная карта и другие", "основной чек-лист и другие", "extra_ru")
t = sub(t, "the main checklist, the route card and other", "the main checklist and other", "extra_en")
t = sub(t, " وبطاقة المسار", "", "extra_ar")
t = sub(t, "Транзитная виза: чек-лист и маршрутная карта", "Транзитная виза: чек-лист", "tr_ru")
t = sub(t, "Transit visa: checklist and route map", "Transit visa: checklist", "tr_en")
t = sub(t, " وخريطة المسار", "", "tr_ar")
t = sub(t, "Маршрутная карта к статье", "Материалы к статье", "wl_ru")
t = sub(t, "Route map for the article", "Materials for the article", "wl_en")
t = sub(t, "خريطة المسار للمقال", "مواد للمقال", "wl_ar")
NT = iter(["Готово. Сообщим, когда по этой теме появятся новые материалы.",
           "Done. We will let you know when there are new materials on this topic.",
           "تم. سنخبرك عند صدور مواد جديدة حول هذا الموضوع."])
t, n = re.subn('"nt_ok": "[^"]*"', lambda m: '"nt_ok": "%s"' % next(NT, ""), t)
if n != 3:
    print("STOP anchor nt_ok", n); sys.exit(1)
compile(t, SRC, "exec")
open(SRC + ".new", "w", encoding="utf-8").write(t)
os.replace(SRC + ".new", SRC)
print("PATCH_OK")
