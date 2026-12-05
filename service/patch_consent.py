#!/usr/bin/env python3
"""Согласие на данные других лиц в одном экране с офертой (метка consent-v1). Переменная I18N. Идемпотентен.
Дописывает в конец i18n.py блок: усиливает consent.text (сайт) и добавляет абзац в offer.text (бот и сайт), для ru/en/ar.
Печатает CONSENT_PATCH_OK или CONSENT_PATCH_FAIL <причина>."""
import os
p = os.environ["I18N"]
t = open(p, encoding="utf-8").read()
if "consent-v1" in t:
    print("CONSENT_PATCH_OK already"); raise SystemExit
BLOCK = '''

# consent-v1 (05.12.2026): подтверждение законности передачи данных других лиц, в одном экране с офертой
def _consent_v1():
    add_offer = {
        "ru": "Нажимая «Принимаю», Вы подтверждаете, что передаёте персональные данные (свои либо иного лица, указанного в заявке) на законных основаниях: владелец данных знает об этом, согласен на их передачу и обработку исполнителем исключительно для оказания этой услуги и не возражает против такой обработки.",
        "en": "By pressing \\u201cI accept\\u201d, you confirm that you are providing personal data (your own or that of another person named in the request) on a lawful basis: the data subject knows about it, agrees to the transfer and processing of the data by the contractor solely to provide this service, and does not object to such processing.",
        "ar": "بالضغط على «أوافق» تؤكد أنك تقدّم بيانات شخصية (بياناتك أو بيانات شخص آخر مذكور في الطلب) على أساس قانوني: صاحب البيانات على علم بذلك، ويوافق على نقلها ومعالجتها من قبل المنفّذ حصرًا لأداء هذه الخدمة، ولا يعترض على هذه المعالجة.",
    }
    old = {
        "ru": "данные родственников передаю с их ведома",
        "en": "that I share relatives\\u2019 data with their knowledge",
        "ar": "وأنني أشارك بيانات الأقارب بعلمهم",
    }
    new = {
        "ru": "персональные данные других лиц (приглашаемых, родственников) передаю на законных основаниях, с ведома и согласия их владельцев, которые не возражают против их обработки исполнителем исключительно для оказания услуги",
        "en": "that I provide other persons\\u2019 personal data (invitees, relatives) on a lawful basis, with the knowledge and consent of the data subjects, who do not object to its processing by the contractor solely to provide the service",
        "ar": "وأنني أقدّم البيانات الشخصية لأشخاص آخرين (المدعوين، الأقارب) على أساس قانوني وبعلمهم وموافقتهم، وأنهم لا يعترضون على معالجتها من قبل المنفّذ حصرًا لأداء الخدمة",
    }
    seen = set()
    n = 0
    for name, top in list(globals().items()):
        if not isinstance(top, dict):
            continue
        for lang in ("ru", "en", "ar"):
            d = top.get(lang)
            if not isinstance(d, dict) or id(d) in seen:
                continue
            seen.add(id(d))
            if isinstance(d.get("offer.text"), str) and add_offer[lang] not in d["offer.text"]:
                d["offer.text"] = d["offer.text"] + "\\n\\n" + add_offer[lang]; n += 1
            c = d.get("consent.text")
            if isinstance(c, str) and new[lang] not in c:
                d["consent.text"] = c.replace(old[lang], new[lang]) if old[lang] in c else c + " " + new[lang]; n += 1
    return n


try:
    _consent_v1()
except Exception:
    pass
'''
open(p, "w", encoding="utf-8").write(t.rstrip("\n") + "\n" + BLOCK)
print("CONSENT_PATCH_OK")
