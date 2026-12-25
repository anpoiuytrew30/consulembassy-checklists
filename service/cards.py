"""Продажа маршрутных карт (PDF) на сайте: заказы, оплата, выдача файла на 24 часа.

Не меняет код оплаты заявок: заказы карт идут отдельным диапазоном номеров (от BASE),
а четыре шага PaymentHandler для таких номеров подменяются (для остальных работают прежние).
Подключается двумя строками в web_intake.do_GET / do_POST (метка cards-v1).
Хранилище: <data_root>/cards/{orders.json, subscribers.json, files/<slug>.<lang>.pdf}
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import re
import os
import secrets
import smtplib
import ssl
import threading
import urllib.parse
import urllib.request
from urllib.parse import urlencode
import time
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path
from urllib.parse import parse_qs, urlparse

log = logging.getLogger("cards")

BASE = 9_000_000          # номера заказов карт; обычные заявки ниже
PRICE = 790               # рублей
DISC = (50, 70)           # скидка на второй и третий язык, %
TTL = 24 * 3600           # срок скачивания и скидок, секунд
LANGS = ("ru", "en", "ar")
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,200}\.[^@\s]{2,24}$")

_lock = threading.RLock()
_wrapped = False
_state: dict = {"catalog": None}


# ---------- хранилище ----------

def _catalog() -> dict:
    if _state["catalog"] is None:
        p = Path(__file__).with_name("cards_catalog.json")
        _state["catalog"] = json.loads(p.read_text(encoding="utf-8"))
    return _state["catalog"]


def _dir(data_root) -> Path:
    d = Path(data_root) / "cards"
    (d / "files").mkdir(parents=True, exist_ok=True)
    return d


def _load(data_root) -> dict:
    p = _dir(data_root) / "orders.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            log.exception("orders.json повреждён")
            raise
    return {"next": 1, "orders": {}, "inv": {}}


def _save(data_root, st: dict) -> None:
    p = _dir(data_root) / "orders.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)


def _prune(st: dict, now: float) -> None:
    # неоплаченные заказы старше 3 суток удаляем
    old = [t for t, o in st["orders"].items() if o["status"] != "paid" and now - o["created"] > 3 * 86400]
    for t in old:
        st["orders"].pop(t, None)
    st["inv"] = {k: v for k, v in st["inv"].items() if v in st["orders"]}


# ---------- логика заказов ----------

def is_card(inv_id) -> bool:
    try:
        return int(str(inv_id)) >= BASE
    except Exception:
        return False


def _price_for(n_paid: int) -> int:
    off = 0 if n_paid == 0 else DISC[0] if n_paid == 1 else DISC[1]
    return round(PRICE * (100 - off) / 100)


def _family(st: dict, root: str) -> list:
    return [o for o in st["orders"].values() if o["root"] == root]


def _offers(st: dict, root: str, now: float) -> list:
    paid = [o for o in _family(st, root) if o["status"] == "paid"]
    if not paid or len(paid) >= 3:
        return []
    first = min(o["paid_at"] for o in paid)
    if now > first + TTL:
        return []
    slug = paid[0]["slug"]
    have = {o["lang"] for o in paid}  # lang-disc-v1: неоплаченный заказ не прячет скидку
    off = DISC[0] if len(paid) == 1 else DISC[1]
    cat = _catalog().get(slug, {})
    out = []
    for l in LANGS:
        if l in have or not (_dir_has_file(slug, l)):
            continue
        out.append({"lang": l, "price": _price_for(len(paid)), "off": off})
    return out if cat else []


_data_root_for_files: list = [None]


def _dir_has_file(slug: str, lang: str) -> bool:
    root = _data_root_for_files[0]
    return bool(root) and (Path(root) / "cards" / "files" / f"{slug}.{lang}.pdf").exists()


def _new_order(st, slug, lang, price, root, now, ui, method, contact="", utm=""):
    token = secrets.token_urlsafe(18)
    inv = BASE + st["next"]
    st["next"] += 1
    st["orders"][token] = {"slug": slug, "lang": lang, "price": price, "root": root or token,
                           "status": "pending", "created": now, "ui": ui, "method": method,
                           "inv": inv, "paid_at": None, "contact": contact, "utm": utm}
    st["inv"][str(inv)] = token
    return token, inv


def _prodamus_url(amount, inv, desc, success_url, return_url) -> str:
    """Та же ссылка, что собирает prodamus.build_payment_url, плюс адреса возврата (входят в подпись)."""
    from . import prodamus as pm
    payform = pm._env("PRODAMUS_PAYFORM_URL").replace("https://", "").replace("http://", "")
    secret = pm._env("PRODAMUS_SECRET_KEY")
    data: dict = {
        "do": "pay", "sys": "consul", "callbackType": "json", "order_id": str(inv),
        "products": [{"name": desc, "price": f"{amount:.2f}", "quantity": "1"}],
        "urls_return": return_url, "urls_success": success_url,
    }
    if pm._env("PRODAMUS_TEST_MODE", "0") == "1":
        data["demo_mode"] = "1"
    data["signature"] = pm._sign(data, secret)
    return "https://%s/?%s" % (payform, urlencode(pm._flatten(data)))


def _payment_url(method: str, price: int, inv: int, title: str, success_url: str = "", return_url: str = "") -> str:
    desc = ("Маршрутная карта PDF: " + title)[:100]
    if method == "intl":
        try:
            return _prodamus_url(price, inv, desc, success_url, return_url)
        except Exception:
            log.exception("prodamus недоступен, используем робокассу")
    from . import robokassa
    return robokassa.build_payment_url(price, inv, desc, None)


def _test_price(data_root, contact: str, now: float):
    """Временная тестовая цена: действует, только если есть файл cards/test_price.json,
    он не истёк и в поле контакта первым словом введён его секретный код. Без файла ничего не меняется."""
    try:
        p = _dir(data_root) / "test_price.json"
        if not p.exists():
            return None
        t = json.loads(p.read_text(encoding="utf-8"))
        if now < float(t["until"]) and contact.strip().split(" ")[0] == str(t["code"]):
            return int(t["price"])
    except Exception:
        log.exception("test_price.json")
    return None


def create_order(data_root, body: dict) -> tuple[int, dict]:
    _data_root_for_files[0] = data_root
    now = time.time()
    ui = body.get("ui") if body.get("ui") in LANGS else "ru"
    method = "intl" if body.get("method") == "intl" else "ru"
    with _lock:
        st = _load(data_root)
        _prune(st, now)
        resume, parent = body.get("resume"), body.get("parent")
        if resume:
            o = st["orders"].get(str(resume))
            if not o or o["status"] == "paid":
                return 404, {"ok": False, "error": "order"}
            token = str(resume)
            inv = BASE + st["next"]
            st["next"] += 1
            o["inv"] = inv
            st["inv"][str(inv)] = token
            o["method"] = method
        else:
            lang = body.get("lang")
            if lang not in LANGS:
                return 400, {"ok": False, "error": "lang"}
            if parent:
                po = st["orders"].get(str(parent))
                if not po:
                    return 404, {"ok": False, "error": "order"}
                offers = {x["lang"]: x for x in _offers(st, po["root"], now)}
                if lang not in offers:
                    return 400, {"ok": False, "error": "offer"}
                slug, price, root = po["slug"], offers[lang]["price"], po["root"]
                contact, utm = po.get("contact", ""), po.get("utm", "")
            else:
                slug = str(body.get("slug") or "")
                price, root = PRICE, None
                contact = str(body.get("contact") or "").strip()[:120]
                utm = str(body.get("utm") or "")[:200]
                tp = _test_price(data_root, contact, now)
                if tp:
                    price = tp
                    contact = contact.partition(" ")[2].strip() or contact
            c = _catalog().get(slug)
            if not c or not c.get("ready") or not _dir_has_file(slug, lang):
                return 400, {"ok": False, "error": "card"}
            # lang-disc-v1: на тот же язык уже есть неоплаченный заказ с этой ценой, берём его, а не создаём второй
            token = next((t for t, x in st["orders"].items() if root and x["root"] == root and x["lang"] == lang
                          and x["status"] == "pending" and x["price"] == price), None)
            if token:
                inv = BASE + st["next"]
                st["next"] += 1
                st["inv"][str(inv)] = token
                st["orders"][token].update(inv=inv, method=method)
            else:
                token, inv = _new_order(st, slug, lang, price, root, now, ui, method, contact, utm)
            o = st["orders"][token]
        _save(data_root, st)
    title = _catalog()[o["slug"]]["title"].get(o["lang"], o["slug"])
    try:
        pref = "/cards/" if o["ui"] == "ru" else "/cards/%s/" % o["ui"]
        url = _payment_url(method, o["price"], inv, title,
                           "https://consulembassy.ru%sorder/?t=%s" % (pref, token),
                           "https://consulembassy.ru%scancel/" % pref)
    except Exception:
        log.exception("не удалось построить ссылку оплаты")
        return 500, {"ok": False, "error": "pay"}
    return 200, {"ok": True, "payment_url": url, "token": token}


def token_by_return(data_root, inv, out_sum, sig):
    """Возврат с Робокассы на SuccessURL: проверяем подпись md5(OutSum:InvId:Пароль1), отдаём токен заказа."""
    pw = os.environ.get("ROBOKASSA_PASSWORD1", "")
    if not pw or not is_card(inv):
        return None
    good = hashlib.md5(("%s:%s:%s" % (out_sum, inv, pw)).encode()).hexdigest()
    if not hmac.compare_digest(good.lower(), str(sig).lower()):
        return None
    with _lock:
        st = _load(data_root)
    return st["inv"].get(str(int(str(inv))))


def order_view(data_root, token: str) -> tuple[int, dict]:
    _data_root_for_files[0] = data_root
    now = time.time()
    with _lock:
        st = _load(data_root)
    o = st["orders"].get(token)
    if not o:
        return 404, {"ok": False, "error": "nf"}
    fam = _family(st, o["root"])
    paid = [x for x in fam if x["status"] == "paid"]
    live = [x for x in paid if now < x["paid_at"] + TTL]
    base = {"ok": True, "token": token, "ui": o.get("ui", "ru")}
    if not paid:
        return 200, dict(base, status="pending")
    if not live:
        return 200, dict(base, status="paid", expired=True)
    cat = _catalog()
    items = []
    for x in sorted(live, key=lambda z: z["paid_at"]):
        otok = next((t for t, v in st["orders"].items() if v is x), None)
        items.append({"url": "/api/cards/file?o=" + otok, "lang": x["lang"],
                      "title": cat.get(x["slug"], {}).get("title", {}).get(x["lang"], x["slug"])})
    left = int(max(x["paid_at"] + TTL for x in live) - now)
    waiting = o["status"] != "paid"
    return 200, dict(base, status="paid", items=items, left=left, waiting=waiting,
                     offers=[] if waiting else _offers(st, o["root"], now))


def mark_paid(data_root, inv_id, out_sum) -> dict | None:
    _data_root_for_files[0] = data_root
    now = time.time()
    with _lock:
        st = _load(data_root)
        token = st["inv"].get(str(int(str(inv_id))))
        o = st["orders"].get(token) if token else None
        if not o:
            return None
        try:
            ok_sum = abs(float(str(out_sum).replace(",", ".")) - float(o["price"])) < 0.01
        except Exception:
            ok_sum = False
        res = {"slug": o["slug"], "lang": o["lang"], "price": o["price"], "sum": str(out_sum),
               "ok": ok_sum, "already": o["status"] == "paid", "contact": o.get("contact", ""),
               "utm": o.get("utm", ""), "ui": o.get("ui", ""), "method": o.get("method", ""), "inv": o["inv"],
               "token": token, "bought": sorted(x["lang"] for x in _family(st, o["root"]) if x["status"] == "paid" and x is not o)}
        if o["status"] != "paid":
            if ok_sum:
                o["status"] = "paid"
                o["paid_at"] = now
            else:
                o["status"] = "sum_mismatch"
            _save(data_root, st)
        return res


def file_path(data_root, order_token: str):
    _data_root_for_files[0] = data_root
    now = time.time()
    with _lock:
        st = _load(data_root)
    o = st["orders"].get(order_token)
    if not o or o["status"] != "paid" or now >= o["paid_at"] + TTL:
        return None
    p = Path(data_root) / "cards" / "files" / f"{o['slug']}.{o['lang']}.pdf"
    return p if p.exists() else None


def subscribe(data_root, body: dict) -> tuple[int, dict]:
    email = str(body.get("email") or "").strip().lower()
    slug = str(body.get("slug") or "")
    lang = body.get("lang") if body.get("lang") in LANGS else "ru"
    if not EMAIL_RE.match(email) or body.get("consent") is not True or slug not in _catalog():
        return 400, {"ok": False, "error": "bad"}
    with _lock:
        p = _dir(data_root) / "subscribers.json"
        lst = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
        if len(lst) < 20000 and not any(x["email"] == email and x["slug"] == slug for x in lst):
            lst.append({"email": email, "slug": slug, "lang": lang, "ts": int(time.time())})
            _notify("Подписка на выход карты: %s\nE-mail: %s\nВерсия сайта: %s" % (_title(slug), email, lang))
            tmp = p.with_suffix(".tmp")
            tmp.write_text(json.dumps(lst, ensure_ascii=False), encoding="utf-8")
            tmp.replace(p)
    return 200, {"ok": True}


# ---------- подмена шагов PaymentHandler для номеров карт ----------

def _notify(text: str) -> None:
    """Сообщение в чат оплат через Bot API (токен и чат из окружения контейнера)."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("PAID_CHAT_ID") or os.environ.get("ADMIN_CHAT_ID", "")
    if not token or not chat:
        log.warning("cards: нет TELEGRAM_BOT_TOKEN или чата для уведомления")
        return
    try:
        data = urllib.parse.urlencode({"chat_id": chat, "text": text[:3900]}).encode()
        urllib.request.urlopen(urllib.request.Request(
            "https://api.telegram.org/bot%s/sendMessage" % token, data=data), timeout=15).read()
    except Exception:
        log.exception("cards: уведомление не отправлено")


