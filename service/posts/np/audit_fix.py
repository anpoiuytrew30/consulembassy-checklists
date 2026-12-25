#!/usr/bin/env python3
"""Правки по аудиту 26.12.2026. Идемпотентно: каждая замена либо делается, либо уже сделана, иначе MISS (без изменений).
Запуск: python3 -I audit_fix.py <корень сайта> [--seo]   --seo: только теги для поиска и карта сайта (после выхода статьи).
Платёжный код и файлы бота не трогает."""
import os, re, sys, html, hashlib
W = sys.argv[1]; SEO_ONLY = '--seo' in sys.argv
HOST = 'https://consulembassy.ru'
E = html.escape
stat = {'done': 0, 'already': 0, 'miss': []}
rd = lambda p: open(os.path.join(W, p), encoding='utf-8').read()
def wr(p, s):
    fp = os.path.join(W, p); tmp = fp + '.tmp-af'
    open(tmp, 'w', encoding='utf-8').write(s); os.chmod(tmp, os.stat(fp).st_mode & 0o777); os.replace(tmp, fp)
def rep(p, pairs):
    if not os.path.exists(os.path.join(W, p)): stat['miss'].append(p + ' (нет файла)'); return
    s0 = s = rd(p)
    for a, b in pairs:
        if a in s and not (a in b and b in s): s = s.replace(a, b); stat['done'] += 1
        elif b and b in s: stat['already'] += 1
        elif not b and a not in s: stat['already'] += 1
        else: stat['miss'].append('%s: %s' % (p, a[:60]))
    if s != s0: wr(p, s)

REL = {'ru': 'viza-dlya-blizkogo-rodstvennika-grazhdanina-rossii', 'en': 'russian-visa-for-close-relative-of-russian-citizen'}
REF = {'ru': 'viza-v-rossiyu-otkaz-v-prieme-dokumentov', 'en': 'visa-refused-or-documents-not-accepted'}
READ = {'ru': 'kak-chitat-rossiyskuyu-vizu', 'en': 'how-to-read-russian-visa-fields-explained'}
PAS = {'ru': 'zagranpasport-vzglyad-iznutri', 'en': 'passport-expired-abroad-inside-view'}
PREF = {'ru': 'otkaz-v-prieme-dokumentov-na-zagranpasport', 'en': 'passport-application-refused-what-to-do'}
KU = [{'ru': 'konsulskiy-uchet-chem-ne-pomozhet', 'en': 'consular-registration-what-it-wont-do'}, {'ru': 'konsulskiy-uchet-kak-podat-pravilno', 'en': 'consular-registration-how-to-apply'},
      {'ru': 'konsulskiy-uchet-vzglyad-iznutri', 'en': 'consular-registration-inside-view'}, {'ru': 'uvedomlenie-o-vnzh-i-vtorom-grazhdanstve', 'en': 'notify-russia-second-citizenship-or-residence-permit'}]
B = lambda l, d: 'blog/%s/%s.html' % (l, d['ru' if l == 'ru' else 'en'])

