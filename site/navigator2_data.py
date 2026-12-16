#!/usr/bin/env python3
"""Навигатор сайта, версия 2 (16.12.2026): 2-3 вопроса, цель поездки первым; без «не знаю». Тексты RU/EN/AR."""
GKEYS = ["tour", "visit", "do", "stay", "other"]
KEYS = ["tour", "rel", "guest", "biz", "work", "study", "hum", "rvp", "asyl", "other"]
SLUG = {"rel": "viza-rodstvenniku", "guest": "chastnaya-viza", "biz": "delovaya-viza", "work": "rabochaya-viza",
        "study": "uchebnaya-viza", "hum": "gumanitarnaya-viza", "rvp": "viza-rvp", "asyl": "viza-ubezhishche"}

NV2 = {
 "ru": {
  "intro": "Ответьте на два-три коротких вопроса, и я подскажу, какой чек-лист Вам нужен и что делать дальше.",
  "step": "Вопрос %d из %d",
  "purpose_t": "Зачем Вы едете в Россию?",
  "purpose": ["Туризм", "К близким родственникам", "В гости к другу или знакомому", "Деловая поездка", "Работа", "Учёба",
              "Гуманитарные цели", "Получить РВП или ВНЖ", "Защита, убежище", "Мероприятие или другое"],
  "tour_t": "Какое у Вас гражданство?",
  "tour_h": "Список стран особого порядка — в чек-листе",
  "tour_o": ["Страна из списка 13 стран особого порядка", "Другая страна"],
  "inv_t": "Кто Вас приглашает?",
  "inv_o": ["Приглашение МВД", "Приглашение МИД", "Приглашения пока нет"],
  "rel_t": "Есть ли заявление близкого родственника, гражданина РФ?",
  "rel_o": ["Да, заявление есть", "Пока нет"],
  "place_t": "Где Вы будете подавать документы?",
  "place_o": ["В стране своего гражданства", "В стране, где живу по ВНЖ или другому праву проживания"],
  "extra_old": "Если Вам уже отказывали в визе",
  "n": {
   "inv_no": "Сначала нужно приглашение: его оформляет приглашающая сторона в России через МВД или МИД, и без него документы, как правило, не примут. Подробности в чек-листе.",
   "rel_no": "Сначала нужно заявление близкого родственника, гражданина РФ: по нему оформляется приглашение. Подробности в чек-листе.",
   "place": "Вы подаёте не в стране гражданства. Нужен действующий ВНЖ или иное право проживания в стране подачи; до подачи уточните в консульстве этой страны, принимает ли оно документы у граждан других стран. Подробности в чек-листе.",
   "place_rel": "Для близкого родственника документ о праве проживания в стране подачи не требуется.",
   "rvp": "Этот чек-лист про визу для получения РВП, а не про само РВП или ВНЖ: их оформляют уже в России.",
  },
 },
 "en": {
  "intro": "Answer two or three short questions and I will tell you which checklist you need and what to do next.",
  "step": "Question %d of %d",
  "purpose_t": "Why are you going to Russia?",
  "purpose": ["Tourism", "To visit close relatives", "To visit a friend or acquaintance", "Business trip", "Work", "Study",
              "Humanitarian purposes", "To obtain a temporary or permanent residence permit", "Protection, asylum", "An event or something else"],
  "tour_t": "What is your citizenship?",
  "tour_h": "The list of countries with the special procedure is in the checklist",
  "tour_o": ["A country from the list of 13 with the special procedure", "Another country"],
  "inv_t": "Who is inviting you?",
  "inv_o": ["Invitation of the Ministry of Internal Affairs", "Invitation of the Ministry of Foreign Affairs", "No invitation yet"],
  "rel_t": "Is there an application from a close relative who is a Russian citizen?",
  "rel_o": ["Yes, there is one", "Not yet"],
  "place_t": "Where will you submit your documents?",
  "place_o": ["In my country of citizenship", "In the country where I live on a residence permit or other right of residence"],
  "extra_old": "If you have already been refused a visa",
  "n": {
   "inv_no": "You need an invitation first: the inviting party in Russia arranges it through the Ministry of Internal Affairs or the Ministry of Foreign Affairs, and without it the documents are generally not accepted. Details are in the checklist.",
   "rel_no": "You need an application from a close relative who is a Russian citizen first: the invitation is issued on it. Details are in the checklist.",
   "place": "You are applying outside your country of citizenship. You need a valid residence permit or other right of residence in the country of application; before applying, check with the consulate there whether it accepts documents from citizens of other countries. Details are in the checklist.",
   "place_rel": "A close relative does not need a document on the right of residence in the country of application.",
   "rvp": "This checklist is about the visa for obtaining a temporary residence permit, not about the permit or residence permit itself: those are processed in Russia.",
  },
 },
 "ar": {
  "intro": "أجب عن سؤالين أو ثلاثة قصيرة وسأخبرك أي قائمة تحقق تناسبك وماذا تفعل بعد ذلك.",
  "step": "السؤال %d من %d",
  "purpose_t": "لماذا تسافر إلى روسيا؟",
  "purpose": ["سياحة", "لزيارة أقارب من الدرجة الأولى", "لزيارة صديق أو معارف", "رحلة عمل تجارية", "عمل", "دراسة",
              "أغراض إنسانية", "للحصول على إقامة مؤقتة أو دائمة", "حماية أو لجوء", "فعالية أو غرض آخر"],
  "tour_t": "ما جنسيتك؟",
  "tour_h": "قائمة الدول ذات الإجراء الخاص في قائمة التحقق",
  "tour_o": ["دولة من قائمة الدول الثلاث عشرة ذات الإجراء الخاص", "دولة أخرى"],
  "inv_t": "من يدعوك؟",
  "inv_o": ["دعوة من وزارة الداخلية", "دعوة من وزارة الخارجية", "لا توجد دعوة بعد"],
  "rel_t": "هل يوجد طلب من قريب مقرّب يحمل الجنسية الروسية؟",
  "rel_o": ["نعم، يوجد", "ليس بعد"],
  "place_t": "أين ستقدّم المستندات؟",
  "place_o": ["في بلد جنسيتي", "في البلد الذي أقيم فيه بإقامة أو بحق إقامة آخر"],
  "extra_old": "إذا رُفضت تأشيرتك من قبل",
  "n": {
   "inv_no": "تحتاج أولًا إلى دعوة: تُصدرها الجهة الداعية في روسيا عبر وزارة الداخلية أو وزارة الخارجية، ومن دونها لا تُقبل المستندات عادة. التفاصيل في قائمة التحقق.",
   "rel_no": "تحتاج أولًا إلى طلب من قريب مقرّب يحمل الجنسية الروسية: تُصدر الدعوة بناءً عليه. التفاصيل في قائمة التحقق.",
   "place": "أنت تقدّم خارج بلد جنسيتك. تلزم إقامة سارية أو حق إقامة آخر في بلد التقديم؛ وقبل التقديم تحقق من القنصلية هناك هل تقبل مستندات مواطني دول أخرى. التفاصيل في قائمة التحقق.",
   "place_rel": "القريب المقرّب لا يحتاج إلى وثيقة حق الإقامة في بلد التقديم.",
   "rvp": "قائمة التحقق هذه عن التأشيرة للحصول على إقامة مؤقتة، وليست عن الإقامة نفسها: فالإقامة تُستخرج داخل روسيا.",
  },
 },
}


