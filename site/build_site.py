#!/usr/bin/env python3
"""Генератор страниц каталога чек-листов для consulembassy.ru.

Читает ../manifest.json, пишет статические страницы в OUT (по умолчанию /var/www/consulembassy):
  /checklists/            каталог (RU), /checklists/en/, /checklists/ar/
  /checklists/<slug>/     страница темы (RU), /checklists/en/<slug>/, /checklists/ar/<slug>/
  /checklists/pdf/*.pdf   файлы
  /r/<slug>/, /r/en/<slug>/, /r/ar/<slug>/   короткие адреса для QR (переход с метками UTM)
  /r/cards/, /r/en/cards/, /r/ar/cards/      общий каталог (для листа «Мне отказали в визе»)
Идемпотентен: повторный запуск перезаписывает только свои файлы.
Оформление берётся из /styles.css и /blog/blog.css сайта.
"""
import html, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.environ.get("OUT", "/var/www/consulembassy")
SITE = "https://consulembassy.ru"
PRE = os.environ.get("NEWPRE", "")   # непустой => новое оформление для пробной папки (например /new-home)
CH = OUT + "/checklists"
ORDER = ["viza-v-rossiyu", "pasport-dlya-vizy", "foto-na-vizu", "vizovaya-anketa",
         "otkaz-v-vize", "turisticheskaya-viza", "turisticheskaya-viza-13-stran",
         "chastnaya-viza", "priglashenie", "viza-rodstvenniku", "delovaya-viza", "uchebnaya-viza",
         "rabochaya-viza", "gumanitarnaya-viza", "viza-rvp", "viza-ubezhishche",
         "perenos-vizy", "kak-chitat-vizu", "konsulskiy-uchet",
         "zagranpasport-vzroslyj", "zagranpasport-deti-do14", "zagranpasport-deti-14-18"]
BOT_LIB = "https://t.me/Consul3_bot"
SIT_URL = SITE + "/anketa.html?service=situation_check&utm_source=checklist&utm_medium=button&lang=%s"
BOT_MAIN = "https://t.me/Consul111bot"
CHANNEL = "https://t.me/consulembassy"
PDFTAG = {"ru": ("PDF, формат A4", "Бесплатный чек-лист"), "en": ("PDF, A4", "Free checklist"), "ar": ("PDF بحجم A4", "قائمة تحقق مجانية")}
ORDERB = {"ru": "Заказать проверку", "en": "Order a review", "ar": "اطلب الفحص"}
ASKB = {"ru": ("Остались вопросы по Вашей ситуации?", "Напишите консулу, он подскажет, что делать дальше", "✍ Написать консулу"),
        "en": ("Still have questions about your situation?", "Write to the consul and he will tell you what to do next", "✍ Write to the consul"),
        "ar": ("هل بقيت لديك أسئلة عن وضعك؟", "اكتب إلى القنصل وسيخبرك بما يجب فعله بعد ذلك", "✍ اكتب إلى القنصل")}