def articles():
    rep(B('ru', REL), [
        ('(п. 2.4 Методического пособия КД МИД по визам)', '(подп. 4 ч. 1 ст. 25 и ст. 25.6 Федерального закона № 114-ФЗ)'),
        ('это не причина для отказа (п. 6.1.2).', 'это не причина для отказа.'),
        ('с возможностью продления в МВД по месту прописки приглашающего родственника ещё на 1 год', 'с возможностью продления в МВД ещё на срок до 1 года (по месту, где на миграционный учёт поставлен сам иностранец)'),
        ('поэтому МИД берёт паузу на проверку, и срочно такую визу не сделаешь.', 'поэтому МИД берёт паузу на проверку. Рассчитывать на срочное оформление не стоит: это редкое исключение.')])
    rep(B('en', REL), [
        ('(para. 2.4 of the Methodological Manual of the MFA Consular Department on visas)', '(Art. 25, part 1, subpara. 4 and Art. 25.6 of Federal Law No. 114-FZ)'),
        ('this is not a ground for refusal (para. 6.1.2).', 'this is not a ground for refusal.'),
        ('with the possibility of an extension by the MVD at the place of registration of the inviting relative for another 1 year', 'with the possibility of an extension by the MVD for up to 1 more year (at the place where the foreigner is registered for migration purposes)'),
        ('so the MFA takes time to verify it, and such a visa cannot be issued urgently.', 'so the MFA takes time to verify it. Do not count on urgent processing: it is a rare exception.')])
    rep(B('ar', REL), [
        ('(البند 2.4 من الدليل المنهجي لإدارة الشؤون القنصلية في وزارة الخارجية الروسية بشأن التأشيرات)', '(البند الفرعي 4 من الجزء 1 من المادة 25، والمادة 25.6 من القانون الاتحادي رقم 114-ФЗ)'.replace('-ФЗ', '')),
        ('وهذا ليس سبباً للرفض (البند 6.1.2).', 'وهذا ليس سبباً للرفض.'),
        ('مع إمكانية تمديدها من وزارة الداخلية في مكان تسجيل القريب الداعي سنة أخرى', 'مع إمكانية تمديدها من وزارة الداخلية لمدة تصل إلى سنة أخرى (في المكان الذي سُجّل فيه الأجنبي نفسه لدى سلطات الهجرة)'),
        ('ولذلك تأخذ وزارة الخارجية وقتاً للتحقق، ولا يمكن إصدار هذه التأشيرة بشكل عاجل.', 'ولذلك تأخذ وزارة الخارجية وقتاً للتحقق. فلا تعوّل على الإصدار العاجل: إنه استثناء نادر.')])
    rep(B('ru', REF), [('(п. 2.1 Методического пособия КД МИД по визам)', '(ст. 25 Федерального закона № 114-ФЗ)'),
                       ('(п. 2.4 Методического пособия)', '(подп. 4 ч. 1 ст. 25 и ст. 25.6 Федерального закона № 114-ФЗ)')])
    rep(B('en', REF), [('(clause 2.1 of the MFA Consular Department’s Methodological Manual on visas)', '(Art. 25 of Federal Law No. 114-FZ)'),
                       ('(clause 2.4 of the Methodological Manual)', '(Art. 25, part 1, subpara. 4 and Art. 25.6 of Federal Law No. 114-FZ)')])
    rep(B('ar', REF), [('(البند 2.1 من الدليل المنهجي لإدارة الشؤون القنصلية في وزارة الخارجية الروسية بشأن التأشيرات)', '(المادة 25 من القانون الاتحادي رقم 114)'),
                       ('(البند 2.4 من الدليل المنهجي)', '(البند الفرعي 4 من الجزء 1 من المادة 25، والمادة 25.6 من القانون الاتحادي رقم 114)')])
    rep(B('ru', READ), [('Билет вам не продадут, а ваше нахождение в этих городах незаконно.', 'Ездить по России этот список не запрещает (ст. 11 Федерального закона № 115-ФЗ), кроме территорий, куда нужен специальный пропуск. Но чтобы не было лишних вопросов, назовите все города заранее, в приглашении и анкете.')])
    rep(B('en', READ), [('You will not be sold a ticket, and your stay in those cities is unlawful.', 'This list does not forbid you to travel around Russia (Art. 11 of Federal Law No. 115-FZ), except for areas that require a special permit. But to avoid unnecessary questions, name all the cities in advance, in the invitation and in the application form.'),
                        ('The cities you may visit are also listed here.', 'The cities you plan to visit are also listed here.')])
    rep(B('ar', READ), [('لن تُباع لك تذكرة، وإقامتك في تلك المدن مخالفة للقانون.', 'هذه القائمة لا تمنعك من التنقل داخل روسيا (المادة 11 من القانون الاتحادي رقم 115)، باستثناء المناطق التي تتطلب تصريحاً خاصاً. ولكن تجنباً للأسئلة اذكر جميع المدن مسبقاً في الدعوة وفي الاستمارة.'),
                        ('وهنا أيضاً المدن المسموح بزيارتها.', 'وهنا أيضاً المدن التي تنوي زيارتها.')])
    rep(B('ru', PAS), [('согласования и печать уже на месте, в консульстве; ориентировочно 2–4 месяца, тоже в зависимости от почты.', 'печатает его само консульство, но только после согласования из Москвы; ориентировочно 2–4 месяца, тоже в зависимости от почты.')])
    rep(B('en', PAS), [('the approvals and printing are done on the spot, at the consulate; roughly 2–4 months, also depending on the mail.', 'the consulate prints it itself, but only after approval from Moscow; roughly 2–4 months, also depending on the mail.')])
    rep(B('ar', PAS), [('الموافقات والطباعة في عين المكان، في القنصلية؛ نحو 2–4 أشهر أيضًا بحسب البريد.', 'تطبعه القنصلية بنفسها، ولكن بعد الموافقة من موسكو فقط؛ نحو 2–4 أشهر أيضًا بحسب البريد.')])

