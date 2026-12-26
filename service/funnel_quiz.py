#!/usr/bin/env python3
"""@Consul3_bot, 26.12.2026 (funnel-v1): чек-листы доходят (новая метка файла, повтор, отправка самим файлом);
вопрос о цене визы ведёт к проверке документов. Запуск: python3 -I funnel_quiz.py <quizbot.py>"""
import ast, re, sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read(); V = '20261226'
BLOCK = r'''
# ---------- funnel-v1 (26.12.2026) ----------
_fn_call = call
_fn_send = send
_fn_handle = __HANDLER__
_FN_PQ = {}
_FN_PHRASE = "Выберите проверку кнопкой ниже"


def _fn_token():
    import os as _os
    for v in list(globals().values()) + list(_os.environ.values()):
        if isinstance(v, str):
            m = re.search(r"(?<!\d)(\d{6,12}:[A-Za-z0-9_-]{30,})", v)
            if m:
                return m.group(1)
    return None


def _fn_upload(params):
    """Скачать файл с сайта и отправить его содержимым: Telegram не нужно ходить по ссылке."""
    import urllib.request as _u, uuid as _id, json as _j
    tok = _fn_token()
    if not tok:
        return None
    url = params["document"]
    req = _u.Request(url, headers={"User-Agent": "consul3bot"})
    data = _u.urlopen(req, timeout=20).read()
    name = url.split("?")[0].rsplit("/", 1)[-1]
    b = _id.uuid4().hex
    body = b""
    for k, v in params.items():
        if k == "document" or v is None:
            continue
        v = v if isinstance(v, str) else _j.dumps(v, ensure_ascii=False)
        body += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode("utf-8")
    kind = "application/zip" if name.endswith(".zip") else "application/pdf"
    body += ("--%s\r\nContent-Disposition: form-data; name=\"document\"; filename=\"%s\"\r\nContent-Type: %s\r\n\r\n" % (b, name, kind)).encode("utf-8")
    body += data + ("\r\n--%s--\r\n" % b).encode("utf-8")
    r = _u.Request("https://api.telegram.org/bot%s/sendDocument" % tok, data=body,
                   headers={"Content-Type": "multipart/form-data; boundary=" + b})
    return _j.loads(_u.urlopen(r, timeout=60).read().decode("utf-8"))


def call(method, params=None, *a, **k):
    r = _fn_call(method, params, *a, **k) if params is not None else _fn_call(method, *a, **k)
    doc = (params or {}).get("document") if isinstance(params, dict) else None
    if method == "sendDocument" and isinstance(doc, str) and doc.startswith("http") and not (r or {}).get("ok"):
        log("sendDocument retry", doc.split("?")[0].rsplit("/", 1)[-1], (r or {}).get("description"))
        try:
            r2 = _fn_upload(params)
            if r2 and r2.get("ok"):
                return r2
        except Exception as e:
            log("upload error", type(e).__name__)
        p2 = dict(params)
        p2["document"] = doc + ("&" if "?" in doc else "?") + "r=%d" % int(time.time())
        r = _fn_call(method, p2, *a, **k)
    return r


def _fn_price_question(text):
    low = str(text or "").lower()
    if re.search(r"\bвиз", low) and re.search(r"сколько|сто[ия]т|стоимост|\bцен|почем|почём|прайс", low):
        return "ru"
    if re.search(r"\bvisa", low) and re.search(r"how much|price|cost|\bfee", low):
        return "en"
    if re.search(r"تأشير|فيزا|تاشير", low) and re.search(r"كم|سعر|تكلف|رسوم|ثمن", low):
        return "ar"
    return None


def _fn_fallbacks():
    """Дежурная фраза «выберите кнопкой» на всех языках: только её и заменяем."""
    found = {_FN_PHRASE}
    for d in list(globals().values()):
        if isinstance(d, dict) and isinstance(d.get("ru"), dict):
            for key, val in d["ru"].items():
                if isinstance(val, str) and _FN_PHRASE in val:
                    for l in ("en", "ar"):
                        v = d.get(l, {}).get(key) if isinstance(d.get(l), dict) else None
                        if isinstance(v, str) and v:
                            found.add(v)
        if isinstance(d, dict) and isinstance(d.get("ru"), str) and _FN_PHRASE in d["ru"]:
            found.update(v for v in d.values() if isinstance(v, str) and v)
    return found


_FN_TXT = {
    "ru": ("Стоимость самой визы зависит от её вида и страны подачи, её называет консульство.\n\n"
           "Мы можем письменно проверить Ваши документы до подачи и подсказать, что исправить. Стоимость проверки: 1499 ₽ / 17 $",
           "Проверить документы для визы"),
    "en": ("The cost of the visa itself depends on its type and on the country where you apply; the consulate names it.\n\n"
           "We can review your documents in writing before you apply and tell you what to correct. Price of the review: 1499 RUB / $17",
           "Review my visa documents"),
    "ar": ("تعتمد تكلفة التأشيرة نفسها على نوعها وعلى بلد التقديم، والقنصلية هي التي تحددها.\n\n"
           "يمكننا مراجعة مستنداتكم كتابيًا قبل التقديم وإخباركم بما يجب تصحيحه. سعر المراجعة: 1499 ₽ / 17 $",
           "مراجعة مستندات التأشيرة"),
}


def send(chat_id, text, *a, **k):
    lang = _FN_PQ.get(str(chat_id))
    if lang and isinstance(text, str) and any(f in text for f in _fn_fallbacks()):
        body, btn = _FN_TXT[lang]
        kb = [[{"text": btn, "url": "https://consulembassy.ru/anketa.html?service=situation_check&utm_source=telegram&utm_medium=bot&utm_campaign=vopros_cena_vizy&lang=" + lang}],
              [{"text": UI[lang]["to_menu"], "callback_data": "m"}]]
        return _fn_send(chat_id, body, kb)
    return _fn_send(chat_id, text, *a, **k)


def __HANDLER__(*a, **k):
    chat = None
    for m in list(a) + list(k.values()):
        if isinstance(m, dict):
            m = m.get("message", m)
            if isinstance(m, dict) and isinstance(m.get("chat"), dict) and _fn_price_question(m.get("text")):
                chat = str(m["chat"].get("id"))
                _FN_PQ[chat] = LANGS.get(chat) if LANGS.get(chat) in _FN_TXT else _fn_price_question(m.get("text"))
    try:
        return _fn_handle(*a, **k)
    finally:
        if chat:
            _FN_PQ.pop(chat, None)
# ---------- /funnel-v1 ----------


'''
def fail(m): print('FUNNEL_QUIZ_FAIL', m); sys.exit(0)
if 'funnel-v1' in s: print('FUNNEL_QUIZ_OK already'); sys.exit(0)
tree = ast.parse(s)
fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and any(isinstance(x, ast.Name) and x.id == 'cl_start' for x in ast.walk(n))]
if len(fn) != 1: fail('обработчик /start: %s' % [n.name for n in fn])
names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
for need in ('call', 'send', 'log', 'cl_pdf'):
    if need not in names: fail('нет функции ' + need)