T = {
 "ru": dict(dir="ltr", locale="ru_RU", home="Главная", blog="Блог", cl="Чек-листы", nv="Какая виза нужна?", nvp="/navigator/", rc="Маршрутные карты", rcp="/r/cards/",
   logo="Консул-бот", skip="Перейти к содержимому", top_bot="Telegram-бот",
   cat_title="Бесплатные чек-листы по визам в Россию — Консул-бот",
   cat_h1="Бесплатные чек-листы: визы в Россию и консульские вопросы",
   cat_lede="Распечатайте лист и пройдите по пунктам до визита в консульство. Файлы бесплатные, без регистрации, на русском, английском и арабском.",
   dl="Скачать PDF", inside="Что внутри", card_ready="Маршрутная карта готова",
   card_soon="Маршрутная карта готовится", card_h="Маршрутная карта по этой теме",
   card_text_ready="Маршрутная карта по этой теме уже готова: пошаговый путь, образцы и нормы. Продажу на сайте откроем в ближайшее время, нажмите кнопку, и мы сообщим.",
   card_text_soon="Маршрутную карту по этой теме мы готовим: пошаговый путь, образцы и нормы. Нажмите кнопку, и мы сообщим, когда она выйдет.",
   card_text_live="Маршрутная карта готова: пошаговый путь, образцы «верно / неверно» и нормы. PDF на русском, английском и арабском, 790 ₽.", card_btn_live="Открыть маршрутную карту",
   notify="Сообщить, когда выйдет", notify_ready="Сообщить об открытии продажи",
   check_h="Остались вопросы по Вашей ситуации?", check_text="Проверим Ваш случай индивидуально и скажем, что исправить до подачи.",
   check_btn="Проверка документов для визы в Россию", bot_open="Открыть в Telegram-боте", sub="Telegram-канал «Консульская жизнь»",
   cards_h="Маршрутные карты", back="Все чек-листы", lang_other="Также на:",
   lang_names={"ru": "Русский", "en": "English", "ar": "العربية"},
   foot1="© 2026 Консул-бот. Частный сервис, не аффилирован с государственными органами.",
   offer="Оферта", privacy="Политика конфиденциальности", pdf_note="PDF, формат A4. Информация справочная, не является юридической консультацией.",
   redirect="Переходим на страницу…", cat_meta="Чек-листы по российским визам: туристическая, частная, деловая, учебная, рабочая и другие. Бесплатно, PDF."),
 "en": dict(dir="ltr", locale="en_US", home="Home", blog="Blog", cl="Checklists", nv="Which visa?", nvp="/navigator/en/", rc="Route cards", rcp="/r/en/cards/",
   logo="Konsul-Bot", skip="Skip to content", top_bot="Telegram bot",
   cat_title="Free checklists for Russian visas — Konsul-Bot",
   cat_h1="Free checklists: Russian visas and consular matters",
   cat_lede="Print a checklist and go through it before your visit to the consulate. Free, no sign-up, in Russian, English and Arabic.",
   dl="Download PDF", inside="What is inside", card_ready="Route card ready",
   card_soon="Route card in preparation", card_h="Route card for this topic",
   card_text_ready="The route card for this topic is ready: step-by-step path, samples and legal basis. Sales on the website will open soon. Press the button and we will let you know.",
   card_text_soon="We are preparing the route card for this topic: step-by-step path, samples and legal basis. Press the button and we will tell you when it is out.",
   card_text_live="The route card is ready: step-by-step path, right/wrong samples and legal basis. PDF in Russian, English and Arabic, 790 ₽.", card_btn_live="Open the route card",
   notify="Tell me when it is out", notify_ready="Tell me when sales open",
   check_h="Questions about your situation?", check_text="We check your case individually and tell you what to fix before you apply.",
   check_btn="Check my situation", bot_open="Open in the Telegram bot", sub="Telegram channel “Consular Life”",
   cards_h="Route cards", back="All checklists", lang_other="Also in:",
   lang_names={"ru": "Русский", "en": "English", "ar": "العربية"},
   foot1="© 2026 Konsul-Bot. A private service, not affiliated with government bodies.",
   offer="Offer", privacy="Privacy policy", pdf_note="PDF, A4. For guidance only, not legal advice.",
   redirect="Redirecting…", cat_meta="Checklists for Russian visas: tourist, private, business, study, work and more. Free PDF."),
 "ar": dict(dir="rtl", locale="ar_AR", home="الرئيسية", blog="المدونة", cl="قوائم التحقق", nv="أي تأشيرة؟", nvp="/navigator/ar/", rc="بطاقات المسار", rcp="/r/ar/cards/",
   logo="Consul-Bot", skip="انتقل إلى المحتوى", top_bot="بوت تيليغرام",
   cat_title="قوائم تحقق مجانية للتأشيرات الروسية — Consul-Bot",
   cat_h1="قوائم تحقق مجانية: التأشيرات الروسية والشؤون القنصلية",
   cat_lede="اطبع القائمة وراجع بنودها قبل زيارة القنصلية. مجانًا ودون تسجيل، بالروسية والإنجليزية والعربية.",
   dl="تحميل PDF", inside="ما في القائمة", card_ready="بطاقة المسار جاهزة",
   card_soon="بطاقة المسار قيد الإعداد", card_h="بطاقة المسار لهذا الموضوع",
   card_text_ready="بطاقة المسار لهذا الموضوع جاهزة: الخطوات والنماذج والأساس القانوني. سيُفتح البيع على الموقع قريبًا. اضغط الزر وسنخبرك.",
   card_text_soon="نعدّ بطاقة المسار لهذا الموضوع: الخطوات والنماذج والأساس القانوني. اضغط الزر وسنخبرك عند صدورها.",
   card_text_live="بطاقة المسار جاهزة: الخطوات والنماذج الصحيحة والخاطئة والأساس القانوني. ملف PDF بالروسية والإنجليزية والعربية، 790 ₽.", card_btn_live="افتح بطاقة المسار",
   notify="أخبرني عند صدورها", notify_ready="أخبرني عند فتح البيع",
   check_h="هل لديك أسئلة عن وضعك؟", check_text="نفحص حالتك بشكل فردي ونقول ما يجب تصحيحه قبل التقديم.",
   check_btn="فحص وضعي", bot_open="افتح في بوت تيليجرام", sub="قناة «الحياة القنصلية» على تيليجرام",
   cards_h="بطاقات المسار", back="كل القوائم", lang_other="متوفر أيضًا بـ:",
   lang_names={"ru": "Русский", "en": "English", "ar": "العربية"},
   foot1="© 2026 Consul-Bot. خدمة خاصة غير تابعة لجهات حكومية.",
   offer="العقد", privacy="سياسة الخصوصية", pdf_note="ملف PDF بحجم A4. للإرشاد فقط وليس استشارة قانونية.",
   redirect="جارٍ التحويل…", cat_meta="قوائم تحقق للتأشيرات الروسية: سياحية وخاصة وتجارية ودراسية وعمل وغيرها. ملفات PDF مجانية."),
}
E = html.escape