# Новая схема (16.12.2026, вечер): сначала крупная группа цели, затем уточнение
for _l, _g in {
 "ru": dict(intro="Ответьте на несколько коротких вопросов, и я подскажу, какая виза Вам нужна и что делать дальше.", lead="Судя по Вашим ответам, Вам нужна:", gt="Зачем Вы едете в Россию?", g=["Туризм", "В гости", "Работа, учёба или деловая поездка", "Остаться в России", "Другая цель"], r={
   "visit": {"t": "К кому Вы едете?", "o": ["К близким родственникам", "К другу или знакомому"], "k": ["rel", "guest"]},
   "do": {"t": "Что именно Вы будете делать в России?", "o": ["Деловая поездка: встречи, переговоры, без трудоустройства", "Работа по трудовому договору", "Учёба"], "k": ["biz", "work", "study"]},
   "stay": {"t": "Что Вы хотите получить?", "o": ["РВП или ВНЖ", "Защиту, убежище"], "k": ["rvp", "asyl"]},
   "other": {"t": "Какая у Вас цель?", "o": ["Гуманитарная: научные, культурные, спортивные, религиозные связи", "Мероприятие или другое"], "k": ["hum", "other"]},
 }),
 "en": dict(intro="Answer a few short questions and I will tell you which visa you need and what to do next.", lead="Judging by your answers, you most likely need:", gt="Why are you going to Russia?", g=["Tourism", "To visit someone", "Work, study or a business trip", "To stay in Russia", "Another purpose"], r={
   "visit": {"t": "Whom are you going to visit?", "o": ["Close relatives", "A friend or acquaintance"], "k": ["rel", "guest"]},
   "do": {"t": "What exactly will you do in Russia?", "o": ["A business trip: meetings and negotiations, no employment", "Work under an employment contract", "Study"], "k": ["biz", "work", "study"]},
   "stay": {"t": "What do you want to obtain?", "o": ["A temporary or permanent residence permit", "Protection, asylum"], "k": ["rvp", "asyl"]},
   "other": {"t": "What is your purpose?", "o": ["Humanitarian: scientific, cultural, sports or religious ties", "An event or something else"], "k": ["hum", "other"]},
 }),
 "ar": dict(intro="أجب عن بعض الأسئلة القصيرة وسأخبرك أي تأشيرة تحتاج وماذا تفعل بعد ذلك.", lead="بحسب إجاباتك، فأنت على الأرجح تحتاج إلى:", gt="لماذا تسافر إلى روسيا؟", g=["سياحة", "لزيارة أحد", "عمل أو دراسة أو رحلة عمل تجارية", "للبقاء في روسيا", "غرض آخر"], r={
   "visit": {"t": "من ستزور؟", "o": ["أقارب من الدرجة الأولى", "صديق أو معارف"], "k": ["rel", "guest"]},
   "do": {"t": "ماذا ستفعل في روسيا تحديدًا؟", "o": ["رحلة عمل تجارية: اجتماعات ومفاوضات دون توظيف", "عمل بموجب عقد عمل", "دراسة"], "k": ["biz", "work", "study"]},
   "stay": {"t": "ماذا تريد أن تحصل عليه؟", "o": ["إقامة مؤقتة أو دائمة", "حماية أو لجوء"], "k": ["rvp", "asyl"]},
   "other": {"t": "ما غرضك؟", "o": ["إنساني: روابط علمية أو ثقافية أو رياضية أو دينية", "فعالية أو غرض آخر"], "k": ["hum", "other"]},
 }),
}.items():
    NV2[_l]["intro"] = _g["intro"]
    NV2[_l]["res_lead"] = _g["lead"]
    NV2[_l]["group_t"] = _g["gt"]
    NV2[_l]["group"] = _g["g"]
    NV2[_l]["refine"] = _g["r"]

