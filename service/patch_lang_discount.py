#!/usr/bin/env python3
"""Скидка на второй язык карты не пропадает, если покупатель нажал «Оплатить» и не заплатил (метка lang-disc-v1).
Меняет только cards.py: какие языки предлагать и повторное использование неоплаченного заказа. Цены и проверка оплаты прежние."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'lang-disc-v1' in s: print('DISC_ALREADY'); raise SystemExit
def sub1(a, b, n):
    global s
    if s.count(a) != 1: print('PATCH_FAIL', n, s.count(a)); raise SystemExit
    s = s.replace(a, b)
sub1('''    have = {o["lang"] for o in _family(st, root) if o["status"] in ("paid", "pending")}
''', '''    have = {o["lang"] for o in paid}  # lang-disc-v1: неоплаченный заказ не прячет скидку
''', 'have')
sub1('''            token, inv = _new_order(st, slug, lang, price, root, now, ui, method, contact, utm)
            o = st["orders"][token]
''', '''            # lang-disc-v1: на тот же язык уже есть неоплаченный заказ с этой ценой, берём его, а не создаём второй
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
''', 'order')
open(p, 'w', encoding='utf-8').write(s); print('PATCH_OK')