FB = {"ru": ("/reviews/", "Отзывы", "/support/", "Сообщить о проблеме"),
      "en": ("/reviews/en/", "Reviews", "/support/en/", "Report a problem"),
      "ar": ("/reviews/ar/", "آراء العملاء", "/support/ar/", "الإبلاغ عن مشكلة")}


def cap(x):
    return x[:1].upper() + x[1:]
LANGS = ["ru", "en", "ar"]


def base(lang):
    return "/checklists/" if lang == "ru" else "/checklists/%s/" % lang


def utm(lang, slug):
    return "?utm_source=checklist&utm_medium=qr&utm_campaign=%s&utm_content=%s" % (slug, lang)


def rewrite(text, lang="ru"):
    """Для пробной папки: внутренние ссылки ведут на пробные страницы, а не на живой сайт."""
    import re
    if not PRE:
        return text
    text = re.sub(r'(["\'=(])/(checklists|r|navigator|proverka|reviews|support)/(?!pdf/)', lambda m: m.group(1) + PRE + "/" + m.group(2) + "/", text)
    blog = {"ru": "ru", "en": "en", "ar": "ar"}.get(lang, "ru")
    text = text.replace('href="/blog/"', 'href="%s/blog/%s/"' % (PRE, blog))
    text = text.replace('href="/"', 'href="%s/%s"' % (PRE, "" if lang == "ru" else lang + "/"))
    return text