T = {'ru': dict(cd='Пройдите по пунктам перед подачей и проверьте себя', cf='Бесплатно, PDF', cb='Скачать', ce='Скачать PDF →', md='Подробный гид с нюансами и образцами', mf='от 790 ₽, PDF', mb='Выбрать карту', me='от 790 ₽, PDF →',
                pas='Загранпаспорт за границей, от 18 лет', ku='Консульский учёт и уведомление о втором гражданстве или ВНЖ', rel='Виза родственнику гражданина РФ'),
     'en': dict(cd='Go through the items before you apply and check yourself', cf='Free, PDF', cb='Download', ce='Download PDF →', md='A detailed guide with nuances and samples', mf='from 790 ₽, PDF', mb='Choose a map', me='from 790 ₽, PDF →',
                pas='Russian passport abroad, 18 and over', ku='Consular registration and notice of a second citizenship or residence permit'),
     'ar': dict(cd='اطّلع على البنود قبل التقديم وتحقق من نفسك', cf='مجاناً، PDF', cb='تحميل', ce='تحميل PDF ←', md='دليل مفصّل مع التفاصيل الدقيقة والنماذج', mf='من 790 ₽، PDF', mb='اختيار خريطة', me='من 790 ₽، PDF ←',
                pas='جواز السفر الروسي في الخارج، من 18 عاماً', ku='التسجيل القنصلي والإخطار بجنسية ثانية أو إقامة')}
def soon_to_live(p, l, kind, href, title):
    """kind: cl (чек-лист) или map (маршрутная карта). Меняет карточку внизу и строку сбоку."""
    t = T[l]
    s0 = s = rd(p)
    if 'href="%s"' % href in s and 'start=wait_%s_' % kind not in s: stat['already'] += 1; return
    c = 'dc--n' if kind == 'cl' else 'dc--w'; d, f, b, e = (t['cd'], t['cf'], t['cb'], t['ce']) if kind == 'cl' else (t['md'], t['mf'], t['mb'], t['me'])
    pr = ' class="pr"' if kind == 'map' else ''
    s, n1 = re.subn(r'(<div class="dc %s"><span class="dc__l">[^<]*</span>)<span class="dc__t">[^<]*</span><span class="dc__s">[^<]*</span><span class="dc__f"><b[^>]*>[^<]*</b><a href="https://t\.me/Consul3_bot\?start=wait_%s_[^"]*">[^<]*</a></span>' % (c, kind),
                    lambda m: m.group(1) + '<span class="dc__t">%s</span><span class="dc__s">%s</span><span class="dc__f"><b%s>%s</b><a href="%s">%s</a></span>' % (title, d, pr, f, href, b), s)
    k = 'f' if kind == 'cl' else 'p'
    s, n2 = re.subn(r'<a class="sd sd--%s" href="https://t\.me/Consul3_bot\?start=wait_%s_[^"]*">(<span class="sd__i">.</span><span>[^<]*<br>)<em[^>]*>[^<]*</em>' % (k, kind),
                    lambda m: '<a class="sd sd--%s" href="%s">%s<em%s>%s</em>' % (k, href, m.group(1), pr, e), s)
    if n1 == 1 and n2 == 1: wr(p, s); stat['done'] += 1
    else: stat['miss'].append('%s: %s %d/%d' % (p, kind, n1, n2))
