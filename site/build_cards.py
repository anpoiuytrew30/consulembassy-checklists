#!/usr/bin/env python3
"""Витрины маршрутных карт для consulembassy.ru (RU/EN/AR).

Запускается после build_site.py (использует его оформление и тексты). Пишет в OUT:
  /r/cards/, /r/en/cards/, /r/ar/cards/             список всех карт
  /r/<карта>/, /r/en/<карта>/, /r/ar/<карта>/       витрина карты (кнопка «Купить») или «Готовится» с подпиской
  /r/<тема чек-листа>/ ...                          перенаправления для QR и кнопок чек-листов
  /cards/order/, /cards/en/order/, /cards/ar/order/  страница заказа (скачивание на 24 часа, скидки на другие языки)
  /cards/cancel/ ...                                 страница после отмены оплаты
Идемпотентен. Оформление берётся из /styles.css и /blog/blog.css сайта.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_site as bs  # noqa: E402
from build_site import E, T, LANGS, write, page, SITE  # noqa: E402

OUT = bs.OUT
PRICE = 790
DISC2, DISC3 = 50, 70

# slug, ready, pages {ru,en,ar}, titles, short descriptions
CARDS = [
    dict(slug="turisticheskaya-viza", ready=True, pages=dict(ru=24, en=24, ar=24),
         title=dict(ru="Туристическая виза в Россию (обычный порядок)",
                    en="Tourist visa to Russia (ordinary procedure)",
                    ar="التأشيرة السياحية إلى روسيا (الإجراء العادي)"),
         desc=dict(ru="Для граждан всех стран, кроме 13 стран особого порядка: два пути подтверждения (туроператор или гостиница), документы, образцы и типичные ошибки.",
                   en="For citizens of all countries except the 13 with a special procedure: two ways to confirm the trip (tour operator or hotel), documents, samples and common mistakes.",
                   ar="لمواطني جميع الدول عدا الدول الثلاث عشرة ذات الإجراء الخاص: طريقان لتأكيد الرحلة (شركة سياحة أو فندق) والمستندات والنماذج والأخطاء الشائعة.")),
    dict(slug="turisticheskaya-viza-13-stran", ready=True, pages=dict(ru=20, en=22, ar=21),
         title=dict(ru="Туристическая виза в Россию для граждан 13 стран",
                    en="Tourist visa to Russia for citizens of 13 countries",
                    ar="التأشيرة السياحية إلى روسيا لمواطني 13 دولة"),
         desc=dict(ru="Особый порядок для 13 стран: что требуется, как проходит проверка, образцы документов и пример отказа.",
                   en="The special procedure for 13 countries: requirements, how the check works, document samples and a sample refusal.",
                   ar="الإجراء الخاص لثلاث عشرة دولة: المتطلبات وكيفية الفحص ونماذج المستندات ونموذج رفض.")),
    dict(slug="viza-rodstvenniku", ready=True, pages=dict(ru=22, en=21, ar=21),
         title=dict(ru="Частная виза в Россию к близким родственникам",
                    en="Private visa to Russia for close relatives",
                    ar="التأشيرة الخاصة إلى روسيا للأقارب المقرّبين"),
         desc=dict(ru="Приглашение по заявлению гражданина РФ: кто считается близким родственником, образцы заявлений, легализация свидетельств.",
                   en="An invitation on the application of a Russian citizen: who counts as a close relative, sample applications, legalisation of certificates.",
                   ar="دعوة بناءً على طلب مواطن روسي: من يُعدّ قريبًا مقرّبًا ونماذج الطلبات وتصديق الشهادات.")),
    dict(slug="chastnaya-viza", ready=True, pages=dict(ru=17, en=15, ar=14),
         title=dict(ru="Обыкновенная частная виза в Россию",
                    en="Ordinary private visa to Russia",
                    ar="التأشيرة الخاصة العادية إلى روسيا"),
         desc=dict(ru="Приглашение через МВД: порядок действий, анкета, фото, документы и образец готовой визы.",
                   en="An invitation through the Ministry of Internal Affairs: the order of steps, application form, photo, documents and a sample visa.",
                   ar="دعوة عبر وزارة الداخلية: ترتيب الخطوات والاستمارة والصورة والمستندات ونموذج التأشيرة.")),
    dict(slug="delovaya-viza", ready=True, pages=dict(ru=16, en=16, ar=15),
         title=dict(ru="Деловая виза в Россию (приглашение МВД или МИД)",
                    en="Business visa to Russia (MVD or MFA invitation)",
                    ar="تأشيرة العمل التجاري إلى روسيا (دعوة وزارة الداخلية أو الخارجية)"),
         desc=dict(ru="Деловая виза по приглашению МВД или МИД: документы, многократная виза, образцы и ошибки.",
                   en="A business visa on an MVD or MFA invitation: documents, multiple-entry visa, samples and mistakes.",
                   ar="تأشيرة تجارية بدعوة من وزارة الداخلية أو الخارجية: المستندات والتأشيرة المتعددة والنماذج والأخطاء.")),
    dict(slug="rabochaya-viza", ready=True, pages=dict(ru=18, en=18, ar=17),
         title=dict(ru="Рабочая виза в Россию (приглашение МВД или МИД)",
                    en="Work visa to Russia (MVD or MFA invitation)",
                    ar="تأشيرة العمل إلى روسيا (دعوة وزارة الداخلية أو الخارجية)"),
         desc=dict(ru="Рабочая виза: цели поездки, особый случай ВКС, справка об отсутствии ВИЧ, образцы документов.",
                   en="A work visa: purposes of the trip, the special case of highly qualified specialists, the HIV certificate, document samples.",
                   ar="تأشيرة العمل: أغراض السفر وحالة المتخصصين عالي التأهيل وشهادة خلو من الإيدز ونماذج المستندات.")),
    dict(slug="uchebnaya-viza", ready=True, pages=dict(ru=20, en=20, ar=19),
         title=dict(ru="Учебная виза в Россию (приглашение МВД или МИД)",
                    en="Student visa to Russia (MVD or MFA invitation)",
                    ar="التأشيرة الدراسية إلى روسيا (دعوة وزارة الداخلية أو الخارجية)"),
         desc=dict(ru="Учебная виза: приглашение вуза, срок паспорта, договор и оплата, образцы и типичные ошибки.",
                   en="A student visa: the university invitation, passport validity, contract and payment, samples and common mistakes.",
                   ar="التأشيرة الدراسية: دعوة الجامعة وصلاحية الجواز والعقد والدفع والنماذج والأخطاء الشائعة.")),
    dict(slug="gumanitarnaya-viza", ready=True, pages=dict(ru=16, en=16, ar=15),
         title=dict(ru="Гуманитарная виза в Россию (приглашение МВД или МИД)",
                    en="Humanitarian visa to Russia (invitation from the MVD or MFA)",
                    ar="التأشيرة الإنسانية إلى روسيا (دعوة من وزارة الداخلية أو وزارة الخارجية)"),
         desc=dict(ru="Гуманитарная виза: цели поездки по приказу МИД, документы, образцы и ошибки.",
                   en="A humanitarian visa: purposes of the trip under the MFA order, documents, samples and mistakes.",
                   ar="التأشيرة الإنسانية: أغراض الرحلة وفق أمر وزارة الخارجية والمستندات والنماذج والأخطاء.")),
    dict(slug="perenos-vizy", ready=True, pages=dict(ru=16, en=17, ar=16),
         title=dict(ru="Перенос российской визы в новый паспорт",
                    en="Transfer of a Russian visa to a new passport",
                    ar="نقل التأشيرة الروسية إلى جواز سفر جديد"),
         desc=dict(ru="Два случая переноса: виза МВД на короткий срок и виза консульского отдела на весь срок; заявление и образцы.",
                   en="Two cases of transfer: a short MVD visa and a consular visa for the whole term; the application and samples.",
                   ar="حالتان للنقل: تأشيرة وزارة الداخلية القصيرة وتأشيرة القنصلية لكامل المدة؛ الطلب والنماذج.")),
    dict(slug="obrazcy-dokumentov", ready=True, pages=dict(ru=25, en=25, ar=24),
         title=dict(ru="Образцы документов для визы в Россию",
                    en="Sample documents for a visa to Russia",
                    ar="نماذج المستندات للحصول على التأشيرة الروسية"),
         desc=dict(ru="Паспорт, фото, анкета, виза и приглашения: образцы «верно / неверно» с пометками, что проверить.",
                   en="Passport, photo, application form, visa and invitations: “correct / incorrect” samples with notes on what to check.",
                   ar="الجواز والصورة والاستمارة والتأشيرة والدعوات: نماذج «صحيح / خاطئ» مع ملاحظات ما يجب التحقق منه.")),
    dict(slug="zagranpasport-vzroslyj", group="passport", ready=True, pages=dict(ru=17, en=17, ar=17),
         title=dict(ru="Загранпаспорт за границей, взрослый (от 18 лет)",
                    en="Russian foreign passport abroad, adult (18 and over)",
                    ar="جواز السفر الروسي في الخارج للبالغين (من 18 سنة)"),
         desc=dict(ru="Паспорт на 10 лет (с чипом) и на 5 лет по приказам МИД № 01 и № 02: порядок подачи в консульстве, документы, образцы и типичные ошибки.",
                   en="A 10-year (chip) and a 5-year passport under MFA orders No. 01 and No. 02: how to apply at the consulate, documents, samples and common mistakes.",
                   ar="جواز لمدة 10 سنوات (بشريحة) وجواز لمدة 5 سنوات وفق أمري وزارة الخارجية رقم 01 و02: طريقة التقديم في القنصلية والمستندات والنماذج والأخطاء الشائعة."),
         inside=dict(ru=["Пошаговый маршрут от решения оформить паспорт до паспорта на руках", "Список документов: что требуется и что часто не подходит",
                         "Образцы «верно / неверно» с пометками, что проверить", "Типичные ошибки и причины отказа в приёме документов", "Приказы МИД и пункты, на которые опирается карта"],
                     en=["A step-by-step route from the decision to apply to the passport in your hands", "A list of documents: what is required and what often does not fit",
                         "“Correct / incorrect” samples with notes on what to check", "Common mistakes and reasons why documents are not accepted", "The MFA orders and clauses the card is based on"],
                     ar=["مسار خطوة بخطوة من قرار تقديم الطلب إلى استلام الجواز", "قائمة المستندات: المطلوب وما لا يناسب غالبًا",
                         "نماذج «صحيح / خاطئ» مع ملاحظات عمّا يجب التحقق منه", "أخطاء شائعة وأسباب عدم قبول المستندات", "أوامر وزارة الخارجية والبنود التي تستند إليها البطاقة"]),
         edition=dict(ru="Редакция: январь 2027", en="Edition: January 2027", ar="الإصدار: يناير 2027"),
         popup=dict(ru=("Меньше, чем две чашки кофе", "и Вы знаете весь путь до загранпаспорта: шаги, документы, образцы и типичные ошибки. Без лишних поездок в консульство."),
                    en=("Less than two cups of coffee", "and you know the whole way to your passport: steps, documents, samples and common mistakes. No extra trips to the consulate."),
                    ar=("أقل من فنجانَي قهوة", "وتعرف الطريق كله إلى جواز السفر: الخطوات والمستندات والنماذج والأخطاء الشائعة. دون رحلات إضافية إلى القنصلية.")),
         check=dict(ru=("Проверка документов на паспорт", "Не хотите разбираться сами? Мы проверим Ваши документы."),
                    en=("Document check for a passport", "Do not want to figure it out yourself? We will check your documents."),
                    ar=("فحص مستندات الجواز", "لا تريد التعامل مع الأمر بنفسك؟ سنفحص مستنداتك."))),
    dict(slug="zagranpasport-deti-do14", group="passport", ready=True, pages=dict(ru=24, en=24, ar=24),
         title=dict(ru="Загранпаспорт за границей, ребёнок до 14 лет",
                    en="Russian foreign passport abroad, child under 14",
                    ar="جواز السفر الروسي في الخارج للطفل دون 14 سنة"),
         desc=dict(ru="Паспорт ребёнку до 14 лет по приказам МИД № 01 и № 02: порядок подачи в консульстве, документы, образцы заявлений и типичные ошибки.",
                   en="A passport for a child under 14 under MFA orders No. 01 and No. 02: how to apply at the consulate, documents, sample applications and common mistakes.",
                   ar="جواز سفر للطفل دون 14 سنة وفق أمري وزارة الخارجية رقم 01 و02: طريقة التقديم في القنصلية والمستندات ونماذج الطلبات والأخطاء الشائعة."),
         inside=dict(ru=["Пошаговый маршрут от решения оформить паспорт до паспорта на руках", "Список документов: что требуется и что часто не подходит",
                         "Образцы «верно / неверно» с пометками, что проверить", "Типичные ошибки и причины отказа в приёме документов", "Приказы МИД и пункты, на которые опирается карта"],
                     en=["A step-by-step route from the decision to apply to the passport in your hands", "A list of documents: what is required and what often does not fit",
                         "“Correct / incorrect” samples with notes on what to check", "Common mistakes and reasons why documents are not accepted", "The MFA orders and clauses the card is based on"],
                     ar=["مسار خطوة بخطوة من قرار تقديم الطلب إلى استلام الجواز", "قائمة المستندات: المطلوب وما لا يناسب غالبًا",
                         "نماذج «صحيح / خاطئ» مع ملاحظات عمّا يجب التحقق منه", "أخطاء شائعة وأسباب عدم قبول المستندات", "أوامر وزارة الخارجية والبنود التي تستند إليها البطاقة"]),
         edition=dict(ru="Редакция: январь 2027", en="Edition: January 2027", ar="الإصدار: يناير 2027"),
         popup=dict(ru=("Меньше, чем две чашки кофе", "и Вы знаете весь путь до загранпаспорта: шаги, документы, образцы и типичные ошибки. Без лишних поездок в консульство."),
                    en=("Less than two cups of coffee", "and you know the whole way to your passport: steps, documents, samples and common mistakes. No extra trips to the consulate."),
                    ar=("أقل من فنجانَي قهوة", "وتعرف الطريق كله إلى جواز السفر: الخطوات والمستندات والنماذج والأخطاء الشائعة. دون رحلات إضافية إلى القنصلية.")),
         check=dict(ru=("Проверка документов на паспорт", "Не хотите разбираться сами? Мы проверим Ваши документы."),
                    en=("Document check for a passport", "Do not want to figure it out yourself? We will check your documents."),
                    ar=("فحص مستندات الجواز", "لا تريد التعامل مع الأمر بنفسك؟ سنفحص مستنداتك."))),
    dict(slug="zagranpasport-deti-14-18", group="passport", ready=True, pages=dict(ru=24, en=24, ar=24),
         title=dict(ru="Загранпаспорт за границей, подростки от 14 до 17 лет включительно",
                    en="Russian foreign passport abroad, teenager aged 14 to 17 inclusive",
                    ar="جواز السفر الروسي في الخارج للمراهقين من 14 إلى 17 سنة ضمناً"),
         desc=dict(ru="Паспорт подростку от 14 до 17 лет включительно по приказам МИД № 01 и № 02: порядок подачи в консульстве, документы, образцы и типичные ошибки.",
                   en="A passport for a teenager aged 14 to 17 inclusive under MFA orders No. 01 and No. 02: how to apply at the consulate, documents, samples and common mistakes.",
                   ar="جواز سفر للمراهق من 14 إلى 17 سنة ضمناً وفق أمري وزارة الخارجية رقم 01 و02: طريقة التقديم في القنصلية والمستندات والنماذج والأخطاء الشائعة."),
         inside=dict(ru=["Пошаговый маршрут от решения оформить паспорт до паспорта на руках", "Список документов: что требуется и что часто не подходит",
                         "Образцы «верно / неверно» с пометками, что проверить", "Типичные ошибки и причины отказа в приёме документов", "Приказы МИД и пункты, на которые опирается карта"],
                     en=["A step-by-step route from the decision to apply to the passport in your hands", "A list of documents: what is required and what often does not fit",
                         "“Correct / incorrect” samples with notes on what to check", "Common mistakes and reasons why documents are not accepted", "The MFA orders and clauses the card is based on"],
                     ar=["مسار خطوة بخطوة من قرار تقديم الطلب إلى استلام الجواز", "قائمة المستندات: المطلوب وما لا يناسب غالبًا",
                         "نماذج «صحيح / خاطئ» مع ملاحظات عمّا يجب التحقق منه", "أخطاء شائعة وأسباب عدم قبول المستندات", "أوامر وزارة الخارجية والبنود التي تستند إليها البطاقة"]),
         edition=dict(ru="Редакция: январь 2027", en="Edition: January 2027", ar="الإصدار: يناير 2027"),
         popup=dict(ru=("Меньше, чем две чашки кофе", "и Вы знаете весь путь до загранпаспорта: шаги, документы, образцы и типичные ошибки. Без лишних поездок в консульство."),
                    en=("Less than two cups of coffee", "and you know the whole way to your passport: steps, documents, samples and common mistakes. No extra trips to the consulate."),
                    ar=("أقل من فنجانَي قهوة", "وتعرف الطريق كله إلى جواز السفر: الخطوات والمستندات والنماذج والأخطاء الشائعة. دون رحلات إضافية إلى القنصلية.")),
         check=dict(ru=("Проверка документов на паспорт", "Не хотите разбираться сами? Мы проверим Ваши документы."),
                    en=("Document check for a passport", "Do not want to figure it out yourself? We will check your documents."),
                    ar=("فحص مستندات الجواز", "لا تريد التعامل مع الأمر بنفسك؟ سنفحص مستنداتك."))),
    dict(slug="zagranpasport-utrata", group="passport", ready=False, pages=None,
         title=dict(ru="Смена данных и написание латиницей: основания и документы", en="Change of personal data and Latin spelling: grounds and documents", ar="تغيير البيانات وكتابة الاسم بالأحرف اللاتينية: الأسس والمستندات"),
         desc=dict(ru="Карту готовим. Оставьте адрес, и мы сообщим, когда она выйдет.",
                   en="We are preparing this card. Leave your contact and we will tell you when it is out.",
                   ar="نعدّ هذه البطاقة. اترك بياناتك وسنخبرك عند صدورها.")),
    dict(slug="zagranpasport-nedejstvitelnyj", group="passport", ready=False, pages=None,
         title=dict(ru="Недействительный загранпаспорт: основания и что делать", en="An invalid foreign passport: grounds and what to do", ar="جواز السفر غير الصالح: الأسباب وما يجب فعله"),
         desc=dict(ru="Карту готовим. Оставьте адрес, и мы сообщим, когда она выйдет.",
                   en="We are preparing this card. Leave your contact and we will tell you when it is out.",
                   ar="نعدّ هذه البطاقة. اترك بياناتك وسنخبرك عند صدورها.")),
    dict(slug="viza-rvp", ready=False, pages=None,
         title=dict(ru="Виза для получения РВП", en="Visa for a temporary residence permit", ar="التأشيرة للحصول على تصريح الإقامة المؤقتة"),
         desc=dict(ru="Карту готовим. Оставьте адрес, и мы сообщим, когда она выйдет.",
                   en="We are preparing this card. Leave your contact and we will tell you when it is out.",
                   ar="نعدّ هذه البطاقة. اترك بياناتك وسنخبرك عند صدورها.")),
    dict(slug="viza-ubezhishche", ready=False, pages=None,
         title=dict(ru="Виза в целях убежища в Россию", en="Asylum visa to Russia", ar="تأشيرة اللجوء إلى روسيا"),
         desc=dict(ru="Карту готовим. Оставьте адрес, и мы сообщим, когда она выйдет.",
                   en="We are preparing this card. Leave your contact and we will tell you when it is out.",
                   ar="نعدّ هذه البطاقة. اترك بياناتك وسنخبرك عند صدورها.")),
]
BY = {c["slug"]: c for c in CARDS}
# темы чек-листов, которые ведут на карту с другим адресом или на общий список
ALIAS = {
    "vizovaya-anketa": "obrazcy-dokumentov", "pasport-dlya-vizy": "obrazcy-dokumentov",
    "foto-na-vizu": "obrazcy-dokumentov", "kak-chitat-vizu": "obrazcy-dokumentov",
    "viza-v-rossiyu": "cards", "otkaz-v-vize": "cards",
}

X = {
 "ru": dict(
   price=f"{PRICE} ₽", price_note="Оплата картой любого банка. Если платите картой иностранного банка, сумма в Вашей валюте зависит от курса Вашего банка.",
   pdf=lambda n: f"PDF, {n} стр.", edition="Редакция: декабрь 2026",
   contact_ph="E-mail или ник в Telegram (необязательно)", contact_note="Чтобы мы могли помочь, если что-то пойдёт не так.", inside_h="Что внутри", buy_h="Маршрутная карта в PDF",
   inside=["Пошаговый маршрут от решения ехать до визы на руках", "Список документов: что требуется и что часто не подходит",
           "Образцы «верно / неверно» с пометками, что проверить", "Типичные ошибки и основания для отказа", "Нормативные акты и пункты, на которые опирается карта"],
   lang_h="Язык карты", pay_h="Оплатить", pay_ru="Картой РФ или СБП", pay_intl="Картой иностранного банка",
   after="После оплаты файл можно скачать в течение 24 часов.",
   err="Не получилось создать заказ. Попробуйте ещё раз или напишите в бот @Consul3_bot.",
   cat_title="Маршрутные карты: визы и загранпаспорт — Консул-бот", cat_h1="Маршрутные карты", grp_visa="Визы в Россию", grp_passport="Загранпаспорта",
   cat_lede="Пошаговый путь, документы, образцы «верно / неверно» и типичные ошибки. Карты по визам в Россию и по загранпаспорту.",
   cat_meta="Маршрутные карты по визам в Россию (туристическая, частная, деловая, рабочая, учебная и другие) и по загранпаспорту. PDF.",
   ready="Готова", soon="Готовится", open="Открыть", back_all="Все маршрутные карты", free_h="Бесплатные чек-листы",
   free_t="Если нужен только короткий список документов, возьмите бесплатный чек-лист.", free_b="Открыть чек-листы",
   sub_h="Сообщить, когда карта выйдет", sub_t="Оставьте e-mail или откройте бота в Telegram: мы напишем один раз, когда карта будет готова.",
   sub_email="Ваш e-mail", sub_btn="Сообщить мне", sub_tg="Или через Telegram", sub_consent="Согласен на хранение e-mail для этого уведомления",
   sub_ok="Готово. Мы напишем, когда карта выйдет.", sub_err="Проверьте e-mail и согласие.",
   free_check="Проверка документов для визы в Россию", free_check_t="Не хотите разбираться сами? Мы проверим Ваши документы.",
   popup_h="Меньше, чем две чашки кофе", popup_t="и Вы знаете весь путь до визы: шаги, документы, образцы и типичные ошибки. Без лишних поездок в консульство.",
   popup_btn="Вернуться к карте", popup_no="Закрыть",
   order_title="Ваш заказ", order_h="Ваш заказ", order_wait="Оплатите заказ во вкладке с оплатой. Как только оплата пройдёт, здесь сама появится кнопка скачивания: страницу можно не обновлять.",
   order_ready="Оплата получена. Скачайте файл:", order_left="Ссылка действует ещё", order_exp="Срок скачивания истёк. Если Вам нужна карта снова, напишите в бот @Consul3_bot.",
   order_dl="Скачать PDF", order_more="Другие языки со скидкой", order_off=lambda p: f"скидка {p}%",
   order_nf="Заказ не найден или ссылка недействительна.", h="ч", m="мин",
   cancel_title="Оплата не завершена", cancel_h="Оплата не завершена",
   cancel_t="Вы остановились на последнем шаге. Карта стоит меньше, чем две чашки кофе, и экономит поездки и время в консульстве.",
   cancel_btn="Вернуться к оплате", cancel_back="Все маршрутные карты"),
 "en": dict(
   price=f"{PRICE} RUB", price_note="Payment by card of any bank. If you pay with a card of a foreign bank, the amount in your currency depends on your bank's exchange rate.",
   pdf=lambda n: f"PDF, {n} pages", edition="Edition: December 2026",
   contact_ph="E-mail or Telegram username (optional)", contact_note="So that we can help if something goes wrong.", inside_h="What is inside", buy_h="Route card in PDF",
   inside=["A step-by-step route from the decision to travel to the visa in your hands", "A list of documents: what is required and what often does not fit",
           "“Correct / incorrect” samples with notes on what to check", "Common mistakes and grounds for refusal", "The legal acts and clauses the card is based on"],
   lang_h="Language of the card", pay_h="Pay", pay_ru="Russian card or SBP", pay_intl="Card of a foreign bank",
   after="After payment you can download the file for 24 hours.",
   err="We could not create the order. Please try again or write to the bot @Consul3_bot.",
   cat_title="Route cards: visas and foreign passport — Consul-Bot", cat_h1="Route cards", grp_visa="Visas to Russia", grp_passport="Foreign passport",
   cat_lede="A step-by-step route, documents, “correct / incorrect” samples and common mistakes. Cards for Russian visas and for the foreign passport.",
   cat_meta="Route cards for Russian visas (tourist, private, business, work, study and more) and for the foreign passport. PDF.",
   ready="Ready", soon="In preparation", open="Open", back_all="All route cards", free_h="Free checklists",
   free_t="If you only need a short list of documents, take a free checklist.", free_b="Open checklists",
   sub_h="Tell me when the card is out", sub_t="Leave your e-mail or open the Telegram bot: we will write once, when the card is ready.",
   sub_email="Your e-mail", sub_btn="Notify me", sub_tg="Or in Telegram", sub_consent="I agree to the storage of my e-mail for this notification",
   sub_ok="Done. We will write when the card is out.", sub_err="Check your e-mail and the consent box.",
   free_check="Review of your documents for a Russian visa", free_check_t="Do not want to work it out yourself? We will check your documents.",
   popup_h="Less than two cups of coffee", popup_t="and you know the whole way to your visa: steps, documents, samples and common mistakes. No extra trips to the consulate.",
   popup_btn="Back to the card", popup_no="Close",
   order_title="Your order", order_h="Your order", order_wait="Complete the payment in the payment tab. As soon as it goes through, the download button will appear here by itself, no need to refresh.",
   order_ready="Payment received. Download the file:", order_left="The link is valid for another", order_exp="The download period has expired. If you need the card again, write to the bot @Consul3_bot.",
   order_dl="Download PDF", order_more="Other languages at a discount", order_off=lambda p: f"{p}% off",
   order_nf="Order not found or the link is no longer valid.", h="h", m="min",
   cancel_title="Payment not completed", cancel_h="Payment not completed",
   cancel_t="You stopped at the last step. The card costs less than two cups of coffee and saves trips and time at the consulate.",
   cancel_btn="Return to payment", cancel_back="All route cards"),
 "ar": dict(
   price=f"{PRICE} روبل", price_note="الدفع ببطاقة أي بنك. عند الدفع ببطاقة بنك أجنبي يتوقف المبلغ بعملتك على سعر الصرف لدى مصرفك.",
   pdf=lambda n: f"PDF، {n} صفحة", edition="الإصدار: ديسمبر 2026",
   contact_ph="البريد الإلكتروني أو اسم المستخدم في تيليغرام (اختياري)", contact_note="لنتمكن من مساعدتك إذا حدث خطأ ما.", inside_h="ما في البطاقة", buy_h="بطاقة المسار بصيغة PDF",
   inside=["مسار خطوة بخطوة من قرار السفر إلى الحصول على التأشيرة", "قائمة المستندات: المطلوب وما لا يناسب غالبًا",
           "نماذج «صحيح / خاطئ» مع ملاحظات ما يجب التحقق منه", "الأخطاء الشائعة وأسباب الرفض", "الأنظمة والبنود التي تستند إليها البطاقة"],
   lang_h="لغة البطاقة", pay_h="ادفع", pay_ru="ببطاقة روسية أو SBP", pay_intl="ببطاقة بنك أجنبي",
   after="بعد الدفع يمكنك تنزيل الملف خلال 24 ساعة.",
   err="تعذّر إنشاء الطلب. حاول مرة أخرى أو اكتب إلى البوت @Consul3_bot.",
   cat_title="بطاقات المسار: التأشيرات وجواز السفر — Consul-Bot", cat_h1="بطاقات المسار", grp_visa="التأشيرات إلى روسيا", grp_passport="جواز السفر",
   cat_lede="مسار خطوة بخطوة ومستندات ونماذج «صحيح / خاطئ» وأخطاء شائعة. بطاقات للتأشيرات الروسية ولجواز السفر.",
   cat_meta="بطاقات المسار للتأشيرات الروسية (سياحية وخاصة وتجارية وعمل ودراسة وغيرها) ولجواز السفر. PDF.",
   ready="جاهزة", soon="قيد الإعداد", open="افتح", back_all="كل بطاقات المسار", free_h="قوائم التحقق المجانية",
   free_t="إذا كنت تحتاج قائمة قصيرة بالمستندات فقط، فخذ قائمة تحقق مجانية.", free_b="افتح القوائم",
   sub_h="أخبرني عند صدور البطاقة", sub_t="اترك بريدك الإلكتروني أو افتح بوت تيليغرام: سنكتب لك مرة واحدة عند جاهزية البطاقة.",
   sub_email="بريدك الإلكتروني", sub_btn="أخبرني", sub_tg="أو عبر تيليغرام", sub_consent="أوافق على حفظ بريدي الإلكتروني لهذا الإشعار",
   sub_ok="تم. سنكتب لك عند صدور البطاقة.", sub_err="تحقق من البريد الإلكتروني ومن الموافقة.",
   free_check="مراجعة مستنداتكم لتأشيرة روسيا", free_check_t="لا تريد التعمق بنفسك؟ سنفحص مستنداتك.",
   popup_h="أقل من فنجاني قهوة", popup_t="وتعرف الطريق كله إلى التأشيرة: الخطوات والمستندات والنماذج والأخطاء الشائعة. دون زيارات إضافية للقنصلية.",
   popup_btn="العودة إلى البطاقة", popup_no="إغلاق",
   order_title="طلبك", order_h="طلبك", order_wait="أكمل الدفع في علامة تبويب الدفع. بمجرد نجاحه سيظهر زر التنزيل هنا تلقائيًا دون الحاجة إلى تحديث الصفحة.",
   order_ready="تم استلام الدفع. نزّل الملف:", order_left="الرابط صالح لمدة", order_exp="انتهت مدة التنزيل. إذا احتجت البطاقة مرة أخرى فاكتب إلى البوت @Consul3_bot.",
   order_dl="تنزيل PDF", order_more="لغات أخرى بخصم", order_off=lambda p: f"خصم {p}%",
   order_nf="الطلب غير موجود أو الرابط لم يعد صالحًا.", h="س", m="د",
   cancel_title="لم يكتمل الدفع", cancel_h="لم يكتمل الدفع",
   cancel_t="توقفت عند الخطوة الأخيرة. البطاقة أرخص من فنجاني قهوة وتوفّر عليك الزيارات والوقت في القنصلية.",
   cancel_btn="العودة إلى الدفع", cancel_back="كل بطاقات المسار"),
}
LANG_LABEL = {"ru": "Русский", "en": "English", "ar": "العربية"}


def rbase(lang):
    return "/r/" if lang == "ru" else "/r/%s/" % lang


def cbase(lang):
    return "/cards/" if lang == "ru" else "/cards/%s/" % lang


def cards_url(lang):
    return rbase(lang) + "cards/"


def card_url(lang, slug):
    return rbase(lang) + slug + "/"


def alts_for(path_fn):
    return {l: path_fn(l) for l in LANGS}


# ---------- страницы ----------

def build_catalog(lang):
    x = X[lang]
    groups = []
    for g in ("visa", "passport"):
        rows = []
        for c in CARDS:
            if c.get("group", "visa") != g:
                continue
            if c["ready"]:
                badge = '<span class="cl-badge cl-badge--ok">%s</span><span class="cl-badge cl-badge--price">%s</span>' % (E(x["pdf"](c["pages"].get(lang, c["pages"]["ru"]))), E(x["price"]))
            else:
                badge = '<span class="cl-badge">%s</span>' % E(x["soon"])
            rows.append('<li class="cl-item cl-item--map"><a class="cl-name" href="%s">%s</a><span class="cl-badges">%s</span></li>'
                        % (card_url(lang, c["slug"]), E(c["title"][lang]), badge))
        if rows:
            groups.append('        <h2 id="cards-%s">%s</h2>\n        <ul class="cl-list"%s>\n          %s\n        </ul>\n'
                          % (g, E(x["grp_" + ("visa" if g == "visa" else "passport")]), ' id="cards"' if g == "visa" else "", "\n          ".join(rows)))
    body = ("".join(groups) +
            '        <div class="cl-box cl-box--free"><h2>%s</h2><p>%s</p></div>\n'
            % (E(x["free_h"]), E(x["free_t"])))
    return page(lang, x["cat_title"], x["cat_meta"], cards_url(lang), alts_for(cards_url), x["cat_h1"], x["cat_lede"], body,
                back=(bs.base(lang), T[lang]["back"]))


def popup_html(lang, c=None):
    x = X[lang]
    ph, pt = (c or {}).get('popup', {}).get(lang) or (x['popup_h'], x['popup_t'])
    return ('<div id="cx-pop" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:50;align-items:center;justify-content:center;padding:16px">'
            '<div style="background:#fff;color:#111;border-radius:14px;max-width:420px;padding:22px 24px;box-shadow:0 8px 30px rgba(0,0,0,.3)">'
            '<h2 style="margin:0 0 8px">%s</h2><p style="margin:0 0 16px">%s</p>'
            '<p style="display:flex;gap:10px;flex-wrap:wrap;margin:0"><button class="btn btn--primary" id="cx-pop-go" type="button">%s</button>'
            '<button class="btn" id="cx-pop-no" type="button">%s</button></p></div></div>'
            % (E(ph), E(pt), E(x["popup_btn"]), E(x["popup_no"])))


def store_js(slug, lang, ready):
    return """<script>