def write(path, text):
    # Живой сайт оформлен заново (site/newsite): старый генератор не должен писать туда напрямую (урок 25.12.2026)
    if not PRE and os.path.realpath(path).startswith("/var/www/consulembassy"):
        raise SystemExit("СТОП: этот генератор не пишет на живой сайт, он вернёт старое оформление")
    if PRE:
        import re
        m = re.search(r'<html lang="(ru|en|ar)"', text)
        text = rewrite(text, m.group(1) if m else "ru")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def page(lang, title, desc, canon_path, alts, h1, lede, body, meta_kind="website", back=None, extra_head="", extra_body=""):
    t = T[lang]
    back_href, back_label = back or (base(lang), t["back"])
    alt_tags = "\n".join('<link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, p) for l, p in alts.items())
    langbar = " · ".join('<a href="%s" hreflang="%s" lang="%s">%s</a>' % (p, l, l, t["lang_names"][l])
                          for l, p in alts.items() if l != lang)
    if PRE:
        return page_new(lang, title, desc, canon_path, alt_tags, langbar, h1, lede, body, back_href, back_label, extra_head, extra_body, alts)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{canon_path}">
<meta name="theme-color" content="#16265a">
<meta property="og:type" content="{meta_kind}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:site_name" content="{E(t['logo'])}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}{canon_path}">
{alt_tags}
<link rel="stylesheet" href="/styles.css?v=blog3">
<link rel="stylesheet" href="/blog/blog.css?v=blog4">
<style>
.cl-list{{list-style:none;margin:0;padding:0;display:grid;gap:12px}}
.cl-item{{border:1px solid var(--line);border-radius:var(--r-md);padding:14px 16px;display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between}}
.cl-item a.cl-name{{font-weight:600;color:var(--ink);text-decoration:none}}
.cl-item a.cl-name:hover{{color:var(--accent)}}
.cl-item{{position:relative;transition:border-color .15s,box-shadow .15s}}.cl-item:hover{{border-color:var(--accent);box-shadow:0 2px 10px rgba(0,0,0,.08)}}
.cl-item a.cl-name::after{{content:"";position:absolute;inset:0;border-radius:inherit}}.cl-item a.cl-name:focus-visible::after{{outline:2px solid var(--accent);outline-offset:2px}}
.cl-badges a.cl-badge{{position:relative;z-index:1}}
.cl-badges{{display:flex;gap:8px;flex-wrap:wrap;font-size:13px}}
.cl-badge{{border:1px solid var(--line);border-radius:999px;padding:2px 10px;color:var(--muted)}}
.cl-badge--ok{{border-color:var(--accent);color:var(--accent)}}
a.cl-badge{{text-decoration:none;display:inline-flex;align-items:center;min-height:40px;padding:6px 16px}}
.cl-actions{{display:flex;gap:10px;flex-wrap:wrap;margin:var(--s3) 0 var(--s4)}}
.cl-box{{border:1px solid var(--line);border-radius:var(--r-md);padding:16px 18px;margin:var(--s4) 0}}
.cl-box h2{{margin:0 0 var(--s2)}}
</style>
{extra_head}
</head>
<body>
<a href="#top" class="skip-link">{E(t['skip'])}</a>

<header class="topbar">
  <div class="topbar__group">
    <a href="{BOT_MAIN}">{E(t['top_bot'])}</a>
    <a href="tel:+79997122515">+7 999 712-25-15</a>
  </div>
</header>

<div class="shell" id="top">
  <nav class="site-nav">
    <a href="/" class="site-nav__logo">{E(t['logo'])}</a>
    <a href="/blog/">{E(t['blog'])}</a>
    <a href="{base(lang)}">{E(t['cl'])}</a>
    <a href="{t['nvp']}">{E(t['nv'])}</a>
    <a href="{t['rcp']}">{E(t['rc'])}</a>
  </nav>

  <main class="article">
    <p style="max-width:760px;margin:0 auto;padding:8px var(--pad) 0;font-size:14px;color:var(--muted)">{E(t['lang_other'])} {langbar}</p>
    <article>
      <header class="article__header">
        <h1>{E(h1)}</h1>
        <p class="article__lede">{E(lede)}</p>
      </header>
      <div class="article__body">
{body}
      </div>
    </article>
    <nav class="breadcrumbs breadcrumbs--bottom">
      <a href="{back_href}">&larr; {E(back_label)}</a>
    </nav>
  </main>

  <footer class="site-footer">
    <p>{E(t['foot1'])}</p>
    <p><a href="{'/offer-en.html' if lang == 'en' else '/offer.html'}">{E(t['offer'])}</a> · <a href="/privacy.html">{E(t['privacy'])}</a> · <a href="{FB[lang][0]}">{E(FB[lang][1])}</a> · <a href="{FB[lang][2]}">{E(FB[lang][3])}</a></p>
  </footer>
</div>
{extra_body}
</body>
</html>
"""


def page_new(lang, title, desc, canon_path, alt_tags, langbar, h1, lede, body, back_href, back_label, extra_head, extra_body, alts=None):
    t = T[lang]
    alts = alts or {}
    pill = "".join(
        ('<span class="on">%s</span>' % l.upper()) if l == lang else
        ('<a href="%s" hreflang="%s">%s</a>' % (alts.get(l) or (PRE + ("/" if l == "ru" else "/%s/" % l)), l, l.upper()))
        for l in LANGS)
    home = PRE + ("/" if lang == "ru" else "/%s/" % lang)
    nav_items = [(home, t["home"]), (PRE + "/blog/" + lang + "/", t["blog"]), (PRE + base(lang), t["cl"]), (PRE + t["nvp"], t["nv"]), (PRE + t["rcp"], t["rc"])]
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' class="on"' if h.rstrip("/") == (PRE + canon_path).rstrip("/") else "", E(n)) for h, n in nav_items)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&amp;family=Caveat:wght@700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{PRE}/assets/pages.css?v=20261217b">
{extra_head}
</head>
<body class="np">
<a href="#top" class="skip-link">{E(t['skip'])}</a>
<div class="np__wrap" id="top">
  <header class="np__hero">
    <div class="np__bar">
      <a href="{home}" class="np__logo"><img src="{PRE}/assets/img/baa8be0306076d689db024ea1250786f.jpg" alt="Consulembassy" width="48" height="48" title="{E(t['home'])}"></a>
      <nav class="np__nav">{nav}</nav>
      <a class="np__cta" href="https://t.me/Consul3_bot?start=consul">{'✍ Написать консулу' if lang=='ru' else ('✍ Write to the consul' if lang=='en' else '✍ اكتب إلى القنصل')}</a>
      <div class="np__lang">{pill}</div>
    </div>
    <h1>{E(h1)}</h1>
    <p class="np__lede">{E(lede)}</p>
  </header>
  <main class="np__main">
    <article class="article"><div class="article__body">
{body}
    </div></article>
    <div class="cta cta--ask"><div class="cta__t"><b>{E(ASKB[lang][0])}</b><span>{E(ASKB[lang][1])}</span></div><div class="cta__b"><a class="btn btn--gold" href="https://t.me/Consul3_bot?start=consul">{E(ASKB[lang][2])}</a></div></div>
    <nav class="breadcrumbs breadcrumbs--bottom"><a href="{back_href}">&larr; {E(back_label)}</a></nav>
  </main>
  <footer class="np__foot">
    <p>{E(t['foot1'])}</p>
    <p><a href="{'/offer-en.html' if lang == 'en' else '/offer.html'}">{E(t['offer'])}</a> · <a href="/privacy.html">{E(t['privacy'])}</a> · <a href="{FB[lang][0]}">{E(FB[lang][1])}</a> · <a href="{FB[lang][2]}">{E(FB[lang][3])}</a></p>
  </footer>
</div>
<script src="{PRE}/assets/site.js?v=1"></script>
{extra_body}
</body>
</html>
"""


CARD_LIVE = {s: s for s in ("turisticheskaya-viza", "turisticheskaya-viza-13-stran", "viza-rodstvenniku", "chastnaya-viza", "delovaya-viza",
             "rabochaya-viza", "uchebnaya-viza", "gumanitarnaya-viza", "perenos-vizy", "obrazcy-dokumentov")}
PASSPORT_SLUGS = ("zagranpasport-vzroslyj", "zagranpasport-deti-do14", "zagranpasport-deti-14-18")
CARD_LIVE.update({s: s for s in PASSPORT_SLUGS})
CARD_LIVE.update({"vizovaya-anketa": "obrazcy-dokumentov", "pasport-dlya-vizy": "obrazcy-dokumentov", "foto-na-vizu": "obrazcy-dokumentov",
                  "kak-chitat-vizu": "obrazcy-dokumentov", "viza-v-rossiyu": "cards", "otkaz-v-vize": "cards"})


PASS_CHECK = {"ru": "Проверка документов на паспорт", "en": "Passport document check", "ar": "فحص مستندات جواز السفر"}


def card_status(e):
    return e.get("card", {}).get("status", "soon")


def build_catalog(lang, items):
    t = T[lang]
    rows = []
    for e in items:
        slug = e["slug"]
        live = slug in CARD_LIVE
        if live:
            href = "/r/%s%s/?utm_source=checklist&utm_medium=catalog&utm_campaign=%s&utm_content=%s" % (
                "" if lang == "ru" else lang + "/", CARD_LIVE[slug], slug, lang)
            badge = '<a class="cl-badge cl-badge--ok" href="%s">%s</a>' % (E(href), E(t["card_ready"]))
        else:
            badge = '<span class="cl-badge">%s</span>' % E(t["card_soon"])
        rows.append(
            '<li class="cl-item"><a class="cl-name" href="%s%s/">%s</a>'
            '<span class="cl-badges"><span class="cl-badge cl-badge--ok cl-pdf">PDF</span>%s</span></li>'
            % (base(lang), slug, E(cap(e["title"][lang])), badge))
    groups = (("cl-visa", {"ru": "Визы в Россию", "en": "Visas to Russia", "ar": "التأشيرات إلى روسيا"}[lang],
               [r for r, e in zip(rows, items) if e["slug"] not in PASSPORT_SLUGS], ' id="cards"'),
              ("cl-passport", {"ru": "Загранпаспорт", "en": "Foreign passport", "ar": "جواز السفر الخارجي"}[lang],
               [r for r, e in zip(rows, items) if e["slug"] in PASSPORT_SLUGS], ""))
    body = "".join('        <h2 id="%s">%s</h2>\n        <ul class="cl-list"%s>\n          %s\n        </ul>\n'
                   % (gid, E(head), extra, "\n          ".join(rs)) for gid, head, rs, extra in groups if rs)
    body += ('        <div class="cl-actions"><a class="btn btn--tg" href="%s?start=catalog_%s">%s</a>'
             '<a class="btn btn--tg" href="%s">%s</a></div>\n' % (BOT_LIB, lang, E(t["bot_open"]), CHANNEL, E(t["sub"])))
    alts = {l: base(l) for l in LANGS}
    return page(lang, t["cat_title"], t["cat_meta"], base(lang), alts, t["cat_h1"], t["cat_lede"], body)


PCAT = {"ru": ("Чек-листы на загранпаспорт за границей", "Выберите возраст, распечатайте лист и пройдите по пунктам до визита в консульство. Бесплатно, без регистрации.", "Все чек-листы, включая визы"),
        "en": ("Russian passport abroad: checklists", "Choose the age, print the sheet and go through it before visiting the consulate. Free, no registration.", "All checklists, including visas"),
        "ar": ("قوائم التحقق لجواز السفر الروسي في الخارج", "اختاروا العمر واطبعوا القائمة وراجعوها قبل زيارة القنصلية. مجاناً ودون تسجيل.", "كل قوائم التحقق، بما فيها التأشيرات")}


def build_passport_catalog(lang, items):
    """/checklists/zagranpasport/: только паспортные чек-листы (решение Александра 26.12.2026)."""
    t = T[lang]; h, lede, allb = PCAT[lang]; rows = []
    by = {e["slug"]: e for e in items}
    for slug in PASSPORT_SLUGS:
        href = "/r/%s%s/?utm_source=checklist&utm_medium=catalog&utm_campaign=%s&utm_content=%s" % ("" if lang == "ru" else lang + "/", slug, slug, lang)
        rows.append('<li class="cl-item"><a class="cl-name" href="%s%s/">%s</a><span class="cl-badges"><span class="cl-badge cl-badge--ok cl-pdf">PDF</span>'
                    '<a class="cl-badge cl-badge--ok" href="%s">%s</a></span></li>' % (base(lang), slug, E(cap(by[slug]["title"][lang])), E(href), E(t["card_ready"])))
    body = '        <ul class="cl-list">\n          %s\n        </ul>\n' % "\n          ".join(rows)
    body += ('        <div class="cta cta--check"><div class="cta__t"><b>%s</b><span>%s</span></div><div class="cta__b"><a class="btn btn--gold" href="/proverka-pasporta/%s?utm_source=checklist&utm_medium=catalog&utm_campaign=zagranpasport">%s</a></div></div>\n'
             % (E(PASS_CHECK[lang]), E(t["check_text"]), "" if lang == "ru" else lang + "/", E(ORDERB[lang])))
    body += '        <div class="cl-actions"><a class="btn btn--tg" href="%s">%s</a></div>\n' % (base(lang), E(allb))
    return page(lang, h, h + ". " + lede, base(lang) + "zagranpasport/", {l: base(l) + "zagranpasport/" for l in LANGS}, h, lede, body)


def build_topic(lang, e):
    t = T[lang]
    slug = e["slug"]
    title = cap(e["title"][lang])
    ready = card_status(e) == "ready"
    pdf = "/checklists/pdf/%s.%s.pdf" % (slug, lang)
    if slug in CARD_LIVE:
        card_href = "/r/%s%s/?utm_source=checklist&utm_medium=page&utm_campaign=%s&utm_content=%s" % ("" if lang == "ru" else lang + "/", CARD_LIVE[slug], slug, lang)
    else:
        card_href = "%s?start=notify_%s_%s" % (BOT_LIB, slug, lang)
    inside = "".join("<li>%s</li>" % E(h) for h in e["sections"][lang])
    if slug in CARD_LIVE:
        # платная карта: яркая синяя плашка, целиком ссылка, цена зелёная
        txt = E(t["card_text_live"]).replace("790 ₽", '<b class="cl-price">790 ₽</b>')
        card_html = ('<a class="cl-card" href="%s"><h2>%s</h2><p>%s</p><span class="cl-card__b">%s &rarr;</span></a>'
                     % (card_href, E(t["card_h"]), txt, E(t["card_btn_live"])))
    else:
        card_html = ('<div class="cl-box"><h2>%s</h2><p>%s</p><p><a class="btn btn--primary" href="%s">%s</a></p></div>'
                     % (E(t["card_h"]), E(t["card_text_ready"] if ready else t["card_text_soon"]), card_href,
                        E(t["notify_ready"] if ready else t["notify"])))
    body = (
        '        <div class="cl-grid"><div class="cl-in"><h2>%s</h2><ul class="cl-in__list">%s</ul></div>\n'
        '        <aside class="cl-dl"><span class="cl-dl__tag">%s</span><b>%s</b>'
        '<a class="btn btn--primary" href="%s" download>%s</a>'
        '<a class="btn btn--tg" href="%s?start=cl_%s_%s">%s</a></aside></div>\n'
        '        %s\n'
        '        <div class="cta cta--check"><div class="cta__t"><b>%s</b><span>%s</span></div>'
        '<div class="cta__b"><a class="btn btn--gold" href="%s">%s</a></div></div>\n'
        % (E(t["inside"]), inside, E(PDFTAG[lang][0]), E(PDFTAG[lang][1]),
           pdf, E(t["dl"]), BOT_LIB, slug, lang, E(t["bot_open"]),
           card_html,
           E(PASS_CHECK[lang] if slug in PASSPORT_SLUGS else t["check_btn"]), E(t["check_text"]),
           ("/proverka-pasporta/%s?utm_source=checklist&utm_medium=button&utm_campaign=%s" % ("" if lang == "ru" else lang + "/", slug)) if slug in PASSPORT_SLUGS else SIT_URL % lang, E(ORDERB[lang])))
    alts = {l: base(l) + slug + "/" for l in LANGS}
    return page(lang, "%s — %s" % (title, t["cl"]), "%s. %s" % (title, t["cat_lede"]),
                base(lang) + slug + "/", alts, title, t["cat_lede"], body)


def redirect_page(lang, target, noun):
    t = T[lang]
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="UTF-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0;url={E(target)}">
<link rel="canonical" href="{SITE}{E(target.split('?')[0])}">
<title>{E(t['redirect'])}</title></head>
<body><p><a href="{E(target)}">{E(t['redirect'])}</a></p>
<script>location.replace({json.dumps(target)});</script></body></html>
"""


def main():
    if not os.environ.get("NEWPRE") and not os.environ.get("OLD_LOOK"):
        print("OLD_LOOK_BLOCKED: старый вид и без Метрики. Собирать через site/build_catalog_live.py"); return 1
    manifest = json.load(open(ROOT + "/manifest.json", encoding="utf-8"))
    by = {e["slug"]: e for e in manifest}
    missing = [s for s in ORDER if s not in by]
    if missing:
        print("MISSING", missing); return 1
    items = [by[s] for s in ORDER]
    n = 0
    for lang in LANGS:
        write(CH + base(lang)[len("/checklists"):] + "index.html", build_catalog(lang, items)); n += 1
        write(CH + base(lang)[len("/checklists"):] + "zagranpasport/index.html", build_passport_catalog(lang, items)); n += 1
        rpref = "/r/" if lang == "ru" else "/r/%s/" % lang
        write(OUT + rpref + "cards/index.html",
              redirect_page(lang, base(lang) + utm(lang, "cards") + "#cards", "cards")); n += 1
        for e in items:
            s = e["slug"]
            write(CH + base(lang)[len("/checklists"):] + s + "/index.html", build_topic(lang, e)); n += 1
            if s not in PASSPORT_SLUGS:  # /r/<слаг> паспортных тем ведёт на платную карту (build_cards), не на чек-лист
                write(OUT + rpref + s + "/index.html",
                      redirect_page(lang, base(lang) + s + "/" + utm(lang, s), s)); n += 1
    os.makedirs(CH + "/pdf", exist_ok=True)
    for f in os.listdir(ROOT + "/pdf"):
        if f.endswith(".pdf"):
            shutil.copyfile(ROOT + "/pdf/" + f, CH + "/pdf/" + f); n += 1
    import zipfile
    for lang in LANGS:
        zp = CH + "/pdf/consulembassy-checklists.%s.zip" % lang
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
            for slug in ORDER:
                z.write(ROOT + "/pdf/%s.%s.pdf" % (slug, lang), "%02d-%s.pdf" % (ORDER.index(slug), slug))
        n += 1
    print("PAGES_OK", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
