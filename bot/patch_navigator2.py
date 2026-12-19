#!/usr/bin/env python3
"""Патч бота @Consul3_bot: навигатор «Какая виза мне нужна?» по новой схеме сайта (nv-v2, 19.12.2026).
Заменяет блок nv-v1. Идемпотентен, якоря ровно по одному разу. Использование: python3 patch_navigator2.py <путь к quizbot.py>
Данные берёт из site/navigator_data.py и site/navigator2_data.py (один источник с сайтом)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "site"))
import navigator_data as D1
import navigator2_data as D2
import build_cards as BC

SRC = sys.argv[1]
text = open(SRC, encoding="utf-8").read()
if "(nv-v4)" in text:
    print("ALREADY_PATCHED"); sys.exit(0)
START = "# ---------- навигатор «Какая виза мне нужна?» (nv-v1) ----------"
for _v in ("v2", "v3"):
    if START not in text:
        START = "# ---------- навигатор «Какая виза мне нужна?» (nv-%s) ----------" % _v
if text.count(START) != 1 or text.count("def nv_callback(") != 1:
    print("STOP anchors"); print("PATCH_FAIL"); sys.exit(0)
i = text.index(START)
k = text.index("def nv_callback(")
if k < i:
    print("STOP order"); print("PATCH_FAIL"); sys.exit(0)
m = re.search(r"\n\n\n(?=\S)", text[k:])
j = k + m.end() if m else len(text)
removed = text[i:j]
for bad in ("def wl_", "def cards", "def setup_profile", "CARDS", "(wl-", "(cards"):
    if bad in removed:
        print("STOP: в заменяемом блоке чужой код:", bad); print("PATCH_FAIL"); sys.exit(0)

KEEP = ("btn", "back", "home", "restart", "res_head", "main", "extra_h", "card_ready", "card_soon",
        "check_btn", "check_text", "order_note", "complex_h", "complex", "notes_h", "disc")
DATA = {}
for lang in ("ru", "en", "ar"):
    t1 = D1.NV[lang]
    n2 = D2.NV2[lang]
    t = {k: v for k, v in n2.items() if k != "n"}
    for k in KEEP:
        t[k] = t1[k]
    notes = dict(n2["n"])
    notes["tour_13"] = t1["notes"]["tour_13"]
    t["tour_unknown"] = t1["q"][0]["o"][2]
    for k in ("long", "tour_multi", "multi_year", "study_note"):
        notes[k] = n2[k]
    t["n"] = notes
    DATA[lang] = t
READY = {c["slug"]: bool(c["ready"]) for c in BC.CARDS}
LINE = {"ru": "Ниже: основной чек-лист, маршрутная карта и другие бесплатные чек-листы по теме.",
        "en": "Below: the main checklist, the route card and other free checklists on the topic.",
        "ar": "في الأسفل: قائمة التحقق الرئيسية وبطاقة المسار وقوائم تحقق مجانية أخرى حول الموضوع."}
for _l in DATA:
    DATA[_l]["extra_line"] = LINE[_l]
EXTRA = {"ready": READY, "gkeys": D2.GKEYS, "slugs": D2.SLUG, "t13": "turisticheskaya-viza-13-stran"}

BLOCK = r'''# ---------- навигатор «Какая виза мне нужна?» (nv-v4) ----------
NVD = __DATA__
NV_X = __EXTRA__
NV = {l: {"btn": NVD[l]["btn"]} for l in NVD}


def nv_url_order(lang):
    return CL_SITE + "/anketa.html?service=situation_check&utm_source=navigator_bot&utm_medium=button&lang=" + lang


def nv_idx(slug):
    for i, t in enumerate(CL_TOPICS):
        if t[0] == slug:
            return i
    return -1


def nv_title(slug, lang):
    i = nv_idx(slug)
    return CL_TOPICS[i][1][lang] if i >= 0 else slug


def nv_need_q2(p):
    return p in ("other", "tour", "biz", "work", "study", "hum", "rel")


def nv_elig(p):
    return p in ("other", "tour", "rel", "guest", "biz", "work", "hum")


def nv_ask_stay(p):
    return p in ("rel", "guest", "work")


def nv_f(S):
    if not S:
        return []
    return ["tour"] + S[1:] if S[0] == "tour" else S[1:]


def nv_total(S):
    f = nv_f(S)
    if not S or not f:
        return "3–5"
    p = f[0]
    b0 = 2 if nv_need_q2(p) else 1
    n = (1 if S[0] == "tour" else 2) + (1 if nv_need_q2(p) else 0) + 1
    if nv_elig(p):
        n += 1
        e = f[b0] if len(f) > b0 else None
        if nv_ask_stay(p) and e != "2":
            n += 1
    return n


def nv_step(S, lang):
    """Возвращает ('ask', заголовок, [(подпись, токен)], подсказка) или ('result',)."""
    t = NVD[lang]
    if not S:
        return ("ask", t["group_t"], list(zip(t["group"], NV_X["gkeys"])), "")
    g = S[0]
    if g != "tour" and len(S) == 1:
        r = t["refine"][g]
        return ("ask", r["t"], list(zip(r["o"], r["k"])), "")
    f = nv_f(S)
    p = f[0]
    if len(f) == 1 and nv_need_q2(p):
        if p == "tour":
            h = "%s «%s»" % (t["tour_h"], nv_title(NV_X["t13"], lang))
            return ("ask", t["tour_t"], list(zip(t["tour_o"] + [t["tour_unknown"]], ["c13", "cx", "cu"])), h)
        if p == "rel":
            return ("ask", t["rel_t"], list(zip(t["rel_o"], ["yes", "no"])), "")
        return ("ask", t["inv_t"], list(zip(t["inv_o"], ["mvd", "mid", "no"])), "")
    b0 = 2 if nv_need_q2(p) else 1
    if nv_elig(p) and len(f) == b0:
        return ("ask", t["ent_t"], list(zip(t["ent_o"], ["0", "1", "2"])), "")
    if nv_elig(p) and nv_ask_stay(p) and f[b0] != "2" and len(f) == b0 + 1:
        return ("ask", t["stay_tn"] if f[b0] != "0" else t["stay_t1"], list(zip(t["stay_o"], ["0", "1"])), "")
    need = b0 + ((2 if nv_ask_stay(p) and f[b0] != "2" else 1) if nv_elig(p) else 0)
    if len(f) == need:
        return ("ask", t["place_t"], list(zip(t["place_o"], ["home", "res"])), "")
    return ("result",)


def nv_parse(path, lang):
    S = []
    for x in (path or "").split("."):
        if x == "":
            continue
        st = nv_step(S, lang)
        if st[0] != "ask" or x not in [o[1] for o in st[2]]:
            return None
        S.append(x)
    return S


def nv_result(S, lang):
    t = NVD[lang]
    N = t["n"]
    f = nv_f(S)
    p = f[0]
    b0 = 2 if nv_need_q2(p) else 1
    q2 = f[1] if nv_need_q2(p) else None
    pl = f[-1]
    ent = int(f[b0]) if nv_elig(p) else None
    stay = int(f[b0 + 1]) if (nv_elig(p) and nv_ask_stay(p) and f[b0] != "2" and len(f) > b0 + 1) else None
    if p == "study":
        ent = 0
    if ent is not None and stay == 1:
        ent = 2
    kb = []
    if p == "other":
        text = "<b>%s</b>\n\n%s" % (esc(t["complex_h"]), esc(t["complex"]))
        stat_inc("nv_result", "complex")
    else:
        main = (NV_X["t13"] if q2 == "c13" else "turisticheskaya-viza") if p == "tour" else NV_X["slugs"][p]
        tk = {"tour": "tour", "rel": "private", "guest": "private", "biz": "biz", "work": "work", "study": "study", "hum": "hum"}.get(p)
        notes, extra, hl = [], [], None
        if p == "tour" and q2 == "c13":
            extra.append("turisticheskaya-viza")
        extra += ["pasport-dlya-vizy", "foto-na-vizu", "vizovaya-anketa"]
        if q2 == "cu":
            notes.append("tour_13")
        if q2 == "no":
            notes.append("rel_no" if p == "rel" else "inv_no")
        if p == "rvp":
            notes.append("rvp")
        if stay == 1 and p != "guest":
            notes.append("long")
        if p == "tour" and ent == 2:
            notes.append("tour_multi")
        if p in ("biz", "hum") and ent == 2:
            notes.append("multi_year")
        if p == "study":
            notes.append("study_note")
        if pl == "res":
            if p == "rel":
                hl = N["place_rel"]
            else:
                notes.append("place")
        if tk:
            title = t["title_fmt"].replace("%a", t["adj"][tk]).replace("%e", t["ent_adj"][ent])
        else:
            title = nv_title(main, lang)
        text = "🛂 %s\n\n<blockquote><b>%s</b></blockquote>" % (esc(t["res_lead"]), esc(title))
        if hl:
            text += "\n\n✅ <b>%s</b>\n%s" % (esc(t["hl_h"]), esc(hl))
        if notes:
            text += "\n\n⚠️ <b>%s</b>\n" % esc(t["notes_h"]) + "\n\n".join("▫️ " + esc(N[k]) for k in notes)
        stat_inc("nv_result", main)
        text += "\n\n👇 <b>%s</b>\n%s" % (esc(t["useful_h"]), esc(t["extra_line"]))
        i = nv_idx(main)
        if i >= 0:
            kb.append([{"text": "📋 " + t["main"] % CL_TOPICS[i][1][lang], "callback_data": "d:%d" % i, "style": "success"}])
            if NV_X["ready"].get(main) or CL_TOPICS[i][2] == "ready":
                kb.append([{"text": "🗺 " + t["card_ready"], "url": cl_page(main, lang), "style": "primary"}])
            else:
                kb.append([{"text": "🗺 " + t["card_soon"], "callback_data": "nt:%d" % i, "style": "primary"}])
        for s in extra + ["otkaz-v-vize"]:
            k = nv_idx(s)
            if k >= 0:
                lab = CL_TOPICS[k][1][lang]
                if s == "otkaz-v-vize":
                    kb.append([{"text": "🔁 " + lab, "callback_data": "d:%d" % k}])
                else:
                    kb.append([{"text": "📋 " + lab, "callback_data": "d:%d" % k, "style": "success"}])
                    if NV_X["ready"].get(s):
                        kb.append([{"text": "🗺 " + t["card_ready"], "url": cl_page(s, lang), "style": "primary"}])
    text += "\n\n💬 <i>%s</i>" % esc(t["check_text"])
    kb.append([{"text": "🔎 " + t["check_btn"], "url": nv_url_order(lang), "style": "danger"}])
    kb.append([{"text": t["restart"], "callback_data": "nv:"}, {"text": t["home"], "callback_data": "m"}])
    return text, kb


def nv_show(chat_id, lang, mid, path):
    S = nv_parse(path, lang)
    if S is None:
        S = []
    t = NVD[lang]
    st = nv_step(S, lang)
    if st[0] == "ask":
        n = len(S) + 1
        text = "<b>%s</b>\n\n" % esc(t["step"].replace("%d", str(n), 1).replace("%d", str(nv_total(S)), 1))
        if n == 1:
            text += esc(t["intro"]) + "\n\n"
        text += "<b>%s</b>" % esc(st[1])
        if st[3]:
            text += "\n\n" + esc(st[3])
        kb = [[{"text": o[0], "callback_data": "nv:" + ".".join(S + [o[1]])}] for o in st[2]]
        nav = []
        if S:
            nav.append({"text": t["back"], "callback_data": "nv:" + ".".join(S[:-1])})
        nav.append({"text": t["home"], "callback_data": "m"})
        kb.append(nav)
        stat_inc("nv_step", str(n))
    else:
        text, kb = nv_result(S, lang)
    if mid:
        edit(chat_id, mid, text, kb)
    else:
        send(chat_id, text, kb)


def nv_callback(chat_id, mid, lang, parts):
    try:
        nv_show(chat_id, lang, mid, parts[1] if len(parts) > 1 else "")
    except Exception as e:
        log("nv error", type(e).__name__, e)


'''.replace("__DATA__", json.dumps(DATA, ensure_ascii=False)).replace("__EXTRA__", repr(EXTRA))

text = text[:i] + BLOCK + text[j:]
tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
os.replace(tmp, SRC)
print("NAVIGATOR2_PATCH_OK")