(function(){
  var SLUG=%s, UI=%s, X=%s, READY=%s;
  function $(s){return document.querySelector(s)}
  function err(m){var e=$('#cx-err'); if(e){e.textContent=m||X.err; e.style.display='block'}}
  function post(url,data){return fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}).then(function(r){return r.json()})}
  var PREF={ru:'/cards/',en:'/cards/en/',ar:'/cards/ar/'};
  window.cxBuy=function(method){
    var w=null; try{w=window.open('about:blank','_blank')}catch(e){}
    var r=document.querySelector('input[name=cl]:checked'); var lang=r?r.value:UI;
    var ct=$('#cx-contact'); post('/api/cards/order',{slug:SLUG,lang:lang,method:method,ui:UI,utm:location.search,contact:ct?ct.value:''}).then(function(d){
      if(d&&d.payment_url){try{localStorage.setItem('cardOrder',JSON.stringify({t:d.token,ui:UI,ts:Date.now()}))}catch(e){}
        if(w){try{w.location.href=d.payment_url; location.href=PREF[UI]+'order/?t='+encodeURIComponent(d.token); return}catch(e){}}
        location.href=d.payment_url}
      else {try{if(w)w.close()}catch(e){} err(d&&d.error)}}).catch(function(){try{if(w)w.close()}catch(e){} err()})};
  window.cxSub=function(){
    var em=$('#cx-email').value.trim(), ok=$('#cx-consent').checked;
    if(!em||em.indexOf('@')<1||!ok){var e=$('#cx-suberr'); e.style.display='block'; return}
    post('/api/cards/subscribe',{slug:SLUG,email:em,lang:UI,consent:true}).then(function(d){
      if(d&&d.ok){$('#cx-subform').style.display='none'; $('#cx-subok').style.display='block'} else {$('#cx-suberr').style.display='block'}
    }).catch(function(){$('#cx-suberr').style.display='block'})};
  if(READY){
    var shown=false; try{shown=sessionStorage.getItem('cxpop')==='1'}catch(e){}
    function pop(){ if(shown) return; shown=true; try{sessionStorage.setItem('cxpop','1')}catch(e){} $('#cx-pop').style.display='flex' }
    document.addEventListener('mouseout',function(e){ if(!e.relatedTarget && e.clientY<8) pop() });
    setTimeout(function(){ if(!shown && window.matchMedia('(max-width:700px)').matches) pop() },45000);
    $('#cx-pop-go').onclick=function(){$('#cx-pop').style.display='none'; var b=$('#cx-buy'); if(b&&b.scrollIntoView) b.scrollIntoView({behavior:'smooth'})};
    $('#cx-pop-no').onclick=function(){$('#cx-pop').style.display='none'};
  }
})();
</script>""" % (json.dumps(slug), json.dumps(lang), json.dumps({k: X[lang][k] for k in ("err",)}, ensure_ascii=False), "true" if ready else "false")


def build_store(lang, c):
    x = X[lang]
    slug = c["slug"]
    title = c["title"][lang]
    if c["ready"]:
        langs_html = "".join(
            '<label style="display:inline-flex;gap:6px;align-items:center;margin-inline-end:16px"><input type="radio" name="cl" value="%s"%s> %s <span style="color:var(--muted);font-size:13px">(%s)</span></label>'
            % (l, " checked" if l == (lang if lang in c.get('langs', LANGS) else c.get('langs', LANGS)[0]) else "", E(LANG_LABEL[l]), E(x["pdf"](c["pages"][l]))) for l in c.get('langs', LANGS))
        inside = "".join("<li>%s</li>" % E(i) for i in c.get("inside", {}).get(lang, x["inside"]))
        chk = c.get("check", {}).get(lang) or (x["free_check"], x["free_check_t"])
        chk_url = "/proverka-pasporta/" if c.get("group") == "passport" else bs.SIT_URL % lang
        body = (
            '        <div class="cl-box" id="cx-buy"><h2>%s</h2>\n'
            '          <p style="font-size:26px;font-weight:700;margin:6px 0">%s</p>\n'
            '          <p style="color:var(--muted);font-size:13px;margin:0 0 12px">%s · %s</p>\n'
            '          <p style="margin:0 0 6px"><b>%s</b></p><p style="margin:0 0 14px">%s</p>\n'
            '          <p style="margin:0 0 4px"><input id="cx-contact" type="text" maxlength="120" placeholder="%s" style="width:100%%;max-width:380px;padding:10px;border:1px solid var(--line);border-radius:8px"></p>\n'
            '          <p style="color:var(--muted);font-size:13px;margin:0 0 12px">%s</p>\n'
            '          <p style="margin:0 0 6px"><b>%s</b></p>\n'
            '          <p class="cl-actions"><button class="btn btn--primary" type="button" onclick="cxBuy(\'ru\')">%s</button>'
            '<button class="btn" type="button" onclick="cxBuy(\'intl\')">%s</button></p>\n'
            '          <p style="color:var(--muted);font-size:13px;margin:0 0 6px">%s</p>\n'
            '          <p style="color:var(--muted);font-size:13px;margin:0">%s</p>\n'
            '          <p id="cx-err" style="display:none;color:#b3261e;margin:10px 0 0"></p></div>\n'
            '        <h2>%s</h2><ul>%s</ul>\n'
            '        <div class="cta cta--check"><div class="cta__t"><b>%s</b><span>%s</span></div><div class="cta__b"><a class="btn btn--gold" href="%s">%s</a></div></div>\n'
            % (E(x["buy_h"]), E(x["price"]), E(x["pdf"](c["pages"].get(lang, c["pages"]["ru"]))), E(c.get("edition", {}).get(lang, x["edition"])),
               E(x["lang_h"]), langs_html, E(x["contact_ph"]), E(x["contact_note"]), E(x["pay_h"]), E(x["pay_ru"]), E(x["pay_intl"]), E(x["price_note"]), E(x["after"]),
               E(x["inside_h"]), inside, E(chk[0]), E(chk[1]), chk_url, E(bs.ORDERB[lang])))
        extra = popup_html(lang, c) + store_js(slug, lang, True)
    else:
        tg = "%s?start=notify_%s_%s" % (bs.BOT_LIB, slug, lang)
        body = (
            '        <div class="cl-box"><h2>%s</h2><p>%s</p>\n'
            '          <div id="cx-subform"><p><input id="cx-email" type="email" placeholder="%s" style="width:100%%;max-width:340px;padding:10px;border:1px solid var(--line);border-radius:8px"></p>\n'
            '          <p><label><input id="cx-consent" type="checkbox"> %s (<a href="/privacy.html">%s</a>)</label></p>\n'
            '          <p class="cl-actions"><button class="btn btn--primary" type="button" onclick="cxSub()">%s</button><a class="btn" href="%s">%s</a></p>\n'
            '          <p id="cx-suberr" style="display:none;color:#b3261e">%s</p></div>\n'
            '          <p id="cx-subok" style="display:none;font-weight:600">%s</p></div>\n'
            % (E(x["sub_h"]), E(x["sub_t"]), E(x["sub_email"]), E(x["sub_consent"]), E(T[lang]["privacy"]),
               E(x["sub_btn"]), E(tg), E(x["sub_tg"]), E(x["sub_err"]), E(x["sub_ok"])))
        extra = store_js(slug, lang, False)
    return page(lang, "%s — %s" % (title, T[lang]["logo"]), c["desc"][lang], card_url(lang, slug),
                alts_for(lambda l: card_url(l, slug)), title, c["desc"][lang], body,
                back=(cards_url(lang), x["back_all"]), extra_body=extra)


def build_order(lang):
    x = X[lang]
    cfg = {k: x[k] for k in ("order_wait", "order_ready", "order_left", "order_exp", "order_dl", "order_more", "order_nf", "h", "m", "err")}
    cfg["off"] = {"50": x["order_off"](DISC2), "70": x["order_off"](DISC3)}
    cfg["lang"] = lang
    body = ('        <div id="co-box" class="cl-box"><p id="co-msg">…</p><div id="co-files"></div><p id="co-left" style="color:var(--muted);font-size:14px"></p>'
            '<div id="co-more"></div></div>\n')
    js = """<script>
