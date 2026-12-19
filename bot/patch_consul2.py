#!/usr/bin/env python3
"""Патч @Consul3_bot (consul-v4, 19.12.2026): два входа «Написать команде консула» (start=consul_team) и
«Написать консулу лично» (start=consul_me), метка в группе, тексты о цене. start=consul и /consul = команде.
Якоря ровно по одному разу. Использование: python3 patch_consul2.py <quizbot.py>"""
import sys
SRC = sys.argv[1]
t = open(SRC, encoding="utf-8").read()
if "(consul-v4)" in t:
    print("ALREADY_PATCHED"); sys.exit(0)
def sub1(text, old, new, label):
    if text.count(old) != 1:
        print("STOP", label, text.count(old)); print("PATCH_FAIL"); sys.exit(0)
    return text.replace(old, new)

KT = '''# (consul-v4) два входа: команде консула и лично консулу
CONSUL_KT = {
    "ru": {"team": "\\n\\nВаше обращение получит команда консула. Если понадобится проверка документов или разбор ситуации, мы назовём стоимость заранее, до оплаты.",
           "me": "\\n\\nВаше обращение получит лично консул. Личная консультация платная: от 5 000 до 15 000 ₽ в зависимости от сложности, стоимость назову заранее, до оплаты."},
    "en": {"team": "\\n\\nYour message will go to the consul's team. If a document check or a review of your situation is needed, we will name the price in advance, before any payment.",
           "me": "\\n\\nYour message will go to the consul personally. A personal consultation is paid: from 5,000 to 15,000 RUB depending on complexity, and I will name the price in advance, before any payment."},
    "ar": {"team": "\\n\\nسيصل طلبك إلى فريق القنصل. إذا لزم فحص المستندات أو دراسة حالتك فسنخبرك بالتكلفة مسبقاً قبل أي دفع.",
           "me": "\\n\\nسيصل طلبك إلى القنصل شخصياً. الاستشارة الشخصية مدفوعة: من 5000 إلى 15000 روبل حسب التعقيد، وسأخبرك بالتكلفة مسبقاً قبل أي دفع."},
}
CONSUL_TAG = {"team": "👥 команде консула", "me": "👤 лично консулу"}

def _consul_kind(d, uid):
    return d.get("kind", {}).get(uid, "team")

'''
t = sub1(t, "def _consul_ids():\n", KT + "def _consul_ids():\n", "ids")
t = sub1(t,
 '    if cmd == "/consul" or (cmd == "/start" and parts[1:2] == ["consul"]):\n        d["mode"][uid] = now\n',
 '    if cmd == "/consul" or (cmd == "/start" and parts[1:2] in (["consul"], ["consul_team"], ["consul_me"])):\n'
 '        kind = "me" if parts[1:2] == ["consul_me"] else "team"\n'
 '        d.setdefault("kind", {})[uid] = kind\n        d["mode"][uid] = now\n', "start")
t = sub1(t, '        send(cid, T["hello"])\n        return True\n',
 '        send(cid, T["hello"] + CONSUL_KT.get(lang, CONSUL_KT["ru"])[kind])\n        return True\n', "hello")
t = sub1(t, '    label = "<b>#%d</b> %s (%s)" % (num[uid], esc(name), esc(un))\n',
 '    label = "<b>#%d</b> %s (%s) · %s" % (num[uid], esc(name), esc(un), CONSUL_TAG[_consul_kind(d, uid)])\n', "label")
t = sub1(t, '    d["mode"][str(chat_id)] = int(time.time())\n    save_json("consul.json", d)\n    stat_inc("consul_start")\n    send(chat_id, CONSUL_TXT.get(lang, CONSUL_TXT["ru"])["hello"])\n',
 '    d["mode"][str(chat_id)] = int(time.time())\n    d.setdefault("kind", {})[str(chat_id)] = "team"\n    save_json("consul.json", d)\n    stat_inc("consul_start")\n'
 '    send(chat_id, CONSUL_TXT.get(lang, CONSUL_TXT["ru"])["hello"] + CONSUL_KT.get(lang, CONSUL_KT["ru"])["team"])\n', "open")
open(SRC, "w", encoding="utf-8").write(t)
print("CONSUL2_PATCH_OK")