def links():
    for l in ('ru', 'en', 'ar'):
        q = '' if l == 'ru' else l + '/'
        for d in (PAS, PREF):
            soon_to_live(B(l, d), l, 'cl', '/checklists/%szagranpasport-vzroslyj/' % q, T[l]['pas']); soon_to_live(B(l, d), l, 'map', '/r/%szagranpasport-vzroslyj/' % q, T[l]['pas'])
        for d in KU: soon_to_live(B(l, d), l, 'cl', '/checklists/%skonsulskiy-uchet/' % q, T[l]['ku'])
        rep(B(l, REL), [('href="/checklists/%s">' % q, 'href="/checklists/%sviza-rodstvenniku/">' % q)] if '<a class="sd sd--f" href="/checklists/%s">' % q in rd(B(l, REL)) else [])
        inv = {'ru': 'priglashenie-pravilno-i-nepravilno', 'en': 'russian-visa-invitation-right-and-wrong'}
        p = B(l, inv)
        if os.path.exists(os.path.join(W, p)):
            s = rd(p); n = re.sub(r'(<a class="sd sd--f" href=")[^"]*(")', r'\g<1>/checklists/%spriglashenie/\2' % q, s)
            n = re.sub(r'(<div class="dc dc--n">.*?<a href=")[^"]*(")', r'\g<1>/checklists/%spriglashenie/\2' % q, n, count=1, flags=re.S)
            if n != s: wr(p, n); stat['done'] += 1

VY = {'вы': 'Вы', 'вас': 'Вас', 'вам': 'Вам', 'вами': 'Вами'}
def capital_vy():
    """Обращение «Вы/Ваш» с заглавной: только видимый текст русских статей и ленты."""
    d = os.path.join(W, 'blog/ru'); n = 0
    for f in sorted(os.listdir(d)):
        if not f.endswith('.html'): continue
        s = rd('blog/ru/' + f)
        parts = re.split(r'(<script.*?</script>|<style.*?</style>|<[^>]+>)', s, flags=re.S)
        for i in range(0, len(parts), 2):
            parts[i], k = re.subn(r'\b(вы|вас|вам|вами|ваш(?:а|е|и|его|ей|ему|им|их|у|ими|ем)?)\b', lambda m: m.group(1)[0].upper() + m.group(1)[1:], parts[i]); n += k
        t = ''.join(parts)
        if t != s: wr('blog/ru/' + f, t)
    print('VY_OK', n)

def site_texts():
    R1 = ('к ней невозможно будет придраться', 'к ней не было вопросов у консульства')
    ru = [('анкету так, что к ней невозможно будет придраться', 'анкету так, чтобы у консульства не было к ней вопросов'), ('Вы на 100% будете готовы к подаче документов на визу', 'Вы будете готовы к подаче документов на визу')]
    rep('index.html', ru); rep('visa/index.html', ru)
    rep('zagranpasport/index.html', [('заявление так, что к нему невозможно будет придраться', 'заявление так, чтобы у консульства не было к нему вопросов'), ('Вы на 100% будете готовы к подаче документов на загранпаспорт', 'Вы будете готовы к подаче документов на загранпаспорт')])
    en = [('so that no one can find fault with it', 'so that the consulate has no questions about it'), ('You will be 100% ready to submit your visa documents', 'You will be ready to submit your visa documents')]
    rep('en/index.html', en); rep('en/visa/index.html', en)
    ar = [('بحيث لا يمكن الاعتراض عليها', 'بحيث لا تُثار لدى القنصلية أسئلة حولها'), ('ستكونون جاهزين تمامًا لتقديم مستندات التأشيرة', 'ستكونون جاهزين لتقديم مستندات التأشيرة')]
    rep('ar/index.html', ar + [('بينما نُعدّ قائمة التحقق والخريطة، ابدؤوا بالمجاني:', 'وابدؤوا أيضًا بالمجاني:')]); rep('ar/visa/index.html', ar)
    rep('about/index.html', [('Мы готовим документы так, что их точно примут в консульстве', 'Мы готовим документы так, как их проверяет само консульство')])
    rep('about/en/index.html', [('We prepare documents so that the consulate will certainly accept them', 'We prepare documents the way the consulate itself checks them')])
    rep('about/ar/index.html', [('نُعدّ المستندات بحيث تقبلها القنصلية بالتأكيد', 'نُعدّ المستندات بالطريقة التي تفحصها بها القنصلية نفسها')])
    # кнопка в шапке «Визы» на телефоне закрывала переключатель языка: короткая подпись, как на странице паспорта
    for p, a, b in (('visa/index.html', 'Написать команде консула', 'Написать'), ('en/visa/index.html', 'Write to the consul’s team', 'Write to us'), ('ar/visa/index.html', 'اكتبوا لفريق القنصل', 'راسلونا')):
        s = rd(p); i = s.find('<div class="mob')
        if i < 0: stat['miss'].append(p + ': mob'); continue
        n, k = re.subn(r'(<a [^>]*white-space:nowrap[^>]*>\s*✍[^<\w]*)' + re.escape(a), lambda m: m.group(1) + b, s[i:], count=1)
        if k: wr(p, s[:i] + n); stat['done'] += 1
        elif re.search(r'✍[^<\w]*' + re.escape(b) + '<', s[i:]): stat['already'] += 1
        else: stat['miss'].append(p + ': кнопка шапки')

