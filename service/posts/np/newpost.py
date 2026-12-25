#!/usr/bin/env python3
# Выход статьи в новом виде сайта: RU, EN, AR страницы /blog/<lang>/<slug>.html, обложки, карточки в лентах, sitemap.
# Идемпотентно. Шаблон страницы берётся с живого сайта (клон статьи про паспорт). Ничего не удаляет.
# Запуск: python3 newpost.py <ключ: do14|podrostok1417|pasport510> [--check]
import os, re, sys, shutil, html
SITE = os.environ.get("SITE_ROOT", "/var/www/consulembassy")
PKG = os.environ.get("PKG_DIR", os.path.dirname(os.path.abspath(__file__)))
CHECK = "--check" in sys.argv
KEY = sys.argv[1]
ART = {
 "do14": dict(cl="zagranpasport-deti-do14", cover_ru="zagranpasport-rebenku-do-14-za-granitsej.jpg", en_cover="foreign-passport-child-under-14-abroad.png"),
 "podrostok1417": dict(cl="zagranpasport-deti-14-18", cover_ru="zagranpasport-podrostku-14-17-za-granitsej.png", en_cover="foreign-passport-teenager-14-17-abroad.png"),
 "pasport510": dict(cl="zagranpasport-vzroslyj", cover_ru="zagranpasport-5-ili-10-let-za-granitsej.png", en_cover="foreign-passport-5-or-10-years-abroad.png"),
}
MAPS = {"do14": ("do14", "zagranpasport-deti-do14"), "podrostok1417": ("1417", "zagranpasport-deti-14-18"), "pasport510": ("510", "zagranpasport-vzroslyj")}
SLUGS = {}  # key -> {ru,en}
META = {}
TEMPL = {"ru": "zagranpasport-vzglyad-iznutri", "en": "passport-expired-abroad-inside-view", "ar": "passport-expired-abroad-inside-view"}
MONTHS = {"ru": ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"],
          "en": ["January","February","March","April","May","June","July","August","September","October","November","December"],
          "ar": ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]}
T = {
 "ru": dict(soon="", cl_t="Бесплатный чек-лист", cl_d="Пройдите по пунктам перед подачей и проверьте себя", cl_f="Бесплатно, PDF", cl_b="Скачать", cl_side="Бесплатный чек-лист по теме", cl_em="Скачать PDF →",
            mp_t="Маршрутная карта", mp_d="Подробный гид с нюансами и образцами", mp_f="от 790 ₽, PDF", mp_b="Выбрать карту", mp_side="Маршрутная карта по теме", mp_em="от 790 ₽, PDF →", toc="Содержание"),
 "en": dict(cl_t="Free checklist", cl_d="Go through the items before you apply and check yourself", cl_f="Free, PDF", cl_b="Download", cl_side="Free checklist on this topic", cl_em="Download PDF →",
            mp_t="Route map", mp_d="A detailed guide with nuances and samples", mp_f="from 790 ₽, PDF", mp_b="Choose a map", mp_side="Route map on this topic", mp_em="from 790 ₽, PDF →", toc="Contents"),
 "ar": dict(cl_t="قائمة تحقق مجانية", cl_d="اطّلع على البنود قبل التقديم وتحقق من نفسك", cl_f="مجاناً، PDF", cl_b="تحميل", cl_side="قائمة تحقق مجانية حول الموضوع", cl_em="تحميل PDF ←",
            mp_t="خريطة المسار", mp_d="دليل مفصّل مع التفاصيل الدقيقة والنماذج", mp_f="من 790 ₽، PDF", mp_b="اختيار خريطة", mp_side="خريطة المسار حول الموضوع", mp_em="من 790 ₽، PDF ←", toc="المحتويات"),
}
CARD_TITLES = {"cl": {"ru": "Паспорт за границей: чек-лист", "en": "Passport abroad: checklist", "ar": "جواز السفر في الخارج: قائمة تحقق"}}
codes = []
rd = lambda p: open(p, encoding="utf-8").read()
def wr(p, s):
    if CHECK: return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)
def bak(p):
    if not CHECK and os.path.exists(p) and not os.path.exists(p + ".bak-np"): shutil.copy2(p, p + ".bak-np")
