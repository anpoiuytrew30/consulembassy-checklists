import re, sys, html
READY = {"ru": "\u041c\u0430\u0440\u0448\u0440\u0443\u0442\u043d\u0430\u044f \u043a\u0430\u0440\u0442\u0430 \u0433\u043e\u0442\u043e\u0432\u0430", "en": "Route card ready", "ar": "\u0628\u0637\u0627\u0642\u0629 \u0627\u0644\u0645\u0633\u0627\u0631 \u062c\u0627\u0647\u0632\u0629"}
LIVE = {"turisticheskaya-viza": "turisticheskaya-viza", "turisticheskaya-viza-13-stran": "turisticheskaya-viza-13-stran", "viza-rodstvenniku": "viza-rodstvenniku", "chastnaya-viza": "chastnaya-viza", "delovaya-viza": "delovaya-viza", "rabochaya-viza": "rabochaya-viza", "uchebnaya-viza": "uchebnaya-viza", "gumanitarnaya-viza": "gumanitarnaya-viza", "perenos-vizy": "perenos-vizy", "obrazcy-dokumentov": "obrazcy-dokumentov", "vizovaya-anketa": "obrazcy-dokumentov", "pasport-dlya-vizy": "obrazcy-dokumentov", "foto-na-vizu": "obrazcy-dokumentov", "kak-chitat-vizu": "obrazcy-dokumentov", "viza-v-rossiyu": "cards", "otkaz-v-vize": "cards"}
E = lambda s: html.escape(s, quote=True)
ROW = re.compile(r'<li class="cl-item"><a class="cl-name" href="([^"]+)">(.*?)</a><span class="cl-badges"><span class="cl-badge cl-badge--ok">PDF</span>(<span class="cl-badge(?: cl-badge--ok)?">.*?</span>)</span></li>')
CSS_OLD = ".cl-badge--ok{border-color:var(--accent);color:var(--accent)}"
CSS_NEW = CSS_OLD + "\na.cl-badge{text-decoration:none;display:inline-flex;align-items:center;min-height:40px;padding:6px 16px}"

def fix(path, lang):
    t = open(path, encoding="utf-8").read()
    if "cl-pdf" in t:
        print("ALREADY", path); return True
    total = t.count('<li class="cl-item">')
    n = [0]
    def rep(m):
        href, name, _old = m.groups()
        parts = [p for p in href.strip("/").split("/") if p]
        slug = parts[-1]
        n[0] += 1
        if slug in LIVE:
            h = "/r/%s%s/?utm_source=checklist&utm_medium=catalog&utm_campaign=%s&utm_content=%s" % ("" if lang == "ru" else lang + "/", LIVE[slug], slug, lang)
            badge = '<a class="cl-badge cl-badge--ok" href="%s">%s</a>' % (E(h), E(READY[lang]))
        else:
            badge = _old
        return ('<li class="cl-item"><a class="cl-name" href="%s">%s</a><span class="cl-badges">'
                '<a class="cl-badge cl-badge--ok cl-pdf" href="/checklists/pdf/%s.%s.pdf" download>PDF</a>%s</span></li>') % (href, name, slug, lang, badge)
    t2 = ROW.sub(rep, t)
    if n[0] != total or total < 15 or t2.count(CSS_OLD) != 1:
        print("STOP", path, "rows", n[0], "of", total, "css", t2.count(CSS_OLD)); return False
    t2 = t2.replace(CSS_OLD, CSS_NEW)
    open(path, "w", encoding="utf-8").write(t2)
    print("FIXED", path, n[0]); return True

base = sys.argv[1]
ok = True
for lang, sub in (("ru", ""), ("en", "en/"), ("ar", "ar/")):
    ok = fix(base + "/checklists/" + sub + "index.html", lang) and ok
print("PATCH_OK" if ok else "PATCH_FAIL")
