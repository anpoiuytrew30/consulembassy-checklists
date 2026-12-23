"""Проверка документов на паспорт: письменный разбор документов перед подачей на загранпаспорт.

Одна ветка. Вопросы: срок, на кого оформляется паспорт (взрослый, ребёнок 14-17, ребёнок до 14),
консульство, срок паспорта (10 или 5 лет), загрузка всех документов, сомнения, мессенджер и контакт.
Что не хватает, нужны ли заявление об утрате и изменение написания, мы сообщаем уже в ответе.
Срочный вариант: ответ за 5 часов, цена вдвое выше (пн-пт 08:00-22:00 МСК), как на визах.
"""

from __future__ import annotations

from typing import Any

from ..engine import (
    CHOICE,
    Flow,
    Step,
    choice_step,
    contact_step,
    switch,
    text_step,
    upload_step,
    Option,
)
from ..models import Conversation
from .situation_check import LANG_NOTE, STRINGS as _SC

_SPEED_KEYS = ("speed_q", "speed_standard", "speed_urgent", "skip", "docs_done")

STRINGS: dict[str, dict[str, str]] = {
    "ru": {
        "age": "На кого оформляется загранпаспорт? Документы можно подавать и за себя, и за ребёнка.",
        "age_adult": "Взрослому (18 лет и старше)",
        "age_teen": "Ребёнку от 14 до 17 лет",
        "age_child": "Ребёнку до 14 лет",
        "city": "В какой стране и в каком городе находится консульство, в которое Вы подаёте документы?",
        "term": "Какой загранпаспорт оформляете?",
        "term_10": "На 10 лет (с электронным носителем)",
        "term_5": "На 5 лет (старого образца)",
        "docs_adult": "Загрузите все документы, которые собираетесь нести в консульство. Фото или сканы, до 10 файлов. Когда закончите, нажмите «Загрузка завершена». " + LANG_NOTE["ru"],
        "docs_teen": "Загрузите все документы, которые собираетесь нести в консульство: документы ребёнка и законного представителя. Фото или сканы, до 10 файлов. Когда закончите, нажмите «Загрузка завершена». " + LANG_NOTE["ru"],
        "docs_child": "Загрузите все документы, которые собираетесь нести в консульство: документы ребёнка и законного представителя. Фото или сканы, до 10 файлов. Когда закончите, нажмите «Загрузка завершена». " + LANG_NOTE["ru"],
        "doubts": "Есть ли вопросы, в которых Вы сомневаетесь или которые Вас смущают? Напишите здесь или нажмите «Нет».",
        "no": "Нет",
        "messenger": "В каком мессенджере Вам удобнее получить результат?",
        "m_whatsapp": "WhatsApp",
        "m_telegram": "Telegram",
        "m_viber": "Viber",
        "m_other": "Другой мессенджер",
        "contact": "Укажите номер телефона (для WhatsApp и Viber) или @имя пользователя (для Telegram), на который прислать результат. Если выбрали другой мессенджер, напишите его название и контакт.",
    },
    "en": {
        "age": "Who is the foreign passport for? You can apply for yourself or for a child.",
        "age_adult": "An adult (18 or older)",
        "age_teen": "A child aged 14 to 17",
        "age_child": "A child under 14",
        "city": "In which country and city is the consulate where you are applying?",
        "term": "Which foreign passport are you applying for?",
        "term_10": "10-year (with an electronic chip)",
        "term_5": "5-year (old style)",
        "docs_adult": "Upload all the documents you plan to take to the consulate. Photos or scans, up to 10 files. When you are done, press “Upload complete”. " + LANG_NOTE["en"],
        "docs_teen": "Upload all the documents you plan to take to the consulate: the child's documents and the legal representative's documents. Photos or scans, up to 10 files. When you are done, press “Upload complete”. " + LANG_NOTE["en"],
        "docs_child": "Upload all the documents you plan to take to the consulate: the child's documents and the legal representative's documents. Photos or scans, up to 10 files. When you are done, press “Upload complete”. " + LANG_NOTE["en"],
        "doubts": "Is there anything you are unsure about or that worries you? Write it here or press “No”.",
        "no": "No",
        "messenger": "Which messenger is best for you to receive the result?",
        "m_whatsapp": "WhatsApp",
        "m_telegram": "Telegram",
        "m_viber": "Viber",
        "m_other": "Another messenger",
        "contact": "Enter the phone number (for WhatsApp and Viber) or the @username (for Telegram) where we should send the result. If you chose another messenger, write its name and your contact.",
    },
    "ar": {
        "age": "لمن يُصدَر جواز السفر؟ يمكنكم التقديم لأنفسكم أو لطفل.",
        "age_adult": "لشخص بالغ (18 عامًا فما فوق)",
        "age_teen": "لطفل من 14 إلى 17 عامًا",
        "age_child": "لطفل دون 14 عامًا",
        "city": "في أي دولة ومدينة توجد القنصلية التي تقدمون إليها؟",
        "term": "أي جواز سفر تريدون إصداره؟",
        "term_10": "لمدة 10 سنوات (بشريحة إلكترونية)",
        "term_5": "لمدة 5 سنوات (النموذج القديم)",
        "docs_adult": "ارفعوا جميع المستندات التي تنوون تقديمها إلى القنصلية. صور أو نسخ ممسوحة، حتى 10 ملفات. عند الانتهاء اضغطوا «اكتمل الرفع». " + LANG_NOTE["ar"],
        "docs_teen": "ارفعوا جميع المستندات التي تنوون تقديمها إلى القنصلية: مستندات الطفل ومستندات الممثل القانوني. صور أو نسخ ممسوحة، حتى 10 ملفات. عند الانتهاء اضغطوا «اكتمل الرفع». " + LANG_NOTE["ar"],
        "docs_child": "ارفعوا جميع المستندات التي تنوون تقديمها إلى القنصلية: مستندات الطفل ومستندات الممثل القانوني. صور أو نسخ ممسوحة، حتى 10 ملفات. عند الانتهاء اضغطوا «اكتمل الرفع». " + LANG_NOTE["ar"],
        "doubts": "هل هناك أسئلة تشكّون فيها أو تقلقكم؟ اكتبوها هنا أو اضغطوا «لا».",
        "no": "لا",
        "messenger": "في أي تطبيق مراسلة يناسبكم استلام النتيجة؟",
        "m_whatsapp": "WhatsApp",
        "m_telegram": "Telegram",
        "m_viber": "Viber",
        "m_other": "تطبيق آخر",
        "contact": "اكتبوا رقم الهاتف (لـ WhatsApp وViber) أو اسم المستخدم @ (لـ Telegram) الذي نرسل إليه النتيجة. وإذا اخترتم تطبيقًا آخر فاكتبوا اسمه ووسيلة التواصل.",
    },
}