E = html.escape
def parse(path):
    t = rd(path)
    head, body = t.split("\n---\n", 1)
    fm = dict(l.split(": ", 1) for l in head.splitlines() if ": " in l)
    blocks = []; ul = None
    for ln in body.splitlines():
        if not ln.strip():
            ul = None; continue
        if ln.startswith("### "): ul = None; blocks.append(("h3", ln[4:]))
        elif ln.startswith("## "): ul = None; blocks.append(("h2", ln[3:]))
        elif ln.startswith("- "):
            if ul is None: ul = []; blocks.append(("ul", ul))
            ul.append(ln[2:])
        else: ul = None; blocks.append(("p", ln))
    return fm, blocks
def urls(lang, key):
    cl_slug = ART[key]["cl"]
    pre = "" if lang == "ru" else "/" + lang
    cl = f"/checklists{pre}/{cl_slug}/"; rc = f"/r{pre}/{cl_slug}/"
    if not os.path.exists(f"{SITE}/checklists{pre}/{cl_slug}/index.html"): cl = f"/checklists{pre}/"; codes.append(f"WARN_CL_FALLBACK_{lang}")
    if not os.path.exists(f"{SITE}/r{pre}/{cl_slug}/index.html"): rc = f"/r{pre}/cards/"; codes.append(f"WARN_RC_FALLBACK_{lang}")
    return cl, rc
def inline(s, lang, key, cl, rc):
    def rep(m):
        txt, tg = m.group(1), m.group(2)
        if tg == "CL": u = cl
        elif tg == "RC": u = rc
        elif tg.startswith("P:"): u = slug_of(tg[2:], lang) + ".html"
        else: u = tg
        return f'<a href="{u}">{E(txt, quote=False)}</a>'
    parts = re.split(r"(\[[^\]]+\]\([^)]+\))", s)
    out = ""
    for p in parts:
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", p)
        out += rep(m) if m else E(p, quote=False)
    return out
def slug_of(k, lang):
    k = {"1417": "podrostok1417", "510": "pasport510"}.get(k, k)
    return SLUGS[k]["ru" if lang == "ru" else "en"]
def render_body(blocks, lang, key, cl, rc):
    out = []; n = 0; toc = []
    for kind, v in blocks:
        if kind == "p": out.append("<p>" + inline(v, lang, key, cl, rc) + "</p>")
        elif kind == "h2":
            n += 1; toc.append((n, v))
            out.append(f'<h2 id="s{n}"><span class="num">{n}.</span> {E(v, quote=False)}</h2>')
        elif kind == "h3": out.append("<h3>" + E(v, quote=False) + "</h3>")
        elif kind == "ul": out.append("<ul>" + "".join("<li>" + inline(i, lang, key, cl, rc) + "</li>" for i in v) + "</ul>")
    return "\n      " + "\n      ".join(out) + "\n      ", toc
def date_str(iso, lang):
    y, m, d = iso.split("-"); mn = MONTHS[lang][int(m) - 1]
    return f"{int(d)} {mn} {y}"
def sub1(s, pat, repl, label, flags=re.S):
    m = list(re.finditer(pat, s, flags))
    if len(m) != 1:
        raise RuntimeError(f"ANCHOR_FAIL {label} x{len(m)}")
    return s[:m[0].start()] + repl(m[0]) + s[m[0].end():]