def anketa():
    p = 'anketa.html'
    if os.path.exists(os.path.join(W, p)):
        s0 = s = rd(p)
        def fx(m):
            v, t = m.group(1), m.group(0)
            if v == 'ru': return t
            for i in set(re.findall(r'\bid="([^"]+)"', t)):
                if i.endswith('-' + v): continue
                t = t.replace('id="%s"' % i, 'id="%s-%s"' % (i, v)).replace('url(#%s)' % i, 'url(#%s-%s)' % (i, v)).replace('href="#%s"' % i, 'href="#%s-%s"' % (i, v))
            return t
        s = re.sub(r'<footer class="sfoot" data-v="(\w\w)">.*?</footer>', fx, s, flags=re.S)
        if s != s0: wr(p, s); print('ANKETA_ICONS_OK')
    n = 0
    for f in pages():
        s = rd(f); l = lang_of(f)
        def add(m):
            u = m.group(1)
            if 'lang=' in u: return m.group(0)
            return 'href="%s%slang=%s"' % (u, '&amp;' if '?' in u else '?', l)
        t = re.sub(r'href="((?:https://consulembassy\.ru)?/?anketa\.html(?:\?[^"#]*)?)"', add, s)
        t = re.sub(r'href="/blog/(ru|en|ar)/([a-z0-9-]+)/"', lambda m: 'href="/blog/%s/%s.html"' % m.groups() if os.path.exists(os.path.join(W, 'blog/%s/%s.html' % m.groups())) else m.group(0), t)
        if t != s: wr(f, t); n += 1
    print('LINKS_LANG_OK', n)

CSS = {'assets/pages.css': '\n/* audit-2612 */#ce-sticky{display:none!important}@media(max-width:900px){.buy{grid-template-columns:minmax(0,1fr)!important}.buy__vis{min-width:0;overflow:hidden}.buyvis{left:50%;margin-left:-220px}.buy .cl-box{min-width:0}}@media(max-width:480px){.buyvis{transform:scale(.68);height:290px;margin-bottom:-10px}}\n',
       'blog/new.css': '\n/* audit-2612 */#ce-sticky{display:none!important}\n', 'blog/list.css': '\n/* audit-2612 */#ce-sticky{display:none!important}\n'}
