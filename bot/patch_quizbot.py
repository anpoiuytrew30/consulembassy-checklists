#!/usr/bin/env python3
"""Патч бота @Consul3_bot: раздел «Чек-листы». Идемпотентен, якоря ровно по одному разу.
Использование: python3 patch_quizbot.py <путь к quizbot.py> [<манифест.json>]
Результат пишется в тот же файл только после успешной проверки py_compile."""
import json, os, sys

SRC = sys.argv[1]
MAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "manifest.json")
ORDER = ["viza-v-rossiyu", "pasport-dlya-vizy", "foto-na-vizu", "vizovaya-anketa",
         "otkaz-v-vize", "turisticheskaya-viza", "turisticheskaya-viza-13-stran",
         "chastnaya-viza", "viza-rodstvenniku", "delovaya-viza", "uchebnaya-viza",
         "rabochaya-viza", "gumanitarnaya-viza", "viza-rvp", "viza-ubezhishche",
         "perenos-vizy", "kak-chitat-vizu"]
man = {e["slug"]: e for e in json.load(open(MAN, encoding="utf-8"))}
cap = lambda s: s[:1].upper() + s[1:]
TOPICS = [[s, {l: cap(man[s]["title"][l]) for l in ("ru", "en", "ar")}, man[s]["card"]["status"]] for s in ORDER]

text = open(SRC, encoding="utf-8").read()
if "(cl-v1)" in text:
    print("ALREADY_PATCHED"); sys.exit(0)


def sub1(t, old, new, label):
    if t.count(old) != 1:
        print("STOP anchor", label, t.count(old)); sys.exit(1)
    return t.replace(old, new, 1)


