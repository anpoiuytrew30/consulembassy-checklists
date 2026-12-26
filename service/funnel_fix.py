#!/usr/bin/env python3
"""26.12.2026: правки сайта по итогам проверки воронки (метка funnel-v1).
Навигатор -> страница карты; EN/AR -> английские документы; анкета: цена, черновик; оферта, возврат, соглашение, политика.
Суммы и код оплаты не меняются. Идемпотентно, якорь не найден = MISS. Запуск: python3 -I funnel_fix.py <папка сайта>"""
import os, re, sys
W = sys.argv[1]; miss = 0
def rd(p): return open(os.path.join(W, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(W, p), 'w', encoding='utf-8').write(s)
def rx(s):  # пробелы и переносы в разметке любые
    s = s.replace('\u00a0', ' ').replace('&nbsp;', ' ')
    return r'(?:\s|&nbsp;)*'.join(re.escape(x) for x in re.split(r'\s+', s.strip()))
def edit(p, pairs):
    global miss
    if not os.path.exists(os.path.join(W, p)): print('MISS нет файла', p); miss += 1; return
    s = s0 = rd(p)
    for name, old, new, mark in pairs:
        if mark in s: print('already', p, name); continue
        s2, n = re.subn(old if name.startswith('re:') else rx(old), lambda m: new, s, flags=re.S)
        if n != 1: print('MISS', p, name, n); miss += 1; continue
        s = s2; print('done', p, name)
    if s != s0: wr(p, s)

# --- навигатор
for p, home in (('navigator/index.html', '/'), ('navigator/en/index.html', '/en/'), ('navigator/ar/index.html', '/ar/')):
    if not os.path.exists(os.path.join(W, p)): print('MISS нет файла', p); miss += 1; continue
    s = s0 = rd(p)
    a = 'link(cl(main),"nv-pl nv-pl--rc","")'; b = 'link(X.cl.replace("/checklists/","/r/")+main+"/","nv-pl nv-pl--rc","")'
    if b not in s:
        if s.count(a) != 1: print('MISS', p, 'карта', s.count(a)); miss += 1
        s = s.replace(a, b)
    if home != '/': s = s.replace('X={"home": "/",', 'X={"home": "%s",' % home)
    if ('X={"home": "%s",' % home) not in s: print('MISS', p, 'home'); miss += 1
    if s != s0: wr(p, s)
    print('ok', p)

# --- ссылки на документы на английских и арабских страницах
n = 0
for d, _, fs in os.walk(W):
    rel = os.path.relpath(d, W).replace(os.sep, '/').split('/')
    if not ({'en', 'ar'} & set(rel)) or {'new', 'new-home', 'legal'} & set(rel[:1]): continue
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(d, f); s = open(p, encoding='utf-8').read()
        t = re.sub(r'(href="(?:https://consulembassy\.ru)?/)(offer|terms|privacy|refund)\.html(?=["?#])(?!\?lang=ru)', r'\1\2-en.html', s)
        if t != s: open(p, 'w', encoding='utf-8').write(t); n += 1
print('LEGAL_EN страниц', n)

# --- загранпаспорт: честно про время
p = 'zagranpasport/index.html'; s = rd(p); new = '✓ По фото документов заполнять быстрее всего'
if new in s: print('already', p)
elif s.count('✓ Заполнение занимает 5–10 минут'): wr(p, s.replace('✓ Заполнение занимает 5–10 минут', new)); print('done', p)
else: print('MISS', p); miss += 1

# --- анкета
J = []
def j(name, old, new): J.append((name, old, new))
j('черновик: функции', '    function chooseService(flow) {\n', '''    /* funnel-v1: черновик живёт в sessionStorage, то есть только в этой вкладке и до её закрытия.
       Файлы в черновик не попадают: после обновления страницы их прикладывают заново. */
    var DRAFT_KEY = "ce_draft_v1";
    function saveDraft() {
        try {
            if (!state.flow || state.sending) { return; }
            if (!state.path.length) { return; }
            sessionStorage.setItem(DRAFT_KEY, JSON.stringify({ flow: state.flow.name, path: state.path, passed: state.passed }));
        } catch (e) {}
    }
    function dropDraft() { try { sessionStorage.removeItem(DRAFT_KEY); } catch (e) {} }
    function loadDraft(flow) {
        var draft = null;
        try { draft = JSON.parse(sessionStorage.getItem(DRAFT_KEY) || "null"); } catch (e) {}
        if (!draft || draft.flow !== flow.name || !Array.isArray(draft.path) || !draft.path.length) { return false; }
        // Проверяем, что ответы по-прежнему ложатся на текущие вопросы.
        state.path = draft.path;
        state.passed = Array.isArray(draft.passed) ? draft.passed : [];
        rebuild();
        var walked = state.trail.filter(function (t) { return t.kind === "answer"; });
        var fits = walked.length === draft.path.length &&
            walked.every(function (t, i) { return t.step === draft.path[i].step; });
        if (!fits) { state.path = []; state.passed = []; dropDraft(); return false; }
        state.passed = state.passed.filter(function (id) {
            var step = flow.steps[id];
            return step && step.kind !== UPLOAD;
        });
        return true;
    }
    var DRAFT_TXT = {
        ru: { kept: "Мы сохранили Ваши ответы. Если прикладывали файлы, приложите их ещё раз.", reset: "Начать заново" },
        en: { kept: "Your answers have been kept. If you attached files, please attach them again.", reset: "Start again" },
        ar: { kept: "احتفظنا بإجاباتكم. إذا أرفقتم ملفات فيرجى إرفاقها مرة أخرى.", reset: "البدء من جديد" }
    };
    function renderPriceLine() {
        var node = $("wizard-price");
        if (!node) {
            node = make("p", "field__hint");
            node.id = "wizard-price";
            el.wizardTitle.parentNode.insertBefore(node, el.wizardTitle.nextSibling);
        }
        var price = state.flow ? priceLines() : null;
        node.hidden = !price;
        if (!price) { return; }
        var open = (state.flow.pricing.surcharges || []).some(function (rule) {
            return rule.key !== "speed" && state.data[rule.key] === undefined;
        });
        var words = { ru: ["Стоимость: ", "от "], en: ["Price: ", "from "], ar: ["السعر: ", "من "] };
        var w = words[state.lang] || words.ru;
        node.textContent = w[0] + (open ? w[1] : "") + price.total;
    }
    function renderDraftNote() {
        var old = $("wizard-draft");
        if (old) { old.parentNode.removeChild(old); }
        if (!state.restored) { return; }
        var t = DRAFT_TXT[state.lang] || DRAFT_TXT.ru;
        var box = make("p", "field__hint", t.kept + " ");
        box.id = "wizard-draft";
        var reset = make("button", "", t.reset);
        reset.type = "button";
        reset.style.cssText = "background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer";
        reset.addEventListener("click", function () { dropDraft(); chooseService(state.flow); });
        box.appendChild(reset);
        el.stepHost.parentNode.insertBefore(box, el.stepHost);
    }

    function chooseService(flow) {
''')
j('черновик: запуск', '        el.wizardTitle.textContent = label(flow.title);\n        rebuild();\n        renderStep();\n',
  '        el.wizardTitle.textContent = label(flow.title);\n        state.restored = loadDraft(flow);\n        rebuild();\n        renderStep();\n')
j('черновик: сохранение', '        el.stepHost.innerHTML = "";\n        if (step === null) { renderReview(); return; }\n',
  '        el.stepHost.innerHTML = "";\n        saveDraft();\n        renderPriceLine();\n        renderDraftNote();\n        if (step === null) { renderReview(); return; }\n')
j('черновик: сброс', '        el.wizard.hidden = true;\n        el.done.hidden = false;\n', '        el.wizard.hidden = true;\n        el.done.hidden = false;\n        dropDraft();\n')
j('назад после загрузки', '        if (!last) { return; }\n        if (last.kind === "answer") {\n',
  '        if (!last) { return; }\n        // Ответы дальше текущего экрана (остались от черновика) при шаге назад не нужны.\n        state.path.length = state.trail.filter(function (t) { return t.kind === "answer"; }).length;\n        if (last.kind === "answer") {\n')
j('оценка шагов', '        var cond = next.cond;\n        var actual = data[cond.key];\n',
  '        var cond = next.cond;\n        var actual = data[cond.key];\n        // Пока способ не выбран, считаем по рекомендуемому: по фото документов.\n        if (actual === undefined && cond.key === "input_mode") { return { id: next.then, sure: false }; }\n')
j('цена до начала', '        wrap.appendChild(make("p", null, t.subtitle));\n',
  '        wrap.appendChild(make("p", null, t.subtitle));\n        if (flow.price) {\n            wrap.appendChild(make("p", null, ({ ru: "Стоимость: ", en: "Price: ", ar: "السعر: " }[state.lang] || "Стоимость: ") + label(flow.price)));\n        }\n')
j('документы по языку', '''        var privacyLink = '<a href="privacy.html">' + ui("consent.privacy_text") + '</a>';
        var offerLink = '<a href="offer.html">' + ui("consent.offer_text") + '</a>';
''', '''        var legal = state.lang === "ru" ? "" : "-en";
        var privacyLink = '<a href="privacy' + legal + '.html" target="_blank" rel="noopener">' + ui("consent.privacy_text") + '</a>';
        var offerLink = '<a href="offer' + legal + '.html" target="_blank" rel="noopener">' + ui("consent.offer_text") + '</a>';
''')
s = rd('anketa.js')
if 'funnel-v1' in s: print('already anketa.js')
else:
    bad = [(n_, s.count(o)) for n_, o, _ in J if s.count(o) != 1]
    if bad: print('MISS anketa.js', bad); miss += 1
    else:
        for _, o, w in J: s = s.replace(o, w)
        wr('anketa.js', s); print('done anketa.js')
s = rd('anketa.html')
if 'funnel-v1' in rd('anketa.js') and 'anketa.js?v=fn1' not in s:
    s, k = re.subn(r'anketa\.js\?v=[\w.-]+', 'anketa.js?v=fn1', s)
    if k != 1: print('MISS anketa.html', k); miss += 1
    else: wr('anketa.html', s); print('done anketa.html')

# --- документы
D = 'Редакция от 26 декабря 2026 года'; DE = 'Edition of 26 December 2026'
date = lambda: ('re:дата', r'Редакция от(?:\s|&nbsp;)*\d+(?:\s|&nbsp;)*\w+(?:\s|&nbsp;)*2026(?:\s|&nbsp;)*года', D, D)
date_en = lambda: ('re:date', r'Edition of \d+ \w+ 2026', DE, DE)
R = '&nbsp;₽'
edit('offer.html', [date(),
  ('перечень', '(«Проверка документов для визы в Россию»);</li>', '(«Проверка документов для визы в Россию»);</li>\n                <li>письменная проверка документов на загранпаспорт («Проверка документов на паспорт»);</li>', '(«Проверка документов на паспорт»)'),
  ('цена', '<li>проверка документов для визы в Россию (письменная проверка документов) — 1 499 ₽;</li>',
   '<li>проверка документов для визы в Россию (письменная проверка документов) — 1&nbsp;499&nbsp;₽;</li>\n                <li>проверка документов на загранпаспорт (письменная проверка документов) — 1&nbsp;499&nbsp;₽;</li>', 'проверка документов на загранпаспорт (письменная')])
edit('offer-en.html', [date_en(),
  ('перечень', '(“Review of your documents for a Russian visa”);</li>', '(“Review of your documents for a Russian visa”);</li>\n                <li>written review of documents for a Russian international passport (“Review of your documents for a passport”);</li>', '(“Review of your documents for a passport”)'),
  ('цена', '<li>review of your documents for a Russian visa (written review of documents): RUB 1,499;</li>',
   '<li>review of your documents for a Russian visa (written review of documents): RUB 1,499;</li>\n                <li>review of your documents for a Russian international passport (written review of documents): RUB 1,499;</li>', 'passport (written review of documents)')])
edit('refund.html', [date(),
  ('цены', '<li>постановка на консульский учёт — 450 ₽.</li>\n </ul>', '''<li>постановка на консульский учёт — 450&nbsp;₽;</li>
                <li>доверенность или согласие, только текст — 1&nbsp;500&nbsp;₽; доверенность в электронной форме с подачей через сайт МИД России — 3&nbsp;000&nbsp;₽;</li>
                <li>проверка документов для визы в Россию — 1&nbsp;499&nbsp;₽;</li>
                <li>проверка документов на загранпаспорт — 1&nbsp;499&nbsp;₽;</li>
                <li>личная консультация — от 5&nbsp;000 до 15&nbsp;000&nbsp;₽, точная стоимость называется до оплаты;</li>
                <li>маршрутная карта — 790&nbsp;₽, та же карта на втором языке — 395&nbsp;₽, на третьем — 237&nbsp;₽.</li>
            </ul>
            <p><strong>Маршрутные карты</strong> — цифровой материал, он передаётся сразу после оплаты. После предоставления доступа оплата не возвращается, кроме случаев, когда файл не открывается или повреждён: исполнитель бесплатно заменяет файл, а если заменить нельзя, возвращает оплату. Если оплата поступила, а доступ не предоставлен, она возвращается полностью. Подробные условия — в разделе&nbsp;16 <a href="/offer.html">оферты</a>. Стадии из раздела&nbsp;4 к маршрутным картам не применяются.</p>''', 'маршрутная карта — 790')])
edit('refund-en.html', [date_en(),
  ('цены', '<li>consular registration — RUB 450.</li>\n </ul>', '''<li>consular registration — RUB 450;</li>
                <li>power of attorney or consent, text only — RUB 1,500; power of attorney in electronic form submitted through the website of the Ministry of Foreign Affairs of Russia — RUB 3,000;</li>
                <li>review of your documents for a Russian visa — RUB 1,499;</li>
                <li>review of your documents for a Russian international passport — RUB 1,499;</li>
                <li>personal consultation — from RUB 5,000 to RUB 15,000, the exact price is named before payment;</li>
                <li>route card — RUB 790, the same card in a second language — RUB 395, in a third language — RUB 237.</li>
            </ul>
            <p><strong>Route cards</strong> are digital material delivered immediately after payment. Once access has been provided the payment is not refunded, except where the file does not open or is damaged: the Contractor replaces the file free of charge and, if it cannot be replaced, refunds the payment. If payment has been received but access has not been provided, it is refunded in full. The detailed terms are in section 16 of the <a href="/offer-en.html">offer</a>. The stages in section 4 do not apply to route cards.</p>''', 'route card — RUB 790')])
edit('terms.html', [date(),
  ('услуги', 'Через бота можно заказать пять платных услуг: подготовку', 'Через бота и&nbsp;сайт можно заказать платные услуги: подготовку', 'Через бота и&nbsp;сайт можно заказать платные услуги'),
  ('перечень', 'документов для постановки на консульский учёт — 450 ₽. Срок подготовки —', 'документов для постановки на&nbsp;консульский учёт — 450&nbsp;₽, а&nbsp;также доверенности и&nbsp;согласия, письменную проверку документов (для визы и&nbsp;на&nbsp;загранпаспорт), личную консультацию и&nbsp;маршрутные карты. Полный перечень и&nbsp;цены указаны в&nbsp;разделе&nbsp;7 оферты. Срок подготовки —', 'Полный перечень и&nbsp;цены указаны')])
edit('terms-en.html', [date_en(),
  ('услуги', 'Five paid services can be ordered through the Bot: preparation', 'Paid services can be ordered through the Bot and the Website: preparation', 'Paid services can be ordered through the Bot and the Website'),
  ('перечень', 'preparation of documents for consular registration — RUB 450. The preparation time', 'preparation of documents for consular registration — RUB 450, as well as powers of attorney and consents, a written review of documents (for a visa and for an international passport), a personal consultation and route cards. The full list and the prices are given in section 7 of the Offer. The preparation time', 'The full list and the prices are given in section 7')])
P1 = '''<p>Сайт использует счётчик веб-аналитики Яндекс&nbsp;Метрика (ООО&nbsp;«ЯНДЕКС», Россия). Он показывает, какие
                страницы читают, с&nbsp;каких площадок приходят посетители, какими устройствами и&nbsp;браузерами они пользуются
                и&nbsp;из&nbsp;какого они региона, а&nbsp;также клики по&nbsp;ссылкам и&nbsp;кнопкам. Для этого Метрика сохраняет в&nbsp;браузере
                файлы cookie. Запись действий на&nbsp;странице (Вебвизор) отключена. Цель&nbsp;— понимать, какие материалы полезны,
                и&nbsp;улучшать сайт. Google&nbsp;Analytics и&nbsp;рекламные пиксели не&nbsp;используются.</p>
            <p>Кроме того, сайт ведёт собственный учёт переходов: до&nbsp;30&nbsp;дней в&nbsp;браузере хранится отметка о&nbsp;том,
                с&nbsp;какой площадки пришёл посетитель (например, YouTube или Telegram). При отправке заявки или заказа эта отметка
                сохраняется вместе с&nbsp;ними. Имён, контактов и&nbsp;IP-адресов в&nbsp;этом учёте нет.</p>
            <p>Отказаться от&nbsp;Метрики можно, запретив файлы cookie в&nbsp;настройках браузера или включив блокировку счётчиков.
                Анкета и&nbsp;остальной сайт при этом продолжат работать.</p>'''
P1E = '''<p>The website uses the Yandex Metrica web analytics counter (YANDEX LLC, Russia). It shows which pages are read, which platforms visitors come from, which devices and browsers they use and which region they are in, as well as clicks on links and buttons. For this purpose Metrica stores cookies in the browser. Recording of actions on the page (Session Replay) is switched off. The purpose is to understand which materials are useful and to improve the website. Google Analytics and advertising pixels are not used.</p>
            <p>The website also keeps its own record of referrals: for up to 30 days the browser stores a mark showing which platform the visitor came from (for example, YouTube or Telegram). When a request or an order is sent, this mark is saved together with it. This record contains no names, contacts or IP addresses.</p>
            <p>You can opt out of Metrica by blocking cookies in the browser settings or by using a tracker blocker. The questionnaire and the rest of the website will continue to work.</p>'''
edit('privacy.html', [date(),
  ('re:аналитика', r'<p>Сайт не(?:\s|&nbsp;)*устанавливает собственные файлы cookie.*?</p>', P1, 'счётчик веб-аналитики Яндекс&nbsp;Метрика'),
  ('re:файлы', r'<p>Все файлы, из(?:\s|&nbsp;)*которых состоят страницы.*?</p>', '<p>Страницы сайта и&nbsp;анкеты хранятся на&nbsp;сервере в&nbsp;Москве. К&nbsp;сторонним серверам браузер обращается для загрузки счётчика Яндекс&nbsp;Метрики и&nbsp;шрифтов Google&nbsp;Fonts; при этом им&nbsp;становится известен IP-адрес посетителя, как и&nbsp;при открытии любого сайта. Содержимое анкеты им&nbsp;не&nbsp;передаётся.</p>', 'шрифтов Google&nbsp;Fonts'),
  ('черновик', 'и на сервер не уходят. Отправка происходит', 'и&nbsp;на&nbsp;сервер не&nbsp;уходят. Чтобы ответы не&nbsp;пропали при обновлении страницы, браузер хранит их&nbsp;до&nbsp;закрытия вкладки. Отправка происходит', 'до&nbsp;закрытия вкладки'),
  ('re:будущее', r'<p>Если в(?:\s|&nbsp;)*будущем на(?:\s|&nbsp;)*сайте появится счётчик.*?</p>', '<p>Если на&nbsp;сайте появятся другие технологии сбора данных, настоящая Политика будет дополнена до&nbsp;начала их&nbsp;использования.</p>', 'появятся другие технологии сбора')])
edit('privacy-en.html', [date_en(),
  ('re:аналитика', r'<p>The website does not set its own cookies.*?</p>', P1E, 'uses the Yandex Metrica web analytics counter'),
  ('re:файлы', r'<p>All the files that make up the pages.*?</p>', '<p>The pages of the website and the questionnaires are stored on a server in Moscow. The browser contacts third-party servers to load the Yandex Metrica counter and Google Fonts; they learn the visitor\'s IP address, as happens when any website is opened. The content of the questionnaire is not passed to them.</p>', 'counter and Google Fonts'),
  ('черновик', 'and do not go to the server. Sending happens', 'and do not go to the server. So that the answers are not lost when the page is refreshed, the browser keeps them until the tab is closed. Sending happens', 'until the tab is closed'),
  ('re:будущее', r'<p>If in future an analytics counter.*?</p>', '<p>If other data collection technologies appear on the website, this Policy will be supplemented before they are used.</p>', 'If other data collection technologies appear')])
print('FUNNEL_SITE_OK' if not miss else 'FUNNEL_SITE_FAIL MISS=%d' % miss)
