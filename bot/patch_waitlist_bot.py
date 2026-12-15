#!/usr/bin/env python3
"""Патч бота @Consul3_bot: лист ожидания (wl-v1). Идемпотентен, якоря строго по одному разу.
Использование: python3 patch_waitlist_bot.py <quizbot.py> <ADMIN_ID[,ADMIN_ID...]> <WAIT_KEY> [wait_titles.json]
Требует cl-v1 (функция cl_start). Печатает WAITLIST_BOT_OK или WAITLIST_BOT_FAIL <причина>."""
import json, os, sys

SRC, ADMIN, KEY = sys.argv[1], sys.argv[2], sys.argv[3]
TIT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "wait_titles.json")
text = open(SRC, encoding="utf-8").read()
if "(wl-v1)" in text:
    print("ALREADY_PATCHED"); print("WAITLIST_BOT_OK"); sys.exit(0)
import re as _re
ADMINS = [a for a in ADMIN.split(",") if a]
if not ADMINS or not all(_re.match(r"^-?[0-9]+$", a) for a in ADMINS) or not KEY:
    print("WAITLIST_BOT_FAIL нет корректных ADMIN_ID или ключа"); sys.exit(0)
for need in ("(cl-v1)", "def cl_start("):
    if need not in text:
        print("WAITLIST_BOT_FAIL нет", need); sys.exit(0)


def sub1(t, old, new, label):
    if t.count(old) != 1:
        print("WAITLIST_BOT_FAIL якорь %s найден %d раз" % (label, t.count(old))); sys.exit(0)
    return t.replace(old, new, 1)


TITLES = json.load(open(TIT, encoding="utf-8"))