for _lang in STRINGS:
    for _key in _SPEED_KEYS:
        STRINGS[_lang][_key] = _SC[_lang][_key]


def _steps() -> dict[str, Step]:
    steps = [
        Step(
            id="speed_choice",
            kind=CHOICE,
            prompt="speed_q",
            store="speed",
            options=(Option("standard", "speed_standard"), Option("urgent", "speed_urgent")),
            columns=1,
            next="age",
        ),
        choice_step(
            "age", "age", "age",
            [("adult", "age_adult"), ("teen", "age_teen"), ("child", "age_child")],
            "city",
        ),
        text_step("city", "city", "city", "term"),
        choice_step(
            "term", "term", "term",
            [("10", "term_10"), ("5", "term_5")],
            switch("age", {"adult": "docs_adult", "teen": "docs_teen", "child": "docs_child"}, "docs_adult"),
        ),
        upload_step("docs_adult", "docs_adult", "docs", "doubts", max_files=10, min_files=1, skip=("docs_done", None)),
        upload_step("docs_teen", "docs_teen", "docs", "doubts", max_files=10, min_files=1, skip=("docs_done", None)),
        upload_step("docs_child", "docs_child", "docs", "doubts", max_files=10, min_files=1, skip=("docs_done", None)),
        text_step("doubts", "doubts", "doubts", "messenger", skip=("no", None)),
        choice_step(
            "messenger", "messenger", "messenger",
            [("whatsapp", "m_whatsapp"), ("telegram", "m_telegram"), ("viber", "m_viber"), ("other", "m_other")],
            "contact",
        ),
        contact_step("contact", "contact", "contact", None),
    ]
    return {step.id: step for step in steps}


def _files(conversation: Conversation, category: str) -> str:
    items = conversation.attachments.get(category, [])
    names = [item.get("original_name") or item.get("stored_name", "") for item in items]
    return ", ".join(name for name in names if name) or "Не загружено"


_AGE = {"adult": "Взрослый (18 лет и старше)", "teen": "Ребёнок от 14 до 17 лет", "child": "Ребёнок до 14 лет"}
_TERM = {"10": "На 10 лет (с электронным носителем)", "5": "На 5 лет (старого образца)"}
_MESSENGER = {"whatsapp": "WhatsApp", "telegram": "Telegram", "viber": "Viber", "other": "Другой мессенджер"}


def sections(conversation: Conversation) -> list[tuple[str, list[tuple[str, Any]]]]:
    d = conversation.data
    result: list[tuple[str, list[tuple[str, Any]]]] = []
    if d.get("speed") == "urgent":
        result.append(("СРОЧНО (x2)", [("Срок", "Срочная проверка за 5 часов (пн–пт, 08:00–22:00 МСК)")]))
    result.append((
        "Запрос",
        [
            ("На кого оформляется паспорт", _AGE.get(d.get("age"), d.get("age"))),
            ("Консульство (страна, город)", d.get("city")),
            ("Какой паспорт", _TERM.get(d.get("term"), d.get("term"))),
        ],
    ))
    result.append(("Документы", [("Загруженные файлы", _files(conversation, "docs"))]))
    result.append(("Сомнения", [("Текст", d.get("doubts") or "Нет")]))
    result.append((
        "Куда прислать результат",
        [("Мессенджер", _MESSENGER.get(d.get("messenger"), d.get("messenger"))), ("Контакт", d.get("contact") or "—")],
    ))
    return result


FLOW = Flow(
    name="passport_check",
    title="menu.passport_check",
    start="speed_choice",
    steps=_steps(),
    strings=STRINGS,
    sections=sections,
    ticket=True,
    document=True,
    payment=True,
    closing="situation.closing",
)
