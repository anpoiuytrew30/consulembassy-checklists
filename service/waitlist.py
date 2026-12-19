"""Лист ожидания на сайте: подписка по e-mail (wl-web-v1). Платёжный код не затрагивается.

Подключается к web_intake.py двумя строками (patch_waitlist_web.py). Хранилище: <data_root>/wait/{emails.json, key, secret}.
Адреса в рассылку попадают только после подтверждения по ссылке из письма. Хранится: адрес, язык, темы с датой, дата согласия.
Письма уходят через Яндекс (данные входа в <data_root>/cards/mail.json, их в репозитории нет).

API:
  POST /api/wait/email    {email, topic, lang, consent}   подписка, письмо с подтверждением
  GET  /api/wait/confirm  ?e=&s=&l=                       подтверждение адреса
  GET  /api/wait/unsub    ?e=&s=&l=[&t=тема]              отписка (от темы или от всего)
  GET  /api/wait/stats    заголовок X-Wait-Key            счётчики по темам
  GET  /api/wait/list     заголовок X-Wait-Key [?topic=]  записи (для администратора)
  POST /api/wait/send     заголовок X-Wait-Key            рассылка подтверждённым (dry: только число)
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import html as _html
import json
import logging
import os
import re
import secrets
import smtplib
import ssl
import threading
import time
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from urllib.parse import parse_qs, urlparse

log = logging.getLogger("waitlist")
_lock = threading.RLock()
_hits: dict = {}
SITE = "https://consulembassy.ru"
LANGS = ("ru", "en", "ar")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}$")
TOPIC_RE = re.compile(r"^(passport|poa|registration|citizenship|transit|cl_\d{1,2}|map_\d{1,2}|n_[a-z0-9-]{1,18})$")
LIMIT_PER_HOUR = 6

NAMES = {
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
KIND = {"cl": {"ru": "Чек-лист к статье", "en": "Checklist for the article", "ar": "قائمة التحقق للمقال"},
        "map": {"ru": "Маршрутная карта к статье", "en": "Route map for the article", "ar": "خريطة المسار للمقال"}}

_titles: dict = {}


def _load_titles() -> dict:
    global _titles
    if not _titles:
        p = Path(__file__).with_name("wait_titles.json")
        try:
            _titles = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            _titles = {}
    return _titles


def topic_name(topic: str, lang: str) -> str:
    if topic in NAMES:
        return NAMES[topic].get(lang) or NAMES[topic]["ru"]
    m = re.match(r"^(cl|map)_(\d+)$", topic)
    if m:
        t = _load_titles().get(m.group(2), {})
        return "%s «%s»" % (KIND[m.group(1)][lang], t.get(lang) or t.get("ru") or "№" + m.group(2))
    if topic.startswith("n_"):
        return "%s «%s»" % (KIND["map"][lang], topic[2:])
    return topic


# ---------- хранилище ----------
def _dir(root) -> Path:
    d = Path(root) / "wait"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _read(root):
    p = _dir(root) / "emails.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"u": {}}


def _write(root, data) -> None:
    p = _dir(root) / "emails.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)
    try:
        os.chmod(p, 0o600)
    except Exception:
        pass


def _secret(root) -> bytes:
    p = _dir(root) / "secret"
    if not p.exists():
        p.write_text(secrets.token_hex(24))
        try:
            os.chmod(p, 0o600)
        except Exception:
            pass
    return p.read_text().strip().encode()


def _key(root) -> str:
    p = _dir(root) / "key"
    return p.read_text().strip() if p.exists() else ""


def _sig(root, purpose: str, email: str) -> str:
    return hmac.new(_secret(root), ("%s|%s" % (purpose, email)).encode(), hashlib.sha256).hexdigest()[:24]


def _enc(email: str) -> str:
    return base64.urlsafe_b64encode(email.encode()).decode().rstrip("=")


def _dec(s: str) -> str:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)).decode()


def _link(root, purpose: str, email: str, lang: str, topic: str = "") -> str:
    q = "e=%s&s=%s&l=%s" % (_enc(email), _sig(root, purpose, email), lang)
    if topic:
        q += "&t=" + topic
    return "%s/api/wait/%s?%s" % (SITE, purpose, q)


# ---------- письма ----------
MAIL = {
    "ru": ("Подтвердите адрес: сообщим, когда выйдет «{name}»",
           "Здравствуйте!\n\nВы оставили этот адрес на сайте consulembassy.ru, чтобы мы сообщили, когда выйдет: {name}.\n\n"
           "Подтвердите адрес по ссылке:\n{link}\n\nЕсли Вы ничего не оставляли, просто не отвечайте на письмо: адрес не будет использован.\n\n"
           "Консул-бот, consulembassy.ru"),
    "en": ("Confirm your address: we will tell you when \"{name}\" is out",
           "Hello!\n\nYou left this address on consulembassy.ru so that we let you know when this is out: {name}.\n\n"
           "Please confirm the address by following the link:\n{link}\n\nIf you did not sign up, just ignore this email: the address will not be used.\n\n"
           "Konsul-Bot, consulembassy.ru"),
    "ar": ("أكّد عنوانك: سنخبرك عند صدور «{name}»",
           "مرحبًا!\n\nتركت هذا العنوان على موقع consulembassy.ru لنخبرك عند صدور: {name}.\n\n"
           "أكّد العنوان عبر الرابط:\n{link}\n\nإذا لم تكن قد سجّلت، تجاهل هذه الرسالة: لن يُستخدم العنوان.\n\n"
           "Consul-Bot, consulembassy.ru"),
}
FOOT = {"ru": "Отписаться: {link}", "en": "Unsubscribe: {link}", "ar": "إلغاء الاشتراك: {link}"}


def _send_mail(root, to: str, subject: str, text: str, html_body: str | None = None) -> bool:
    try:
        cfg = json.loads((Path(root) / "cards" / "mail.json").read_text(encoding="utf-8"))
        msg = EmailMessage()
        msg["From"] = formataddr((cfg.get("from_name", "Консул-бот"), cfg["user"]))
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(text)
        if html_body:
            msg.add_alternative(html_body, subtype="html")
        with smtplib.SMTP_SSL("smtp.yandex.ru", 465, context=ssl.create_default_context(), timeout=25) as sm:
            sm.login(cfg["user"], cfg["password"])
            sm.send_message(msg)
        return True
    except Exception:
        log.exception("waitlist: письмо не отправлено")
        return False


def _clean(v, n) -> str:
    v = (v if isinstance(v, str) else "")
    return "".join(ch for ch in v if ch >= " ").strip()[:n]


def _ip(h) -> str:
    for k in ("X-Real-IP", "X-Forwarded-For"):
        v = h.headers.get(k)
        if v:
            return v.split(",")[0].strip()
    try:
        return h.client_address[0]
    except Exception:
        return "?"


def _limited(ip: str) -> bool:
    now = time.time()
    with _lock:
        arr = [t for t in _hits.get(ip, []) if now - t < 3600]
        if len(arr) >= LIMIT_PER_HOUR:
            _hits[ip] = arr
            return True
        arr.append(now)
        _hits[ip] = arr
        if len(_hits) > 5000:
            _hits.clear()
    return False


# ---------- действия ----------
def subscribe(root, body: dict, ip: str, send=None):
    send = send or _send_mail
    if _clean(body.get("hp"), 50):
        return 200, {"ok": True}                       # ловушка для ботов
    email = _clean(body.get("email"), 254).lower()
    topic = _clean(body.get("topic"), 20)
    lang = body.get("lang") if body.get("lang") in LANGS else "ru"
    if not EMAIL_RE.match(email):
        return 400, {"ok": False, "error": "email"}
    if not TOPIC_RE.match(topic):
        return 400, {"ok": False, "error": "topic"}
    if body.get("consent") is not True:
        return 400, {"ok": False, "error": "consent"}
    if _limited(ip):
        return 429, {"ok": False, "error": "limit"}
    now = int(time.time())
    with _lock:
        d = _read(root)
        u = d["u"].setdefault(email, {"lang": lang, "t": {}, "ok": False, "consent": now})
        u["lang"] = lang
        if topic in u["t"]:
            if u["ok"]:
                return 200, {"ok": True, "status": "already"}
            if now - u.get("sent", 0) < 600:          # письмо с подтверждением уже ушло недавно
                return 200, {"ok": True, "status": "pending"}
        else:
            u["t"][topic] = now
            if u["ok"]:
                _write(root, d)
                return 200, {"ok": True, "status": "added"}
        u["sent"] = now
        _write(root, d)
    name = topic_name(topic, lang)
    subj, tpl = MAIL[lang]
    ok = send(root, email, subj.format(name=name), tpl.format(name=name, link=_link(root, "confirm", email, lang)))
    return (200, {"ok": True, "status": "confirm"}) if ok else (502, {"ok": False, "error": "mail"})


def confirm(root, email: str, sig: str):
    if not hmac.compare_digest(sig, _sig(root, "confirm", email)):
        return False
    with _lock:
        d = _read(root)
        u = d["u"].get(email)
        if not u:
            return False
        u["ok"] = True
        _write(root, d)
    return True


def unsub(root, email: str, sig: str, topic: str = ""):
    if not hmac.compare_digest(sig, _sig(root, "unsub", email)):
        return False
    with _lock:
        d = _read(root)
        u = d["u"].get(email)
        if u:
            if topic and topic in u["t"]:
                u["t"].pop(topic)
                if not u["t"]:
                    d["u"].pop(email)
            else:
                d["u"].pop(email)
            _write(root, d)
    return True


def stats(root) -> dict:
    d = _read(root)
    out: dict = {}
    for u in d["u"].values():
        for t in u["t"]:
            s = out.setdefault(t, {"ok": 0, "pending": 0})
            s["ok" if u["ok"] else "pending"] += 1
    return out


def rows(root, topic: str = "") -> list:
    """Записи для администратора: адрес, язык, подтверждён ли, темы с датой."""
    out = []
    for e, u in _read(root)["u"].items():
        t = {k: v for k, v in u["t"].items() if not topic or k == topic}
        if t:
            out.append({"e": e, "lang": u.get("lang", "ru"), "ok": bool(u["ok"]), "t": t})
    return out


def _html_mail(text: str) -> str:
    esc = _html.escape(text)
    esc = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), esc)
    return "<div style=\"font-family:Arial,sans-serif;font-size:15px;line-height:1.5\">%s</div>" % esc.replace("\n", "<br>")


def _plain_mail(text: str) -> str:
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"\1: \2", text)


def send_topic(root, topic: str, texts: dict, dry: bool, send=None):
    send = send or _send_mail
    """texts: {ru: {subject, body}, en: ..., ar: ...}; язык без текста получает русский. После отправки тема у адреса снимается."""
    if not TOPIC_RE.match(topic) or not isinstance(texts, dict) or not isinstance(texts.get("ru"), dict):
        return 400, {"ok": False, "error": "args"}
    with _lock:
        d = _read(root)
        rows = [(e, u) for e, u in d["u"].items() if u["ok"] and topic in u["t"]]
        if dry:
            return 200, {"ok": True, "dry": True, "count": len(rows)}
        sent = failed = 0
        for e, u in rows:
            tx = texts.get(u["lang"]) or texts["ru"]
            body = tx.get("body", "") + "\n\n" + FOOT[u["lang"] if u["lang"] in FOOT else "ru"].format(link=_link(root, "unsub", e, u["lang"]))
            ok = send(root, e, tx.get("subject", ""), _plain_mail(body), _html_mail(body))
            if ok:
                u["t"].pop(topic, None)
                sent += 1
            else:
                failed += 1
            time.sleep(0.3)
        for e in [e for e, u in d["u"].items() if not u["t"]]:
            d["u"].pop(e)
        _write(root, d)
    return 200, {"ok": True, "sent": sent, "failed": failed}


# ---------- HTTP ----------
PAGE = {
    "confirm": {"ru": ("Адрес подтверждён", "Спасибо. Мы напишем, как только выйдет то, что Вы ждёте."),
                "en": ("Address confirmed", "Thank you. We will write as soon as what you are waiting for is out."),
                "ar": ("تم تأكيد العنوان", "شكرًا لك. سنكتب إليك فور صدور ما تنتظره.")},
    "unsub": {"ru": ("Вы отписались", "Мы больше не будем писать на этот адрес по этой теме."),
              "en": ("You have unsubscribed", "We will no longer write to this address on this topic."),
              "ar": ("تم إلغاء الاشتراك", "لن نراسل هذا العنوان بعد الآن في هذا الموضوع.")},
    "bad": {"ru": ("Ссылка не сработала", "Ссылка устарела или повреждена. Напишите нам: consul1428@ya.ru"),
            "en": ("The link did not work", "The link is outdated or damaged. Write to us: consul1428@ya.ru"),
            "ar": ("لم يعمل الرابط", "الرابط قديم أو تالف. راسلنا: consul1428@ya.ru")},
}


def _page(h, kind: str, lang: str) -> None:
    lang = lang if lang in LANGS else "ru"
    t, p = PAGE[kind][lang]
    body = ("<!doctype html><html lang=\"%s\" dir=\"%s\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex\"><title>%s</title></head>"
            "<body style=\"margin:0;background:#f4efe6;font-family:Arial,sans-serif;color:#10285c\">"
            "<div style=\"max-width:520px;margin:12vh auto;padding:32px;background:#fff;border-top:4px solid #c9a85c;text-align:center\">"
            "<h1 style=\"font-size:24px;margin:0 0 12px\">%s</h1><p style=\"margin:0 0 22px;line-height:1.5\">%s</p>"
            "<a href=\"%s/\" style=\"color:#1b4388\">consulembassy.ru</a></div></body></html>"
            % (lang, "rtl" if lang == "ar" else "ltr", _html.escape(t), _html.escape(t), _html.escape(p), SITE)).encode("utf-8")
    h.send_response(200 if kind != "bad" else 400)
    h.send_header("Content-Type", "text/html; charset=utf-8")
    h.send_header("Content-Length", str(len(body)))
    h.send_header("Cache-Control", "no-store")
    h.end_headers()
    h.wfile.write(body)


def handle(h, method: str) -> bool:
    p = urlparse(h.path)
    if not p.path.startswith("/api/wait/"):
        return False
    root = h.intake.data_root
    try:
        if method == "POST" and p.path == "/api/wait/email":
            if hasattr(h, "_origin_ok") and not h._origin_ok():
                h._send(403, {"ok": False, "error": "origin"})
                return True
            body = h._read_json()
            if not isinstance(body, dict):
                h._send(400, {"ok": False, "error": "json"})
                return True
            h._send(*subscribe(root, body, _ip(h)))
        elif method == "GET" and p.path in ("/api/wait/confirm", "/api/wait/unsub"):
            q = {k: v[0] for k, v in parse_qs(p.query).items()}
            lang = q.get("l", "ru")
            try:
                e = _dec(q.get("e", ""))
            except Exception:
                e = ""
            kind = p.path.rsplit("/", 1)[1]
            ok = bool(e) and (confirm(root, e, q.get("s", "")) if kind == "confirm" else unsub(root, e, q.get("s", ""), q.get("t", "")))
            _page(h, kind if ok else "bad", lang)
        elif p.path in ("/api/wait/stats", "/api/wait/send", "/api/wait/list"):
            k = _key(root)
            if not k or not hmac.compare_digest(h.headers.get("X-Wait-Key", ""), k):
                h._send(403, {"ok": False, "error": "key"})
                return True
            if method == "GET" and p.path.endswith("/stats"):
                h._send(200, {"ok": True, "topics": stats(root)})
            elif method == "GET" and p.path.endswith("/list"):
                tq = parse_qs(p.query).get("topic", [""])[0]
                h._send(200, {"ok": True, "rows": rows(root, tq if TOPIC_RE.match(tq) else "")})
            elif method == "POST" and p.path.endswith("/send"):
                body = h._read_json()
                if not isinstance(body, dict):
                    h._send(400, {"ok": False, "error": "json"})
                    return True
                h._send(*send_topic(root, _clean(body.get("topic"), 20), body.get("texts"), bool(body.get("dry"))))
            else:
                h._send(404, {"ok": False, "error": "nf"})
        else:
            h._send(404, {"ok": False, "error": "nf"})
    except Exception:
        log.exception("waitlist: ошибка запроса %s", p.path)
        try:
            h._send(500, {"ok": False, "error": "server"})
        except Exception:
            pass
    return True