MAIL = {
    "ru": ("Ваша маршрутная карта готова к скачиванию",
           "Здравствуйте!\n\nСпасибо за покупку. Маршрутная карта «{title}» ({lang}) ждёт Вас по ссылке:\n{link}\n\n"
           "Ссылка действует 24 часа с момента оплаты, скачивать можно сколько угодно раз. "
           "В эти же сутки другой язык карты со скидкой 50%, третий со скидкой 70%: предложение на странице по ссылке.\n\n"
           "Консул-бот, consulembassy.ru"),
    "en": ("Your route card is ready to download",
           "Hello!\n\nThank you for your purchase. The route card \"{title}\" ({lang}) is waiting for you at:\n{link}\n\n"
           "The link is valid for 24 hours from payment, you can download the file as many times as you need. "
           "During the same 24 hours another language of the card is 50% off and a third one 70% off: see the offer on the page.\n\n"
           "Konsul-Bot, consulembassy.ru"),
    "ar": ("بطاقة المسار جاهزة للتنزيل",
           "مرحبًا!\n\nشكرًا لشرائك. بطاقة المسار «{title}» ({lang}) بانتظارك على الرابط:\n{link}\n\n"
           "الرابط صالح لمدة 24 ساعة من وقت الدفع ويمكنك التنزيل أكثر من مرة. "
           "وخلال اليوم نفسه لغة أخرى للبطاقة بخصم 50% والثالثة بخصم 70%: العرض في الصفحة.\n\n"
           "Consul-Bot, consulembassy.ru"),
}


