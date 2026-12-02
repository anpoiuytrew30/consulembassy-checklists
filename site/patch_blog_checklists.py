#!/usr/bin/env python3
"""Блок «Бесплатный чек-лист по этой теме» в статьях блога (RU, EN, AR). Идемпотентен: повторный запуск ничего не меняет.
Вставляется перед «Читайте также» (article__related), а если его нет, перед article__cta."""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.environ.get("OUT", "/var/www/consulembassy")
MAN = {e["slug"]: e for e in json.load(open(ROOT + "/manifest.json", encoding="utf-8"))}

RU = {
 "vizovaya-anketa-pravilno-i-nepravilno": ["vizovaya-anketa"],
 "foto-na-vizu-pravilno-i-nepravilno": ["foto-na-vizu"],
 "trebovaniya-k-pasportu-dlya-rossijskoj-vizy": ["pasport-dlya-vizy"],
 "kak-chitat-rossiyskuyu-vizu": ["kak-chitat-vizu"],
 "uvedomlenie-o-vnzh-i-vtorom-grazhdanstve": ["konsulskiy-uchet"],
 "perenos-vizy-v-novyj-pasport-dlya-inostrantsa": ["perenos-vizy"],
 "viza-dlya-polucheniya-rvp-v-rossiyu-dlya-inostrantsa": ["viza-rvp"],
 "viza-v-tselyah-ubezhishcha-v-rossiyu-dlya-inostrantsa": ["viza-ubezhishche"],
 "gumanitarnaya-viza-v-rossiyu-dlya-inostrantsa": ["gumanitarnaya-viza"],
 "rabochaya-viza-v-rossiyu-dlya-inostrantsa": ["rabochaya-viza"],
 "uchebnaya-viza-v-rossiyu-dlya-inostrantsa": ["uchebnaya-viza"],
 "turisticheskaya-viza-osobyj-poryadok": ["turisticheskaya-viza-13-stran"],
 "turisticheskaya-viza-v-rossiyu-dlya-inostrantsa": ["turisticheskaya-viza"],
 "delovaya-viza-v-rossiyu-dlya-inostrantsa": ["delovaya-viza"],
 "viza-dlya-blizkogo-rodstvennika-grazhdanina-rossii": ["viza-rodstvenniku"],
 "chastnaya-viza-v-rossiyu-priglashenie": ["chastnaya-viza", "priglashenie"],
 "priglashenie-pravilno-i-nepravilno": ["priglashenie"],
 "viza-dlya-inostrantsa-osnovaniya": ["viza-v-rossiyu"],
 "viza-v-rossiyu-otkaz-v-prieme-dokumentov": ["otkaz-v-vize"],
 "viza-v-rossiyu-vzglyad-iznutri": ["otkaz-v-vize"],
 "konsulskiy-uchet-vzglyad-iznutri": ["konsulskiy-uchet"],
 "konsulskiy-uchet-chem-ne-pomozhet": ["konsulskiy-uchet"],
 "konsulskiy-uchet-kak-podat-pravilno": ["konsulskiy-uchet"],
}
EN = {  # одинаковые адреса для /blog/en/ и /blog/ar/
 "russian-visa-invitation-right-and-wrong": ["priglashenie"],
 "russian-visa-form-right-and-wrong": ["vizovaya-anketa"],
 "russian-visa-photo-right-and-wrong": ["foto-na-vizu"],
 "passport-requirements-for-russian-visa": ["pasport-dlya-vizy"],
 "how-to-read-russian-visa-fields-explained": ["kak-chitat-vizu"],
 "notify-russia-second-citizenship-or-residence-permit": ["konsulskiy-uchet"],
 "transferring-russian-visa-to-new-passport": ["perenos-vizy"],
 "russian-temporary-residence-permit-visa-grounds-and-validity": ["viza-rvp"],
 "russian-asylum-visa-grounds-and-validity": ["viza-ubezhishche"],
 "russian-humanitarian-visa-grounds-and-validity": ["gumanitarnaya-viza"],
 "russian-work-visa-grounds-and-validity": ["rabochaya-viza"],
 "russian-student-visa-grounds-and-validity": ["uchebnaya-viza"],
 "russian-tourist-visa-special-procedure": ["turisticheskaya-viza-13-stran"],
 "russian-tourist-visa-grounds-and-validity": ["turisticheskaya-viza"],
 "russian-business-visa-grounds-and-validity": ["delovaya-viza"],
 "russian-visa-for-close-relative-of-russian-citizen": ["viza-rodstvenniku"],
 "russian-visa-types-and-grounds": ["viza-v-rossiyu"],
 "private-visa-to-russia-invitation": ["chastnaya-viza", "priglashenie"],
 "visa-refused-or-documents-not-accepted": ["otkaz-v-vize"],
 "why-russian-consulate-refuses-visa": ["otkaz-v-vize"],
}
TXT = {
 "ru": ("Бесплатный чек-лист по этой теме", "Распечатайте лист и пройдите по пунктам до обращения в консульство. PDF, без регистрации.", "/checklists/"),
 "en": ("Free checklist on this topic", "Print the sheet and go through the items before you contact the consulate. PDF, no sign-up.", "/checklists/en/"),
 "ar": ("قائمة تحقق مجانية حول هذا الموضوع", "اطبع القائمة وراجع بنودها قبل مراجعة القنصلية. ملف PDF ودون تسجيل.", "/checklists/ar/"),
}
E = html.escape
res = dict(patched=0, have=0, nofile=[], noanchor=[])


def block(lang, slugs):
    h, p, base = TXT[lang]
    items = ""
    for s in slugs:
        title = MAN[s]["title"][lang]
        title = title[:1].upper() + title[1:]
        href = "%s%s/?utm_source=blog&utm_medium=checklist_block&utm_campaign=%s&utm_content=%s" % (base, s, s, lang)
        items += '<li><a href="%s">%s</a></li>' % (E(href), E(title))
    return ('<aside class="article__checklist" style="margin:32px 0;padding:20px 24px;border-inline-start:4px solid #d4a63e;'
            'background:rgba(212,166,62,.10)"><h2 style="margin-top:0">\U0001F4CB %s</h2><p>%s</p><ul>%s</ul></aside>\n' % (E(h), E(p), items))


def patch(path, lang, slugs):
    if not os.path.isfile(path):
        res["nofile"].append(path.replace(OUT, "")); return
    t = open(path, encoding="utf-8").read()
    if "article__checklist" in t:
        res["have"] += 1; return
    for a in ('<aside class="article__related"', '<aside class="article__cta"'):
        if t.count(a) == 1:
            t = t.replace(a, block(lang, slugs) + a, 1)
            open(path, "w", encoding="utf-8").write(t)
            res["patched"] += 1; return
    res["noanchor"].append(path.replace(OUT, ""))


for slug, cl in RU.items():
    patch("%s/blog/%s/index.html" % (OUT, slug), "ru", cl)
for lang in ("en", "ar"):
    for slug, cl in EN.items():
        patch("%s/blog/%s/%s/index.html" % (OUT, lang, slug), lang, cl)
print("BLOG_PATCHED", res["patched"], "уже было", res["have"])
if res["nofile"]:
    print("НЕТ ФАЙЛА", " ".join(res["nofile"]))
if res["noanchor"]:
    print("НЕТ ЯКОРЯ", " ".join(res["noanchor"]))