BLOCK = r'''
# ---------- чек-листы (cl-v1) ----------
CL_TOPICS = __TOPICS__
CL_SITE = "https://consulembassy.ru"
CL_CHANNEL = "https://t.me/consulembassy"
CL_CHANNEL_ID = "@consulembassy"
CL_BOT_MAIN = "https://t.me/Consul111bot"
CL = {
    "ru": {"btn": "Бесплатные чек-листы", "head": "Бесплатные чек-листы",
           "text": "Выберите тему, и я пришлю PDF. Распечатайте и пройдите по пунктам до визита в консульство.",
           "card_ready": "Маршрутная карта (готова)", "card_soon": "Маршрутная карта (готовится)",
           "check": "Проверка документов для визы в Россию", "sub": "Подписаться на канал", "all": "Все листы архивом",
           "nl_on": "Сообщать, если правила изменятся", "nl_off": "Не сообщать об изменениях", "list": "Все чек-листы",
           "nt": "Сообщить, когда выйдет карта", "page": "Страница на сайте",
           "nt_ok": "Готово. Сообщим, когда по этой теме выйдет маршрутная карта или откроется её продажа.",
           "nl_ok": "Готово. Напишем, если изменятся правила по визам.", "nl_no": "Хорошо, не будем сообщать об изменениях.",
           "need_sub": "Архив со всеми листами доступен подписчикам канала. Подпишитесь и нажмите «Я подписался».",
           "done_sub": "Я подписался", "fail": "Не получилось отправить файл. Скачайте его на сайте: ",
           "arch_cap": "Все чек-листы одним архивом", "doc_cap": "Бесплатный чек-лист. Информация справочная."},
    "en": {"btn": "Free checklists", "head": "Free checklists",
           "text": "Choose a topic and I will send you the PDF. Print it and go through the items before your visit to the consulate.",
           "card_ready": "Route card (ready)", "card_soon": "Route card (in preparation)",
           "check": "Check my situation", "sub": "Subscribe to the channel", "all": "All checklists in one archive",
           "nl_on": "Tell me if the rules change", "nl_off": "Stop rule-change messages", "list": "All checklists",
           "nt": "Tell me when the card is out", "page": "Page on the website",
           "nt_ok": "Done. We will let you know when the route card for this topic is out or goes on sale.",
           "nl_ok": "Done. We will write if visa rules change.", "nl_no": "Okay, no more rule-change messages.",
           "need_sub": "The archive is for channel subscribers. Subscribe and press the button below.",
           "done_sub": "I subscribed", "fail": "I could not send the file. Download it on the website: ",
           "arch_cap": "All checklists in one archive", "doc_cap": "Free checklist. For guidance only."},
    "ar": {"btn": "قوائم تحقق مجانية", "head": "قوائم تحقق مجانية",
           "text": "اختر موضوعًا وسأرسل لك ملف PDF. اطبعه وراجع بنوده قبل زيارة القنصلية.",
           "card_ready": "بطاقة المسار (جاهزة)", "card_soon": "بطاقة المسار (قيد الإعداد)",
           "check": "فحص وضعي", "sub": "اشترك في القناة", "all": "كل القوائم في أرشيف واحد",
           "nl_on": "أخبروني إذا تغيّرت القواعد", "nl_off": "إيقاف رسائل تغيّر القواعد", "list": "كل القوائم",
           "nt": "أخبرني عند صدور البطاقة", "page": "الصفحة على الموقع",
           "nt_ok": "تم. سنخبرك عندما تصدر بطاقة المسار لهذا الموضوع أو يبدأ بيعها.",
           "nl_ok": "تم. سنكتب لك إذا تغيّرت قواعد التأشيرات.", "nl_no": "حسنًا، لن نرسل رسائل عن التغييرات.",
           "need_sub": "الأرشيف لمشتركي القناة. اشترك ثم اضغط الزر أدناه.",
           "done_sub": "اشتركت", "fail": "تعذّر إرسال الملف. حمّله من الموقع: ",
           "arch_cap": "كل القوائم في أرشيف واحد", "doc_cap": "قائمة تحقق مجانية. للإرشاد فقط."},
}


def cl_utm(slug, lang):
    return "?utm_source=telegram&utm_medium=bot&utm_campaign=%s&utm_content=%s" % (slug, lang)


def cl_page(slug, lang):
    pref = "/checklists/" if lang == "ru" else "/checklists/%s/" % lang
    return CL_SITE + pref + slug + "/" + cl_utm(slug, lang)


def cl_pdf(slug, lang):
    return "%s/checklists/pdf/%s.%s.pdf" % (CL_SITE, slug, lang)


def cl_list(chat_id, lang, mid=None):
    c = CL[lang]
    text = "<b>%s</b>\n\n%s" % (esc(c["head"]), esc(c["text"]))
    kb = [[{"text": t[1][lang], "callback_data": "d:%d" % i}] for i, t in enumerate(CL_TOPICS)]
    if lang == "ru":
        kb.append([{"text": c["all"], "callback_data": "sa"}])
    kb.append([{"text": c["sub"], "url": CL_CHANNEL}])
    kb.append([{"text": c["nl_on"], "callback_data": "nl:1"}])
    kb.append([{"text": UI[lang]["to_menu"], "callback_data": "m"}])
    if mid:
        edit(chat_id, mid, text, kb)
    else:
        send(chat_id, text, kb)


def cl_send_doc(chat_id, lang, idx):
    slug, titles, status = CL_TOPICS[idx]
    c = CL[lang]
    kb = [[{"text": c["card_ready"] if status == "ready" else c["card_soon"], "url": cl_page(slug, lang)}],
          [{"text": c["nt"], "callback_data": "nt:%d" % idx}],
          [{"text": c["check"], "url": CL_BOT_MAIN}],
          [{"text": c["sub"], "url": CL_CHANNEL}],
          [{"text": c["list"], "callback_data": "c"}]]
    r = call("sendDocument", {"chat_id": chat_id, "document": cl_pdf(slug, lang),
                              "caption": "%s\n%s" % (titles[lang], c["doc_cap"]),
                              "reply_markup": {"inline_keyboard": kb}})
    stat_inc("cl_doc", slug)
    if not r.get("ok"):
        log("sendDocument failed", slug, lang, r.get("description"))
        send(chat_id, esc(c["fail"]) + cl_pdf(slug, lang), kb)


def cl_store(chat_id, lang, topic=None, rules=None):
    d = load_json("notify.json", {})
    e = d.setdefault(str(chat_id), {"topics": [], "rules": False})
    e["lang"] = lang
    if topic and topic not in e["topics"]:
        e["topics"].append(topic)
    if rules is not None:
        e["rules"] = bool(rules)
    save_json("notify.json", d)


def cl_notify_topic(chat_id, lang, idx):
    cl_store(chat_id, lang, topic=CL_TOPICS[idx][0])
    stat_inc("cl_notify", CL_TOPICS[idx][0])
    send(chat_id, esc(CL[lang]["nt_ok"]))


def cl_rules(chat_id, lang, on):
    cl_store(chat_id, lang, rules=on)
    stat_inc("cl_rules", "on" if on else "off")
    kb = [[{"text": CL[lang]["nl_off"] if on else CL[lang]["nl_on"], "callback_data": "nl:0" if on else "nl:1"}]]
    send(chat_id, esc(CL[lang]["nl_ok"] if on else CL[lang]["nl_no"]), kb)


def cl_archive(chat_id, lang, user_id):
    c = CL[lang]
    ok = False
    try:
        r = call("getChatMember", {"chat_id": CL_CHANNEL_ID, "user_id": user_id})
        ok = (r.get("result") or {}).get("status") in ("member", "administrator", "creator")
        if not r.get("ok"):
            log("getChatMember failed", r.get("description"))
    except Exception as e:
        log("getChatMember error", type(e).__name__)
    if ok:
        stat_inc("cl_archive", "ok")
        url = "%s/checklists/pdf/consulembassy-checklists.%s.zip" % (CL_SITE, lang)
        r = call("sendDocument", {"chat_id": chat_id, "document": url, "caption": c["arch_cap"]})
        if not r.get("ok"):
            send(chat_id, esc(c["fail"]) + url)
    else:
        stat_inc("cl_archive", "need_sub")
        send(chat_id, esc(c["need_sub"]), [[{"text": c["sub"], "url": CL_CHANNEL}],
                                            [{"text": c["done_sub"], "callback_data": "sa"}]])


def cl_callback(cb, chat_id, mid, lang, kind, parts):
    try:
        idx = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else -1
        if kind == "c":
            stat_inc("cl_list")
            cl_list(chat_id, lang, mid)
        elif kind == "d" and 0 <= idx < len(CL_TOPICS):
            cl_send_doc(chat_id, lang, idx)
        elif kind == "nt" and 0 <= idx < len(CL_TOPICS):
            cl_notify_topic(chat_id, lang, idx)
        elif kind == "nl":
            cl_rules(chat_id, lang, len(parts) > 1 and parts[1] == "1")
        elif kind == "sa":
            cl_archive(chat_id, lang, (cb.get("from") or {}).get("id"))
    except Exception as e:
        log("cl error", type(e).__name__, e)


def cl_start(chat_id, lang, payload):
    """Обработка /start <payload> с сайта. True, если payload наш."""
    p = payload.split("_")
    if p[0] == "catalog" and len(p) == 2 and p[1] in CL:
        LANGS[str(chat_id)] = p[1]
        save_json("langs.json", LANGS)
        stat_inc("cl_start", "catalog")
        cl_list(chat_id, p[1])
        return True
    if p[0] in ("cl", "notify") and len(p) >= 3 and p[-1] in CL:
        slug, l = "_".join(p[1:-1]), p[-1]
        for i, t in enumerate(CL_TOPICS):
            if t[0] == slug:
                LANGS[str(chat_id)] = l
                save_json("langs.json", LANGS)
                stat_inc("cl_start", p[0])
                if p[0] == "cl":
                    cl_send_doc(chat_id, l, i)
                else:
                    cl_notify_topic(chat_id, l, i)
                    cl_send_doc(chat_id, l, i)
                return True
    return False


'''.replace("__TOPICS__", json.dumps(TOPICS, ensure_ascii=False))

