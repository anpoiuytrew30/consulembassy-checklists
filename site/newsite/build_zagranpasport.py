# Страница «Загранпаспорт» (RU) из готовой страницы «Виза»: python3 build_zagranpasport.py <корень newlive> 
import sys, re, os
from bs4 import BeautifulSoup
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'preview/newlive'
HERE = os.path.dirname(os.path.abspath(__file__))
ANIM = open(os.path.join(HERE, 'passport_anim.html'), encoding='utf-8').read()
html = open(f'{ROOT}/visa/index.html', encoding='utf-8').read()
BUR = '#7b1e2e'
MODE = os.environ.get('HERO', 'photo')
def frag(s): return BeautifulSoup(s, 'html.parser')
def nsty(tag, **kw): pass
def setstyle(tag, old, new):
    st = tag.get('style', ''); tag['style'] = st.replace(old, new)

TILE = 'background:#ffffff;color:#10285c;border-radius:24px;padding:24px;display:flex;flex-direction:column;gap:10px'
SOON = 'background:#ffffff;color:#10285c;border:2px dashed #c9a85c;border-radius:24px;padding:24px;display:flex;flex-direction:column;gap:10px'
def tile(n, title, desc, bullets, left, btn, soon=False, free=False, hl=False):
    b = ''.join(f'<span style="font-size:14px;line-height:1.4;color:#4a5675">✓ {x}</span>' for x in bullets)
    if soon:
        return (f'<a href="https://t.me/Consul3_bot?start=wait_passport_ru" style="display:contents;color:inherit;text-decoration:none"><div style="{SOON}">'
                f'<span class="hand" style="font-size:54px;line-height:1;color:#c9a85c">{n}</span><h3 style="font-size:22px;font-weight:800">{title}</h3>'
                f'<p style="font-size:15px;line-height:1.5;color:#4a5675">{desc}</p>'
                f'<div style="margin-top:auto;display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span style="background:#5c1a28;color:#ffffff;padding:5px 14px;border-radius:999px;font-size:13px;font-weight:700">Скоро</span></div></div></a>')
    pill = (f'<span style="font-size:14px;font-weight:800;color:#1b4388">{left}</span>' if free else
            f'<span style="white-space:nowrap;background:#3fcf7a;color:#0a3b20;padding:5px 12px;border-radius:999px;font-size:13px;font-weight:800">{left}</span>')
    bt = ('background:#c9a85c;color:#10285c' if hl else 'background:#10285c;color:#ffffff')
    return (f'<div style="{TILE}"><span class="hand" style="font-size:54px;line-height:1;color:#c9a85c">{n}</span>'
            f'<h3 style="font-size:22px;font-weight:800">{title}</h3><p style="font-size:15px;line-height:1.5;color:#4a5675">{desc}</p>'
            f'<div style="display:flex;flex-direction:column;gap:4px">{b}</div>'
            f'<div style="margin-top:auto;padding-top:14px;border-top:2px solid #c9a85c;display:flex;justify-content:space-between;align-items:center;gap:10px">{pill}'
            f'<a href="{btn[1]}" style="{bt};padding:10px 18px;border-radius:999px;font-weight:800;font-size:13px;white-space:nowrap">{btn[0]}</a></div></div>')

