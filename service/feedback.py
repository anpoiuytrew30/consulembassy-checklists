"""Отзывы с модерацией и сообщения о технических проблемах (метка feedback-v1).

POST /api/feedback/review   {name, text, rating, lang, order, consent, website}  -> на модерацию, уведомление Александру
GET  /api/feedback/reviews                                                       -> опубликованные отзывы
POST /api/feedback/problem  {contact, text, order, lang, website}                -> сразу уведомление Александру в Telegram
POST /api/feedback/moderate {id, act, k}                                         -> опубликовать / отклонить (подпись k из ссылки в уведомлении)
Хранилище: <data_root>/feedback/{reviews.json, problems.json, secret}. Платёжный код не затрагивается.
Подключается двумя строками в web_intake.do_GET / do_POST (как cards-v1).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import secrets
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlparse

log = logging.getLogger("feedback")

_lock = threading.RLock()
_hits: dict = {}
LIMIT = {"review": 3, "problem": 5}     # обращений в час с одного адреса
MAXTEXT = 2000
SITE = "https://consulembassy.ru"


def _dir(root) -> Path:
    d = Path(root) / "feedback"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _read(root, name, default):
    p = _dir(root) / name
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            log.exception("feedback: %s повреждён", name)
            raise
    return default


def _write(root, name, data) -> None:
    p = _dir(root) / name
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)


def _secret(root) -> bytes:
    p = _dir(root) / "secret"
    if not p.exists():
        p.write_text(secrets.token_hex(24))
        try:
            os.chmod(p, 0o600)
        except Exception:
            pass
    return p.read_text().strip().encode()


def _sig(root, rid: str) -> str:
    return hmac.new(_secret(root), rid.encode(), hashlib.sha256).hexdigest()[:24]


def _notify(text: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("ADMIN_CHAT_ID") or os.environ.get("PAID_CHAT_ID", "")
    if not token or not chat:
        log.warning("feedback: нет TELEGRAM_BOT_TOKEN или чата для уведомления")
        return False
    try:
        data = urllib.parse.urlencode({"chat_id": chat, "text": text[:3900], "disable_web_page_preview": "true"}).encode()
        urllib.request.urlopen(urllib.request.Request(
            "https://api.telegram.org/bot%s/sendMessage" % token, data=data), timeout=15).read()
        return True
    except Exception:
        log.exception("feedback: уведомление не отправлено")
        return False


def _clean(v, n) -> str:
    v = (v if isinstance(v, str) else "")
    v = "".join(ch for ch in v if ch == "\n" or ch >= " ")
    return v.strip()[:n]


def _ip(h) -> str:
    for k in ("X-Real-IP", "X-Forwarded-For"):
        v = h.headers.get(k)
        if v:
            return v.split(",")[0].strip()
    try:
        return h.client_address[0]
    except Exception:
        return "?"


def _limited(kind: str, ip: str) -> bool:
    now = time.time()
    with _lock:
        key = (kind, ip)
        arr = [t for t in _hits.get(key, []) if now - t < 3600]
        if len(arr) >= LIMIT[kind]:
            _hits[key] = arr
            return True
        arr.append(now)
        _hits[key] = arr
        if len(_hits) > 5000:
            _hits.clear()
    return False


def add_review(root, body: dict, ip: str):
    if _clean(body.get("website"), 50):          # ловушка для ботов: поле скрыто от людей
        return 200, {"ok": True}
    text = _clean(body.get("text"), MAXTEXT)
    name = _clean(body.get("name"), 60) or "Аноним"
    if len(text) < 10:
        return 400, {"ok": False, "error": "short"}
    if not body.get("consent"):
        return 400, {"ok": False, "error": "consent"}
    if _limited("review", ip):
        return 429, {"ok": False, "error": "limit"}
    try:
        rating = int(body.get("rating") or 0)
    except Exception:
        rating = 0
    rating = rating if 1 <= rating <= 5 else 0
    with _lock:
        st = _read(root, "reviews.json", {"next": 1, "items": {}})
        rid = str(st["next"])
        st["next"] += 1
        st["items"][rid] = {"id": rid, "name": name, "text": text, "rating": rating,
                            "lang": _clean(body.get("lang"), 3) or "ru", "order": _clean(body.get("order"), 40),
                            "created": time.time(), "status": "new"}
        _write(root, "reviews.json", st)
    k = _sig(root, "r" + rid)
    link = "%s/moderate/?id=%s&k=%s" % (SITE, rid, k)
    _notify("Новый отзыв № %s на модерации\nИмя: %s\nОценка: %s\nЗаявка/карта: %s\n\n%s\n\nОпубликовать или отклонить: %s"
            % (rid, name, rating or "—", _clean(body.get("order"), 40) or "—", text, link))
    return 200, {"ok": True}


def list_reviews(root):
    st = _read(root, "reviews.json", {"next": 1, "items": {}})
    out = [{"name": r["name"], "text": r["text"], "rating": r["rating"], "created": int(r["created"]),
            "lang": r.get("lang", "ru"), "reply": r.get("reply", "")}
           for r in st["items"].values() if r["status"] == "ok"]
    out.sort(key=lambda r: -r["created"])
    return 200, {"ok": True, "items": out[:200]}


def add_problem(root, body: dict, ip: str):
    if _clean(body.get("website"), 50):
        return 200, {"ok": True}
    text = _clean(body.get("text"), MAXTEXT)
    contact = _clean(body.get("contact"), 120)
    if len(text) < 10:
        return 400, {"ok": False, "error": "short"}
    if len(contact) < 3:
        return 400, {"ok": False, "error": "contact"}
    if _limited("problem", ip):
        return 429, {"ok": False, "error": "limit"}
    with _lock:
        st = _read(root, "problems.json", {"next": 1, "items": []})
        n = st["next"]
        st["next"] += 1
        st["items"].append({"id": n, "contact": contact, "text": text, "order": _clean(body.get("order"), 40),
                            "lang": _clean(body.get("lang"), 3) or "ru", "created": time.time()})
        _write(root, "problems.json", st)
    sent = _notify("Проблема с сайта № %s\nКак связаться: %s\nЗаявка/карта: %s\nЯзык сайта: %s\n\n%s"
                   % (n, contact, _clean(body.get("order"), 40) or "—", _clean(body.get("lang"), 3) or "ru", text))
    if not sent:
        log.error("feedback: проблема № %s сохранена, но уведомление не ушло", n)
    return 200, {"ok": True}


def moderate(root, body: dict):
    rid = _clean(str(body.get("id", "")), 12)
    act = body.get("act")
    k = _clean(body.get("k"), 64)
    if not rid.isdigit() or act not in ("approve", "reject", "view", "reply") or not hmac.compare_digest(k, _sig(root, "r" + rid)):
        return 403, {"ok": False, "error": "k"}
    with _lock:
        st = _read(root, "reviews.json", {"next": 1, "items": {}})
        r = st["items"].get(rid)
        if not r:
            return 404, {"ok": False, "error": "nf"}
        if act == "reply":
            r["reply"] = _clean(body.get("reply"), 1000)       # пустой ответ снимает ответ
            r["reply_at"] = time.time() if r["reply"] else 0
            _write(root, "reviews.json", st)
        elif act != "view":
            r["status"] = "ok" if act == "approve" else "no"
            _write(root, "reviews.json", st)
    return 200, {"ok": True, "status": r["status"],
                 "review": {"name": r["name"], "text": r["text"], "rating": r["rating"], "order": r.get("order", ""),
                            "reply": r.get("reply", "")}}


def handle(h, method: str) -> bool:
    p = urlparse(h.path)
    if not p.path.startswith("/api/feedback/"):
        return False
    root = h.intake.data_root
    try:
        if method == "GET" and p.path == "/api/feedback/reviews":
            h._send(*list_reviews(root))
        elif method == "POST" and p.path in ("/api/feedback/review", "/api/feedback/problem", "/api/feedback/moderate"):
            if hasattr(h, "_origin_ok") and not h._origin_ok():
                h._send(403, {"ok": False, "error": "origin"})
                return True
            body = h._read_json()
            if not isinstance(body, dict):
                h._send(400, {"ok": False, "error": "json"})
                return True
            if p.path.endswith("/review"):
                h._send(*add_review(root, body, _ip(h)))
            elif p.path.endswith("/problem"):
                h._send(*add_problem(root, body, _ip(h)))
            else:
                h._send(*moderate(root, body))
        else:
            h._send(404, {"ok": False, "error": "nf"})
    except Exception:
        log.exception("feedback: ошибка запроса %s", p.path)
        try:
            h._send(500, {"ok": False, "error": "server"})
        except Exception:
            pass
    return True
