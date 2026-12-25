#!/usr/bin/env python3
"""«Анкета на загранпаспорт» -> «Заявление на загранпаспорт» (RU, EN, AR) и шаг «Чек-лист» на /zagranpasport/. Решение Александра 26.12.2026.
site <корень сайта> | bot <папка consulembassy> | check <старый flows.json> <новый flows.json>. Идемпотентно. Цены и id услуг не меняются."""
import json, os, re, sys
MODE, ROOT = sys.argv[1], sys.argv[2]
SP = r'(?:\s|&nbsp;|\\u00a0)+'
F = {'анкета': 'заявление', 'анкеты': 'заявления', 'анкете': 'заявлению', 'анкету': 'заявление', 'анкетой': 'заявлением', 'анкет': 'заявлений'}
def cs(src, dst): return dst.upper() if src.isupper() and len(src) > 1 else dst[0].upper() + dst[1:] if src[0].isupper() else dst
RX = re.compile(r'\b(?P<w>[Аа]нкет(?:а|ы|е|у|ой)?|АНКЕТ(?:А|Ы|Е|У|ОЙ)?)(?P<par>' + SP + r'\(заявления\))?(?P<t>' + SP + r'(?:на|НА)' + SP + r'(?:оформление' + SP + r')?(?:заграничн\w+' + SP + r')?(?:загран)?паспорт)', re.I)
def ru(t):
    def f(m):
        s = t[max(0, m.start() - 60):m.start()]
        if 'за помощь в подготовке' in s: return m.group(0)      # отзыв клиента: чужие слова не правим
        w = m.group('w'); d = F[w.lower()]
        if w.lower() == 'анкете' and re.search(r'\b[вВоО]\s*$', s): d = 'заявлении'
        return cs(w, d) + m.group('t')
    return RX.sub(f, t)
esc = lambda s: json.dumps(s)[1:-1]
PAIRS = [('Passport application form', 'Passport application'), ('passport application form', 'passport application'),
         ('an application form for an international passport', 'an application for an international passport'),
         ('استمارة طلب جواز السفر', 'طلب جواز السفر')]
def pairs(t, ps):
    for a, b in ps:
        for x, y in ((a, b), (esc(a), esc(b)), (esc(a).replace('\\u', '\\\\u'), esc(b).replace('\\u', '\\\\u'))):
            t = t.replace(x, y)
    return t
# Оплата срочной заявки вне часов приёма (вариант А, решение Александра 26.12.2026)
NOTE = {'ru': 'Если оплата поступит вне часов приёма, 5 часов отсчитываются с ближайшего начала приёма (понедельник–пятница, 8:00 по Москве).',
        'en': 'If payment is received outside these hours, the 5 hours are counted from the next opening (Monday–Friday, 8:00 Moscow time).',
        'ar': 'إذا وصل الدفع خارج أوقات الاستقبال، تُحتسب الساعات الخمس من أقرب بداية للاستقبال (من الاثنين إلى الجمعة، الساعة 8:00 بتوقيت موسكو).'}
TAIL = {'ru': '22:00 по Москве).', 'en': '22:00 Moscow time).', 'ar': '22:00 بتوقيت موسكو).'}
def notes(t):
    for l in NOTE:
        for e in (lambda x: x, esc):
            a, n = e(TAIL[l]), e(NOTE[l])
            if n not in t and a in t: t = t.replace(a, a + ' ' + n)
            if l == 'en': break
    return t
BLOCK = '''

# --- urgent-note-v1: оплата срочной заявки вне часов приёма (26.12.2026)
for _ul, _un in %s.items():
    for _ud in (COMMON, SITE):
        for _uk, _uv in list(_ud.get(_ul, {}).items()):
            if "urgent" in _uk and isinstance(_uv, str) and len(_uv) > 60 and _un not in _uv and any(_x in _uv for _x in ("5 час", "5 hours", "5 \\u0633\\u0627\\u0639")):
                _ud[_ul][_uk] = _uv.rstrip() + " " + _un
    _ut = %s[_ul]
    for _uk, _uv in list(COMMON.get(_ul, {}).items()):  # общий вопрос о сроке подготовки у всех услуг
        if isinstance(_uv, str) and _ut in _uv and _un not in _uv:
            COMMON[_ul][_uk] = _uv.replace(_ut, _ut + " " + _un, 1)
''' % (json.dumps(NOTE), json.dumps(TAIL))
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
    m = os.stat(p).st_mode & 0o777; open(p + '.tmp-rn', 'w', encoding='utf-8').write(s); os.chmod(p + '.tmp-rn', m); os.replace(p + '.tmp-rn', p)