for need in ('UI', 'LANGS'):
    if not re.search(r'^%s\s*=' % need, s, re.M): fail('нет ' + need)
if '"to_menu"' not in s: fail('нет to_menu')
if s.count('Выберите проверку кнопкой ниже') < 1: fail('нет дежурной фразы')
g = list(re.finditer(r'^if __name__ ?== ?["\']__main__["\'] ?:', s, re.M))
if len(g) != 1: fail('нет строки запуска: %d' % len(g))
s2, n = re.subn(r'pdf\?v=\w+', 'pdf?v=' + V, s)
if n == 0:
    a = '"%s/checklists/pdf/%s.%s.pdf"'
    if s.count(a) != 1: fail('cl_pdf')
    s2 = s.replace(a, '"%s/checklists/pdf/%s.%s.pdf?v=' + V + '"')
i = re.search(r'^if __name__ ?== ?["\']__main__["\'] ?:', s2, re.M).start()
imp = ''.join('import %s\n' % m for m in ('re', 'time') if not re.search(r'^import .*\b%s\b' % m, s, re.M))
s2 = s2[:i] + imp + BLOCK.replace('__HANDLER__', fn[0].name) + s2[i:]
try: compile(s2, P, 'exec')
except SyntaxError as e: fail(e)
open(P, 'w', encoding='utf-8').write(s2); print('FUNNEL_QUIZ_OK обработчик', fn[0].name, 'меток', n)