NV2["ru"]["useful_h"] = "Вам может пригодиться"
NV2["en"]["useful_h"] = "You may find useful"
NV2["ar"]["useful_h"] = "قد يفيدك"

NV2["ru"]["n"]["place"] = "Вам необходимо будет иметь действующий ВНЖ или иное право проживания в стране подачи. Подробности в чек-листе."
NV2["en"]["n"]["place"] = "You will need a valid residence permit or other right of residence in the country of application. Details are in the checklist."
NV2["ar"]["n"]["place"] = "ستحتاج إلى إقامة سارية أو حق إقامة آخر في بلد التقديم. التفاصيل في قائمة التحقق."

NV2["ru"]["n"]["place_rel"] = "Для близкого родственника документ о праве проживания в стране подачи не требуется. Если сотрудник консульства требует его у Вас, у него нет на это оснований: сошлитесь на это."
NV2["en"]["n"]["place_rel"] = "A close relative does not need a document on the right of residence in the country of application. If a consulate employee asks you for it, there are no grounds for that: point this out."
NV2["ar"]["n"]["place_rel"] = "القريب المقرّب لا يحتاج إلى وثيقة حق الإقامة في بلد التقديم. إذا طلبها منك موظف القنصلية فلا أساس لذلك: أشِر إلى هذا."
NV2["ru"]["hl_h"] = "Важно"; NV2["en"]["hl_h"] = "Important"; NV2["ar"]["hl_h"] = "مهم"

