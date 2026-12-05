#!/usr/bin/env python3
"""Навигатор «Какая виза мне нужна?»: тексты (RU/EN/AR) и логика результата.
Один источник для бота (patch_navigator.py вставляет resolve и NV) и для страницы сайта (build_navigator.py).
Ответы: [гражданство, цель, приглашение, место подачи, отказ] — индексы вариантов."""

# индексы: гражданство 0=13 стран,1=другая,2=не знаю; цель 0..10; приглашение 0..5; место 0..2; отказ 0=да,1=нет
SLUG_BY_PURPOSE = {1: "viza-rodstvenniku", 2: "chastnaya-viza", 3: "delovaya-viza", 4: "rabochaya-viza",
                   5: "uchebnaya-viza", 6: "gumanitarnaya-viza", 7: "viza-rvp", 8: "viza-ubezhishche"}
SIZES = [3, 11, 6, 3, 2]


def resolve(a):
    c, p, i, pl, r = a
    complex_ = p in (9, 10)
    notes = []
    extra = []
    main = None
    if r == 0:
        notes.append("refusal")
        extra.append("otkaz-v-vize")
    if not complex_:
        if p == 0:
            main = "turisticheskaya-viza-13-stran" if c == 0 else "turisticheskaya-viza"
        else:
            main = SLUG_BY_PURPOSE[p]
        if p == 0 and c == 0:
            extra.append("turisticheskaya-viza")
        extra += ["pasport-dlya-vizy", "foto-na-vizu", "vizovaya-anketa"]
        if p == 0 and i in (0, 1, 2, 3):
            notes.append("tour_inv")
        if p == 0 and c == 2:
            notes.append("tour_13")
        if p == 1 and i in (1, 2, 3, 4):
            notes.append("rel_inv")
        if p == 4 and i == 4:
            notes.append("work_inv")
        if (p != 0 and i == 5) or (p not in (0, 1) and i == 3):
            notes.append("inv_unknown")
        if p == 7:
            notes.append("rvp")
        if pl == 1:
            notes.append("place_rel" if p == 1 else "place")
    return {"complex": complex_, "main": main, "card": main, "extra": extra, "notes": notes}