(function(){
  var X=%s; var q=new URLSearchParams(location.search); var T=q.get('t')||'';
  var INV=q.get('inv'), SUM=q.get('sum'), SIG=q.get('sig');
  try{ if(!T&&!INV){var o=JSON.parse(localStorage.getItem('cardOrder')||'{}'); T=o.t||''} }catch(e){}
  var PREF={ru:'/cards/',en:'/cards/en/',ar:'/cards/ar/'};
  function $(s){return document.querySelector(s)}
  function msg(t){$('#co-msg').textContent=t}
  function fmt(sec){var h=Math.floor(sec/3600), m=Math.floor((sec%%3600)/60); return h+' '+X.h+' '+m+' '+X.m}
  var timer=null;
  function load(){
    if(!T&&!INV){msg(X.order_nf);return}
    var url=INV?('/api/cards/order?inv='+encodeURIComponent(INV)+'&sum='+encodeURIComponent(SUM||'')+'&sig='+encodeURIComponent(SIG||'')):('/api/cards/order?t='+encodeURIComponent(T));
    fetch(url).then(function(r){return r.json()}).then(function(d){
      if(!d||d.error){
        if(INV){try{var o2=JSON.parse(localStorage.getItem('cardOrder')||'{}'); if(o2.t){INV=null;T=o2.t;load();return}}catch(e){}}
        msg(X.order_nf);return}
      if(d.token){try{localStorage.setItem('cardOrder',JSON.stringify({t:d.token,ui:d.ui||X.lang,ts:Date.now()}))}catch(e){}}
      if(d.ui&&d.ui!==X.lang&&!window.__redir){window.__redir=1; location.replace(PREF[d.ui]+'order/'+location.search); return}
      if(d.status==='pending'){msg(X.order_wait); if(!timer) timer=setInterval(load,4000); return}
      if(d.waiting){if(!timer) timer=setInterval(load,4000)} else if(timer){clearInterval(timer); timer=null}
      if(d.expired){msg(X.order_exp); $('#co-files').innerHTML=''; $('#co-more').innerHTML=''; $('#co-left').textContent=''; return}
      msg(X.order_ready);
      $('#co-files').innerHTML=(d.items||[]).map(function(i){return '<p><a class="btn btn--primary" href="'+i.url+'" download>'+X.order_dl+' · '+i.title+' ('+i.lang.toUpperCase()+')</a></p>'}).join('');
      $('#co-left').textContent=X.order_left+' '+fmt(d.left||0);
      var m=(d.offers||[]).map(function(o){return '<button class="btn" type="button" data-l="'+o.lang+'" data-m="'+o.method+'">'+o.lang.toUpperCase()+' · '+o.price+' ₽ · '+X.off[String(o.off)]+'</button>'}).join(' ');
      $('#co-more').innerHTML=m?('<h2>'+X.order_more+'</h2><p>'+m+'</p>'):'';
      Array.prototype.forEach.call(document.querySelectorAll('#co-more button'),function(b){b.onclick=function(){
        var w=null; try{w=window.open('about:blank','_blank')}catch(e){}
        fetch('/api/cards/order',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({parent:T,lang:b.getAttribute('data-l'),method:'ru',ui:X.lang})}).then(function(r){return r.json()}).then(function(d2){
          if(d2&&d2.payment_url){try{localStorage.setItem('cardOrder',JSON.stringify({t:d2.token,ui:X.lang,ts:Date.now()}))}catch(e){}
            if(w){try{w.location.href=d2.payment_url; location.href=PREF[X.lang]+'order/?t='+encodeURIComponent(d2.token); return}catch(e){}}
            location.href=d2.payment_url} else {try{if(w)w.close()}catch(e){} msg(X.err)}})}});
    }).catch(function(){msg(X.err)});
  }
  load();
})();
</script>""" % json.dumps(cfg, ensure_ascii=False)
    return page(lang, x["order_title"] + " — " + T[lang]["logo"], x["order_title"], cbase(lang) + "order/",
                alts_for(lambda l: cbase(l) + "order/"), x["order_h"], "", body,
                back=(cards_url(lang), x["back_all"]), extra_head='<meta name="robots" content="noindex">', extra_body=js)


def build_cancel(lang):
    x = X[lang]
    body = ('        <div class="cl-box"><p>%s</p><p class="cl-actions"><button class="btn btn--primary" id="cc-go" type="button">%s</button>'
            '<a class="btn" href="%s">%s</a></p><p id="cc-err" style="display:none;color:#b3261e"></p></div>\n'
            % (E(x["cancel_t"]), E(x["cancel_btn"]), cards_url(lang), E(x["cancel_back"])))
    js = """<script>