# Обыкновенные визы, кратность и срок пребывания (16.12.2026, вечер)
for _l, _d in {
 "ru": {
  "tit": {
   "tour": "Обыкновенная туристическая виза",
   "private": "Обыкновенная частная виза",
   "biz": "Обыкновенная деловая виза",
   "work": "Обыкновенная рабочая виза",
   "study": "Обыкновенная учебная виза",
   "hum": "Обыкновенная гуманитарная виза"
  },
  "ent_t": "Сколько раз Вы планируете въезжать в Россию за срок действия визы?",
  "ent_o": [
   "Один раз",
   "Два раза",
   "Несколько раз (больше двух)"
  ],
  "stay_t1": "Сколько Вы планируете пробыть в России?",
  "stay_tn": "Сколько Вы планируете пробыть в России за каждый заезд?",
  "stay_o": [
   "До 3 месяцев",
   "Больше 3 месяцев"
  ],
  "chip_e": [
   "Однократная",
   "Двукратная",
   "Многократная"
  ],
  "chip_s": [
   "Пребывание до 3 месяцев",
   "Пребывание больше 3 месяцев"
  ],
  "long": "Вы планируете остаться больше 3 месяцев: срок визы и условия пребывания зависят от цели поездки. Подробности в чек-листе."
 },
 "en": {
  "tit": {
   "tour": "Ordinary tourist visa",
   "private": "Ordinary private visa",
   "biz": "Ordinary business visa",
   "work": "Ordinary work visa",
   "study": "Ordinary study visa",
   "hum": "Ordinary humanitarian visa"
  },
  "ent_t": "How many times do you plan to enter Russia during the validity of the visa?",
  "ent_o": [
   "Once",
   "Twice",
   "Several times (more than twice)"
  ],
  "stay_t1": "How long do you plan to stay in Russia?",
  "stay_tn": "How long do you plan to stay in Russia on each trip?",
  "stay_o": [
   "Up to 3 months",
   "More than 3 months"
  ],
  "chip_e": [
   "Single entry",
   "Double entry",
   "Multiple entry"
  ],
  "chip_s": [
   "Stay up to 3 months",
   "Stay of more than 3 months"
  ],
  "long": "You plan to stay for more than 3 months: the validity of the visa and the conditions of stay depend on the purpose of the trip. Details are in the checklist."
 },
 "ar": {
  "tit": {
   "tour": "تأشيرة سياحية عادية",
   "private": "تأشيرة خاصة عادية",
   "biz": "تأشيرة عمل تجاري عادية",
   "work": "تأشيرة عمل عادية",
   "study": "تأشيرة دراسية عادية",
   "hum": "تأشيرة إنسانية عادية"
  },
  "ent_t": "كم مرة تخطط لدخول روسيا خلال مدة صلاحية التأشيرة؟",
  "ent_o": [
   "مرة واحدة",
   "مرتان",
   "عدة مرات (أكثر من مرتين)"
  ],
  "stay_t1": "كم تخطط للبقاء في روسيا؟",
  "stay_tn": "كم تخطط للبقاء في روسيا في كل زيارة؟",
  "stay_o": [
   "حتى 3 أشهر",
   "أكثر من 3 أشهر"
  ],
  "chip_e": [
   "دخول مرة واحدة",
   "دخول مرتين",
   "دخول متعدد"
  ],
  "chip_s": [
   "إقامة حتى 3 أشهر",
   "إقامة أكثر من 3 أشهر"
  ],
  "long": "تخطط للبقاء أكثر من 3 أشهر: مدة التأشيرة وشروط الإقامة تعتمد على غرض السفر. التفاصيل في قائمة التحقق."
 }
}.items():
    NV2[_l].update(_d)

# Правки 16.12 (20:35): название визы одной строкой с кратностью; туризм без вопроса о сроке
_ADJ = {
 "ru": {"tour": "туристическая", "private": "частная", "biz": "деловая", "work": "рабочая", "study": "учебная", "hum": "гуманитарная"},
 "en": {"tour": "tourist", "private": "private", "biz": "business", "work": "work", "study": "study", "hum": "humanitarian"},
 "ar": {"tour": "سياحية", "private": "خاصة", "biz": "عمل تجاري", "work": "عمل", "study": "دراسية", "hum": "إنسانية"},
}
_ENT = {"ru": ["однократная", "двукратная", "многократная"], "en": ["single-entry", "double-entry", "multiple-entry"],
        "ar": ["بدخول مرة واحدة", "بدخولين", "متعددة الدخول"]}
