"""Уведомления о платежах по постоянным ссылкам Продамуса -> группа «Оплачено» (linkpay-v1).
Приём: POST /api/linkpay. Подпись проверяется секретом платёжной страницы. Код оплаты не меняется.
Заказы сайта и бота (номер заказа из одних цифр) пропускаются: о них сообщает прежний код."""
import hashlib, hmac, io, json, logging, os, re, threading, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

log = logging.getLogger("linkpay")
MSK = timezone(timedelta(hours=3))
PATH = "/api/linkpay"
WATCH = "/api/prodamus_result"  # прежний адрес: только читаем копию (linkpay-v2)
_lock = threading.Lock()


def parse_body(raw: bytes, ctype: str) -> dict:
    ctype = ctype or ""
    if "json" in ctype:
        return json.loads(raw.decode("utf-8"))
    if "multipart/form-data" in ctype:
        from email.parser import BytesParser
        from email.policy import HTTP
        msg = BytesParser(policy=HTTP).parsebytes(b"Content-Type: " + ctype.encode() + b"\r\n\r\n" + raw)
        pairs = [(p.get_param("name", header="content-disposition"),
                  (p.get_payload(decode=True) or b"").decode("utf-8")) for p in msg.iter_parts()]
    else:
        pairs = urllib.parse.parse_qsl(raw.decode("utf-8"), keep_blank_values=True)
    root: dict = {}
    for key, val in pairs:
        parts = [key.split("[", 1)[0]] + re.findall(r"\[([^\]]*)\]", key)
        node = root
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = val
    return _lists(root)


def _lists(x):
    if not isinstance(x, dict):
        return x
    x = {k: _lists(v) for k, v in x.items()}
    if x and sorted(x) == sorted(str(i) for i in range(len(x))):
        return [x[str(i)] for i in range(len(x))]
    return x


def _strings(x):
    if isinstance(x, dict):
        return {k: _strings(x[k]) for k in sorted(x)}
    if isinstance(x, list):
        return [_strings(v) for v in x]
    return "" if x is None else str(x)


def own_sign(data: dict, secret: str) -> str:
    s = json.dumps(_strings(data), ensure_ascii=False, separators=(",", ":")).replace("/", "\\/")
    return hmac.new(secret.encode(), s.encode(), hashlib.sha256).hexdigest()


def verify(data: dict, sign: str, secret: str) -> bool:
    if not sign or not secret:
        return False
    sign = sign.strip().lower()
    if hmac.compare_digest(own_sign(data, secret).encode(), sign.encode()):
        return True
    try:  # функция, которой подписываются ссылки сайта (только вызов)
        from . import prodamus as pm
        other = pm._sign(json.loads(json.dumps(data)), secret)
        return hmac.compare_digest(str(other).lower().encode(), sign.encode())
    except Exception:
        log.exception("prodamus._sign недоступна")
        return False


def urgent_deadline(now: datetime) -> datetime:
    """5 часов; приём срочных пн-пт 08:00-22:00 МСК, вне окна счёт с ближайшего начала приёма."""
    t = now.astimezone(MSK)
    if not (t.weekday() < 5 and 8 <= t.hour < 22):
        if t.hour >= 8:
            t += timedelta(days=1)
        t = t.replace(hour=8, minute=0, second=0, microsecond=0)
        while t.weekday() >= 5:
            t += timedelta(days=1)
    return t + timedelta(hours=5)


def message(data: dict, now: datetime) -> str:
    products = data.get("products") or []
    if isinstance(products, dict):
        products = list(products.values())
    names = [str(p.get("name", "")).strip() for p in products if isinstance(p, dict)]
    name = "; ".join(n for n in names if n) or "назначение не указано"
    lines = ["✅ Оплачено по ссылке", name[:1].upper() + name[1:]]
    if str(data.get("sum", "")):
        lines.append("Сумма: %s ₽" % str(data["sum"]).replace(".00", ""))
    for label, key in (("Почта", "customer_email"), ("Телефон", "customer_phone"),
                       ("Комментарий", "customer_extra"), ("Способ", "payment_type")):
        if str(data.get(key, "")).strip():
            lines.append("%s: %s" % (label, str(data[key]).strip()[:300]))
    lines.append("Получено: %s МСК" % now.astimezone(MSK).strftime("%d.%m %H:%M"))
    if "СРОЧНО" in name.upper():
        lines.append("⏰ Срочно: ответить до %s МСК" % urgent_deadline(now).strftime("%d.%m %H:%M"))
    if str(data.get("order_num", "")).strip():
        lines.append("Заказ: %s" % data["order_num"])
    return "\n".join(lines)