bad = []
def must(p, a, b, n=None):
    s = rd(p); c = s.count(a)
    if c and (n is None or c == n): wr(p, s.replace(a, b))
    elif c or b not in s: bad.append('%s: %s x%d' % (os.path.relpath(p, ROOT), a[:40], c))

def site():
    J = lambda p: os.path.join(ROOT, p); n = 0
    for p in ('index.html', 'en/index.html', 'ar/index.html', 'offer.html', 'offer-en.html', 'terms.html', 'refund.html', 'privacy.html', 'services.json'):
        if not os.path.exists(J(p)): print('НЕТ_ФАЙЛА', p); continue
        s = rd(J(p)); t = pairs(ru(s), PAIRS)
        if t != s: wr(J(p), t); n += 1; print('ПЕРЕИМЕНОВАНО', p)
    must(J('index.html'), 'Подготовка, анкета, проверка', 'Подготовка, заявление, проверка')
    must(J('index.html'), 'Заполним анкету так, чтобы у консульства не было к ней вопросов', 'Заполним заявление так, чтобы у консульства не было к нему вопросов')
    must(J('en/index.html'), 'Preparation, form, check', 'Preparation, application, check')
    must(J('en/index.html'), 'We will fill in the form so that', 'We will fill in the application so that')
    must(J('ar/index.html'), 'التحضير والاستمارة والمراجعة', 'التحضير والطلب والمراجعة')
    must(J('ar/index.html'), 'سنملأ الاستمارة بحيث لا تُثار لدى القنصلية أسئلة حولها', 'سنملأ الطلب بحيث لا تُثار لدى القنصلية أسئلة حوله')
    must(J('blog/ru/otkaz-v-prieme-dokumentov-na-zagranpasport.html'), 'внимательно заполнить анкету', 'внимательно заполнить заявление')
    must(J('blog/en/passport-application-refused-what-to-do.html'), 'fill in the form carefully', 'fill in the application carefully')
    must(J('blog/ar/passport-application-refused-what-to-do.html'), 'ملء الاستمارة بعناية', 'ملء الطلب بعناية')
    for p, a, b in (('offer.html', 'стоимость вдвое выше стоимости услуги.', ' Если оплата поступила вне указанного времени, срок исчисляется с ближайшего начала приёма срочных заявок (понедельник–пятница, 8:00 по московскому времени).'),
                    ('offer-en.html', 'its price is twice the price of the service.', ' If the payment is received outside this time, the period is counted from the next opening of urgent requests (Monday to Friday, 8:00 Moscow time).')):
        if not os.path.exists(J(p)): continue
        s = rd(J(p))
        if b in s: print('ОФЕРТА_УЖЕ', p)
        elif s.count(a) == 1: wr(J(p), s.replace(a, a + b)); print('ОФЕРТА_OK', p)
        else: bad.append('%s: срочный тариф x%d' % (p, s.count(a)))
    # шаг 2 «Чек-лист» между навигатором и маршрутной картой
    p = J('zagranpasport/index.html'); s = rd(p)
    H = re.compile(r'(<span class="hand" style="font-size:54px;[^"]*">)(\d)(</span><h3[^>]*>)([^<]*)')
    got = [(m.group(2), m.group(4)) for m in H.finditer(s)]
    if [x for x in got if x[1] == 'Чек-лист']: print('ШАГ_УЖЕ_ЕСТЬ')
    elif len(got) != 10 or [g[0] for g in got] != list('1234512345'): bad.append('zagranpasport: шаги %s' % got)
    else:
        s = H.sub(lambda m: m.group(1) + (str(int(m.group(2)) + 1) if m.group(2) != '1' else '1') + m.group(3) + m.group(4), s)
        out = ''; pos = 0
        for m in H.finditer(s):
            if m.group(4) != 'Маршрутная карта': continue
            i = s.rfind('<div style="background:#ffffff', 0, m.start()); g = '#4a5675'
            card = (s[i:m.start()] + m.group(1) + '2' + m.group(3) + 'Чек-лист</h3><p style="font-size:15px;line-height:1.5;color:%s">Что подготовить и проверить перед визитом в консульство. Отдельный лист для каждого возраста</p>'
                    '<div style="display:flex;flex-direction:column;gap:4px"><span style="font-size:14px;line-height:1.4;color:%s">✓ Список документов</span><span style="font-size:14px;line-height:1.4;color:%s">✓ До 14 лет, 14–17 лет и от 18 лет</span></div>'
                    '<div style="margin-top:auto;padding-top:14px;border-top:2px solid #c9a85c;display:flex;justify-content:space-between;align-items:center;gap:10px"><span style="font-size:14px;font-weight:800;color:#1b4388">Бесплатно, PDF</span>'
                    '<a href="/checklists/zagranpasport/" style="background:#10285c;color:#ffffff;padding:10px 18px;border-radius:999px;font-weight:800;font-size:13px;white-space:nowrap">Скачать чек-лист</a></div></div>' % (g, g, g))
            out += s[pos:i] + card; pos = i
        s = out + s[pos:]
        if [m.group(2) + m.group(4)[:3] for m in H.finditer(s)][:3] == ['1Нав', '2Чек', '3Мар'] and len(H.findall(s)) == 12: wr(p, s); print('ШАГ_ЧЕКЛИСТ_OK')
        else: bad.append('zagranpasport: вставка')