def _send_mail(data_root, to: str, subject: str, body: str) -> bool:
    """Письмо через Яндекс. Данные входа лежат в <data>/cards/mail.json (user, password, from_name); в репозитории их нет."""
    try:
        cfg = json.loads((_dir(data_root) / "mail.json").read_text(encoding="utf-8"))
        msg = EmailMessage()
        msg["From"] = formataddr((cfg.get("from_name", "Консул-бот"), cfg["user"]))
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP_SSL("smtp.yandex.ru", 465, context=ssl.create_default_context(), timeout=25) as sm:
            sm.login(cfg["user"], cfg["password"])
            sm.send_message(msg)
        return True
    except Exception:
        log.exception("cards: письмо не отправлено")
        return False


def _mail_paid(data_root, res: dict) -> None:
    to = (res.get("contact") or "").strip().lower()
    if not EMAIL_RE.match(to):
        return
    ui = res.get("ui") if res.get("ui") in LANGS else "ru"
    pref = "/cards/" if ui == "ru" else "/cards/%s/" % ui
    link = "https://consulembassy.ru%sorder/?t=%s" % (pref, res["token"])
    subj, tpl = MAIL[ui]
    ok = _send_mail(data_root, to, subj, tpl.format(title=_title(res["slug"], res["lang"]), lang=res["lang"].upper(), link=link))
    _notify("Письмо со ссылкой %s: %s" % ("отправлено" if ok else "НЕ отправлено", to))


