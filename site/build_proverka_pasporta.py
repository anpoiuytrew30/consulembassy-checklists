#!/usr/bin/env python3
"""Страница услуги «Проверка документов на паспорт»: /proverka-pasporta/, /proverka-pasporta/en/, /proverka-pasporta/ar/. Идемпотентен."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site as B

E = B.E
ORDER_URL = B.SITE + "/anketa.html?service=passport_check&utm_source=landing&utm_medium=page&lang=%s"

P = {
 "ru": dict(
  title="Проверка документов на паспорт: письменный разбор до визита в консульство — Консул-бот",
  desc="Письменный разбор Ваших документов на загранпаспорт до визита в консульство: что верно, чего не хватает и что сделать до подачи. 1 499 ₽, ответ в течение суток, срочно за 5 часов.",
  h1="Проверка документов на паспорт",
  lede="Письменный разбор документов на загранпаспорт до визита в консульство: что верно, чего не хватает и что сделать до подачи. Для взрослых и для детей.",
  who_h="Кому подойдёт",
  who=["Вы не уверены, что собрали полный комплект документов на загранпаспорт.",
       "Ситуация нестандартная: паспорт утрачен или просрочен, другое написание фамилии, документы на ребёнка.",
       "Не хотите ехать в консульство и получить отказ из-за мелочи."],
  how_h="Как это работает",
  how=["Отвечаете на несколько вопросов: на кого оформляется паспорт (взрослый, ребёнок от 14 до 17 лет или до 14 лет), консульство, на какой срок паспорт.",
       "Прикладываете документы, которые собираетесь нести в консульство, и пишете, что Вас смущает.",
       "Оплачиваете услугу.",
       "Получаете письменный ответ в удобном Вам мессенджере: что верно, чего не хватает, что исправить и в каком порядке действовать."],
  get_h="Что Вы получите",
  get=["Список замечаний по Вашим документам.",
       "Что именно исправить или добавить до подачи, включая нужные заявления.",
       "Порядок действий по шагам."],
  price_h="Стоимость и сроки",
  price=["Стоимость: <strong>1&nbsp;499&nbsp;₽</strong> (для оплаты в долларах — около 17&nbsp;$, сумма ориентировочная и зависит от курса конвертации Вашего банка).",
         "Срок: обычно в течение суток с момента оплаты.",
         "Срочная проверка: в течение <strong>5 часов</strong>, стоимость вдвое выше. Срочные заявки принимаются с понедельника по пятницу с 8:00 до 22:00 по московскому времени."],
  note_h="Важно",
  note="Проверка носит информационный характер. Решение о выдаче визы, паспорта или другого документа принимает консульское учреждение, исполнитель его не гарантирует. Условия оказания услуги — в <a href=\"/offer.html\">оферте</a>.",
  cta="Заказать проверку", free="Сначала посмотрите бесплатные чек-листы", free_url="/checklists/zagranpasport/"),
 "en": dict(
  title="Review of your documents for a foreign passport: a written check before you visit the consulate — Konsul-Bot",
  desc="A written review of your documents for a Russian foreign passport before you visit the consulate: what is correct, what is missing and what to do first. 17 USD, answer within a day, urgent in 5 hours.",
  h1="Review of your documents for a foreign passport",
  lede="A written review of your documents for a foreign passport before you visit the consulate: what is correct, what is missing and what to do before you apply. For adults and children.",
  who_h="Who it is for",
  who=["You are not sure your set of documents for the passport is complete.",
       "Your case is unusual: a lost or expired passport, a different spelling of your name, documents for a child.",
       "You do not want to go to the consulate and be refused over a small detail."],
  how_h="How it works",
  how=["Answer a few questions: who the passport is for (an adult, a child aged 14 to 17 or a child under 14), the consulate and the passport term.",
       "Attach the documents you plan to take to the consulate and tell us what worries you.",
       "Pay for the service.",
       "Receive a written answer in your messenger: what is correct, what is missing, what to fix and in what order to act."],
  get_h="What you get",
  get=["A list of remarks on your documents.",
       "What exactly to fix or add before you apply, including the statements you need.",
       "A step-by-step order of actions."],
  price_h="Price and timing",
  price=["Price: <strong>17&nbsp;USD</strong> (1,499&nbsp;RUB if you pay in roubles). The dollar amount is approximate and depends on the conversion rate of your bank.",
         "Timing: usually within a day of payment.",
         "Urgent review: within <strong>5 hours</strong>, at double the price. Urgent requests are accepted Monday to Friday, 8:00 to 22:00 Moscow time."],
  note_h="Important",
  note="The review is for information only. The decision on a visa, passport or other document is made by the consular office, and the service provider does not guarantee it. The terms of the service are in the <a href=\"/offer-en.html\">offer</a>.",
  cta="Order a review", free="First look at the free checklists", free_url="/checklists/en/zagranpasport/"),
 "ar": dict(
  title="مراجعة مستنداتكم لجواز السفر: فحص مكتوب قبل زيارة القنصلية — بوت القنصلية",
  desc="مراجعة مكتوبة لمستنداتكم لجواز السفر الروسي قبل زيارة القنصلية: ما هو صحيح، وما الناقص، وماذا تفعلون قبل التقديم. 17 دولارًا، الجواب خلال يوم، وبشكل عاجل خلال 5 ساعات.",
  h1="مراجعة مستنداتكم لجواز السفر",
  lede="مراجعة مكتوبة لمستنداتكم لجواز السفر قبل زيارة القنصلية: ما هو صحيح، وما الناقص، وماذا تفعلون قبل التقديم. للبالغين وللأطفال.",
  who_h="لمن هذه الخدمة",
  who=["لستم متأكدين من اكتمال مجموعة مستنداتكم لجواز السفر.",
       "وضعكم غير معتاد: جواز مفقود أو منتهي، أو كتابة مختلفة للاسم، أو مستندات لطفل.",
       "لا تريدون الذهاب إلى القنصلية والحصول على رفض بسبب تفصيل صغير."],
  how_h="كيف تعمل الخدمة",
  how=["تجيبون عن بضعة أسئلة: لمن يُصدَر الجواز (بالغ، أو طفل من 14 إلى 17 عامًا، أو طفل دون 14 عامًا)، والقنصلية، ومدة الجواز.",
       "تُرفقون المستندات التي تنوون تقديمها إلى القنصلية وتكتبون ما يقلقكم.",
       "تدفعون ثمن الخدمة.",
       "تستلمون جوابًا مكتوبًا في تطبيق المراسلة الذي تختارونه: ما هو صحيح، وما الناقص، وما الذي يجب تصحيحه، وبأي ترتيب تتصرفون."],
  get_h="ماذا تحصلون",
  get=["قائمة بالملاحظات على مستنداتكم.",
       "ما الذي يجب تصحيحه أو إضافته قبل التقديم، بما في ذلك الطلبات اللازمة.",
       "ترتيب الخطوات بالتفصيل."],
  price_h="السعر والمدة",
  price=["السعر: <strong>17&nbsp;دولارًا</strong> تقريبًا (1&nbsp;499 روبلًا عند الدفع بالروبل). المبلغ بالدولار تقريبي ويتوقف على سعر الصرف الذي يطبقه بنككم.",
         "المدة: عادة خلال يوم من الدفع.",
         "المراجعة العاجلة: خلال <strong>5 ساعات</strong> وبضعف السعر. تُقبل الطلبات العاجلة من الاثنين إلى الجمعة من الساعة 8:00 إلى 22:00 بتوقيت موسكو."],
  note_h="مهم",
  note="المراجعة ذات طابع إعلامي. قرار منح التأشيرة أو الجواز أو أي وثيقة أخرى تتخذه المؤسسة القنصلية، ولا يضمنه مقدّم الخدمة. شروط الخدمة في <a href=\"/offer.html\">العرض العام</a>.",
  cta="اطلبوا المراجعة", free="ابدؤوا بقوائم التحقق المجانية", free_url="/checklists/ar/zagranpasport/"),
}


def path(lang):
    return "/proverka-pasporta/" if lang == "ru" else "/proverka-pasporta/%s/" % lang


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
    print("PROVERKA_PASPORTA_OK", n)


if __name__ == "__main__":
    main()
