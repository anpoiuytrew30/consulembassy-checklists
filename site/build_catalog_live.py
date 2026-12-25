#!/usr/bin/env python3
"""Каталоги чек-листов и карт, страницы заказа и паспортных услуг В НОВОМ ВИДЕ и со счётчиком Метрики.
Единственный правильный способ пересобрать /checklists/, /r/, /cards/, /proverka-pasporta/, /status-pasporta/ для живого сайта.
Запуск: python3 site/build_catalog_live.py <папка сайта>   (на сервере или preview/newlive)
Старые build_site.py / build_cards.py напрямую в живую папку НЕ запускать: они дают старый вид без Метрики."""
import os, re, sys, shutil, subprocess, tempfile, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.abspath(sys.argv[1])
REF = os.path.join(os.path.dirname(HERE), "preview", "newlive")
TMP = tempfile.mkdtemp()
env = dict(os.environ, OUT=TMP, NEWPRE="/new-home")
for g in ("build_site", "build_cards", "build_proverka_pasporta", "build_status_pasporta"):
    r = subprocess.run([sys.executable, os.path.join(HERE, g + ".py")], env=env, capture_output=True, text=True, cwd=HERE)
    print(g, (r.stdout.strip().splitlines() or ["?"])[-1])
    if r.returncode: print(r.stderr[-600:]); sys.exit("BUILD_FAIL " + g)
rd = lambda p: open(p, encoding="utf-8").read()
LANGREF = {"ru": "proverka/index.html", "en": "proverka/en/index.html", "ar": "proverka/ar/index.html"}
FOOT, SNIP = {}, ""
for l, p in LANGREF.items():
    t = rd(os.path.join(REF, p))
    FOOT[l] = re.search(r'<footer class="sfoot">.*?</footer>', t, re.S).group(0)
    if l == "ru":
        SNIP = "\n" + re.search(r'<script type="text/javascript">\(function\(m,e,t.*?</noscript>', t, re.S).group(0) + "\n"
assert "113812211" in SNIP
CTA = {"✍ Написать консулу": "✍ Написать команде консула", "✍ Write to the consul<": "✍ Write to the consul’s team<", "✍ اكتب إلى القنصل": "✍ اكتب إلى فريق القنصل"}
ver = lambda q: hashlib.md5(open(os.path.join(WEB if os.path.exists(os.path.join(WEB, q)) else REF, q), "rb").read()).hexdigest()[:8]
V = {"pages.css": ver("assets/pages.css"), "site.js": ver("assets/site.js")}
IMG = os.path.join(REF, "assets", "img")
FULL = {f[:8]: f for f in os.listdir(IMG)}
C8 = {"ru": {"turisticheskaya-viza": "2b7c6207", "viza-rodstvenniku": "75e04e4a", "delovaya-viza": "88794972", "turisticheskaya-viza-13-stran": "b6f6627e", "rabochaya-viza": "cec055fb", "chastnaya-viza": "f72c6bca"},
      "en": {"viza-rodstvenniku": "0f21c577", "chastnaya-viza": "3578770f", "turisticheskaya-viza-13-stran": "59680ad1", "turisticheskaya-viza": "92473e59", "delovaya-viza": "b0113238", "rabochaya-viza": "c9854138"},
      "ar": {"chastnaya-viza": "4036bcc8", "viza-rodstvenniku": "4450eacc", "delovaya-viza": "6783f7c5", "turisticheskaya-viza-13-stran": "7d334950", "turisticheskaya-viza": "acebbaa6", "rabochaya-viza": "c68b1273"}}
INSIDE = {"ru": ["8deb7db3", "b9cd3a9f", "10fac805"], "en": ["fdff4158", "4ff70df2", "ea1d1cb5"], "ar": ["ef0c8bf4", "2e5dcf5b", "cc93ca78"]}
ALT = {"ru": ("Обложка маршрутной карты", "Страница карты"), "en": ("Route card cover", "Route card page"), "ar": ("غلاف بطاقة المسار", "صفحة من البطاقة")}
def gallery(t, slug, lang):
    mark = '<div class="cl-box" id="cx-buy">'
    if mark not in t: return t
    own = "cover_%s_%s.jpg" % (slug, lang)
    cov = FULL[C8[lang][slug]] if slug in C8[lang] else (own if os.path.exists(os.path.join(IMG, own)) else None)
    if not cov: print("NO_COVER", slug, lang); return t
    ins = ["inside_%s_%s_%d.jpg" % (slug, lang, i) for i in (1, 2, 3)]
    if not all(os.path.exists(os.path.join(IMG, x)) for x in ins): ins = [FULL[x] for x in INSIDE[lang]]
    a, b = ALT[lang]; im = lambda c, f, x: '<img class="%s" src="/assets/img/%s" alt="%s">' % (c, f, x)
    vis = '<div class="buy__vis"><div class="buyvis">' + im("buyvis__c", cov, a) + im("buyvis__p p1", ins[1], b) + im("buyvis__p p3", ins[2], b) + im("buyvis__p p2", ins[0], b) + "</div></div>\n        "
    i = t.index(mark); j = t.index("</div>\n        <h2>", i)
    return t[:i] + '<div class="buy">' + vis + t[i:j] + "</div></div>" + t[j + 6:]
n = 0
for dp, _, fs in os.walk(TMP):
    for f in fs:
        if not f.endswith(".html"): continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, TMP).replace(os.sep, "/"); t = rd(p)
        t = t.replace("https://consulembassy.ru/new-home", "https://consulembassy.ru").replace("/new-home", "").replace('<meta name="robots" content="noindex,nofollow">\n', "")
        if 'http-equiv="refresh"' not in t:
            lang = re.search(r'<html[^>]*lang="(ru|en|ar)"', t).group(1)
            for a, b in CTA.items(): t = t.replace(a, b)
            t, k = re.subn(r'<footer class="np__foot">.*?</footer>', lambda m: FOOT[lang], t, count=1, flags=re.S)
            if k != 1: sys.exit("FOOT_FAIL " + rel)
            if rel.startswith("r/"):
                t = re.sub(r'\s*<div class="cl-box cl-box--free">.*?</div>', "", t, count=1, flags=re.S)
                t = gallery(t, rel.split("/")[-2], lang)
            for k_, v in V.items(): t = re.sub(re.escape(k_) + r"\?v=[A-Za-z0-9]+", k_ + "?v=" + v, t)
            if t.count("</body>") != 1: sys.exit("BODY_FAIL " + rel)
            t = t.replace("</body>", SNIP + "</body>")
            if 'class="np"' not in t or "113812211" not in t or "712-25-15" in t: sys.exit("NEWLOOK_FAIL " + rel)
        d = os.path.join(WEB, rel); os.makedirs(os.path.dirname(d), exist_ok=True)
        open(d, "w", encoding="utf-8").write(t); n += 1
shutil.rmtree(TMP)
print("CATALOG_LIVE_OK", n)