def bot():
    n = 0
    for dp, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in ('__pycache__', 'data')]
        for f in fs:
            if not f.endswith(('.py', '.json')): continue
            p = os.path.join(dp, f); s = rd(p); t = pairs(ru(s), PAIRS); r = os.path.relpath(p, ROOT)
            J2 = r'(\s*(?:"\s*\n\s*")?\s*)'
            t = re.sub('Ваша' + J2 + 'анкета' + J2 + 'будет' + J2 + 'подготовлена' + J2 + 'и' + J2 + 'загружена', r'Ваши\1документы\2будут\3подготовлены\4и\5загружены', t)
            t = pairs(t, [('سيتم إعداد استمارتكم ورفعها', 'سيتم إعداد مستنداتكم ورفعها')])
            if r == 'services/passport.py':
                pass
            if r == 'i18n.py':
                for a, b in (('Заполнить анкету', 'Заполнить заявление'), ('Fill in the form', 'Fill in the application'), ('املأ الاستمارة', 'املأ الطلب')):
                    for x, y in ((a, b), (esc(a), esc(b))): t = re.sub(r'(card\.passport\.link"\]?\s*[:=]\s*")' + re.escape(x) + '"', lambda m: m.group(1) + y + '"', t)
            if r != 'i18n.py' and f.endswith('.py'): t = notes(t)
            if r == 'i18n.py' and 'urgent-note-v1' not in t: t = t.rstrip() + BLOCK
            if t != s:
                if f.endswith('.py'): compile(t, p, 'exec')
                else: json.loads(t)
                wr(p, t); n += 1; print('ИЗМЕНЁН', r)
    print('ФАЙЛОВ', n)

def check():
    a, b = json.load(open(sys.argv[2], encoding='utf-8')), json.load(open(sys.argv[3], encoding='utf-8')); d = []
    def w(x, y, p=''):
        if type(x) is not type(y) or isinstance(x, dict) and set(x) != set(y) or isinstance(x, list) and len(x) != len(y): bad.append('структура %s %s' % (p, sorted(set(x) ^ set(y))[:6] if isinstance(x, dict) and isinstance(y, dict) else ''))
        elif isinstance(x, dict): [w(x[k], y[k], p + '.' + k) for k in x]
        elif isinstance(x, list): [w(i, j, p + '.' + str(n)) for n, (i, j) in enumerate(zip(x, y))]
        elif x != y: d.append(p); (isinstance(x, str) and re.search('анкет|form|استمار|5 час|5 hours|5 ساعات', x, re.I)) or bad.append('лишняя правка ' + p)
    w(a, b)
    f = f0 = next(x for x in b['flows'] if x['name'] == 'passport')
    if f['title'] != {'ru': 'Заявление на загранпаспорт', 'en': 'Passport application', 'ar': 'طلب جواز السفر'}: bad.append('название: %s' % f['title'])
    for f in b['flows']:
        q = f.get('steps', {}).get('speed_choice')
        if q: [bad.append('срочно %s %s' % (f['name'], l)) for l in NOTE if NOTE[l] not in q['prompt'][l]]
    for k in ('done.subtitle_urgent', 'done.subtitle_urgent_5h'):
        v = b['site'].get(k); [bad.append('срочно %s %s' % (k, l)) for l in NOTE if not v or NOTE[l] not in v[l]]
    if re.search('анкета', json.dumps(f0.get('closing', ''), ensure_ascii=False)): print('ЗАМЕТКА: в завершающем тексте осталась «анкета»')
    left = re.findall(r'[^"\\]{0,30}анкет\w* на (?:загран|паспорт)[^"\\]{0,20}', json.dumps(b, ensure_ascii=False), re.I); left and bad.append('осталось %s' % left[:3])
    print('ИЗМЕНЕНО_ТЕКСТОВ', len(d)); [print('  ', x) for x in d]
{'site': site, 'bot': bot, 'check': check}[MODE]()
for x in bad: print('СТОП', x)
print('RN_%s_%s' % (MODE.upper(), 'FAIL' if bad else 'OK'))
