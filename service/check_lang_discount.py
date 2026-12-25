"""Проверка на копии модуля, в отдельной временной папке. Настоящие заказы не читает и не меняет."""
import importlib.util, os, sys, tempfile, pathlib
sp = importlib.util.spec_from_file_location('cards_t', sys.argv[1]); c = importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
d = tempfile.mkdtemp(); f = pathlib.Path(d) / 'cards' / 'files'; f.mkdir(parents=True)
c._state['catalog'] = {'x': {'ready': True, 'title': {'ru': 'X', 'en': 'X', 'ar': 'X'}}}
for l in ('ru', 'en', 'ar'): (f / ('x.%s.pdf' % l)).write_bytes(b'%PDF')
c._payment_url = lambda *a, **k: 'url'
ck = []; inv = lambda t: c._load(d)['orders'][t]['inv']
s, a = c.create_order(d, {'slug': 'x', 'lang': 'ru'}); ck.append(('первая 790', s == 200 and c._load(d)['orders'][a['token']]['price'] == 790))
ck.append(('до оплаты скидок нет', c._offers(c._load(d), a['token'], c.time.time()) == []))
c.mark_paid(d, inv(a['token']), '790.00')
of = lambda: [(x['lang'], x['price']) for x in c.order_view(d, a['token'])[1]['offers']]
ck.append(('две скидки 395', of() == [('en', 395), ('ar', 395)]))
s, b = c.create_order(d, {'parent': a['token'], 'lang': 'en'}); i1 = inv(b['token'])
ck.append(('после неоплаты скидка на месте', of() == [('en', 395), ('ar', 395)]))
s, b2 = c.create_order(d, {'parent': a['token'], 'lang': 'en', 'method': 'intl'})
ck.append(('второй заказ не создан', b2['token'] == b['token'] and inv(b['token']) != i1))
r = c.mark_paid(d, i1, '395.00'); ck.append(('оплата по старой ссылке засчитана', r and r['ok']))
ck.append(('третий язык 237', of() == [('ar', 237)]))
s, g = c.create_order(d, {'parent': a['token'], 'lang': 'ar'}); r = c.mark_paid(d, inv(g['token']), '1.00')
ck.append(('неверная сумма отклонена', r['ok'] is False and c.file_path(d, g['token']) is None))
s, h = c.create_order(d, {'parent': a['token'], 'lang': 'en'}); ck.append(('оплаченный язык второй раз не продаём', s == 400))
bad = [n for n, ok in ck if not ok]
print('DISC_CHECK_FAIL ' + '; '.join(bad) if bad else 'DISC_CHECK_OK %d' % len(ck))
