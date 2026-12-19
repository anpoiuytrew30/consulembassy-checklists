"""Другой вопрос — свободное обращение вне остальных категорий.

Человек описывает ситуацию своими словами, при желании прикладывает документы и
оставляет контакт. Команда консула проверяет, называет цену и выставляет счёт на
оплату; после оплаты отвечает по существу. Оплата в самой форме не проводится.
"""

from __future__ import annotations

from typing import Any

from ..engine import Flow, Step, text_step, upload_step
from ..models import Conversation


STRINGS: dict[str, dict[str, str]] = {
    "ru": {
        "question": (
            "Опишите Вашу ситуацию подробно и, если нужно, приложите документы. "
            "Команда консула проверит, назовёт цену и выставит счёт на оплату. "
            "После оплаты команда консула отвечает по существу."
        ),
        "docs": (
            "Приложите документы, если они нужны для ответа: фото или сканы, до 10 файлов. "
            "Если документов нет, нажмите «Продолжить без документов»."
        ),
        "docs_done": "Продолжить без документов",
        "contact": (
            "Укажите, пожалуйста, контакт для ответа: адрес электронной почты, "
            "WhatsApp, номер телефона или другой мессенджер."
        ),
    },
    "en": {
        "question": (
            "Please describe your situation in detail and attach documents if needed. "
            "The consul's team will review it, name a price and issue an invoice for "
            "payment. After payment, the consul's team will reply on the substance."
        ),
        "docs": (
            "Attach documents if they are needed for the reply: photos or scans, up to "
            "10 files. If you have none, just press “Continue without documents”."
        ),
        "docs_done": "Continue without documents",
        "contact": (
            "Please provide a contact for our reply: an e-mail address, WhatsApp, "
            "a telephone number or another messenger."
        ),
    },
    "ar": {
        "question": (
            "يرجى وصف حالتكم بالتفصيل وإرفاق المستندات عند الحاجة. سيراجع فريق القنصل "
            "طلبكم ويحدد السعر ويصدر فاتورة للدفع. وبعد الدفع يرد فريق القنصل على "
            "طلبكم بشكل وافٍ."
        ),
        "docs": (
            "أرفقوا المستندات إن لزم الأمر للرد: صور أو نسخ ممسوحة، حتى 10 ملفات. "
            "وإن لم تكن لديكم مستندات فاضغطوا مباشرة «المتابعة بدون مستندات»."
        ),
        "docs_done": "المتابعة بدون مستندات",
        "contact": (
            "يرجى تزويدنا بوسيلة تواصل للرد عليكم: بريد إلكتروني أو واتساب أو رقم هاتف "
            "أو تطبيق مراسلة آخر."
        ),
    },
}


def _steps() -> dict[str, Step]:
    steps = [
        text_step("question", "question", "question", "docs"),
        upload_step("docs", "docs", "docs", "contact", max_files=10, min_files=0, skip=("docs_done", None)),
        # Контакт не проверяем: человек вправе оставить почту, телефон или мессенджер.
        text_step("contact", "contact", "contact", None, validate=None),
    ]
    return {step.id: step for step in steps}


def _files(conversation: Conversation, category: str) -> str:
    items = conversation.attachments.get(category, [])
    names = [item.get("original_name") or item.get("stored_name", "") for item in items]
    return ", ".join(name for name in names if name) or "Не загружено"


def sections(conversation: Conversation) -> list[tuple[str, list[tuple[str, Any]]]]:
    data = conversation.data
    return [
        (
            "Обращение",
            [
                ("Вопрос", data.get("question")),
                ("Приложенные документы", _files(conversation, "docs")),
                ("Контакт для ответа", data.get("contact")),
            ],
        )
    ]


FLOW = Flow(
    name="other",
    title="menu.other",
    start="question",
    steps=_steps(),
    strings=STRINGS,
    sections=sections,
    ticket=True,
    document=True,
    payment=False,
    closing="common.closing_message",
)