(function(){
  var ERR=%s; var o={}; try{o=JSON.parse(localStorage.getItem('cardOrder')||'{}')}catch(e){}
  var go=document.getElementById('cc-go');
  if(!o.t){go.style.display='none'}
  go.onclick=function(){
    fetch('/api/cards/order',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({resume:o.t,method:'ru',ui:%s})}).then(function(r){return r.json()}).then(function(d){
      if(d&&d.payment_url){location.href=d.payment_url} else {var e=document.getElementById('cc-err'); e.textContent=ERR; e.style.display='block'}});
  };
})();
</script>""" % (json.dumps(x["err"], ensure_ascii=False), json.dumps(lang))
    return page(lang, x["cancel_title"] + " — " + T[lang]["logo"], x["cancel_title"], cbase(lang) + "cancel/",
                alts_for(lambda l: cbase(l) + "cancel/"), x["cancel_h"], "", body,
                back=(cards_url(lang), x["back_all"]), extra_head='<meta name="robots" content="noindex">', extra_body=js)


def main():
    if not os.environ.get("NEWPRE") and not os.environ.get("OLD_LOOK"):
        print("OLD_LOOK_BLOCKED: старый вид и без Метрики. Собирать через site/build_catalog_live.py"); return 1
    n = 0
    for lang in LANGS:
        rp = rbase(lang)
        write(OUT + rp + "cards/index.html", build_catalog(lang)); n += 1
        for c in CARDS:
            write(OUT + rp + c["slug"] + "/index.html", build_store(lang, c)); n += 1
        for slug, target in ALIAS.items():
            dest = (cards_url(lang) if target == "cards" else card_url(lang, target)) + bs.utm(lang, slug)
            write(OUT + rp + slug + "/index.html", bs.redirect_page(lang, dest, slug)); n += 1
        write(OUT + cbase(lang) + "order/index.html", build_order(lang)); n += 1
        write(OUT + cbase(lang) + "cancel/index.html", build_cancel(lang)); n += 1
    cat = {c["slug"]: {"ready": c["ready"], "title": c["title"]} for c in CARDS}
    svc = os.path.join(os.path.dirname(HERE), "service")
    if os.path.isdir(svc):
        json.dump(cat, open(os.path.join(svc, "cards_catalog.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("CARDS_PAGES_OK", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
