"""Проверка документов для визы в Россию: письменный разбор документов.

Две ветки. Быстрая: тема, город, загрузка всех документов, пожелания, контакт.
Подробная: те же шаги плюс вопросы об основании, отказах и сомнениях.
Срочный вариант: ответ за 5 часов (во всех услугах срочный срок 5 часов).
"""

from __future__ import annotations

from typing import Any

from ..engine import (
    CHOICE,
    Flow,
    Option,
    Step,
    choice_step,
    contact_step,
    switch,
    text_step,
    upload_step,
)
from ..models import Conversation


LANG_NOTE = {
    "ru": "Отвечаем на русском, английском и арабском. Если Вы владеете русским или английским, пишите на одном из них: качество разбора будет выше.",
    "en": "We reply in Russian, English and Arabic. If you know Russian or English, please use one of them: the quality of our review will be higher.",
    "ar": "نرد بالروسية والإنجليزية والعربية. إذا كنتم تجيدون الروسية أو الإنجليزية فيُفضَّل الكتابة بإحداهما: ستكون جودة المراجعة أعلى.",
}

STRINGS: dict[str, dict[str, str]] = {
    "ru": {
        "speed_q": "Срок проверки. Обычно ответ приходит в течение суток после оплаты. Срочная проверка — в течение 5 часов, стоимость вдвое выше (принимаем с понедельника по пятницу с 08:00 до 22:00 по Москве). Если оплата поступит вне часов приёма, 5 часов отсчитываются с ближайшего начала приёма (понедельник–пятница, 8:00 по Москве).",
        "speed_standard": "Обычный срок (в течение суток)",
        "speed_urgent": "⚡ Срочно (5 часов, цена ×2)",
        "mode": (
            "Выберите вид проверки.\n\n"
            "⚡ Быстрая: загрузите документы, которые собираетесь нести в консульство, и ответьте на пару вопросов. Подойдёт в большинстве случаев.\n\n"
            "🔎 Подробная: больше вопросов и место, где можно описать, что Вас беспокоит. Выберите её, если ситуация сложная, есть сомнения или хотите что-то уточнить.\n\n"
            + LANG_NOTE["ru"]
        ),
        "mode_quick": "⚡ Быстрая проверка",
        "mode_full": "🔎 Подробная проверка",
        "topic": "На какую услугу или визу Вы подаётесь? Например: частная виза по приглашению родственника, загранпаспорт, доверенность.",
        "city": "В какой стране и в каком городе находится консульство, в которое Вы подаёте документы?",
        "docs": "Загрузите все документы, которые собираетесь нести в консульство: паспорт, анкету, фото, приглашение и другие. Фото или сканы, до 10 файлов. Когда всё загрузите, нажмите «Загрузка завершена».",
        "docs_done": "Загрузка завершена",
        "wishes": "Если хотите что-то добавить (пожелания, вопросы, пояснения), напишите здесь. Или нажмите «Пропустить».",
        "skip": "Пропустить",
        "who": "Для кого проверка?",
        "who_self": "Для себя",
        "who_family": "Для члена семьи или ребёнка",
        "who_other": "Для другого человека",
        "citizen": "Гражданство человека, который подаёт документы:",
        "history": "Подавали ли Вы уже документы по этому вопросу?",
        "history_first": "Нет, подаю впервые",
        "history_refuse_accept": "Да, отказали в приёме документов",
        "history_refuse_issue": "Да, документы приняли, но визу или документ не выдали",
        "refusal": "Расскажите, когда это было и что сказали сотрудники консульства. Если в паспорте стоит штамп «Принято, погашено», укажите это.",
        "goal": "Цель поездки или обращения, нужный срок и кратность (если это виза):",
        "basis": "На каком основании Вы подаёте: приглашение (МВД, МИД, от родственника), туроператор, ВНЖ или другое? Коротко опишите и укажите, кто приглашает и кем Вам приходится:",
        "concern": "Что Вас беспокоит больше всего? Какие у Вас сомнения или вопросы?",
        "wishes_full": "Дополнительные пожелания (можно пропустить):",
    },
    "en": {
        "speed_q": "Turnaround. Normally the answer arrives within 24 hours after payment. An urgent review takes 5 hours and costs twice as much (we accept urgent requests Monday to Friday from 08:00 to 22:00 Moscow time). If payment is received outside these hours, the 5 hours are counted from the next opening (Monday–Friday, 8:00 Moscow time).",
        "speed_standard": "Standard (within 24 hours)",
        "speed_urgent": "⚡ Urgent (5 hours, price ×2)",
        "mode": (
            "Choose the type of review.\n\n"
            "⚡ Quick: upload the documents you plan to take to the consulate and answer a couple of questions. This is enough in most cases.\n\n"
            "🔎 Detailed: more questions and a place to describe what worries you. Choose it if your situation is complicated, you have doubts or want to add something.\n\n"
            + LANG_NOTE["en"]
        ),
        "mode_quick": "⚡ Quick review",
        "mode_full": "🔎 Detailed review",
        "topic": "Which service or visa are you applying for? For example: private visa on a relative's invitation, foreign passport, power of attorney.",
        "city": "In which country and city is the consulate where you are applying?",
        "docs": "Upload all the documents you plan to take to the consulate: passport, application form, photo, invitation and others. Photos or scans, up to 10 files. When you are done, press “Upload complete”.",
        "docs_done": "Upload complete",
        "wishes": "If you want to add anything (wishes, questions, explanations), write it here. Or press “Skip”.",
        "skip": "Skip",
        "who": "Who is the review for?",
        "who_self": "For myself",
        "who_family": "For a family member or child",
        "who_other": "For another person",
        "citizen": "Citizenship of the person who is applying:",
        "history": "Have you already submitted documents on this matter?",
        "history_first": "No, this is my first time",
        "history_refuse_accept": "Yes, they refused to accept my documents",
        "history_refuse_issue": "Yes, the documents were accepted but the visa or document was not issued",
        "refusal": "Tell us when it happened and what the consulate staff said. If your passport has a “Accepted, cancelled” stamp, please mention it.",
        "goal": "Purpose of the trip or request, the term you need and the number of entries (if it is a visa):",
        "basis": "On what basis are you applying: an invitation (Ministry of Internal Affairs, Foreign Ministry, from a relative), a tour operator, a residence permit or something else? Describe briefly and say who is inviting and how they are related to you:",
        "concern": "What worries you most? What doubts or questions do you have?",
        "wishes_full": "Additional wishes (you can skip this):",
    },
    "ar": {
        "speed_q": "مدة المراجعة. عادةً يصلكم الرد خلال 24 ساعة بعد الدفع. المراجعة العاجلة خلال 5 ساعات وتكلفتها ضعف السعر (نستقبل الطلبات العاجلة من الاثنين إلى الجمعة من 08:00 إلى 22:00 بتوقيت موسكو). إذا وصل الدفع خارج أوقات الاستقبال، تُحتسب الساعات الخمس من أقرب بداية للاستقبال (من الاثنين إلى الجمعة، الساعة 8:00 بتوقيت موسكو).",
        "speed_standard": "عادي (خلال 24 ساعة)",
        "speed_urgent": "⚡ عاجل (5 ساعات، السعر ×2)",
        "mode": (
            "اختاروا نوع المراجعة.\n\n"
            "⚡ سريعة: ارفعوا المستندات التي تنوون تقديمها إلى القنصلية وأجيبوا عن سؤالين. تكفي في معظم الحالات.\n\n"
            "🔎 مفصّلة: أسئلة أكثر ومساحة لوصف ما يقلقكم. اختاروها إذا كان وضعكم معقدًا أو لديكم شكوك أو تريدون إضافة شيء.\n\n"
            + LANG_NOTE["ar"]
        ),
        "mode_quick": "⚡ مراجعة سريعة",
        "mode_full": "🔎 مراجعة مفصّلة",
        "topic": "ما الخدمة أو التأشيرة التي تتقدمون لها؟ مثلًا: تأشيرة خاصة بدعوة من قريب، جواز سفر، توكيل.",
        "city": "في أي دولة ومدينة توجد القنصلية التي تقدمون إليها؟",
        "docs": "ارفعوا جميع المستندات التي تنوون تقديمها إلى القنصلية: جواز السفر، الاستمارة، الصورة، الدعوة وغيرها. صور أو نسخ ممسوحة، حتى 10 ملفات. عند الانتهاء اضغطوا «اكتمل الرفع».",
        "docs_done": "اكتمل الرفع",
        "wishes": "إذا أردتم إضافة شيء (رغبات، أسئلة، توضيحات) فاكتبوه هنا. أو اضغطوا «تخطّي».",
        "skip": "تخطّي",
        "who": "لمن هذه المراجعة؟",
        "who_self": "لي شخصيًا",
        "who_family": "لأحد أفراد الأسرة أو لطفل",
        "who_other": "لشخص آخر",
        "citizen": "جنسية الشخص الذي يقدّم المستندات:",
        "history": "هل قدمتم مستندات في هذا الموضوع من قبل؟",
        "history_first": "لا، هذه أول مرة",
        "history_refuse_accept": "نعم، رُفض استلام مستنداتي",
        "history_refuse_issue": "نعم، قُبلت المستندات لكن لم تُمنح التأشيرة أو الوثيقة",
        "refusal": "أخبرونا متى حدث ذلك وماذا قال موظفو القنصلية. وإذا كان في جواز السفر ختم «قُبل، أُلغي» فاذكروه.",
        "goal": "الغرض من السفر أو الطلب، والمدة المطلوبة وعدد مرات الدخول (إذا كانت تأشيرة):",
        "basis": "على أي أساس تتقدمون: دعوة (وزارة الداخلية، وزارة الخارجية، من قريب)، أو شركة سياحة، أو إقامة، أو غير ذلك؟ صفوا باختصار واذكروا من يدعوكم وما صلته بكم:",
        "concern": "ما الذي يقلقكم أكثر؟ ما شكوككم أو أسئلتكم؟",
        "wishes_full": "رغبات إضافية (يمكن تخطيها):",
    },
}


