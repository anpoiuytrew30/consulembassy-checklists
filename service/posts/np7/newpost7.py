#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Выход одной статьи (только RU) в новом виде сайта. Шаблон берётся с живой страницы той же темы.
Запуск: python3 -I newpost7.py <slug> <корень сайта>. Идемпотентно. Ничего не удаляет."""
import os, re, sys, html, shutil
SLUG, SITE = sys.argv[1], sys.argv[2]
PKG = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(s, quote=False)
MONTHS = ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, s):
    if os.path.exists(p) and not os.path.exists(p + ".bak-np7"): shutil.copy2(p, p + ".bak-np7")
    open(p, "w", encoding="utf-8").write(s)
def sub1(s, pat, new, label):
    m = list(re.finditer(pat, s, re.S))
    if len(m) != 1: raise SystemExit("NP7_FAIL anchor %s x%d" % (label, len(m)))
    return s[:m[0].start()] + new(m[0]) + s[m[0].end():]
def parse(slug):
    head, body = rd(f"{PKG}/src/{slug}.md").split("\n---\n", 1)
    return dict(l.split(": ", 1) for l in head.splitlines()), body
def inline(s):
    out = ""
    for p in re.split(r"(\[[^\]]+\]\([^)]+\))", s):
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", p)
        out += f'<a href="{html.escape(m.group(2))}">{E(m.group(1))}</a>' if m else E(p)
    return out
def render(body):
    out, toc, ul = [], [], []
    def flush():
        if ul: out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in ul) + "</ul>"); ul.clear()
    for ln in body.splitlines():
        if ln.startswith("- "): ul.append(ln[2:]); continue
        flush()
        n = re.match(r"(\d+)\. (.*)", ln)
        if n:
            if n.group(1) == "1": out.append("<ol></ol>")
            out[-1] = out[-1][:-5] + f"<li>{inline(n.group(2))}</li></ol>"; continue
        if ln.startswith("> "):
            out.append(f'<blockquote style="margin:16px 0;padding:12px 18px;border-left:4px solid #1b4388;background:#eef1f7"><p style="margin:0">{inline(ln[2:])}</p></blockquote>'); continue
        if not ln.strip(): continue
        if ln.startswith("## "):
            toc.append(ln[3:]); out.append(f'<h2 id="s{len(toc)}"><span class="num">{len(toc)}.</span> {E(ln[3:])}</h2>')
        else: out.append(f"<p>{inline(ln)}</p>")
    flush()
    return "\n      " + "\n      ".join(out) + "\n      ", toc
fm, body = parse(SLUG)
y, mo, d = fm["date"].split("-")
tpl, title, desc = fm["template"], fm["title"], fm["description"]
tp = f"{SITE}/blog/ru/{tpl}.html"
s = re.sub(r"<!--seo-->.*?<!--/seo-->", "", rd(tp), flags=re.S)
bh, toc = render(body)
cover = f"{SLUG}.png"
s = sub1(s, r"<title>.*?</title>", lambda m: f"<title>{E(title)} — Consul-Bot</title>", "title")
s = sub1(s, r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{html.escape(desc)}">', "desc")
s = sub1(s, r'<div class="lang">.*?</div>', lambda m: f'<div class="lang"><a class="on" href="{SLUG}.html">RU</a></div>', "lang")
s = sub1(s, r'(<p class="topic"[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + E(fm["category"]) + " · Взгляд изнутри" + m.group(2), "topic")
s = sub1(s, r"<h1>.*?</h1>", lambda m: f"<h1>{E(title)}</h1>", "h1")
s = sub1(s, r'(<p class="meta"[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + f"{int(d)} {MONTHS[int(mo)-1]} {y}" + m.group(2), "meta")
s = sub1(s, r'<p class="lede">.*?</p>', lambda m: f'<p class="lede">{E(desc)}</p>', "lede")
s = sub1(s, r'<img class="cover" src="[^"]*" alt="">', lambda m: f'<img class="cover" src="../images/blog/{cover}" alt="{html.escape(title)}">', "cover")
s = sub1(s, r'<div class="body">.*?</div></article>', lambda m: '<div class="body">' + bh + "</div></article>", "body")
s = sub1(s, r'(<div class="toc"><div class="toc__h">[^<]*</div>).*?(</div><a class="sd )', lambda m: m.group(1) + "".join(f'<a href="#s{i}"><span>{i}</span>{E(t)}</a>' for i, t in enumerate(toc, 1)) + m.group(2), "toc")
rl = ""
for r in fm["related"].split():
    p = f"{SITE}/blog/ru/{r}.html"
    if not os.path.exists(p): print("WARN related missing", r); continue
    t = rd(p); h = re.search(r"<h1>(.*?)</h1>", t, re.S).group(1); l = re.search(r'<p class="lede">(.*?)</p>', t, re.S).group(1)
    rl += f'<a class="rl" href="{r}.html"><b>{h}</b><span>{l}</span></a>'
s = sub1(s, r'<div class="rlw">.*?(?=<div class="tg">)', lambda m: f'<div class="rlw"><b>Читайте также</b><div class="rls">{rl}</div></div>\n' if rl else "", "related")
# лента блога
lp = f"{SITE}/blog/ru/index.html"; lst = rd(lp)
if f'href="{SLUG}.html"' not in lst:
    m = re.search(r'<a class="card[^"]*" href="%s\.html".*?</a>(?=<a class="card|</div>)' % re.escape(tpl), lst, re.S)
    if not m: raise SystemExit("NP7_FAIL card template")
    c = m.group(0)
    k = -10 - (int(mo) * 31 + int(d))
    low = html.escape((title + " " + desc).lower().replace("ё", "е"))
    c = c.replace(f'href="{tpl}.html"', f'href="{SLUG}.html"', 1)
    c = re.sub(r'class="card[^"]*"', 'class="card"', c, count=1)
    c = sub1(c, r'data-d="[^"]*"', lambda m: f'data-d="{fm["date"]}"', "card-date")
    c = sub1(c, r'data-k="[^"]*"', lambda m: f'data-k="{k}"', "card-k")
    c = sub1(c, r'data-s="[^"]*"', lambda m: f'data-s="{low}"', "card-s")
    c = sub1(c, r'(?<=<img class="card__i" src=")[^"]*', lambda m: f"../images/blog/{cover}", "card-img")
    c = sub1(c, r"<h3>.*?</h3>", lambda m: f"<h3>{E(title)}</h3>", "card-h3")
    c = sub1(c, r"(?<=</h3><p>).*?(?=</p>)", lambda m: E(desc), "card-p")
    lst = sub1(lst, r'<div class="grid" id="grid">', lambda m: m.group(0) + c, "grid")
    newlist = True
else: newlist = False
# всё проверено, пишем
os.makedirs(f"{SITE}/blog/images/blog", exist_ok=True)
shutil.copy2(f"{PKG}/img/{cover}", f"{SITE}/blog/images/blog/{cover}")
wr(f"{SITE}/blog/ru/{SLUG}.html", s)
if newlist: wr(lp, lst)
print("NP7_OK", SLUG)