SJ = ('assets/site.js', 'blog/site.js')
def bar_off():
    """Жёлтая плашка «запускаемся и тестируем оплату» убрана (решение Александра 26.12.2026)."""
    a = "var K='ce_launch_bar_v1';"; ver = {}
    for p in SJ:
        if not os.path.exists(os.path.join(W, p)): stat['miss'].append(p); continue
        s = rd(p)
        if a + 'return;' in s: stat['already'] += 1
        elif s.count(a) == 1: wr(p, s.replace(a, a + 'return;')); stat['done'] += 1
        else: stat['miss'].append(p + ': плашка')
        ver[p] = hashlib.md5(open(os.path.join(W, p), 'rb').read()).hexdigest()[:8]
    n = 0
    for f in pages(all_=True):
        s = rd(f); t = s
        for p, v in ver.items():
            t = re.sub(r'(src="%s\?v=)[0-9a-zA-Z]+' % (re.escape('/assets/site.js') if p.startswith('assets') else re.escape('../site.js')), r'\g<1>' + v, t)
        if t != s: wr(f, t); n += 1
    print('BAR_OFF', ver, 'pages', n)

def css():
    for p, add in CSS.items():
        if not os.path.exists(os.path.join(W, p)): stat['miss'].append(p); continue
        s = rd(p)
        if 'audit-2612' in s: continue
        wr(p, s.rstrip() + add)
    ver = {os.path.basename(p): hashlib.md5(open(os.path.join(W, p), 'rb').read()).hexdigest()[:8] for p in CSS if os.path.exists(os.path.join(W, p))}
    n = 0
    for f in pages(all_=True):
        s = rd(f); t = s
        for b, v in ver.items(): t = re.sub(r'(/%s\?v=)[0-9a-zA-Z]+' % re.escape(b), r'\g<1>' + v, t)
        if t != s: wr(f, t); n += 1
    print('CSS_OK', ver, 'pages', n)

SKIP = ('new/', 'new-home/', 'moderate/', 'cards/', 'backup', 'poa/', 'images/')
def pages(all_=False):
    out = []
    for r in ('.', 'blog/ru', 'blog/en', 'blog/ar'):
        d = os.path.join(W, r)
        if os.path.isdir(d): out += [os.path.normpath(os.path.join(r, f)) for f in os.listdir(d) if f.endswith('.html')]
    for r in ('en', 'ar', 'visa', 'about', 'navigator', 'proverka', 'proverka-pasporta', 'status-pasporta', 'reviews', 'support', 'zagranpasport', 'checklists', 'r') + (('cards', 'moderate') if all_ else ()):
        for dp, _, fs in os.walk(os.path.join(W, r)): out += [os.path.relpath(os.path.join(dp, f), W) for f in fs if f.endswith('.html')]
    return sorted(set(out))
def lang_of(f):
    m = re.search(r'(?:^|/)(en|ar)/', f); return m.group(1) if m else 'ru'
def url_of(f): return HOST + '/' + (f[:-10] if f.endswith('index.html') else f)
def alts(f, s):
    """Три языковые версии страницы: {язык: файл}; только существующие."""
    l = lang_of(f); r = {}
    if f.startswith('blog/'):
        m = re.search(r'<div class="lang">(.*?)</div>', s, re.S)
        if m:
            for k, x in re.findall(r'href="\.\./(ru|en|ar)/([^"]+)"', m.group(1)): r[k] = 'blog/%s/%s' % (k, x)
    else:
        b = re.sub(r'(^|/)(en|ar)/', r'\1', f, count=1)
        for k in ('ru', 'en', 'ar'):
            c = [b] if k == 'ru' else [k + '/' + b] + ([b.split('/', 1)[0] + '/' + k + '/' + b.split('/', 1)[1]] if '/' in b else [])
            for x in c:
                if os.path.exists(os.path.join(W, x)): r[k] = x; break
    r[l] = f
    return {k: v for k, v in r.items() if os.path.exists(os.path.join(W, v))}