def _title(slug: str, lang: str = "ru") -> str:
    return _catalog().get(slug, {}).get("title", {}).get(lang, slug)


def _paid_text(res: dict) -> str:
    n = len(res["bought"]) + 1
    lines = ["Оплачена маршрутная карта",
             "Карта: %s" % _title(res["slug"]),
             "Язык файла: %s%s" % (res["lang"].upper(), " (покупка №%d в этом заказе, скидка)" % n if n > 1 else ""),
             "Сумма: %s ₽ (%s)" % (res["sum"], "иностранная карта" if res["method"] == "intl" else "РФ карта или СБП"),
             "Контакт: %s" % (res["contact"] or "не оставил"),
             "Версия сайта: %s" % (res["ui"] or "-"),
             "Источник: %s" % (res["utm"] or "-"),
             "Заказ №%s" % res["inv"]]
    return "\n".join(lines)


def _root_of(self):
    r = getattr(self, "data_root", None)
    if r is None:
        r = Path(getattr(self, "payments_log")).parent
    return r


def _install_wrap() -> None:
    global _wrapped
    with _lock:
        if _wrapped:
            return
        from . import payment_handler as ph
        cls = ph.PaymentHandler
        last: dict = {}

        def wrap(name, orig):
            def w(self, inv_id, *a, **k):
                if not is_card(inv_id):
                    return orig(self, inv_id, *a, **k)
                root = _root_of(self)
                if name == "_log_payment":
                    try:
                        orig(self, inv_id, *a, **k)  # запись в payments.json как у всех оплат
                    except Exception:
                        log.exception("payments.json")
                    out_sum = a[0] if a else k.get("out_sum", "")
                    res = mark_paid(root, inv_id, out_sum)
                    last[str(inv_id)] = res
                elif name == "_notify_admin":
                    res = last.get(str(inv_id))
                    if res is None:
                        _notify("Оплата с неизвестным номером карты %s" % inv_id)
                    elif res["already"]:
                        pass
                    elif res["ok"]:
                        _notify(_paid_text(res))
                        threading.Thread(target=_mail_paid, args=(root, res), daemon=True).start()
                    else:
                        _notify("ВНИМАНИЕ: сумма %s не совпала с ценой %s ₽, карта не выдана, заказ %s" % (res["sum"], res["price"], inv_id))
                return None
            return w

        for n in ("_log_payment", "_notify_admin", "_deliver_paid", "_notify_client"):
            setattr(cls, n, wrap(n, getattr(cls, n)))
        _wrapped = True
        log.info("cards: подмена шагов оплаты установлена")