def send(text: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("PAID_CHAT_ID") or os.environ.get("ADMIN_CHAT_ID", "")
    if not token or not chat:
        log.error("linkpay: нет токена или чата")
        return False
    try:
        body = urllib.parse.urlencode({"chat_id": chat, "text": text[:3900]}).encode()
        urllib.request.urlopen("https://api.telegram.org/bot%s/sendMessage" % token, data=body, timeout=15).read()
        return True
    except Exception as e:  # без адреса запроса в журнале: в нём токен
        log.error("linkpay: не отправлено: %s", type(e).__name__)
        return False


def process(data: dict, sign: str, secret: str, data_root, sender=send, now=None) -> tuple:
    """(код ответа, пометка)."""
    if not verify(data, sign, secret):
        return 403, "bad_sign"
    if str(data.get("payment_status", "")).lower() != "success":
        return 200, "not_success"
    if str(data.get("order_num", "")).strip().isdigit():
        return 200, "site_order"
    key = str(data.get("order_id") or sign)
    path = Path(data_root) / "linkpay_seen.json"
    with _lock:
        try:
            seen = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            seen = []
        if key in seen:
            return 200, "duplicate"
        if not sender(message(data, now or datetime.now(timezone.utc))):
            return 500, "send_failed"  # Продамус повторит
        path.write_text(json.dumps((seen + [key])[-2000:]), encoding="utf-8")
    return 200, "sent"


class _Replay:
    """Отдаёт прежнему обработчику уже прочитанное тело, байт в байт, затем исходный поток."""
    def __init__(self, body: bytes, orig):
        self._buf, self._left, self._orig = io.BytesIO(body), len(body), orig

    def _take(self, name, *a):
        if self._left <= 0:
            return getattr(self._orig, name)(*a)
        out = getattr(self._buf, name)(*a)
        self._left -= len(out)
        return out

    def read(self, *a):
        return self._take("read", *a)

    def readline(self, *a):
        return self._take("readline", *a)

    def __getattr__(self, name):
        return getattr(self._orig, name)


def _observe(raw: bytes, ctype: str, sign: str, data_root, pauses=(0, 20, 60, 180)) -> str:
    """Фоновый разбор копии. На ответ Продамусу и на прежний код не влияет."""
    note = "error"
    try:
        data = parse_body(raw, ctype)
        body_sign = data.pop("sign", None) or data.pop("signature", None)
        for pause in pauses:
            time.sleep(pause)
            note = process(data, sign or str(body_sign or ""), os.environ.get("PRODAMUS_SECRET_KEY", ""), data_root)[1]
            if note != "send_failed":
                break
        log.warning("linkpay: %s order_num=%r поля=%s", note, str(data.get("order_num", ""))[:40], sorted(data))
    except Exception:
        log.exception("linkpay: разбор копии")
    return note


def _watch(h) -> None:
    size = int(h.headers.get("Content-Length") or 0)
    if not 0 < size <= 65536:
        return
    raw = h.rfile.read(size)
    h.rfile = _Replay(raw, h.rfile)
    threading.Thread(target=_observe, daemon=True, args=(
        raw, h.headers.get("Content-Type"), h.headers.get("Sign") or "", h.intake.data_root)).start()


def handle(h, method: str) -> bool:
    path = urllib.parse.urlparse(h.path).path
    if path == WATCH and method == "POST":
        try:
            _watch(h)
        except Exception:
            log.exception("linkpay: копия не снята")
        return False  # всегда дальше, прежнему коду
    if path != PATH:
        return False
    code, note = 200, "ready"
    if method == "POST":
        try:
            size = int(h.headers.get("Content-Length") or 0)
            if not 0 < size <= 65536:
                code, note = 400, "bad_size"
            else:
                data = parse_body(h.rfile.read(size), h.headers.get("Content-Type"))
                sign = h.headers.get("Sign") or ""
                body_sign = data.pop("sign", None) or data.pop("signature", None)
                code, note = process(data, sign or str(body_sign or ""),
                                     os.environ.get("PRODAMUS_SECRET_KEY", ""), h.intake.data_root)
                log.warning("linkpay: %s order_num=%r поля=%s", note, str(data.get("order_num", ""))[:40], sorted(data))
        except Exception:
            log.exception("linkpay")
            code, note = 500, "error"
    body = ("linkpay:" + note).encode()
    h.send_response(code)
    h.send_header("Content-Type", "text/plain; charset=utf-8")
    h.send_header("Content-Length", str(len(body)))
    h.end_headers()
    h.wfile.write(body)
    return True


def selftest() -> None:
    """Пробное подписанное уведомление через разбор копии. Прежний код оплаты не вызывается."""
    import tempfile
    secret = os.environ.get("PRODAMUS_SECRET_KEY", "")
    data = {"order_id": "selftest", "order_num": "", "sum": "0.00", "payment_status": "success",
            "products": [{"name": "ПРОВЕРКА СВЯЗИ № 2, это не оплата", "price": "0.00", "quantity": "1"}]}
    raw = json.dumps(data, ensure_ascii=False).encode()
    note = _observe(raw, "application/json", own_sign(data, secret), tempfile.mkdtemp(), pauses=(0,))
    print("LINKPAY2_SELFTEST_OK" if note == "sent" else "LINKPAY2_SELFTEST_FAIL " + note)