def _steps() -> dict[str, Step]:
    steps = [
        Step(
            id="speed_choice",
            kind=CHOICE,
            prompt="speed_q",
            store="speed",
            options=(Option("standard", "speed_standard"), Option("urgent", "speed_urgent")),
            columns=1,
            next="mode",
        ),
        choice_step(
            "mode", "mode", "mode",
            [("quick", "mode_quick"), ("full", "mode_full")],
            switch("mode", {"quick": "q_topic", "full": "d_topic"}, "q_topic"),
        ),
        # Быстрая ветка
        text_step("q_topic", "topic", "topic", "q_city"),
        text_step("q_city", "city", "city", "q_docs"),
        upload_step("q_docs", "docs", "docs", "q_wishes", max_files=10, min_files=1, skip=("docs_done", None)),
        text_step("q_wishes", "wishes", "wishes", "contact", skip=("skip", None)),
        # Подробная ветка
        text_step("d_topic", "topic", "topic", "d_city"),
        text_step("d_city", "city", "city", "d_who"),
        choice_step(
            "d_who", "who", "who",
            [("self", "who_self"), ("family", "who_family"), ("other", "who_other")],
            "d_citizen",
        ),
        text_step("d_citizen", "citizen", "citizen", "d_history"),
        choice_step(
            "d_history", "history", "history",
            [("first", "history_first"), ("refuse_accept", "history_refuse_accept"), ("refuse_issue", "history_refuse_issue")],
            switch("history", {"refuse_accept": "d_refusal", "refuse_issue": "d_refusal"}, "d_goal"),
        ),
        text_step("d_refusal", "refusal", "refusal", "d_goal"),
        text_step("d_goal", "goal", "goal", "d_basis"),
        text_step("d_basis", "basis", "basis", "d_docs"),
        upload_step("d_docs", "docs", "docs", "d_concern", max_files=10, min_files=1, skip=("docs_done", None)),
        text_step("d_concern", "concern", "concern", "d_wishes"),
        text_step("d_wishes", "wishes_full", "wishes", "contact", skip=("skip", None)),
        contact_step("contact", "common.contact", "contact", None),
    ]
    return {step.id: step for step in steps}