A = 'https://consulembassy.ru/anketa.html?service='
STEPS = ''.join([
 tile(1, 'Навигатор', 'Ответьте на 4 вопроса, и мы определим Ваш случай и подскажем, какая маршрутная карта Вам подойдёт', ['Займёт меньше минуты', 'Без регистрации'], 'Бесплатно, онлайн', ('Пройти навигатор', '/navigator/zagranpasport/')),
 tile(2, 'Маршрутная карта', 'Пошаговый PDF с образцами: куда идти и что нести. Отдельные карты по возрастам', ['Пошаговый маршрут', 'Образцы и типичные ошибки'], '790 ₽, PDF', ('Выбрать карту', '/r/cards/#cards-passport')),
 tile(3, 'Заявление о выдаче загранпаспорта', 'Заполним заявление так, что к нему невозможно будет придраться', ['Заполнение занимает 5–10 минут', 'Документы готовы в течение суток', 'Срочно за 5 часов, цена в 2 раза выше'], '900 ₽, онлайн', ('Заполнить заявление', A + 'passport')),
 tile(4, 'Проверка готовности паспорта', 'Узнаем, на какой стадии готовности находится Ваш загранпаспорт', ['Запрос в уполномоченный орган', 'Результат в течение суток'], '450 ₽, онлайн', ('Проверить готовность', A + 'passport_status')),
 tile(5, 'Проверка документов на паспорт', 'Вы на 100% будете готовы к подаче документов на загранпаспорт', ['Подробные ответы по Вашему комплекту', 'Срочно за 5 часов, цена в 2 раза выше'], '1 499 ₽, онлайн', ('Проверить', A + 'passport_check'), hl=True),
])
def CL_TILE(t, sub, href, soon=False):
    if soon:
        return (f'<a href="https://t.me/Consul3_bot?start=wait_passport_ru" style="background:#ffffff;border:2px dashed #c9a85c;border-radius:20px;padding:18px 22px;display:flex;flex-direction:column;gap:6px">'
                f'<h3 style="font-size:17px;line-height:1.25;font-weight:800">{t}</h3><span style="margin-top:auto;padding-top:10px;font-size:13px;font-weight:800;color:#5c1a28">Скоро</span></a>')
    return (f'<a href="{href}" style="background:#ffffff;border-radius:20px;padding:18px 22px;display:flex;flex-direction:column;gap:6px">'
            f'<h3 style="font-size:17px;line-height:1.25;font-weight:800">{t}</h3><span style="margin-top:auto;padding-top:10px;border-top:2px solid #c9a85c;font-size:13px;font-weight:800;color:#1b4388">{sub}</span></a>')
CLS = (CL_TILE('Загранпаспорт ребёнку до 14 лет', 'Бесплатно, PDF', '/checklists/zagranpasport-deti-do14/') + CL_TILE('Загранпаспорт подростку 14–17 лет', 'Бесплатно, PDF', '/checklists/zagranpasport-deti-14-18/') + CL_TILE('Загранпаспорт за границей, от 18 лет', 'Бесплатно, PDF', '/checklists/zagranpasport-vzroslyj/'))
def card_tile(t, price, href, soon=False):
    if soon:
        return (f'<a href="https://t.me/Consul3_bot?start=wait_passport_ru" style="background:#ffffff;border:2px dashed #c9a85c;border-radius:20px;padding:16px 18px;display:flex;gap:14px;align-items:center;min-height:99px">'
                f'<div style="display:flex;flex-direction:column;gap:6px;align-self:stretch;min-width:0"><h3 style="font-size:16px;line-height:1.25;font-weight:800">{t}</h3><span style="margin-top:auto;align-self:flex-start;background:#5c1a28;color:#ffffff;padding:5px 14px;border-radius:999px;font-size:13px;font-weight:700">Скоро</span></div></a>')
    return (f'<a href="{href}" style="background:#ffffff;border-radius:20px;padding:16px 18px;display:flex;gap:14px;align-items:center;min-height:99px">'
            f'<div style="display:flex;flex-direction:column;gap:6px;align-self:stretch;min-width:0"><h3 style="font-size:16px;line-height:1.25;font-weight:800">{t}</h3><span style="margin-top:auto;align-self:flex-start;background:#3fcf7a;color:#0a3b20;padding:5px 14px;border-radius:999px;font-size:14px;font-weight:800">{price}</span></div></a>')
