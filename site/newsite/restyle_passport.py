# -*- coding: utf-8 -*-
"""Паспортные страницы и каталоги в новом оформлении.
Берёт шапку, подвал и скрипты из готовых страниц preview/newlive, а содержимое из генераторов.
Запуск из корня репозитория: python3 site/newsite/restyle_passport.py"""
import os, re, shutil, subprocess, sys, tempfile, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, "preview", "newlive")
G = tempfile.mkdtemp()
PRE = "/new-home"
for g in ("build_site", "build_cards"):
    subprocess.run([sys.executable, os.path.join(ROOT, "site", g + ".py")], check=True,
                   env=dict(os.environ, OUT=G, NEWPRE=PRE), stdout=subprocess.DEVNULL)


def rd(p):
    return open(p, encoding="utf-8").read()


HEAD = [r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>',
        r'<meta property="og:title"[^>]*>', r'<meta property="og:description"[^>]*>', r'<meta property="og:url"[^>]*>']
BODY = [r"<h1[^>]*>.*?</h1>", r'<p class="np__lede">.*?</p>', r'<div class="np__lang">.*?</div>', r"<main[^>]*>.*?</main>"]
SITE_JS = r'<script src="/assets/site\.js[^"]*"></script>'
METRIKA = '<script type="text/javascript">(function(m,e,t,r,i,k,a)'


def skin(tpl, gen):
    out = tpl
    for rx in HEAD + BODY:
        a, b = re.search(rx, out, re.S), re.search(rx, gen, re.S)
        assert bool(a) == bool(b), rx
        if a:
            out = out[:a.start()] + b.group(0) + out[a.end():]
    alts = re.findall(r'<link rel="alternate"[^>]*>', gen)
    old = re.findall(r'<link rel="alternate"[^>]*>', out)
    assert len(alts) == len(old)
    for x, y in zip(old, alts):
        out = out.replace(x, y, 1)
    # скрипты самой страницы (между site.js и счётчиком)
    ga = re.search(SITE_JS, gen)
    extra = gen[ga.end():gen.index("</body>")]
    ta = re.search(SITE_JS, out)
    return out[:ta.end()] + extra + out[out.index(METRIKA):]


def gen_page(rel):
    t = rd(os.path.join(G, rel)).replace(PRE + "/", "/").replace(PRE, "")
    t = re.sub(r'\s*<meta name="robots" content="noindex,nofollow">', "", t)
    return t.replace("✍ Написать консулу", "✍ Написать команде консула")


done = []
for f in sorted(glob.glob(G + "/**/index.html", recursive=True)):
    rel = os.path.relpath(f, G)
    top, rest = rel.split(os.sep, 1)
    lang = rest.split(os.sep)[0] if rest.split(os.sep)[0] in ("en", "ar") else ""
    L = lang + "/" if lang else ""
    cl_catalog = rel == "checklists/%sindex.html" % L
    card_catalog = rel == "r/%scards/index.html" % L
    if "zagranpasport" not in rel and not cl_catalog and not card_catalog:
        continue
    g = gen_page(rel)
    if "<main" not in g:            # переадресация: берём как есть
        out = g
    else:
        if cl_catalog or card_catalog:
            tpl = rd(os.path.join(P, rel))
        elif top == "checklists":
            tpl = rd(os.path.join(P, "checklists/%sperenos-vizy/index.html" % L))
        else:
            tpl = rd(os.path.join(P, "r/%sviza-rodstvenniku/index.html" % L))
        out = skin(tpl, g)
    os.makedirs(os.path.dirname(os.path.join(P, rel)), exist_ok=True)
    open(os.path.join(P, rel), "w", encoding="utf-8").write(out)
    done.append(rel)

# ссылки «паспорт» на главной и на странице «Загранпаспорт» открывают паспортный раздел
def cl(l): return "/checklists/" + (l + "/" if l else "")
def rc(l): return "/r/" + (l + "/" if l else "") + "cards/"
for l in ("", "en", "ar"):
    f = os.path.join(P, l, "index.html")
    t = rd(f)
    n = [0]
    def fix(m):
        even = n[0] % 2 == 0
        n[0] += 1
        return '<a href="%s" style="display:contents;' % (cl(l) + "#cl-passport" if even else rc(l) + "#cards-passport")
    t = re.sub(r'<a href="(?:/checklists/|/r/(?:en/|ar/)?cards/)(?:en/|ar/)?(?:#[\w-]+)?" style="display:contents;', fix, t)
    assert n[0] == 4, (l, n[0])
    open(f, "w", encoding="utf-8").write(t)
f = os.path.join(P, "zagranpasport/index.html")
t = rd(f)
t, n = re.subn(r'<a href="/checklists/(?:#cl-passport)?" style="background:#10285c', '<a href="/checklists/#cl-passport" style="background:#10285c', t)
assert n == 2, n
open(f, "w", encoding="utf-8").write(t)
shutil.rmtree(G)
print("RESTYLED", len(done), "страниц")
for d in done:
    print(" ", d)