NV2["ru"]["title_fmt"] = "Обыкновенная %a %e виза"
NV2["en"]["title_fmt"] = "Ordinary %e %a visa"
NV2["ar"]["title_fmt"] = "تأشيرة %a عادية %e"
for _l in ("ru", "en", "ar"):
    NV2[_l]["adj"] = _ADJ[_l]
    NV2[_l]["ent_adj"] = _ENT[_l]
NV2["ru"]["long"] = "Вы планируете остаться больше 3 месяцев: на такой срок выдаётся только многократная виза. Подробности в чек-листе."
NV2["en"]["long"] = "You plan to stay for more than 3 months: only a multiple-entry visa is issued for such a period. Details are in the checklist."
NV2["ar"]["long"] = "تخطط للبقاء أكثر من 3 أشهر: لهذه المدة تُصدر تأشيرة متعددة الدخول فقط. التفاصيل في قائمة التحقق."
NV2["ru"]["tour_multi"] = "Многократная туристическая виза выдаётся на срок до 6 месяцев; находиться в России по ней можно не более 90 дней из каждых 180. Однократная и двукратная выдаются на срок до 3 месяцев."
NV2["en"]["tour_multi"] = "A multiple-entry tourist visa is issued for up to 6 months; you may stay in Russia on it for no more than 90 days in any 180. Single- and double-entry visas are issued for up to 3 months."
NV2["ar"]["tour_multi"] = "تُصدر التأشيرة السياحية المتعددة الدخول لمدة تصل إلى 6 أشهر، ولا يجوز البقاء في روسيا بموجبها أكثر من 90 يومًا من كل 180 يومًا. أما التأشيرة بدخول مرة واحدة أو مرتين فتُصدر لمدة تصل إلى 3 أشهر."

NV2["ru"]["multi_year"] = "Многократная виза выдаётся на срок до 1 года; находиться в России по ней можно не более 90 дней из каждых 180. Однократная и двукратная выдаются на срок до 3 месяцев."
NV2["en"]["multi_year"] = "A multiple-entry visa is issued for up to 1 year; you may stay in Russia on it for no more than 90 days in any 180. Single- and double-entry visas are issued for up to 3 months."
NV2["ar"]["multi_year"] = "تُصدر التأشيرة المتعددة الدخول لمدة تصل إلى سنة، ولا يجوز البقاء في روسيا بموجبها أكثر من 90 يومًا من كل 180 يومًا. أما التأشيرة بدخول مرة واحدة أو مرتين فتُصدر لمدة تصل إلى 3 أشهر."
NV2["ru"]["guest_note"] = "Многократная частная виза и срок больше 3 месяцев бывают только в порядке взаимности (ст. 25.6 Федерального закона № 114-ФЗ). Обычно частная виза однократная или двукратная, до 3 месяцев."
NV2["en"]["guest_note"] = "A multiple-entry private visa and a period of more than 3 months are possible only on a reciprocal basis (Article 25.6 of Federal Law No. 114-FZ). Usually a private visa is single- or double-entry, for up to 3 months."
NV2["ar"]["guest_note"] = "التأشيرة الخاصة المتعددة الدخول ومدة تزيد على 3 أشهر لا تُمنح إلا على أساس المعاملة بالمثل (المادة 25.6 من القانون الاتحادي رقم 114). وعادةً تكون التأشيرة الخاصة بدخول مرة واحدة أو مرتين لمدة تصل إلى 3 أشهر."
NV2["ru"]["study_note"] = "Первая учебная виза выдаётся консульством на срок до 3 месяцев, обычно однократная. Дальше визу продлевает МВД в России: многократной визой на период обучения, но не более чем на год для каждой следующей визы."
NV2["en"]["study_note"] = "The first study visa is issued by the consulate for up to 3 months, usually single-entry. The visa is then extended by the Ministry of Internal Affairs in Russia as a multiple-entry visa for the period of study, but for no more than a year each time."
NV2["ar"]["study_note"] = "تُصدر القنصلية أول تأشيرة دراسية لمدة تصل إلى 3 أشهر، وعادةً بدخول مرة واحدة. ثم تمدّد وزارة الداخلية التأشيرة داخل روسيا بتأشيرة متعددة الدخول لفترة الدراسة، على ألا تزيد كل مرة على سنة."