CARDS = card_tile('Загранпаспорт ребёнку до 14 лет', '790 ₽, PDF, 24 стр.', '/r/zagranpasport-deti-do14/') + card_tile('Загранпаспорт подростку 14–17 лет', '790 ₽, PDF, 24 стр.', '/r/zagranpasport-deti-14-18/') + card_tile('Загранпаспорт за границей, взрослый (от 18 лет)', '790 ₽, PDF, 17 стр.', '/r/zagranpasport-vzroslyj/')
def faq(i, q, a):
    return (f'<details{" open" if i==0 else ""} style="background:#ffffff;border-radius:20px;padding:20px 26px"><summary style="cursor:pointer;font-size:18px;font-weight:800;display:flex;justify-content:space-between;gap:16px">{q}'
            f'<span class="pm" style="color:#c9a85c;font-size:22px;line-height:1">＋</span></summary><p style="margin-top:12px;font-size:15px;line-height:1.55;color:#4a5675">{a}</p></details>')
FAQ = ''.join(faq(i, q, a) for i, (q, a) in enumerate([
 ('Чем отличается паспорт на 10 лет от паспорта на 5 лет?', 'Паспорт на 10 лет биометрический, с электронным носителем информации (чипом); паспорт на 5 лет старого образца, без чипа. Порядок оформления каждого установлен отдельным приказом МИД России: № 01 и № 02 от 09.01.2025'),
 ('Что входит в проверку документов на паспорт?', 'Мы смотрим комплект, который Вы собираетесь подать, находим, чего не хватает и что не подойдёт, и подробно отвечаем, как исправить это до визита в консульство. Стоимость 1 499 ₽'),
 ('Когда будет готов ответ?', 'В течение суток после оплаты. Если нужно срочно, ответим за 5 часов, это в 2 раза дороже. Срочные заявки принимаем в будни, пн–пт, с 8:00 до 22:00 по Москве'),
 ('Можно ли оформить паспорт ребёнку или подростку?', 'Да. Для детей до 14 лет и подростков 14–17 лет набор документов отличается. Для каждого возраста у нас есть бесплатный чек-лист и маршрутная карта, а проверка документов принимает такие заявки сразу'),
 ('Где оформить: на сайте или в Telegram?', 'Где Вам удобнее: услуги, цены и документы одинаковые. В Telegram оформление идёт через бота'),
 ('Не нашли свой случай?', 'Напишите консулу, он подскажет, с какого шага начать'),
]))

