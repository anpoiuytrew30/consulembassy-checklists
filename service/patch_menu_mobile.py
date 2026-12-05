#!/usr/bin/env python3
"""Меню на телефонах (метка mnav-v1): на экранах до 1080 px меню главной скрывалось целиком. Добавляем полосу со ссылками
под шапкой (прокручивается пальцем), пункты «Отзывы» и «Сообщить о проблеме», стили в конец styles.css.
Переменные: INDEX, CSS. Печатает MOBILE_MENU_OK или MOBILE_MENU_FAIL <причина>. Идемпотентен."""
import os, re
ip, cp = os.environ["INDEX"], os.environ["CSS"]
t = open(ip, encoding="utf-8").read()
c = open(cp, encoding="utf-8").read()
if 'class="mnav"' in t and "mnav-v1" in c:
    print("MOBILE_MENU_OK already"); raise SystemExit
def fail(m):
    print("MOBILE_MENU_FAIL " + m); raise SystemExit
if 'class="mnav"' in t:
    fail("полоса уже есть, стилей нет")
# 1. пункты меню: после «Маршрутные карты»
m = re.findall(r'\n([ ]*)(<a href="/r/cards/" data-nvlink="rc">[^\n]*</a>)\n', t)
if len(m) != 1:
    fail("якорь rc найден %d раз" % len(m))
ind, anchor = m[0]
if 'data-nvlink="rv"' not in t:
    t = t.replace(ind + anchor + "\n", ind + anchor + "\n" + ind + '<a href="/reviews/" data-nvlink="rv">Отзывы</a>\n'
                  + ind + '<a href="/support/" data-nvlink="sp">Сообщить о проблеме</a>\n', 1)
if t.count("nvlink.js?v=nl2") != 1:
    fail("версия nvlink.js: %d" % t.count("nvlink.js?v=nl2"))
t = t.replace("nvlink.js?v=nl2", "nvlink.js?v=nl3", 1)
# 2. полоса: ссылки берём из существующего меню
nv = re.findall(r'<nav class="nav"[^>]*>(.*?)</nav>', t, re.S)
if len(nv) != 1:
    fail("меню nav найдено %d раз" % len(nv))
links = re.findall(r'<a [^>]*>.*?</a>', nv[0], re.S)
if len(links) < 4:
    fail("в меню мало ссылок: %d" % len(links))
mn = '<nav class="mnav" aria-label="Menu">' + "".join(links) + '</nav>\n'
mm = list(re.finditer(r'<main\b', t))
if len(mm) != 1:
    fail("<main найден %d раз" % len(mm))
t = t[:mm[0].start()] + mn + t[mm[0].start():]
vs = re.findall(r'styles\.css\?v=\w+', t)
if len(vs) != 1:
    fail("версия styles.css найдена %d раз" % len(vs))
t = t.replace(vs[0], "styles.css?v=mn1", 1)
# 3. стили
css = """
/* mnav-v1: меню на телефонах и в режиме «версия для компьютера» */
.mnav{display:none}
@media (max-width:1080px){
 .mnav{display:flex;gap:8px;overflow-x:auto;padding:10px 16px;background:#fff;border-bottom:1px solid #e3e6ee;white-space:nowrap;-webkit-overflow-scrolling:touch;scrollbar-width:none}
 .mnav::-webkit-scrollbar{display:none}
 .mnav a{flex:0 0 auto;padding:9px 15px;border:1px solid #d9dde8;border-radius:999px;font-size:14.5px;line-height:1.2;color:#16265a;text-decoration:none;background:#fff}
 .mnav a:active{background:#eef1f8}
}
@media (max-width:700px){.site-nav{flex-wrap:wrap;row-gap:6px}}
"""
open(ip, "w", encoding="utf-8").write(t)
open(cp, "w", encoding="utf-8").write(c.rstrip("\n") + "\n" + css)
print("MOBILE_MENU_OK %d ссылок" % len(links))