def build_page(lang, key, fm, blocks):
    tp = f"{SITE}/blog/{lang}/{TEMPL[lang]}.html"
    s = re.sub(r'<!--seo-->.*?<!--/seo-->', '', rd(tp), flags=re.S)  # теги поиска шаблона; свои добавит audit_fix.py --seo
    cl, rc = urls(lang, key)
    body, toc = render_body(blocks, lang, key, cl, rc)
    t = T[lang]
    title, desc = fm["title"], fm["description"]
    slug = SLUGS[key]["ru"] if lang == "ru" else SLUGS[key]["en"]
    s = sub1(s, r"<title>.*?</title>", lambda m: f"<title>{E(title, quote=False)} — Consul-Bot</title>", "title")
    s = sub1(s, r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{E(desc)}">', "desc")
    ru, en = SLUGS[key]["ru"], SLUGS[key]["en"]
    def lg(l, on): return f'<a class="{"on" if on else ""}" href="../{l}/{ru if l=="ru" else en}.html">{l.upper()}</a>'
    s = sub1(s, r'<div class="lang">.*?</div>', lambda m: '<div class="lang">' + lg("ru", lang == "ru") + lg("en", lang == "en") + lg("ar", lang == "ar") + "</div>", "lang")
    s = sub1(s, r"<h1>.*?</h1>", lambda m: f"<h1>{E(title, quote=False)}</h1>", "h1")
    s = sub1(s, r'(<p class="meta"[^>]*>)[^<]*(</p>)', lambda m: m.group(1) + date_str(fm["date"], lang) + m.group(2), "meta")
    s = sub1(s, r'<p class="lede">.*?</p>', lambda m: f'<p class="lede">{E(desc, quote=False)}</p>', "lede")
    cv = ART[key]["cover_ru"] if lang == "ru" else ART[key]["en_cover"]
    cvp = f"../images/blog/{cv}" if lang == "ru" else f"../images/blog/{lang}/{cv}"
    s = sub1(s, r'<img class="cover" src="[^"]*" alt="">', lambda m: f'<img class="cover" src="{cvp}" alt="">', "cover")
    s = sub1(s, r'<div class="body">.*?</div></article>', lambda m: '<div class="body">' + body + "</div></article>", "body")
    tocs = "".join(f'<a href="#s{n}"><span>{n}</span>{E(v, quote=False)}</a>' for n, v in toc)
    s = sub1(s, r'<div class="toc">.*?</div><a class="sd sd--f".*?</a><a class="sd sd--p".*?</a></aside>',
             lambda m: f'<div class="toc"><div class="toc__h">{t["toc"]}</div>{tocs}</div>'
                       f'<a class="sd sd--f" href="{cl}"><span class="sd__i">✓</span><span>{t["cl_side"]}<br><em>{t["cl_em"]}</em></span></a>'
                       f'<a class="sd sd--p" href="{rc}"><span class="sd__i">★</span><span>{t["mp_side"]}<br><em class="pr">{t["mp_em"]}</em></span></a></aside>', "side")
    cl_title = {"ru": "Загранпаспорт за границей: чек-лист", "en": "Foreign passport abroad: checklist", "ar": "جواز السفر في الخارج: قائمة تحقق"}[lang]
    mp_title = {"ru": "Загранпаспорт за границей: маршрутная карта", "en": "Foreign passport abroad: route map", "ar": "جواز السفر في الخارج: خريطة المسار"}[lang]
    s = sub1(s, r'<div class="dcs">.*?</div></div>\n(?=<div class="two">)',
             lambda m: f'<div class="dcs"><div class="dc dc--n"><span class="dc__l">{t["cl_t"]}</span><span class="dc__t">{cl_title}</span><span class="dc__s">{t["cl_d"]}</span><span class="dc__f"><b>{t["cl_f"]}</b><a href="{cl}">{t["cl_b"]}</a></span></div>'
                       f'<div class="dc dc--w"><span class="dc__l">{t["mp_t"]}</span><span class="dc__t">{mp_title}</span><span class="dc__s">{t["mp_d"]}</span><span class="dc__f"><b class="pr">{t["mp_f"]}</b><a href="{rc}">{t["mp_b"]}</a></span></div></div>\n', "dcs")
    return slug, s
def card_for(lang, key, fm):
    lp = f"{SITE}/blog/{lang}/index.html"
    s = rd(lp)
    slug = SLUGS[key]["ru"] if lang == "ru" else SLUGS[key]["en"]
    if f'href="{slug}.html"' in s: codes.append(f"LIST_OK_{lang}(уже)"); return
    tpl = TEMPL[lang]
    m = re.search(r'<a class="card[^"]*" href="%s\.html".*?</a>(?=<a class="card|</div>)' % re.escape(tpl), s, re.S)
    if not m: codes.append(f"LIST_FAIL_{lang}"); return
    c = m.group(0)
    cv = ART[key]["cover_ru"] if lang == "ru" else ART[key]["en_cover"]
    cvp = f"../images/blog/{cv}" if lang == "ru" else f"../images/blog/{lang}/{cv}"
    c = c.replace(f'href="{tpl}.html"', f'href="{slug}.html"', 1)
    c = re.sub(r'class="card[^"]*"', 'class="card"', c, 1)
    c = re.sub(r'data-d="[^"]*"', f'data-d="{fm["date"]}"', c, 1)
    c = re.sub(r'data-k="[^"]*"', f'data-k="{ {"do14":-3,"podrostok1417":-2,"pasport510":-1}[KEY] }"', c, 1)
    low = (fm["title"] + " " + fm["description"]).lower().replace("ё", "е")
    c = re.sub(r'data-s="[^"]*"', 'data-s="%s"' % E(low), c, 1)
    c = re.sub(r'(<img class="card__i" src=")[^"]*"', lambda mm: mm.group(1) + cvp + '"', c, 1)
    c = re.sub(r"<h3>.*?</h3>", lambda mm: f"<h3>{E(fm['title'], quote=False)}</h3>", c, 1, flags=re.S)
    c = re.sub(r"</h3><p>.*?</p>", lambda mm: f"</h3><p>{E(fm['description'], quote=False)}</p>", c, 1, flags=re.S)
    anchor = '<div class="grid" id="grid">'
    if s.count(anchor) != 1: codes.append(f"LIST_FAIL_{lang}(grid)"); return
    bak(lp); wr(lp, s.replace(anchor, anchor + c, 1)); codes.append(f"LIST_OK_{lang}")
def sitemap(key):
    sp = f"{SITE}/sitemap.xml"
    if not os.path.exists(sp): codes.append("SITEMAP_NONE"); return
    s = rd(sp); add = ""
    for l in ("ru", "en", "ar"):
        slug = SLUGS[key]["ru"] if l == "ru" else SLUGS[key]["en"]
        u = f"https://consulembassy.ru/blog/{l}/{slug}.html"
        if u not in s: add += f"  <url><loc>{u}</loc><lastmod>{META[key]['date']}</lastmod></url>\n"
    if not add: codes.append("SITEMAP_OK(уже)"); return
    if s.count("</urlset>") != 1: codes.append("SITEMAP_FAIL"); return
    bak(sp); wr(sp, s.replace("</urlset>", add + "</urlset>")); codes.append("SITEMAP_OK")
def main():
    global SLUGS
    for k in ART:
        ru = parse(f"{PKG}/src/{k}.ru.md")[0]; en = parse(f"{PKG}/src/{k}.en.md")[0]
        SLUGS[k] = {"ru": ru["slug"], "en": en["slug"]}; META[k] = ru
    docs = {}
    for l in ("ru", "en", "ar"):
        fm, bl = parse(f"{PKG}/src/{KEY}.{l}.md"); docs[l] = (fm, bl)
    nb = {l: sum(1 if k != "ul" else len(v) for k, v in docs[l][1]) for l in docs}
    if len({tuple(k for k, _ in docs[l][1]) for l in docs}) != 1:
        print("ABORT: структура блоков RU/EN/AR не совпала", {l: len(docs[l][1]) for l in docs}); return 2
    pages = {}
    for l in ("ru", "en", "ar"):
        slug, s = build_page(l, KEY, docs[l][0], docs[l][1])
        if re.search(r"[\u0400-\u04FF]", re.sub(r'<a class="[^"]*" href="[^"]*">RU</a>', "", s)) and l != "ru":
            # кириллица допустима только в ссылке «RU»? проверим тело статьи
            body = s[s.find('<div class="body">'):s.find("</article>")]
            if re.search(r"[\u0400-\u04FF]", body): print("ABORT: кириллица в теле", l); return 2
        pages[l] = (slug, s)
    for l, (slug, s) in pages.items():
        p = f"{SITE}/blog/{l}/{slug}.html"
        if os.path.exists(p) and rd(p) == s: codes.append(f"PAGE_OK_{l}(уже)"); continue
        bak(p); wr(p, s); codes.append(f"PAGE_OK_{l}")
    # обложки
    for l in ("ru", "en", "ar"):
        cv = ART[KEY]["cover_ru"] if l == "ru" else ART[KEY]["en_cover"]
        src = f"{PKG}/img/{l}/{cv}"
        dst = f"{SITE}/blog/images/blog/{cv}" if l == "ru" else f"{SITE}/blog/images/blog/{l}/{cv}"
        if not os.path.exists(src): codes.append(f"IMG_MISSING_{l}"); continue
        if CHECK: continue
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst); codes.append(f"IMG_OK_{l}")
    for l in ("ru", "en", "ar"): card_for(l, KEY, docs[l][0])
    sitemap(KEY)
    print(" ".join(codes))
    bad = [c for c in codes if "FAIL" in c or "MISSING" in c]
    print("NEWPOST_FAIL" if bad else "NEWPOST_OK")
    return 1 if bad else 0
if __name__ == "__main__":
    try: sys.exit(main())
    except RuntimeError as e:
        print("NEWPOST_FAIL", e); sys.exit(1)