def convert(block, mobile):
    c = block.find('div', recursive=False).find_all(recursive=False)
    # --- 0: hero
    hero = c[0]
    setstyle(hero, '#10285c', '#3a0d18')
    for d in hero.find_all('div', recursive=False):
        s = d.get('style', '')
        if 'url(/assets/img/54647cec' in s:
            if MODE == 'photo':
                d['style'] = 'position:absolute;inset:0;background:url(/assets/img/passport-consul.jpg) ' + ('62% center/cover no-repeat;order:2' if mobile else 'center/cover no-repeat')
            else:
                d['style'] = 'position:absolute;inset:0;background:radial-gradient(ellipse at 78% 48%,#8e2238 0%,#5c1426 46%,#2a0912 100%)'
        elif 'backdrop-filter' in s:
            if MODE == 'photo':
                d['style'] = (('position:absolute;left:0;top:0;bottom:0;width:100%;backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);background:linear-gradient(180deg,rgba(50,8,20,0.86) 0%,rgba(70,12,28,0.7) 60%,rgba(70,12,28,0.5) 100%);order:4') if mobile else
                              'position:absolute;left:0;top:0;bottom:0;width:600px;backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);background:linear-gradient(90deg,rgba(50,8,20,0.82) 0%,rgba(70,12,28,0.66) 55%,rgba(90,16,34,0.3) 100%);-webkit-mask-image:linear-gradient(90deg,#000 62%,transparent 100%);mask-image:linear-gradient(90deg,#000 62%,transparent 100%)')
            else:
                d['style'] = 'position:absolute;left:0;top:0;bottom:0;width:780px;background:linear-gradient(90deg,rgba(30,4,10,0.55) 0%,rgba(30,4,10,0.25) 60%,transparent 100%)'
        elif 'border-radius: 999px' in s and 'padding: 4px' in s:
            setstyle(d, '#1b4388', '#8a1f33')
    for a in hero.find_all('a'):
        if a.get('hreflang'):
            h = a['href']; a['href'] = h.replace('/en/visa/', '/en/').replace('/ar/visa/', '/ar/').replace('/visa/', '/zagranpasport/')
            if a.get_text() == 'RU' and a.get('style'): a['style'] = a['style'].replace('#10285c', '#5c1426')
    for sp in hero.find_all('span', class_='hand'):
        if 'Для иностранцев' in sp.get_text():
            sp.string = 'Для россиян за границей'; setstyle(sp, '#5a9be8', '#a8324a')
    for t in hero.find_all(style=True):
        t['style'] = t['style'].replace('#1b4388', '#8a1f33')
    h1 = hero.find('h1'); h1.clear(); h1.append(BeautifulSoup('Загранпаспорт<br>за границей', 'html.parser'))
    setstyle(h1, 'width: 343px; height: 141px', 'width: 520px')
    for d in hero.find_all('div', recursive=False):
        if MODE == 'photo' and d.find('img') and 'box-shadow' in d.get('style', ''):
            im = d.find('img'); im['src'] = '/assets/img/passport-compare.jpg'; im['alt'] = 'Загранпаспорт на 5 лет и биометрический загранпаспорт на 10 лет'
            if not mobile:
                d.decompose()
                SH = 'filter:drop-shadow(0 14px 22px rgba(15,2,6,.6))'
                LBL = lambda big, small, al: ('<div style="text-align:%s"><div class="hand" style="font-size:46px;line-height:1;color:#e3c27a;text-shadow:0 2px 12px rgba(20,2,8,.7)">%s</div><div style="margin-top:4px;font-size:15px;font-weight:800;line-height:1.25;color:#ffffff;text-shadow:0 2px 10px rgba(20,2,8,.8)">%s</div></div>' % (al, big, small))
                hero.append(frag('<div style="position:absolute;right:22px;top:104px;width:192px;z-index:3;display:flex;flex-direction:column;gap:12px">' + LBL('10 лет', 'Биометрический загранпаспорт', 'right') + '<img src="/assets/img/passport-10-cut.png" alt="Биометрический загранпаспорт на 10 лет" style="display:block;width:100%;height:auto;transform:rotate(5deg);' + SH + '"></div>'))
                hero.append(frag('<div style="position:absolute;left:72px;bottom:44px;width:192px;z-index:3;display:flex;flex-direction:column;gap:12px">' + LBL('5 лет', 'Загранпаспорт старого образца', 'left') + '<img src="/assets/img/passport-5-cut.png" alt="Загранпаспорт старого образца на 5 лет" style="display:block;width:100%;height:auto;transform:rotate(-3deg);' + SH + '"></div>'))
            break
        if d.find('img') and 'box-shadow' in d.get('style', ''):
            wrap = frag('<div style="position:%s;%swidth:%s;height:%s;z-index:2;margin:%s;pointer-events:none;order:11"><style>.pp{background:none!important}.pp .gl{opacity:.6}%s</style>%s</div>' % (
                *(('relative', '', '100%', '350px', '0') if mobile else ('absolute', 'right:8px;top:80px;', '560px', '500px', '0')), ('.pp{transform:scale(.74);transform-origin:50%% 0}' if mobile else ''), ANIM))
            d.replace_with(wrap)
            break
    # --- 1: intro (убрать глобус)
    intro = c[1]
    for svg in intro.find_all('svg'):
        p = svg.parent
        if p is not None and 'z-index:1' in p.get('style', '') and ('height:190px' in p.get('style', '') or 'height:250px' in p.get('style', '')):
            p.decompose(); break
    h2 = intro.find('h2'); h2.string = 'Здесь Вы поймёте, как оформить загранпаспорт за границей и что подготовить'
    p = intro.find('p'); p.clear()
    p.append(BeautifulSoup('Расскажем, как подать документы в консульство, чем отличается паспорт на 10 лет от паспорта на 5 лет и что чаще всего вызывает вопросы. Предлагаем начать с <a href="/navigator/zagranpasport/" style="font-weight:800;color:#1b4388;text-decoration:underline;text-decoration-color:#c9a85c;text-decoration-thickness:2px;text-underline-offset:3px">бесплатного навигатора</a>, а дальше выбрать удобный для Вас путь', 'html.parser'))
    for a in intro.find_all('a'):
        if a.get_text().strip().startswith('Открыть') and 'навигатор' in a.get_text().lower():
            a['href'] = '/navigator/zagranpasport/'; a.string = 'Открыть бесплатный навигатор →'
    # --- 2: шаги
    st = c[2]; setstyle(st, '#2f8f5b', '#1b4388')
    grid = st.find_all('div', recursive=False)[1]; grid.clear(); grid.append(frag(STEPS))
    for b in st.find_all('div', recursive=False):
        for a in b.find_all('a'):
            if 'Написать' in a.get_text():
                pass
    # --- 3: чек-листы
    cl = c[3]; setstyle(cl, '#2f8f5b', '#1b4388')
    cl.find('p').string = 'Без регистрации. Распечатайте и пройдите перед визитом в консульство'
    cg = cl.find_all('div', recursive=False)[1]; cg.clear(); cg.append(frag(CLS))
    for a in cl.find_all('a'):
        if 'Все чек-листы' in a.get_text(): a['href'] = '/checklists/'
    # --- 4: карты
    mp = c[4]
    p0 = mp.find_all('p')
    p0[0].string = 'Три карты по возрастам: до 14 лет, 14–17 лет и от 18 лет. В каждой пошаговый путь до паспорта на руках, документы, образцы «верно / неверно» и типичные ошибки. PDF'
    li = ''.join('<span style="font-size:14px;line-height:1.4;color:#ffffff">✓ %s</span>' % x for x in ['Куда идти и что нести: шаги от решения до получения паспорта', 'Список документов: что требуется и что часто не подходит', 'Образцы «верно / неверно» с пометками, что проверить', 'Типичные ошибки и причины отказа в приёме документов', 'Приказы МИД и пункты, на которые опирается карта'])
    blk = BeautifulSoup('<div style="display:flex;flex-direction:column;gap:5px">%s</div><p style="font-size:15px;font-weight:800;color:#ffffff">Меньше, чем две чашки кофе, и Вы знаете весь путь до загранпаспорта без лишних поездок в консульство</p>' % li, 'html.parser')
    p0[1].insert_after(blk)
    mg = mp.find_all('div', recursive=False)[1]; mg.clear(); mg.append(frag(CARDS))
    for a_ in mp.find_all('a'):
        if a_.get_text().strip().startswith('Все карты'): a_['href'] = '/r/cards/#cards-passport'
    for im in mp.find_all('img'):
        im.decompose()
    if mobile:
        for d in mp.find_all('div'):
            if 'position:relative;height:235px' in d.get('style', ''):
                d['style'] = 'min-width:0;width:100%;max-width:440px;align-self:center'
                d.clear(); d.append(frag('<img src="/assets/img/passport-card-fan.png" alt="Маршрутная карта: загранпаспорт за границей, взрослый" style="display:block;width:100%;height:auto">'))
    if not mobile:
        mp['style'] = mp.get('style', '') + ';position:relative'
        mp.append(frag('<div style="position:absolute;right:48px;top:28px;width:500px;z-index:2;display:flex;flex-direction:column;align-items:center;gap:8px"><img src="/assets/img/passport-card-fan.png" alt="Маршрутная карта: загранпаспорт за границей, взрослый" style="display:block;width:100%;height:auto"><div style="display:flex;align-items:center;gap:14px"><span style="background:#3fcf7a;color:#0a3b20;padding:8px 18px;border-radius:999px;font-size:18px;font-weight:800">790 ₽, PDF, 17 стр.</span><span style="color:#ffffff;font-size:14px;line-height:1.35;max-width:230px">Весь путь до паспорта и все подводные камни в одном файле</span></div></div>'))
    for q in mp.find_all('p'):
        if 'Карты для всех типов виз' in q.get_text():
            q.clear(); q.append(BeautifulSoup('Маршрутные карты по всем видам загранпаспортов собраны в разделе <a href="/r/cards/#cards-passport" style="font-weight:800;text-decoration:underline;color:#ffffff">«Все карты»</a>', 'html.parser'))
    # --- 5: статьи/видео
    ar = c[5]; setstyle(ar, '#2f8f5b', '#1b4388')
    arts = ar.find_all('a', href=re.compile(r'^/blog/ru/'))
    new = [('/blog/ru/zagranpasport-vzglyad-iznutri.html', 'Загранпаспорт истёк за границей', 'Что делать, если срок паспорта вышел, а Вы далеко от дома'),
           ('/blog/ru/otkaz-v-prieme-dokumentov-na-zagranpasport.html', 'Отказали в приёме документов', 'Почему консульство не принимает документы на паспорт и что с этим делать')]
    for a, (hr, t, d) in zip(arts, new):
        a['href'] = hr; a.find('h3').string = t; a.find('p').string = d
    for d in ar.find_all('div', recursive=False)[1].find_all('div', recursive=False):
        if 'Полное видео по визам' in d.get_text():
            vs = d['style']
            va = frag('<a href="https://youtube.com/shorts/daSUgWcltfk" target="_blank" rel="noopener" style="%s;text-decoration:none;color:inherit"><span class="hand" style="font-size:24px;color:#8a6a24">видео</span><h3 style="font-size:19px;line-height:1.25;font-weight:800">Видео про загранпаспорт</h3><p style="font-size:14px;line-height:1.5;color:#4a5675">Загранпаспорт просрочен, а Вы за границей? Что проверить до визита в консульство</p><div style="margin-top:auto;padding-top:6px"><span style="background:#10285c;color:#ffffff;padding:5px 14px;border-radius:999px;font-size:13px;font-weight:700">Смотреть</span></div></a>' % vs)
            d.replace_with(va)
    # --- 6: FAQ
    fq = c[6]; fg = fq.find_all('div', recursive=False)[0]; fg.clear(); fg.append(frag(FAQ))