def _files(conversation: Conversation, category: str) -> str:
    items = conversation.attachments.get(category, [])
    names = [item.get("original_name") or item.get("stored_name", "") for item in items]
    return ", ".join(name for name in names if name) or "Не загружено"


_WHO = {"self": "Для себя", "family": "Для члена семьи или ребёнка", "other": "Для другого человека"}
_HISTORY = {
    "first": "Подаёт впервые",
    "refuse_accept": "Отказали в приёме документов",
    "refuse_issue": "Приняли, но не выдали",
}


def sections(conversation: Conversation) -> list[tuple[str, list[tuple[str, Any]]]]:
    d = conversation.data
    full = d.get("mode") == "full"
    result: list[tuple[str, list[tuple[str, Any]]]] = []
    if d.get("speed") == "urgent":
        result.append(("СРОЧНО (x2)", [("Срок", "Срочная проверка за 5 часов (пн–пт, 08:00–22:00 МСК)")]))
    result.append(("Вид проверки", [("Ветка", "Подробная" if full else "Быстрая")]))
    result.append(("Запрос", [("Услуга или виза", d.get("topic")), ("Консульство (страна, город)", d.get("city"))]))
    if full:
        result.append((
            "О ситуации",
            [
                ("Для кого", _WHO.get(d.get("who"), d.get("who"))),
                ("Гражданство", d.get("citizen")),
                ("Ранее подавали", _HISTORY.get(d.get("history"), d.get("history"))),
                ("Что сказали при отказе", d.get("refusal") or "—"),
                ("Цель, срок, кратность", d.get("goal")),
                ("Основание", d.get("basis")),
                ("Что беспокоит", d.get("concern")),
            ],
        ))
    result.append(("Документы", [("Загруженные файлы", _files(conversation, "docs"))]))
    result.append(("Пожелания", [("Текст", d.get("wishes") or "—")]))
    result.append(("Куда прислать результат", [("Контакт", d.get("contact") or "—")]))
    return result


FLOW = Flow(
    name="situation_check",
    title="menu.situation_check",
    start="speed_choice",
    steps=_steps(),
    strings=STRINGS,
    sections=sections,
    ticket=True,
    document=True,
    payment=True,
    closing="situation.closing",
)
