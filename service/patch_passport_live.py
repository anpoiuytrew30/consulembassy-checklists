#!/usr/bin/env python3
"""Главная (RU/EN/AR): вместо «Скоро» у чек-листа и маршрутной карты по паспортам живые ссылки;
в русском меню «Загранпаспорт» ведёт на страницу /zagranpasport/. Идемпотентно.
Запуск: python3 -I patch_passport_live.py <корень сайта> [--metrika]
--metrika: вставить счётчик Метрики (взят с главной) в новые страницы zagranpasport и navigator/zagranpasport."""
import os, re, sys

WEB = sys.argv[1] if len(sys.argv) > 1 else '/var/www/consulembassy'
ANCH = re.compile(r'<a href="https://t\.me/Consul3_bot\?start=wait_passport_(?:ru|en|ar)" style="display:contents;color:inherit;text-decoration:none">(.*?)</a>', re.S)
SOON = re.compile(r'<span style="background:#5c1a28;color:#ffffff;padding:5px 14px;border-radius:999px;font-size:13px;font-weight:700">[^<]*</span>')
fails = 0


def patch_home(rel):
    global fails
    p = os.path.join(WEB, rel)
    if not os.path.exists(p):
        print('SKIP_NO_FILE', rel); return
    t = open(p, encoding='utf-8').read()
    ms = list(ANCH.finditer(t))
    if not ms:
        print('HOME_ALREADY', rel)
        new = t
    else:
        if len(ms) != 4:
            print('HOME_FAIL', rel, 'anchors', len(ms)); fails += 1; return
        out, pos = [], 0
        for i, m in enumerate(ms):
            href = '/checklists/' if i % 2 == 0 else '/r/cards/'
            inner = SOON.sub('', m.group(1)).replace('border:2px dashed #c9a85c', 'border:2px solid #c9a85c')
            out.append(t[pos:m.start()])
            out.append('<a href="%s" style="display:contents;color:inherit;text-decoration:none">%s</a>' % (href, inner))
            pos = m.end()
        out.append(t[pos:])
        new = ''.join(out)
        print('HOME_OK', rel, 'anchors 4, Скоро убрано')
    if rel == 'index.html':
        n0 = new
        new = new.replace('пока готовим чек-лист и карту, начните с бесплатного:', 'а ещё начните с бесплатного:')
        for a in ('href="#passport"', 'href="#passport-m"', 'href="/#passport"'):
            new = new.replace(a, 'href="/zagranpasport/"')
        print('MENU_OK' if new != n0 else 'MENU_ALREADY', rel)
    if new != t:
        open(p, 'w', encoding='utf-8').write(new)


def patch_menu(rel):
    p = os.path.join(WEB, rel)
    if not os.path.exists(p):
        print('SKIP_NO_FILE', rel); return
    t = open(p, encoding='utf-8').read()
    new = t.replace('href="/#passport"', 'href="/zagranpasport/"').replace('href="/#passport-m"', 'href="/zagranpasport/"')
    if new != t:
        open(p, 'w', encoding='utf-8').write(new); print('MENU_OK', rel)
    else:
        print('MENU_ALREADY', rel)


def add_metrika():
    src = open(os.path.join(WEB, 'index.html'), encoding='utf-8').read()
    i = src.find('mc.yandex.ru/metrika/tag.js'); j = src.find('mc.yandex.ru/watch')
    if i < 0 or j < 0:
        print('METRIKA_NOT_FOUND'); return
    a = src.rfind('<script', 0, i); b = src.find('</script>', i) + 9
    c = src.rfind('<noscript', 0, j); d = src.find('</noscript>', j) + 11
    snip = '\n' + src[a:b] + '\n' + src[c:d] + '\n'
    for rel in ('zagranpasport/index.html', 'navigator/zagranpasport/index.html'):
        p = os.path.join(WEB, rel)
        if not os.path.exists(p):
            continue
        t = open(p, encoding='utf-8').read()
        if 'mc.yandex.ru' in t or t.count('</body>') != 1:
            print('METRIKA_ALREADY_OR_SKIP', rel); continue
        open(p, 'w', encoding='utf-8').write(t.replace('</body>', snip + '</body>')); print('METRIKA_OK', rel)


# шаг 5 «Проверка документов на паспорт»: новая услуга, 1 499 ₽ (решение Александра 26.12.2026)
STEP5 = re.compile(r'<a href="https://consulembassy\.ru/anketa\.html\?service=situation_check".*?</a>', re.S)
STEP5_TXT = {
    'index.html': ('Проверка документов на паспорт', '450 ₽, онлайн', '1&nbsp;499&nbsp;₽, онлайн'),
    'en/index.html': ('Passport document check', '450 RUB / $5, online', '1,499 RUB / $17, online'),
    'ar/index.html': ('فحص مستندات جواز السفر', '450 ₽ / 5 $، عبر الإنترنت', '1499 ₽ / 17 $، عبر الإنترنت'),
}


def patch_step5(rel):
    global fails
    p = os.path.join(WEB, rel)
    if not os.path.exists(p):
        return
    t = open(p, encoding='utf-8').read()
    title, old, price = STEP5_TXT[rel]
    done = []

    def fix(m):
        block = m.group(0)
        if title not in block or block.count(old) != 1:
            return block
        done.append(1)
        return block.replace('service=situation_check', 'service=passport_check').replace(old, price)

    new = STEP5.sub(fix, t)
    if len(done) == 2:
        open(p, 'w', encoding='utf-8').write(new); print('PRICE_OK', rel, '1499')
    elif not done and 'service=passport_check' in t:
        print('PRICE_ALREADY', rel)
    else:
        print('PRICE_FAIL', rel, 'blocks', len(done)); fails += 1


for rel in ('index.html', 'en/index.html', 'ar/index.html'):
    patch_home(rel)
    patch_step5(rel)
patch_menu('visa/index.html')
if '--metrika' in sys.argv:
    add_metrika()
print('PATCH_DONE' if not fails else 'PATCH_FAILS %d' % fails)