soup = BeautifulSoup(html, 'html.parser')
for cls, mob in (('dsk', False), ('mob', True)):
    convert(soup.find('div', class_=cls), mob)
# на телефоне длинная кнопка в шапке закрывала переключатель языка
for a_ in soup.find('div', class_='mob').find_all('a'):
    if 'box-shadow' in a_.get('style', '') and 'Написать команде консула' in a_.get_text():
        a_['aria-label'] = 'Написать команде консула'; a_.string = '✍️ Написать'
        break
out = str(soup)
out = out.replace('Виза в Россию: путь по шагам | Консул-бот', 'Загранпаспорт за границей: путь по шагам | Консул-бот')
out = out.replace('/en/visa/', '/en/').replace('/ar/visa/', '/ar/')
out = out.replace('href="/#passport"', 'href="/zagranpasport/"').replace('href="#passport"', 'href="/zagranpasport/"').replace('href="#passport-m"', 'href="/zagranpasport/"')
out = re.sub(r'(href="https://consulembassy\.ru)/visa/', r'\1/zagranpasport/', out)
out = out.replace('<meta name="robots" content="noindex,nofollow">', '')
os.makedirs(f'{ROOT}/zagranpasport', exist_ok=True)
open(f'{ROOT}/zagranpasport/index.html', 'w', encoding='utf-8').write(out)
print('OK', len(out))