NV = {
 "ru": {
  "btn": "Какая виза мне нужна?",
  "title": "Какая виза мне нужна?",
  "intro": "Ответьте на пять коротких вопросов, и я подскажу, какой чек-лист Вам нужен и что делать дальше. Это справочная подсказка, а не юридическая консультация.",
  "step": "Вопрос %d из 5",
  "back": "Шаг назад", "home": "На главную", "restart": "Начать заново",
  "q": [
   {"t": "Какое у Вас гражданство?", "hint": "Список стран особого порядка есть в чек-листе «Туристическая виза, особый порядок 13 стран».",
    "o": ["Страна из списка 13 стран особого порядка", "Другая страна", "Затрудняюсь ответить"]},
   {"t": "Зачем Вы едете в Россию?", "hint": "",
    "o": ["Туризм", "К близким родственникам", "В гости к другу или знакомому", "Деловая поездка", "Работа", "Учёба",
          "Гуманитарные цели", "Получить РВП или ВНЖ", "Защита, убежище", "Мероприятие (конференция, форум, соревнование)", "Другое"]},
   {"t": "Есть ли у Вас приглашение?", "hint": "",
    "o": ["Заявление близкого родственника (гражданина РФ)", "Приглашение МВД", "Приглашение МИД", "Другое приглашение", "Приглашения нет", "Не знаю"]},
   {"t": "Где Вы будете подавать документы?", "hint": "",
    "o": ["В стране своего гражданства", "В стране, где живу по ВНЖ или другому праву проживания", "Пока не знаю"]},
   {"t": "Вам уже отказывали в визе в Россию?", "hint": "", "o": ["Да", "Нет"]},
  ],
  "res_head": "Что Вам подойдёт",
  "main": "Чек-лист: %s", "extra_h": "Пригодится", "free": "Бесплатно",
  "card_ready": "Маршрутная карта, 790 ₽", "card_soon": "Сообщить, когда выйдет карта",
  "check_btn": "Проверка документов для визы в Россию — 1 499 ₽ / 17 $",
  "check_text": "Если остались сомнения, закажите письменную проверку документов для визы в Россию.",
  "complex_h": "Сложный случай",
  "complex": "По Вашим ответам вид визы зависит от многих деталей: цели поездки, организатора, страны подачи и документов. Ответить на это уверенно по короткой анкете мы не можем. Если подать документы без разбора ситуации, с большой долей вероятности в консульстве Вам откажут. Закажите у нас проверку документов для визы в Россию: мы разберём, какая виза Вам нужна и какие документы подавать.",
  "notes_h": "Обратите внимание",
  "notes": {
   "refusal": "Прежде чем подавать снова, разберитесь в причине отказа: откройте чек-лист «Мне отказали в визе» и при необходимости закажите проверку документов для визы в Россию.",
   "tour_inv": "Для туристической визы основанием служит подтверждение туроператора, а не приглашение родственника, МВД или МИД. Убедитесь, что цель поездки выбрана верно.",
   "tour_13": "Если Вы гражданин одной из 13 стран особого порядка, откройте и чек-лист для 13 стран: там дополнительные документы и собеседование.",
   "rel_inv": "Маршрутная карта описывает путь по заявлению близкого родственника гражданина РФ. При другом основании порядок иной, лучше проверить ситуацию.",
   "work_inv": "Для рабочей визы, как правило, нужно приглашение на работу, чаще от МВД. Без него документы обычно не примут.",
   "inv_unknown": "Вид приглашения определяет порядок подачи и документы. Уточните его у приглашающей стороны: это первое, что проверит консульство.",
   "rvp": "Этот чек-лист про визу для получения РВП, а не про само РВП или ВНЖ: их оформляют уже в России.",
   "place": "При подаче не в стране гражданства, как правило, нужен документ о праве проживания в стране подачи. Подробности в чек-листе.",
   "place_rel": "Для близкого родственника документ о праве проживания в стране подачи не требуется.",
  },
  "disc": "Подсказка носит справочный характер и не гарантирует решение консульства.",
  "open_bot": "Пройти в Telegram-боте", "open_catalog": "Все чек-листы", "order_note": "Заказать проверку",
 },
 "en": {
  "btn": "Which visa do I need?",
  "title": "Which visa do I need?",
  "intro": "Answer five short questions and I will tell you which checklist you need and what to do next. This is a reference tip, not legal advice.",
  "step": "Question %d of 5",
  "back": "Step back", "home": "Home", "restart": "Start over",
  "q": [
   {"t": "What is your citizenship?", "hint": "The list of countries with the special procedure is in the checklist “Tourist visa, special procedure for 13 countries”.",
    "o": ["A country from the list of 13 with the special procedure", "Another country", "Not sure"]},
   {"t": "Why are you going to Russia?", "hint": "",
    "o": ["Tourism", "To visit close relatives", "To visit a friend or acquaintance", "Business trip", "Work", "Study",
          "Humanitarian purposes", "To obtain a temporary or permanent residence permit", "Protection, asylum", "An event (conference, forum, competition)", "Other"]},
   {"t": "Do you have an invitation?", "hint": "",
    "o": ["Application by a close relative (a Russian citizen)", "Invitation issued by the Ministry of Internal Affairs", "Invitation issued by the Ministry of Foreign Affairs", "Another kind of invitation", "No invitation", "I do not know"]},
   {"t": "Where will you submit your documents?", "hint": "",
    "o": ["In the country of my citizenship", "In the country where I live under a residence permit or other right of residence", "I do not know yet"]},
   {"t": "Have you been refused a visa to Russia before?", "hint": "", "o": ["Yes", "No"]},
  ],
  "res_head": "What suits you",
  "main": "Checklist: %s", "extra_h": "Also useful", "free": "Free",
  "card_ready": "Route card, 790 RUB", "card_soon": "Tell me when the card is out",
  "check_btn": "Review of your documents for a Russian visa: 17 $ / 1,499 RUB",
  "check_text": "If you still have doubts, order a written review of your documents for a Russian visa.",
  "complex_h": "A complex case",
  "complex": "According to your answers, the type of visa depends on many details: the purpose of the trip, the organizer, the country of application and the documents. We cannot answer this reliably from a short questionnaire. If you apply without sorting out your situation, the consulate is very likely to refuse you. Order a review of your documents for a Russian visa from us: we will work out which visa you need and which documents to submit.",
  "notes_h": "Please note",
  "notes": {
   "refusal": "Before applying again, find out why you were refused: open the checklist “I was refused a visa” and, if needed, order a review of your documents for a Russian visa.",
   "tour_inv": "For a tourist visa the basis is the confirmation of a tour operator, not an invitation from a relative, the Ministry of Internal Affairs or the Ministry of Foreign Affairs. Make sure you chose the purpose of the trip correctly.",
   "tour_13": "If you are a citizen of one of the 13 countries with the special procedure, also open the checklist for the 13 countries: it has additional documents and the interview.",
   "rel_inv": "The route card describes the path on the application of a close relative who is a Russian citizen. On another basis the procedure is different, so it is better to have your situation reviewed.",
   "work_inv": "A work visa normally requires an invitation to work, most often from the Ministry of Internal Affairs. Without it the documents are usually not accepted.",
   "inv_unknown": "The type of invitation determines the procedure and the documents. Find it out from the inviting party: it is the first thing the consulate will check.",
   "rvp": "This checklist is about the visa for obtaining a temporary residence permit, not about the permit or residence permit itself: those are processed in Russia.",
   "place": "If you apply outside your country of citizenship, you generally need a document proving your right of residence in the country of application. Details are in the checklist.",
   "place_rel": "A close relative does not need a document on the right of residence in the country of application.",
  },
  "disc": "This tip is for reference and does not guarantee the consulate’s decision.",
  "open_bot": "Go through it in the Telegram bot", "open_catalog": "All checklists", "order_note": "Order a review",
 },
 "ar": {
  "btn": "أي تأشيرة أحتاج؟",
  "title": "أي تأشيرة أحتاج؟",
  "intro": "أجب عن خمسة أسئلة قصيرة وسأخبرك أي قائمة تحقق تناسبك وماذا تفعل بعد ذلك. هذه نصيحة إرشادية وليست استشارة قانونية.",
  "step": "السؤال %d من 5",
  "back": "خطوة للخلف", "home": "الرئيسية", "restart": "ابدأ من جديد",
  "q": [
   {"t": "ما جنسيتك؟", "hint": "قائمة الدول ذات الإجراء الخاص موجودة في قائمة التحقق «التأشيرة السياحية، الإجراء الخاص لـ13 دولة».",
    "o": ["دولة من قائمة الدول الثلاث عشرة ذات الإجراء الخاص", "دولة أخرى", "لست متأكدًا"]},
   {"t": "لماذا تسافر إلى روسيا؟", "hint": "",
    "o": ["سياحة", "لزيارة أقارب من الدرجة الأولى", "لزيارة صديق أو معارف", "رحلة عمل تجارية", "عمل", "دراسة",
          "أغراض إنسانية", "للحصول على إقامة مؤقتة أو دائمة", "حماية أو لجوء", "فعالية (مؤتمر، منتدى، مسابقة)", "غير ذلك"]},
   {"t": "هل لديك دعوة؟", "hint": "",
    "o": ["طلب من قريب مقرّب (مواطن روسي)", "دعوة من وزارة الداخلية", "دعوة من وزارة الخارجية", "دعوة من نوع آخر", "لا توجد دعوة", "لا أعرف"]},
   {"t": "أين ستقدّم مستنداتك؟", "hint": "",
    "o": ["في بلد جنسيتي", "في البلد الذي أقيم فيه بإقامة أو بحق إقامة آخر", "لا أعرف بعد"]},
   {"t": "هل رُفضت لك تأشيرة إلى روسيا من قبل؟", "hint": "", "o": ["نعم", "لا"]},
  ],
  "res_head": "ما يناسبك",
  "main": "قائمة التحقق: %s", "extra_h": "ستحتاج أيضًا", "free": "مجانًا",
  "card_ready": "بطاقة المسار، 790 روبلًا", "card_soon": "أخبرني عند صدور البطاقة",
  "check_btn": "فحص وضعي — 17 دولارًا / 1499 روبلًا",
  "check_text": "إذا بقيت لديك شكوك، اطلب فحصًا مكتوبًا لوضعك.",
  "complex_h": "حالة معقدة",
  "complex": "بحسب إجاباتك، يتوقف نوع التأشيرة على تفاصيل كثيرة: غرض الرحلة والجهة المنظِّمة وبلد التقديم والمستندات. لا نستطيع الإجابة عن ذلك بثقة من استبيان قصير. وإذا قدّمت المستندات دون دراسة وضعك فمن المرجّح جدًا أن ترفض القنصلية طلبك. اطلب منا فحص وضعك: سنحدد أي تأشيرة تحتاج وأي مستندات تقدّم.",
  "notes_h": "انتبه",
  "notes": {
   "refusal": "قبل التقديم من جديد، اعرف سبب الرفض: افتح قائمة التحقق «رُفضت تأشيرتي» واطلب عند الحاجة فحص وضعك.",
   "tour_inv": "أساس التأشيرة السياحية هو تأكيد من شركة سياحية، وليس دعوة من قريب أو من وزارة الداخلية أو وزارة الخارجية. تأكد من أنك اخترت غرض الرحلة بشكل صحيح.",
   "tour_13": "إذا كنت من مواطني إحدى الدول الثلاث عشرة ذات الإجراء الخاص، فافتح أيضًا قائمة التحقق الخاصة بها: فيها مستندات إضافية ومقابلة.",
   "rel_inv": "بطاقة المسار تصف الطريق بناءً على طلب قريب مقرّب مواطن روسي. وعلى أساس آخر يختلف الإجراء، والأفضل فحص وضعك.",
   "work_inv": "تأشيرة العمل تتطلب في العادة دعوة للعمل، غالبًا من وزارة الداخلية. وبدونها لا تُقبل المستندات عادة.",
   "inv_unknown": "نوع الدعوة يحدد إجراءات التقديم والمستندات. اسأل الجهة الداعية عنه: هذا أول ما ستتحقق منه القنصلية.",
   "rvp": "قائمة التحقق هذه عن التأشيرة للحصول على إقامة مؤقتة، وليست عن الإقامة نفسها: فالإقامة تُستخرج داخل روسيا.",
   "place": "عند التقديم خارج بلد جنسيتك تلزم عادة وثيقة تثبت حق الإقامة في بلد التقديم. التفاصيل في قائمة التحقق.",
   "place_rel": "القريب المقرّب لا يحتاج إلى وثيقة حق الإقامة في بلد التقديم.",
  },
  "disc": "هذه النصيحة إرشادية ولا تضمن قرار القنصلية.",
  "open_bot": "ابدأ في بوت تيليجرام", "open_catalog": "كل القوائم", "order_note": "اطلب الفحص",
 },
}
