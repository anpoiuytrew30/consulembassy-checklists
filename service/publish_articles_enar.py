#!/usr/bin/env python3
# Публикация EN/AR версий 13 статей: страницы, картинки, hreflang и ссылка на RU-страницах, карточки в списках. Идемпотентно. --check: без записи.
import os, re, sys, shutil, html
BASE = os.environ.get("BASE", "/var/www/consulembassy")
SRC = os.environ.get("SRC", "/root/cl/service/articles_enar")
BLOG = BASE + "/blog"
CHECK = "--check" in sys.argv
S = re.S
MAP = {
 "chego-konsul-ne-udostoverit": "what-a-consul-will-not-certify",
 "doverennost-peredacha-v-rossiyu": "sending-a-power-of-attorney-to-russia",
 "doverennost-v-konsulstve": "power-of-attorney-at-the-consulate",
 "kak-ustroeno-konsulstvo-iznutri": "how-a-consulate-works-inside",
 "konsulskiy-uchet-chem-ne-pomozhet": "consular-registration-what-it-wont-do",
 "konsulskiy-uchet-kak-podat-pravilno": "consular-registration-how-to-apply",
 "konsulskiy-uchet-vzglyad-iznutri": "consular-registration-inside-view",
 "otkaz-v-prieme-dokumentov-na-zagranpasport": "passport-application-refused-what-to-do",
 "pismo-v-konsulstvo-deti-za-rubezhom": "letter-to-consulate-children-abroad",
 "rukoprikladchik-doverennost-v-konsulstve": "signatory-on-power-of-attorney-consulate",
 "skolko-stoit-doverennost-v-konsulstve": "power-of-attorney-cost-at-consulate",
 "svidetelstvo-na-vozvrashchenie": "certificate-of-return-lost-passport",
 "zagranpasport-vzglyad-iznutri": "passport-expired-abroad-inside-view"}
if "--rollback" in sys.argv:
    for en in MAP.values():
        for l in ("en", "ar"):
            shutil.rmtree(f"{BLOG}/{l}/{en}", ignore_errors=True)
            try: os.remove(f"{BASE}/images/blog/{l}/{en}.jpg")
            except OSError: pass
    for l in ("en", "ar"):
        try: os.remove(f"{BASE}/images/blog/{l}/letter-sample.jpg")
        except OSError: pass
    print("ROLLBACK_DONE"); sys.exit(0)
codes = []
rd = lambda p: open(p, encoding="utf-8").read()
def wr(p, s):
    if CHECK: return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)
def cp(a, b):
    if CHECK: return
    os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
# 0. проверка исходников
for ru, en in MAP.items():
    for l in ("en", "ar"):
        if not os.path.exists(f"{SRC}/{l}/{en}/index.html") or not os.path.exists(f"{SRC}/images/{l}/{en}.jpg"):
            print("ABORT: нет файлов", l, en); sys.exit(2)
        if not os.path.exists(f"{BLOG}/{ru}/index.html"):
            print("ABORT: нет RU-страницы", ru); sys.exit(2)
# 1. страницы и картинки
n = 0
for ru, en in MAP.items():
    for l in ("en", "ar"):
        cp(f"{SRC}/{l}/{en}/index.html", f"{BLOG}/{l}/{en}/index.html")
        cp(f"{SRC}/images/{l}/{en}.jpg", f"{BASE}/images/blog/{l}/{en}.jpg"); n += 1
for l in ("en", "ar"):
    cp(f"{SRC}/images/{l}/letter-sample.jpg", f"{BASE}/images/blog/{l}/letter-sample.jpg")
codes.append(f"PAGES_OK({n} страниц)")
# 2. RU-страницы: hreflang и «Также на»
for ru, en in MAP.items():
    p = f"{BLOG}/{ru}/index.html"; s = rd(p)
    if 'hreflang="en"' in s and "langbar-ru" in s:
        codes.append(f"RU_OK_{ru}(уже)"); continue
    if 'hreflang="en"' not in s:
        hl = (f'<link rel="alternate" hreflang="ru" href="https://consulembassy.ru/blog/{ru}/">\n'
              f'<link rel="alternate" hreflang="en" href="https://consulembassy.ru/blog/en/{en}/">\n'
              f'<link rel="alternate" hreflang="ar" href="https://consulembassy.ru/blog/ar/{en}/">\n')
        i = s.find('<link rel="stylesheet" href="/styles.css')
        if i < 0: codes.append(f"RU_FAIL_{ru}(нет styles.css)"); continue
        s = s[:i] + hl + s[i:]
    if "langbar-ru" not in s:
        bar = ('<p class="langbar-ru" data-langlink="1" style="max-width:760px;margin:0 auto;padding:8px var(--pad) 0;font-size:14px;color:var(--muted)">Также на: '
               f'<a href="/blog/en/{en}/" hreflang="en" lang="en" style="color:var(--accent);text-decoration:none;margin:0 6px">English</a> · '
               f'<a href="/blog/ar/{en}/" hreflang="ar" lang="ar" style="color:var(--accent);text-decoration:none;margin:0 6px">العربية</a></p>')
        j = s.find('class="breadcrumbs'); k = s.find('</nav>', j) if j >= 0 else -1
        if k < 0: codes.append(f"RU_FAIL_{ru}(нет breadcrumbs)"); continue
        k += 6; s = s[:k] + "\n" + bar + s[k:]
    if not CHECK and not os.path.exists(p + ".bak-enar"): shutil.copy2(p, p + ".bak-enar")
    wr(p, s); codes.append(f"RU_OK_{ru}")
# 3. карточки в списках /blog/en/ и /blog/ar/ (в конец сетки)
E = lambda x: html.escape(x, quote=True)
for l in ("en", "ar"):
    p = f"{BLOG}/{l}/index.html"; s = rd(p); add = ""
    for ru, en in MAP.items():
        if f"/blog/{l}/{en}/" in s: continue
        pg = rd(f"{SRC}/{l}/{en}/index.html")
        meta = re.search(r'<p class="article__meta">\s*([^<]*?)\s*</p>', pg, S).group(1)
        h1 = re.search(r'<h1>(.*?)</h1>', pg, S).group(1)
        lede = re.search(r'<p class="article__lede">(.*?)</p>', pg, S).group(1)
        add += (f'      <a class="post-card" href="/blog/{l}/{en}/">\n        <p class="post-card__meta">{meta}</p>\n'
                f'        <h3>{h1}</h3>\n        <p>{lede}</p>\n      </a>\n')
    if not add: codes.append(f"LIST_OK_{l}(уже)"); continue
    m = re.search(r'<section class="blog-grid">.*?(\n\s*)</section>', s, S)
    if not m: codes.append(f"LIST_FAIL_{l}"); continue
    if not CHECK and not os.path.exists(p + ".bak-enar"): shutil.copy2(p, p + ".bak-enar")
    s = s[:m.start(1)] + "\n" + add.rstrip("\n") + s[m.start(1):]
    wr(p, s); codes.append(f"LIST_OK_{l}")
print("\n".join(codes))
print("CHECK_DONE" if CHECK else "PUBLISH_DONE")