BLOCK = r'''
# ---------- лист ожидания (wl-v1) ----------
WL_ADMINS = {__ADMIN__}
WL_KEY = "__KEY__"
WL_API = "https://consulembassy.ru/api/wait/"
WL_TITLES = __TITLES__
WL_LANGS = ("ru", "en", "ar")
WL_NAMES = {
    "passport": {"ru": "Загранпаспорт", "en": "Foreign passport", "ar": "جواز السفر"},
    "poa": {"ru": "Доверенности, согласия, консульский учёт",
            "en": "Powers of attorney, consents, consular registration",
            "ar": "التوكيلات والموافقات والتسجيل القنصلي"},
    "registration": {"ru": "Консульский учёт", "en": "Consular registration", "ar": "التسجيل القنصلي"},
    "citizenship": {"ru": "Гражданство", "en": "Citizenship", "ar": "الجنسية"},
    "transit": {"ru": "Транзитная виза: чек-лист и маршрутная карта",
                "en": "Transit visa: checklist and route map",
                "ar": "تأشيرة العبور: قائمة التحقق وخريطة المسار"},
}
WL_KIND = {"cl": {"ru": "Чек-лист к статье", "en": "Checklist for the article", "ar": "قائمة التحقق للمقال"},
           "map": {"ru": "Маршрутная карта к статье", "en": "Route map for the article", "ar": "خريطة المسار للمقال"}}
WL_MENU = ["passport", "poa", "citizenship", "transit"]
WL = {
    "ru": {"pick": "О чём сообщить, когда выйдет? Выберите тему.",
           "ask": "Сообщим, когда выйдет: %s.\n\nЗаписать Вас в список?", "yes": "Да, сообщите", "no": "Нет",
           "done": "Записал. Напишу, как только выйдет: %s.", "already": "Вы уже в списке: %s.",
           "declined": "Хорошо, не записываю.", "rm": "Убрать меня из списка", "removed": "Убрал. По этой теме больше не напишу.",
           "removed_all": "Убрал из всех списков. Больше не напишу.", "unknown": "Не нашёл такую тему. Выберите из списка.",
           "menu": "В меню", "err": "Не получилось записать. Попробуйте ещё раз чуть позже.", "stop_none": ""},
    "en": {"pick": "What should we tell you about when it is out? Choose a topic.",
           "ask": "We will let you know when this is out: %s.\n\nAdd you to the list?", "yes": "Yes, tell me", "no": "No",
           "done": "Done. I will write as soon as this is out: %s.", "already": "You are already on the list: %s.",
           "declined": "Okay, I will not add you.", "rm": "Remove me from the list", "removed": "Removed. I will not write about this topic.",
           "removed_all": "Removed from all lists. I will not write again.", "unknown": "I could not find that topic. Choose from the list.",
           "menu": "Menu", "err": "Could not add you. Please try again a little later.", "stop_none": ""},
    "ar": {"pick": "بماذا نخبرك عند صدوره؟ اختر موضوعًا.",
           "ask": "سنخبرك عند صدور: %s.\n\nهل نضيفك إلى القائمة؟", "yes": "نعم، أخبروني", "no": "لا",
           "done": "تم التسجيل. سأكتب لك فور صدور: %s.", "already": "أنت في القائمة بالفعل: %s.",
           "declined": "حسنًا، لن أسجّلك.", "rm": "احذفني من القائمة", "removed": "تم الحذف. لن أكتب لك في هذا الموضوع.",
           "removed_all": "تم الحذف من كل القوائم. لن أكتب لك مجددًا.", "unknown": "لم أجد هذا الموضوع. اختر من القائمة.",
           "menu": "القائمة", "err": "تعذّر التسجيل. حاول مرة أخرى بعد قليل.", "stop_none": ""},
}


def wl_ok_topic(t):
    import re as _re
    return bool(_re.match(r"^(passport|poa|registration|citizenship|transit|cl_\d{1,2}|map_\d{1,2})$", t or ""))


def wl_name(topic, lang):
    if topic in WL_NAMES:
        return WL_NAMES[topic].get(lang) or WL_NAMES[topic]["ru"]
    import re as _re
    m = _re.match(r"^(cl|map)_(\d+)$", topic or "")
    if m:
        t = WL_TITLES.get(m.group(2), {})
        return "%s «%s»" % (WL_KIND[m.group(1)][lang], t.get(lang) or t.get("ru") or "№" + m.group(2))
    return topic


def wl_load():
    d = load_json("wait.json", {})
    d.setdefault("u", {})
    return d


def wl_html(text):
    import re as _re
    s = esc(text)
    return _re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)


def wl_api(path, payload=None, timeout=15):
    import json as _json, urllib.request as _rq
    req = _rq.Request(WL_API + path, data=None if payload is None else _json.dumps(payload).encode("utf-8"),
                      headers={"X-Wait-Key": WL_KEY, "Content-Type": "application/json"})
    with _rq.urlopen(req, timeout=timeout) as r:
        return _json.loads(r.read().decode("utf-8"))


def wl_menu(chat_id, lang, mid=None):
    c = WL[lang]
    kb = [[{"text": wl_name(t, lang), "callback_data": "wl:a:" + t}] for t in WL_MENU]
    kb.append([{"text": c["menu"], "callback_data": "m"}])
    if mid:
        edit(chat_id, mid, esc(c["pick"]), kb)
    else:
        send(chat_id, esc(c["pick"]), kb)


def wl_ask(chat_id, lang, topic, mid=None):
    c = WL[lang]
    kb = [[{"text": c["yes"], "callback_data": "wl:y:" + topic}, {"text": c["no"], "callback_data": "wl:n"}]]
    txt = esc(c["ask"] % wl_name(topic, lang))
    if mid:
        edit(chat_id, mid, txt, kb)
    else:
        send(chat_id, txt, kb)


def wl_start(chat_id, lang, payload):
    p = payload.split("_")
    if p[0] != "wait":
        return False
    rest = p[1:]
    if rest and rest[-1] in WL_LANGS:
        lang = rest[-1]
        LANGS[str(chat_id)] = lang
        save_json("langs.json", LANGS)
        rest = rest[:-1]
    topic = "_".join(rest)
    stat_inc("wl_start", topic or "menu")
    if not topic:
        wl_menu(chat_id, lang)
    elif wl_ok_topic(topic):
        wl_ask(chat_id, lang, topic)
    else:
        send(chat_id, esc(WL[lang]["unknown"]))
        wl_menu(chat_id, lang)
    return True


def wl_add(cb, chat_id, mid, lang, topic):
    c = WL[lang]
    if not wl_ok_topic(topic):
        send(chat_id, esc(c["unknown"]))
        return
    fr = cb.get("from") or {}
    d = wl_load()
    key = str(fr.get("id") or chat_id)
    u = d["u"].setdefault(key, {"un": "", "nm": "", "lang": lang, "t": {}})
    u["un"] = fr.get("username") or u.get("un", "")
    u["nm"] = (fr.get("first_name") or u.get("nm", ""))[:60]
    u["lang"] = lang
    kb = [[{"text": c["rm"], "callback_data": "wl:x:" + topic}], [{"text": c["menu"], "callback_data": "m"}]]
    if topic in u["t"]:
        txt = c["already"] % wl_name(topic, lang)
    else:
        u["t"][topic] = int(__import__("time").time())
        save_json("wait.json", d)
        stat_inc("wl_add", topic)
        txt = c["done"] % wl_name(topic, lang)
    edit(chat_id, mid, esc(txt), kb)


def wl_remove(cb, chat_id, mid, lang, topic):
    c = WL[lang]
    d = wl_load()
    key = str((cb.get("from") or {}).get("id") or chat_id)
    u = d["u"].get(key)
    if u:
        if topic and topic in u["t"]:
            u["t"].pop(topic)
            if not u["t"]:
                d["u"].pop(key)
        else:
            d["u"].pop(key, None)
        save_json("wait.json", d)
    stat_inc("wl_remove", topic or "all")
    edit(chat_id, mid, esc(c["removed"]), [[{"text": c["menu"], "callback_data": "m"}]])


def wl_counts(d):
    out = {}
    for u in d["u"].values():
        for t in u["t"]:
            out[t] = out.get(t, 0) + 1
    return out


def wl_stats(chat_id):
    d = wl_load()
    tg = wl_counts(d)
    mail, note = {}, ""
    try:
        r = wl_api("stats")
        mail = r.get("topics", {})
    except Exception as e:
        note = "\n\nE-mail сейчас недоступен: %s" % type(e).__name__
    topics = sorted(set(tg) | set(mail))
    if not topics:
        send(chat_id, esc("Пока никого нет в листе ожидания." + note))
        return
    rows, total = [], 0
    for t in topics:
        m = mail.get(t, {"ok": 0, "pending": 0})
        n = tg.get(t, 0) + m["ok"]
        total += n
        extra = " (ещё не подтвердили e-mail: %d)" % m["pending"] if m["pending"] else ""
        rows.append("%s: %d (Telegram %d, e-mail %d)%s" % (wl_name(t, "ru"), n, tg.get(t, 0), m["ok"], extra))
    send(chat_id, esc("Лист ожидания, всего подписок: %d\n\n" % total + "\n".join(rows) + note))


def wl_list(chat_id, topic):
    import time as _t
    d = wl_load()
    day = lambda ts: _t.strftime("%d.%m", _t.localtime(ts))
    items = {}
    for key, u in d["u"].items():
        who = ("@" + u["un"]) if u.get("un") else "id " + key
        for t, ts in u["t"].items():
            if not topic or t == topic:
                items.setdefault(t, []).append("• %s %s (Telegram, %s, %s)" % (who, u.get("nm", ""), u.get("lang", "ru"), day(ts)))
    note = ""
    try:
        r = wl_api("list" + ("?topic=" + topic if topic else ""))
        for row in r.get("rows", []):
            for t, ts in row["t"].items():
                if topic and t != topic:
                    continue
                items.setdefault(t, []).append("• %s (e-mail, %s, %s, %s)" % (
                    row["e"], row["lang"], day(ts), "подтверждён" if row["ok"] else "ждёт подтверждения"))
    except Exception as e:
        note = "\nE-mail сейчас недоступен: %s" % type(e).__name__
    if not items:
        send(chat_id, esc("Пока записей нет." + note))
        return
    lines, n = [], 0
    for t in sorted(items):
        lines.append("")
        lines.append("%s: %d" % (wl_name(t, "ru"), len(items[t])))
        for row in items[t]:
            n += 1
            if n <= 400:
                lines.append(row)
    if n > 400:
        lines.append("\nПоказаны первые 400 из %d. Уточните тему: /wait_list тема" % n)
    chunk = ""
    for line in lines + [note]:
        if len(chunk) + len(line) > 3300:
            send(chat_id, esc(chunk.strip()))
            chunk = ""
        chunk += line + "\n"
    if chunk.strip():
        send(chat_id, esc(chunk.strip()))


def wl_texts(raw):
    import re as _re
    parts = _re.split(r"\s*\|\s*(en|ar)\s*:\s*", raw.strip())
    texts = {"ru": parts[0].strip()}
    for i in range(1, len(parts) - 1, 2):
        texts[parts[i]] = parts[i + 1].strip()
    return {k: v for k, v in texts.items() if v}


def wl_subject(topic, lang):
    pre = {"ru": "Вышло: ", "en": "Now available: ", "ar": "صدر: "}[lang]
    return pre + wl_name(topic, lang)


def wl_send_prepare(chat_id, topic, raw):
    import uuid as _uuid
    if not wl_ok_topic(topic) or not raw.strip():
        send(chat_id, esc("Формат: /wait_send тема Текст на русском | en: English text | ar: النص\n"
                          "Темы: passport, poa, registration, citizenship, transit, cl_N, map_N. "
                          "Ссылки пишите так: [слова](https://адрес)"))
        return
    texts = wl_texts(raw)
    d = wl_load()
    tg = sum(1 for u in d["u"].values() if topic in u["t"])
    try:
        mail = wl_api("send", {"topic": topic, "texts": {k: {"subject": wl_subject(topic, k), "body": v} for k, v in texts.items()},
                               "dry": True}).get("count", 0)
        mnote = ""
    except Exception as e:
        mail, mnote = 0, "\nE-mail сейчас недоступен: %s" % type(e).__name__
    pid = _uuid.uuid4().hex[:6]
    d.setdefault("pend", {})
    d["pend"] = {pid: {"topic": topic, "texts": texts}}
    save_json("wait.json", d)
    shown = "\n\n".join("[%s]\n%s" % (k, v) for k, v in texts.items())
    send(chat_id, wl_html("Предпросмотр рассылки: %s\n\n%s\n\nПолучат: Telegram %d, e-mail %d.%s" % (wl_name(topic, "ru"), shown, tg, mail, mnote)),
         [[{"text": "Отправить", "callback_data": "wl:go:" + pid}, {"text": "Отмена", "callback_data": "wl:c"}]])


def wl_send_go(chat_id, mid, pid):
    import time as _t
    d = wl_load()
    pend = (d.get("pend") or {}).get(pid)
    if not pend:
        edit(chat_id, mid, esc("Рассылка не найдена или уже отправлена."), [])
        return
    d["pend"] = {}
    topic, texts = pend["topic"], pend["texts"]
    save_json("wait.json", d)
    sent = failed = 0
    for key, u in list(d["u"].items()):
        if topic not in u["t"]:
            continue
        tx = texts.get(u.get("lang")) or texts["ru"]
        r = call("sendMessage", {"chat_id": int(key), "text": wl_html(tx), "parse_mode": "HTML", "disable_web_page_preview": True})
        if r.get("ok"):
            u["t"].pop(topic, None)
            sent += 1
        else:
            failed += 1
        _t.sleep(0.05)
    for key in [k for k, u in d["u"].items() if not u["t"]]:
        d["u"].pop(key)
    mail_s = mail_f = 0
    note = ""
    try:
        r = wl_api("send", {"topic": topic, "texts": {k: {"subject": wl_subject(topic, k), "body": v} for k, v in texts.items()}, "dry": False}, timeout=600)
        mail_s, mail_f = r.get("sent", 0), r.get("failed", 0)
    except Exception as e:
        note = "\nE-mail не отправлен: %s" % type(e).__name__
    d.setdefault("log", []).append({"t": int(_t.time()), "topic": topic, "tg": sent, "mail": mail_s})
    d["log"] = d["log"][-50:]
    save_json("wait.json", d)
    stat_inc("wl_send", topic)
    edit(chat_id, mid, esc("Готово: %s. Telegram отправлено %d (не доставлено %d), e-mail отправлено %d (не доставлено %d).%s"
                           % (wl_name(topic, "ru"), sent, failed, mail_s, mail_f, note)), [])


def wl_command(cmd, text, chat_id, lang):
    """Команды листа ожидания. True, если обработано. /wait и /wait_send только для администратора."""
    if cmd == "/stop":
        d = wl_load()
        if str(chat_id) in d["u"]:
            d["u"].pop(str(chat_id))
            save_json("wait.json", d)
            stat_inc("wl_remove", "stop")
            send(chat_id, esc(WL[lang]["removed_all"]))
            return True
        return False
    if cmd in ("/wait", "/wait_send", "/wait_list") and chat_id in WL_ADMINS:
        if cmd == "/wait":
            wl_stats(chat_id)
        elif cmd == "/wait_list":
            parts = text.split()
            wl_list(chat_id, parts[1] if len(parts) > 1 and wl_ok_topic(parts[1]) else "")
        else:
            parts = text.split(None, 2)
            wl_send_prepare(chat_id, parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else "")
        return True
    return False


def wl_callback(cb, chat_id, mid, lang, parts):
    try:
        k = parts[1] if len(parts) > 1 else ""
        arg = ":".join(parts[2:]) if len(parts) > 2 else ""
        if k == "a":
            wl_ask(chat_id, lang, arg, mid) if wl_ok_topic(arg) else wl_menu(chat_id, lang, mid)
        elif k == "y":
            wl_add(cb, chat_id, mid, lang, arg)
        elif k == "n":
            edit(chat_id, mid, esc(WL[lang]["declined"]), [[{"text": WL[lang]["menu"], "callback_data": "m"}]])
        elif k == "x":
            wl_remove(cb, chat_id, mid, lang, arg)
        elif k == "go" and chat_id in WL_ADMINS:
            wl_send_go(chat_id, mid, arg)
        elif k == "c":
            edit(chat_id, mid, esc("Отменено."), [])
    except Exception as e:
        log("wl error", type(e).__name__, e)
        try:
            send(chat_id, esc(WL[lang]["err"]))
        except Exception:
            pass


'''.replace("__ADMIN__", ", ".join(ADMINS)).replace("__KEY__", KEY).replace("__TITLES__", json.dumps(TITLES, ensure_ascii=False))

text = sub1(text, '    p = payload.split("_")\n',
            '    p = payload.split("_")\n    if p[0] == "wait" and wl_start(chat_id, lang, payload):\n        return True\n', "cl_start")
text = sub1(text, '    if kind in ("c", "d", "nt", "nl", "sa"):\n',
            '    if kind == "wl":\n        wl_callback(cb, chat_id, mid, lang, parts)\n        return\n\n'
            '    if kind in ("c", "d", "nt", "nl", "sa"):\n', "callback")
text = sub1(text, '        if cmd == "/start":\n',
            '        if wl_command(cmd, text, chat_id, lang):\n            return\n        if cmd == "/start":\n', "cmd")

text = sub1(text, "def setup_profile():", BLOCK + "def setup_profile():", "setup_profile")
tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
try:
    compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
except SyntaxError as e:
    print("WAITLIST_BOT_FAIL синтаксис", e); os.remove(tmp); sys.exit(0)
os.replace(tmp, SRC)
print("WAITLIST_BOT_OK")