text = sub1(text, "def setup_profile():", BLOCK + "def setup_profile():", "setup_profile")
text = sub1(text,
            '    kb.append([{"text": UI[lang]["site_btn"], "url": UI[lang]["site_url"]}])\n',
            '    kb.append([{"text": CL[lang]["btn"], "callback_data": "c"}])\n'
            '    kb.append([{"text": UI[lang]["site_btn"], "url": UI[lang]["site_url"]}])\n', "menu_kb")
text = sub1(text,
            '        if cmd == "/start":\n            stat_inc("start")\n',
            '        if cmd == "/start":\n            stat_inc("start")\n'
            '            if len(text.split()) > 1 and cl_start(chat_id, lang, text.split()[1]):\n'
            '                return\n', "start")
text = sub1(text,
            "    quiz = QUIZZES.get(parts[1]) if len(parts) > 1 else None\n",
            '    if kind in ("c", "d", "nt", "nl", "sa"):\n'
            '        cl_callback(cb, chat_id, mid, lang, kind, parts)\n'
            '        return\n\n'
            "    quiz = QUIZZES.get(parts[1]) if len(parts) > 1 else None\n", "callback")

tmp = SRC + ".new"
open(tmp, "w", encoding="utf-8").write(text)
compile(open(tmp, encoding="utf-8").read(), tmp, "exec")
os.replace(tmp, SRC)
print("PATCH_OK")
