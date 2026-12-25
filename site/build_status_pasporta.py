#!/usr/bin/env python3
"""Страница услуги «Проверка документов на паспорт»: /status-pasporta/, /status-pasporta/en/, /status-pasporta/ar/. Идемпотентен."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site as B

E = B.E
ORDER_URL = B.SITE + "/anketa.html?service=passport_status&utm_source=landing&utm_medium=page&lang=%s"

P = {
 "ru": dict(
  title="Проверка готовности загранпаспорта: на какой стадии Ваш паспорт — Консул-бот",
  desc="Узнаем, на какой стадии готовности находится Ваш загранпаспорт: запрос в уполномоченный орган, результат в течение суток. 450 ₽.",
  h1="Проверка готовности загранпаспорта",
  lede="Узнаем, на какой стадии готовности находится Ваш загранпаспорт, поданный в консульском учреждении за границей.",
  who_h="Кому подойдёт",
  who=["Вы подали документы на загранпаспорт и не знаете, готов ли он.",
       "Не хотите ехать в консульство впустую или ждать ответа неделями."],
  how_h="Как это работает",
  how=["Нажимаете «Проверить готовность» и выбираете, где Вам удобнее продолжить: на сайте или в Telegram.",
       "Отвечаете на несколько вопросов: консульство, дата подачи, данные заявителя.",
       "Оплачиваете услугу.",
       "Мы отправляем запрос в уполномоченный орган и сообщаем результат."],
  get_h="Что Вы получите",
  get=["Сведения о стадии готовности Вашего загранпаспорта.",
       "Подсказку, что делать дальше."],
  price_h="Стоимость и сроки",
  price=["Стоимость: <strong>450&nbsp;₽</strong>, онлайн.", "Срок: результат в течение суток."],
  note_h="Важно",
  note="Услуга информационная. Решение о выдаче паспорта принимает уполномоченный орган. Условия оказания услуг изложены в <a href=\"/offer.html\">оферте</a>.",
  cta="Проверить готовность", free="Маршрутные карты по загранпаспорту", free_url="/r/cards/#cards-passport"),
 "en": dict(
  title="Passport readiness check: where your foreign passport stands — Konsul-Bot",
  desc="We find out at what stage your Russian foreign passport is: a request to the authorised body, the result within a day. 450 RUB.",
  h1="Passport readiness check",
  lede="We find out at what stage your foreign passport is, if you applied for it at a Russian consular office abroad.",
  who_h="Who it is for",
  who=["You applied for a foreign passport and do not know whether it is ready.",
       "You do not want to go to the consulate for nothing or wait for weeks for an answer."],
  how_h="How it works",
  how=["Press “Check readiness” and choose where it is more convenient to continue: on the website or in Telegram.",
       "Answer a few questions: the consulate, the date of application, the applicant's details.",
       "Pay for the service.",
       "We send a request to the authorised body and tell you the result."],
  get_h="What you get",
  get=["Information on the stage your foreign passport has reached.", "A hint on what to do next."],
  price_h="Price and timing",
  price=["Price: <strong>450&nbsp;RUB</strong>, online. The amount in your currency depends on your bank's rate.", "Timing: the result within a day."],
  note_h="Important",
  note="The service is for information only. The decision to issue a passport is made by the authorised body. The terms of the service are set out in the <a href=\"/offer-en.html\">offer</a>.",
  cta="Check readiness", free="Route cards for the foreign passport", free_url="/r/en/cards/#cards-passport"),
 "ar": dict(
  title="التحقق من جاهزية جواز السفر: أين وصل جوازكم — بوت القنصلية",
  desc="نستعلم عن مرحلة جاهزية جواز سفركم الروسي: طلب إلى الجهة المختصة والنتيجة خلال يوم. 450 روبلًا.",
  h1="التحقق من جاهزية جواز السفر",
  lede="نستعلم عن المرحلة التي وصل إليها جواز سفركم إذا قدّمتم الطلب في مؤسسة قنصلية روسية في الخارج.",
  who_h="لمن هذه الخدمة",
  who=["قدّمتم طلب جواز السفر ولا تعلمون إن كان جاهزًا.",
       "لا تريدون الذهاب إلى القنصلية دون جدوى أو الانتظار أسابيع للحصول على جواب."],
  how_h="كيف تعمل الخدمة",
  how=["تضغطون «تحقق من الجاهزية» وتختارون الأنسب لكم: الموقع أو تيليغرام.",
       "تجيبون عن بضعة أسئلة: القنصلية وتاريخ التقديم وبيانات مقدّم الطلب.",
       "تدفعون ثمن الخدمة.",
       "نرسل طلبًا إلى الجهة المختصة ونخبركم بالنتيجة."],
  get_h="ماذا تحصلون",
  get=["معلومات عن المرحلة التي وصل إليها جواز سفركم.", "إرشاد لما يجب فعله بعد ذلك."],
  price_h="السعر والمدة",
  price=["السعر: <strong>450&nbsp;روبلًا</strong>، عبر الإنترنت. المبلغ بعملتكم يتوقف على سعر صرف مصرفكم.", "المدة: النتيجة خلال يوم."],
  note_h="مهم",
  note="الخدمة ذات طابع إعلامي. قرار إصدار الجواز تتخذه الجهة المختصة. شروط الخدمة مبينة في <a href=\"/offer-en.html\">العرض</a>.",
  cta="تحقق من الجاهزية", free="بطاقات المسار لجواز السفر", free_url="/r/ar/cards/#cards-passport"),
}


def path(lang):
    return "/status-pasporta/" if lang == "ru" else "/status-pasporta/%s/" % lang


def li(items):
    return "<ul>" + "".join("<li>%s</li>" % (x if "<" in x else E(x)) for x in items) + "</ul>"


def build(lang):
    p = P[lang]
    alts = {l: path(l) for l in B.LANGS}
    body = ('        <h2>%s</h2>\n        %s\n        <h2>%s</h2>\n        <ol>%s</ol>\n'
            '        <h2>%s</h2>\n        %s\n        <h2>%s</h2>\n        %s\n'
            '        <div class="cta cta--check"><div class="cta__t"><b>%s</b><span>%s</span></div><div class="cta__b"><a class="btn btn--gold" href="%s">%s</a> '
            '<a class="btn btn--ghost" href="%s">%s</a></div></div>\n'
            '        <div class="cl-box"><h2>%s</h2><p>%s</p></div>\n') % (
        E(p["who_h"]), li(p["who"]), E(p["how_h"]),
        "".join("<li>%s</li>" % E(x) for x in p["how"]),
        E(p["get_h"]), li(p["get"]), E(p["price_h"]), li(p["price"]),
        E(p["h1"]), E(p["lede"]), E(ORDER_URL % lang), E(p["cta"]), E(p["free_url"]), E(p["free"]),
        E(p["note_h"]), p["note"])
    html = B.page(lang, p["title"], p["desc"], path(lang), alts, p["h1"], p["lede"], body)
    html = re.sub(r'\s*<nav class="breadcrumbs breadcrumbs--bottom">.*?</nav>', "", html, flags=re.S)
    return html


def main():
    if not os.environ.get("NEWPRE") and not os.environ.get("OLD_LOOK"):
        print("OLD_LOOK_BLOCKED: старый вид и без Метрики. Собирать через site/build_catalog_live.py"); return 1
    n = 0
    for lang in B.LANGS:
        B.write(B.OUT + path(lang) + "index.html", build(lang)); n += 1
    # карта сайта
    sp = B.OUT + "/sitemap.xml"
    if os.path.exists(sp):
        import datetime
        s = open(sp, encoding="utf-8").read()
        add = ""
        for lang in B.LANGS:
            loc = B.SITE + path(lang)
            if "<loc>%s</loc>" % loc not in s:
                add += "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (loc, datetime.date.today().isoformat())
        if add:
            open(sp, "w", encoding="utf-8").write(s.replace("</urlset>", add + "</urlset>"))
    print("STATUS_PASPORTA_OK", n)


if __name__ == "__main__":
    main()