# ---------- HTTP ----------

def handle(h, method: str) -> bool:
    """Вызывается в начале do_GET/do_POST. True: запрос обработан."""
    p = urlparse(h.path)
    if not p.path.startswith("/api/cards/"):
        # вебхуки оплаты: подмену ставим до первой оплаты
        if method == "POST" and p.path in ("/api/robokassa_result", "/api/prodamus_result"):
            try:
                _install_wrap()
            except Exception:
                log.exception("не удалось установить подмену шагов оплаты")
        return False
    root = h.intake.data_root
    try:
        _install_wrap()
        qs = parse_qs(p.query)
        if method == "GET" and p.path == "/api/cards/order":
            tok = (qs.get("t") or [""])[0]
            if not tok and qs.get("inv"):
                tok = token_by_return(root, (qs.get("inv") or [""])[0], (qs.get("sum") or [""])[0], (qs.get("sig") or [""])[0]) or ""
            st, pl = order_view(root, tok)
            h._send(st, pl)
        elif method == "GET" and p.path == "/api/cards/file":
            fp = file_path(root, (qs.get("o") or [""])[0])
            if fp is None:
                h._send(404, {"ok": False, "error": "nf"})
            else:
                h._stream(fp)
        elif method == "POST" and p.path in ("/api/cards/order", "/api/cards/subscribe"):
            if hasattr(h, "_origin_ok") and not h._origin_ok():
                h._send(403, {"ok": False, "error": "origin"})
                return True
            body = h._read_json()
            if not isinstance(body, dict):
                h._send(400, {"ok": False, "error": "json"})
                return True
            st, pl = create_order(root, body) if p.path.endswith("/order") else subscribe(root, body)
            h._send(st, pl)
        else:
            h._send(404, {"ok": False, "error": "nf"})
    except Exception:
        log.exception("cards: ошибка запроса %s", p.path)
        try:
            h._send(500, {"ok": False, "error": "server"})
        except Exception:
            pass
    return True