DESC = {'index.html': 'Консульские услуги онлайн для россиян за рубежом и иностранцев: визы в Россию, загранпаспорт, доверенности, консульский учёт. Чек-листы, маршрутные карты и проверка документов.',
        'en/index.html': 'Online consular services for Russians abroad and foreigners: visas to Russia, passports, powers of attorney, consular registration. Checklists, route maps and document checks.',
        'ar/index.html': 'خدمات قنصلية عبر الإنترنت للروس في الخارج وللأجانب: التأشيرات إلى روسيا وجواز السفر والتوكيلات والتسجيل القنصلي. قوائم تحقق وخرائط مسار ومراجعة المستندات.',
        'visa/index.html': 'Как получить визу в Россию по шагам: навигатор по типу визы, бесплатный чек-лист, проверка приглашения, маршрутная карта, анкета и проверка документов до подачи.',
        'en/visa/index.html': 'How to get a Russian visa step by step: visa type navigator, free checklist, invitation check, route map, application form and document check before you apply.',
        'ar/visa/index.html': 'كيف تحصلون على تأشيرة روسيا خطوة بخطوة: مرشد لنوع التأشيرة وقائمة تحقق مجانية والتحقق من الدعوة وخريطة المسار والاستمارة ومراجعة المستندات.',
        'zagranpasport/index.html': 'Загранпаспорт за границей по шагам: какой паспорт выбрать, бесплатный чек-лист, маршрутная карта, заявление и проверка документов до визита в консульство.'}
def seo():
    n = 0; urls = []
    for f in pages():
        s = rd(f)
        if re.search(r'http-equiv="refresh"|name="robots"[^>]*noindex', s) or f in ('anketa.html',) or '/' not in f and f != 'index.html': continue
        t = re.sub(r'<!--seo-->.*?<!--/seo-->', '', s, flags=re.S)
        if '</head>' not in t: continue
        urls.append(f)
        a = alts(f, t); u = url_of(f); h = t[:t.find('</head>')]
        ti = html.unescape((re.search(r'<title>(.*?)</title>', h, re.S) or [0, ''])[1]).strip()
        dm = re.search(r'<meta name="description" content="([^"]*)"', h); de = html.unescape(dm.group(1)) if dm else DESC.get(f, '')
        o = ''
        if not dm and de: o += '<meta name="description" content="%s">' % E(de)
        if 'rel="canonical"' not in h: o += '<link rel="canonical" href="%s">' % u
        if len(a) > 1 and '<link rel="alternate" hreflang' not in h:
            o += ''.join('<link rel="alternate" hreflang="%s" href="%s">' % (k, url_of(a[k])) for k in ('ru', 'en', 'ar') if k in a)
            if 'ru' in a: o += '<link rel="alternate" hreflang="x-default" href="%s">' % url_of(a['ru'])
        if 'property="og:' not in h:
            im = HOST + '/assets/img/og-default.jpg'
            m = re.search(r'<img class="cover" src="\.\./([^"]+)"', t)
            if m: im = HOST + '/blog/' + m.group(1)
            o += ''.join('<meta property="og:%s" content="%s">' % (k, E(v)) for k, v in (('type', 'article' if m else 'website'), ('site_name', 'Consulembassy'), ('title', ti), ('description', de), ('url', u), ('image', im), ('locale', {'ru': 'ru_RU', 'en': 'en_US', 'ar': 'ar_AR'}[lang_of(f)])) if v)
            o += '<meta name="twitter:card" content="summary_large_image">'
        t = t.replace('</head>', '<!--seo-->' + o + '<!--/seo--></head>', 1)
        if t != s: wr(f, t); n += 1
    sp = 'sitemap.xml'; k = 0
    if os.path.exists(os.path.join(W, sp)):
        s = rd(sp); have = set(re.findall(r'<loc>([^<]+)</loc>', s)); add = ''
        for f in urls:
            if url_of(f) not in have: add += '  <url><loc>%s</loc></url>\n' % url_of(f); k += 1
        if add and s.count('</urlset>') == 1: wr(sp, s.replace('</urlset>', add + '</urlset>'))
    print('SEO_OK pages', len(urls), 'changed', n, 'sitemap +%d' % k)
if __name__ == '__main__':
    if not SEO_ONLY:
        articles(); links(); site_texts(); anketa(); css(); bar_off(); capital_vy()
        q = os.path.join(W, 'blog/publish_post.py')
        if os.path.exists(q): os.chmod(q, 0o600)
    seo()
    print('FIX done=%d already=%d miss=%d' % (stat['done'], stat['already'], len(stat['miss'])))
    for m in stat['miss']: print('MISS', m)
    print('AUDIT_FIX_OK' if not stat['miss'] else 'AUDIT_FIX_PARTIAL')
