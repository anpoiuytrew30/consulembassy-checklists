#!/usr/bin/env python3
"""Патч бота @Consul3_bot: навигатор «Какая виза мне нужна?» (nv-v1). Идемпотентен, якоря ровно по одному разу.
Использование: python3 patch_navigator.py <путь к quizbot.py>
Требует, чтобы раньше были установлены раздел чек-листов (cl-v1) и ссылка cl_check."""
import inspect, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "site"))
import navigator_data as D

SRC = sys.argv[1]
text = open(SRC, encoding="utf-8").read()
if "(nv-v1)" in text:
    print("ALREADY_PATCHED"); sys.exit(0)
for need in ("(cl-v1)", "def cl_check("):
    if need not in text:
        print("STOP: нет", need); print("PATCH_FAIL"); sys.exit(0)


def sub1(t, old, new, label):
    if t.count(old) != 1:
        print("STOP anchor", label, t.count(old)); print("PATCH_FAIL"); sys.exit(0)
    return t.replace(old, new, 1)


NV = {l: {k: v for k, v in d.items() if k not in ("open_bot", "open_catalog", "order_note")} for l, d in D.NV.items()}
RESOLVE_SRC = "SLUG_BY_PURPOSE = " + repr(D.SLUG_BY_PURPOSE) + "\n\n\n" + inspect.getsource(D.resolve)

BLOCK = r'''
# ---------- навигатор «Какая виза мне нужна?» (nv-v1) ----------
NV = __NV__
NV_SIZES = __SIZES__
__RESOLVE__

NV_BOT = "https://t.me/Consul3_bot"


def nv_url_order(lang):
    return CL_SITE + "/anketa.html?service=situation_check&utm_source=navigator_bot&utm_medium=button&lang=" + lang


def nv_idx(slug):
    for i, t in enumerate(CL_TOPICS):
        if t[0] == slug:
            return i
    return -1


def nv_parse(path):
    a = []
    for x in (path or "").split("."):
        if x == "":
            continue
        if not x.isdigit():
            return []
        a.append(int(x))
    if len(a) > 5:
        return []
    for n, v in enumerate(a):
        if v >= NV_SIZES[n]:
            return []
    return a


def nv_show(chat_id, lang, mid, path):
    a = nv_parse(path)
    t = NV[lang]
    n = len(a)
    if n < 5:
        q = t["q"][n]
        head = "<b>%s</b>\n\n" % esc(t["step"] % (n + 1))
        if n == 0:
            head += esc(t["intro"]) + "\n\n"
        text = head + "<b>%s</b>" % esc(q["t"])
        if q["hint"]:
            text += "\n\n" + esc(q["hint"])
        kb = [[{"text": o, "callback_data": "nv:" + ".".join(str(x) for x in a + [k])}] for k, o in enumerate(q["o"])]
        nav = []
        if n > 0:
            nav.append({"text": t["back"], "callback_data": "nv:" + ".".join(str(x) for x in a[:-1])})
        nav.append({"text": t["home"], "callback_data": "m"})
        kb.append(nav)
        stat_inc("nv_step", str(n + 1))
    else:
        r = nv_resolve(a)
        if r["complex"]:
            text = "<b>%s</b>\n\n%s" % (esc(t["complex_h"]), esc(t["complex"]))
            stat_inc("nv_result", "complex")
        else:
            text = "<b>%s</b>\n\n%s" % (esc(t["res_head"]), esc(t["main"] % CL_TOPICS[nv_idx(r["main"])][1][lang]))
            stat_inc("nv_result", r["main"])
            if r["notes"]:
                text += "\n\n<b>%s</b>\n" % esc(t["notes_h"]) + "\n".join("• " + esc(t["notes"][k]) for k in r["notes"])
        text += "\n\n" + esc(t["disc"])
        kb = []
        if r["main"]:
            i = nv_idx(r["main"])
            kb.append([{"text": t["main"] % CL_TOPICS[i][1][lang], "callback_data": "d:%d" % i}])
            if CL_TOPICS[i][2] == "ready":
                kb.append([{"text": t["card_ready"], "url": cl_page(r["main"], lang)}])
            else:
                kb.append([{"text": t["card_soon"], "callback_data": "nt:%d" % i}])
        for s in r["extra"]:
            i = nv_idx(s)
            if i >= 0:
                kb.append([{"text": CL_TOPICS[i][1][lang], "callback_data": "d:%d" % i}])
        kb.append([{"text": t["check_btn"], "url": nv_url_order(lang)}])
        kb.append([{"text": t["restart"], "callback_data": "nv:"}, {"text": t["home"], "callback_data": "m"}])
    if mid:
        edit(chat_id, mid, text, kb)
    else:
        send(chat_id, text, kb)


def nv_callback(chat_id, mid, lang, parts):
    try:
        nv_show(chat_id, lang, mid, parts[1] if len(parts) > 1 else "")
    except Exception as e:
        log("nv error", type(e).__name__, e)


'''.replace("__NV__", json.dumps(NV, ensure_ascii=False)).replace("__SIZES__", json.dumps(D.SIZES)).replace(
    "__RESOLVE__", RESOLVE_SRC.replace("def resolve(", "def nv_resolve(").replace("SLUG_BY_PURPOSE", "NV_SLUG_BY_PURPOSE"))

text = sub1(text, "def setup_profile():", BLOCK + "def setup_profile():", "setup_profile")
text = sub1(text,
            '    kb.append([{"text": CL[lang]["btn"], "callback_data": "c"}])\n',
            '    kb.append([{"text": NV[lang]["btn"], "callback_data": "nv"}])\n'
            '    kb.append([{"text": CL[lang]["btn"], "callback_data": "c"}])\n', "menu_kb")
text = sub1(text,
            '    if p[0] == "catalog" and len(p) == 2 and p[1] in CL:\n',
            '    if p[0] == "navigator" and len(p) == 2 and p[1] in CL:\n'
            '        LANGS[str(chat_id)] = p[1]\n'
            '        save_json("langs.json", LANGS)\n'
            '        stat_inc("cl_start", "navigator")\n'
            '        nv_show(chat_id, p[1], None, "")\n'
            '        return True\n'
            '    if p[0] == "catalog" and len(p) == 2 and p[1] in CL:\n', "start")
text = sub1(text,
            '    if kind in ("c", "d", "nt", "nl", "sa"):\n',
            '    if kind == "nv":\n'
            '        nv_callback(chat_id, mid, lang, parts)\n'
            '        return\n\n'
            '    if kind in ("c", "d", "nt", "nl", "sa"):\n', "callback")

tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
os.replace(tmp, SRC)
print("NAVIGATOR_PATCH_OK")
