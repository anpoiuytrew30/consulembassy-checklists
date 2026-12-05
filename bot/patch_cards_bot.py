#!/usr/bin/env python3
"""Патч бота @Consul3_bot (cl-v2): в чек-листах для готовых карт кнопка «Купить маршрутную карту, 790 ₽» ведёт на витрину сайта.
Идемпотентен, якоря ровно по одному разу. Использование: python3 patch_cards_bot.py <quizbot.py>"""
import os, sys
SRC = sys.argv[1]
text = open(SRC, encoding="utf-8").read()
if "(cl-v2)" in text:
    print("ALREADY_PATCHED"); sys.exit(0)
if "(cl-v1)" not in text:
    print("НЕТ cl-v1"); sys.exit(1)


def sub1(t, old, new, label):
    if t.count(old) != 1:
        print("STOP anchor", label, t.count(old)); sys.exit(1)
    return t.replace(old, new, 1)


HELP = '''# ---------- витрина карт (cl-v2) ----------
CL_LIVE = {"turisticheskaya-viza": "turisticheskaya-viza", "turisticheskaya-viza-13-stran": "turisticheskaya-viza-13-stran",
           "viza-rodstvenniku": "viza-rodstvenniku", "chastnaya-viza": "chastnaya-viza", "delovaya-viza": "delovaya-viza",
           "rabochaya-viza": "rabochaya-viza", "uchebnaya-viza": "uchebnaya-viza", "gumanitarnaya-viza": "gumanitarnaya-viza",
           "perenos-vizy": "perenos-vizy", "obrazcy-dokumentov": "obrazcy-dokumentov",
           "vizovaya-anketa": "obrazcy-dokumentov", "pasport-dlya-vizy": "obrazcy-dokumentov", "foto-na-vizu": "obrazcy-dokumentov",
           "kak-chitat-vizu": "obrazcy-dokumentov", "viza-v-rossiyu": "cards", "otkaz-v-vize": "cards"}
CL_BUY = {"ru": "Купить маршрутную карту, 790 ₽", "en": "Buy the route card, 790 RUB", "ar": "اشترِ بطاقة المسار، 790 ₽"}
CL_LIVE_TXT = {"ru": "Маршрутная карта по этой теме уже в продаже: 790 ₽, PDF на русском, английском или арабском. Нажмите кнопку ниже.",
               "en": "The route card for this topic is on sale: 790 RUB, PDF in Russian, English or Arabic. Press the button below.",
               "ar": "بطاقة المسار لهذا الموضوع متاحة للشراء: 790 ₽، ملف PDF بالروسية أو الإنجليزية أو العربية. اضغط الزر أدناه."}


def cl_card_url(slug, lang):
    pre = "/r/" if lang == "ru" else "/r/%s/" % lang
    return "%s%s%s/?utm_source=bot&utm_medium=checklist&utm_campaign=%s&utm_content=%s" % (CL_SITE, pre, CL_LIVE[slug], slug, lang)


'''
text = sub1(text, "def cl_send_doc(chat_id, lang, idx):", HELP + "def cl_send_doc(chat_id, lang, idx):", "send_doc")
text = sub1(text,
            '    kb = [[{"text": c["card_ready"] if status == "ready" else c["card_soon"], "url": cl_page(slug, lang)}],\n'
            '          [{"text": c["nt"], "callback_data": "nt:%d" % idx}],\n',
            '    live = slug in CL_LIVE\n'
            '    kb = [[{"text": CL_BUY[lang] if live else (c["card_ready"] if status == "ready" else c["card_soon"]),\n'
            '            "url": cl_card_url(slug, lang) if live else cl_page(slug, lang)}]] + \\\n'
            '         ([] if live else [[{"text": c["nt"], "callback_data": "nt:%d" % idx}]]) + [\n', "kb")
text = sub1(text,
            "def cl_notify_topic(chat_id, lang, idx):\n    cl_store(chat_id, lang, topic=CL_TOPICS[idx][0])\n",
            "def cl_notify_topic(chat_id, lang, idx):\n"
            "    if CL_TOPICS[idx][0] in CL_LIVE:\n"
            "        send(chat_id, esc(CL_LIVE_TXT[lang]))\n"
            "        return\n"
            "    cl_store(chat_id, lang, topic=CL_TOPICS[idx][0])\n", "notify")
tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
os.replace(tmp, SRC)
print("PATCH_OK")
