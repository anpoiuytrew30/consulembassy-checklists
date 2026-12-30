#!/usr/bin/env python3
"""Мягкий подвал чек-листов (30.12.2026, закон о рекламе). Меняет только низ готовых PDF и жёлтую приписку.
Запуск: python3 -I generators/soft_footer.py <папка_исходных_pdf> <папка_результата>
Исходные (яркие) файлы: arhiv/2026-12-30-yarkij-variant/pdf."""
import base64, glob, os, sys
import pymupdf as fitz
from playwright.sync_api import sync_playwright

T = {
 'ru': dict(itog='<b>Итог:</b> Если Вы ответили на все пункты, которые Вас касаются, Вы готовы: смело подавайтесь.',
  otk='<b>Итог:</b> Отказ в приёме значит «доделайте», а не «нет»: исправьте и приходите снова. Отказ в выдаче повод не сдаваться, а пересобрать пакет.',
  ask='Остались вопросы? Всё нужное, с образцами и пояснениями, Вы можете посмотреть в нашей <u>маршрутной карте</u>.',
  otk_ask='Остались вопросы? Всё нужное, с образцами и пояснениями, Вы можете посмотреть в <u>маршрутной карте</u> по Вашему виду визы.',
  qr='Наведите камеру: маршрутная карта', otk_qr='Выберите карту по Вашему виду визы', nxt='Что дальше',
  bot=('Проверьте себя в боте', 'Бесплатный тест: всё ли готово к подаче'),
  card=('Маршрутная карта', 'Образцы, пояснения, нормы и порядок действий'),
  check=('Проверка Вашей ситуации', 'Если Ваш случай отличается от обычного, можно обсудить его с нами'),
  pdocs=('Документы на паспорт', 'Если есть сомнения, комплект можно посмотреть вместе с нами до визита'),
  status=('Готовность паспорта', 'Как узнать, на какой стадии Ваш паспорт'),
  cases='<b>Разборы реальных случаев из консульства:</b> что на самом деле проверяют, где чаще всего отказывают и как этого избежать, читайте в Телеграм-канале <u>«Консульская жизнь»</u>',
  note='Это не конец пути. Если не знаю, что делать дальше, могу спросить консультантов «Консульской жизни»'),
 'en': dict(itog='<b>Result:</b> If you have answered all the items that apply to you, you are ready: go ahead and apply.',
  otk='<b>Result:</b> A refusal to accept documents means “finish it”, not “no”: fix it and come again. A refusal to issue a visa is a reason not to give up but to rebuild the package.',
  ask='Any questions left? You can find everything you need, with samples and explanations, in our <u>route card</u>.',
  otk_ask='Any questions left? You can find everything you need, with samples and explanations, in the <u>route card</u> for your type of visa.',
  qr='Scan with your camera: route card', otk_qr='Choose the card for your type of visa', nxt='What’s next',
  bot=('Check yourself in the bot', 'A free test: is everything ready for filing'),
  card=('Route card', 'Samples, explanations, rules and the order of steps'),
  check=('Review of your situation', 'If your case differs from the usual one, you can discuss it with us'),
  pdocs=('Passport documents', 'If in doubt, we can look through your set with you before the visit'),
  status=('Passport readiness', 'How to find out what stage your passport is at'),
  cases='<b>Real cases from the consulate:</b> what is actually checked, where refusals happen most often and how to avoid them: read it in the Telegram channel <u>“Consular Life”</u>',
  note='This is not the end of the road. If I do not know what to do next, I can ask the “Consular Life” consultants'),
 'ar': dict(itog='<b>الخلاصة:</b> إذا أجبتَ عن كل البنود التي تخصّك فأنت جاهز: تقدّم بثقة.',
  otk='<b>الخلاصة:</b> رفض استلام الوثائق يعني «أكمِل» لا «لا»: صحّح وعُد من جديد. ورفض المنح ليس سبباً للاستسلام بل لإعادة تجهيز الملف.',
  ask='هل بقيت لديك أسئلة؟ يمكنك الاطلاع على كل ما تحتاجه، مع النماذج والشروحات، في <u>خريطة المسار</u>.',
  otk_ask='هل بقيت لديك أسئلة؟ يمكنك الاطلاع على كل ما تحتاجه، مع النماذج والشروحات، في <u>خريطة المسار</u> الخاصة بنوع تأشيرتك.',
  qr='وجّه الكاميرا: خريطة المسار', otk_qr='اختر الخريطة حسب نوع تأشيرتك', nxt='ماذا بعد؟',
  bot=('اختبر نفسك في البوت', 'اختبار مجاني: هل كل شيء جاهز للتقديم'),
  card=('خريطة المسار', 'نماذج وشروحات وأنظمة وترتيب الخطوات'),
  check=('دراسة حالتك', 'إذا كانت حالتك تختلف عن المعتاد، يمكنك مناقشتها معنا'),
  pdocs=('وثائق جواز السفر', 'عند الشك يمكننا مراجعة ملفك معك قبل الزيارة'),
  status=('جاهزية الجواز', 'كيف تعرف المرحلة التي وصل إليها جوازك'),
  cases='<b>حالات حقيقية من القنصلية:</b> ما الذي يُفحص فعلاً، وأين يكثر الرفض وكيف تتجنبه، تجدونها في قناة تيليغرام <u>«الحياة القنصلية»</u>',
  note='هذه ليست نهاية الطريق. وإن لم أعرف ما أفعل بعد ذلك، يمكنني سؤال مستشاري «الحياة القنصلية»'),
}
FONT = {'ru': '"Fira Sans",sans-serif', 'en': '"Fira Sans",sans-serif', 'ar': '"DejaVu Sans",sans-serif'}
K = 4 / 3  # pt -> css px


def key_of(u):
    if '/status-pasporta/' in u: return 'status'
    if '/proverka-pasporta/' in u: return 'pdocs'
    if '/proverka/' in u: return 'check'
    if '/r/' in u and 'utm_medium=qr' in u: return 'qr'
    if '/r/' in u: return 'card'
    if 'Consul3_bot' in u: return 'bot'
    if 't.me/consulembassy' in u: return 'chan'
    return 'site'


def html(lang, w, body, size):
    rtl = lang == 'ar'; side = 'right' if rtl else 'left'
    return f'''<!doctype html><html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}"><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}} html,body{{width:{w}px;background:transparent}}
body{{font-family:{FONT[lang]};color:#1d2a44;font-size:{size}pt;line-height:{1.45 if rtl else 1.32}}}
u{{font-weight:700;color:#0f2a5e}}
.itog{{display:flex;gap:12px;align-items:center;background:#f6f8fb;border-{side}:3px solid #9fb0cc;border-radius:4px;padding:10px 12px}}
.itog p+p{{margin-top:5px}} .txt{{flex:1}}
.qr{{flex:0 0 96px;text-align:center;font-size:{size-2.6}pt;font-weight:700;color:#0f2a5e}} .qr img{{width:78px;height:78px}}
.cases{{margin-top:8px;border:1px solid #cfd7e6;border-radius:8px;padding:8px 12px;font-size:{size-0.8}pt}}
.next{{margin-top:10px;border:1px solid #cfd7e6;border-radius:10px;padding:10px 12px}}
.next h3{{font-size:{size}pt;color:#0f2a5e;margin-bottom:7px}}
.cards{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:9px}}
.card{{background:#f6f8fb;border:1px solid #cfd7e6;border-radius:7px;padding:8px 10px;font-size:{size-1.2}pt}}
.card b{{display:block;color:#0f2a5e;font-size:{size-0.4}pt;margin-bottom:3px}}
</style><body>{body}</body></html>'''


def run(src, dst, page_maker):
    base = os.path.basename(src)[:-4]; slug, lang = base.rsplit('.', 1); t = T[lang]
    passport = slug.startswith('zagranpasport'); otk = slug == 'otkaz-v-vize'
    d = fitz.open(src); p = d[-1]
    green = [x['rect'] for x in p.get_drawings() if x.get('fill') and abs(x['fill'][0]-.894) < .02 and abs(x['fill'][1]-.957) < .02 and x['rect'].width > 300]
    assert len(green) == 1 or green, base
    g = green[0]; top = g.y0
    foot_top = max((l['bbox'] for b in p.get_text('dict')['blocks'] for l in b.get('lines', [])), key=lambda r: r[1])[1]
    region = fitz.Rect(g.x0 - 3, top - 1, g.x1 + 3, foot_top - 2)
    links = {}
    for l in p.get_links():
        if l['from'].intersects(region) and l.get('uri') and l['from'].y0 < foot_top - 3:
            links.setdefault(key_of(l['uri']), l['uri'])
    imgs = [i for i in p.get_image_info(xrefs=True) if region.intersects(fitz.Rect(i['bbox']))]
    assert len(imgs) == 1, (base, len(imgs))
    pix = fitz.Pixmap(d, imgs[0]['xref'])
    if pix.n - pix.alpha > 3: pix = fitz.Pixmap(fitz.csRGB, pix)
    qr = base64.b64encode(pix.tobytes('png')).decode()
    order = ['card', 'pdocs', 'status'] if passport else ['bot', 'card', 'check']
    for k in order + ['card']:
        assert k in links, (base, k, sorted(links))
    cards = ''.join(f'<div class="card" data-k="{k}"><b>{t[k][0]}</b>{t[k][1]}</div>' for k in order)
    body = (f'<div class="itog"><div class="txt"><p>{t["otk" if otk else "itog"]}</p><p>{t["otk_ask" if otk else "ask"].replace("<u>", "<u data-k=card>")}</p></div>'
            f'<div class="qr" data-k="qr"><img src="data:image/png;base64,{qr}"><br>{t["otk_qr" if otk else "qr"]}</div></div>')
    if passport:
        body += f'<div class="cases">{t["cases"].replace("<u>", "<u data-k=chan>")}</div>'
    body += f'<div class="next"><h3>{t["nxt"]}</h3><div class="cards">{cards}</div></div>'

    # жёлтая приписка в колонке
    notes = []
    for pg in d:
        for x in pg.get_drawings():
            f = x.get('fill'); r = x['rect']
            if f and abs(f[0]-1) < .01 and .96 < f[1] < .99 and .86 < f[2] < .94 and 150 < r.width < 300 and r.y1 <= (top if pg.number == p.number else 9999):
                txt = pg.get_text('text', clip=r)
                if '↳' in txt or '↲' in txt:
                    size = max(s['size'] for b in pg.get_text('dict', clip=r)['blocks'] for l in b.get('lines', []) for s in l['spans'] if s['text'].strip() not in ('↳', '↲'))
                    notes.append((pg.number, r, size, tuple(f)))
    if notes:
        mark = {'ru': 'не конец', 'en': 'end of the road'}.get(lang)
        if mark:
            notes = [n for n in notes if mark in ' '.join(d[n[0]].get_text('text', clip=n[1]).split())]
        else:
            notes = sorted(notes, key=lambda n: (n[0], n[1].y1))[-1:]
    assert len(notes) == (0 if passport else 1), (base, len(notes))

    for k in [l for l in p.get_links() if l['from'].intersects(region) and l['from'].y0 < foot_top - 3]:
        p.delete_link(k)
    p.add_redact_annot(region, fill=False)
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=fitz.PDF_REDACT_TEXT_REMOVE)

    w = g.width * K; size = 8.8 if lang != 'ar' else 8.2
    while True:
        pdfb, h, boxes = page_maker(html(lang, w, body, size), w)
        if h / K <= foot_top - 4 - top or size < 6.8: break
        size -= 0.3
    assert h / K <= foot_top - 4 - top, (base, 'не влезает', h / K, foot_top - top)
    f = fitz.open('pdf', pdfb)
    p.show_pdf_page(fitz.Rect(g.x0, top, g.x0 + g.width, top + f[0].rect.height), f, 0)
    for k, x0, y0, x1, y1 in boxes:
        if k in links:
            p.insert_link({'kind': fitz.LINK_URI, 'uri': links[k], 'from': fitz.Rect(g.x0 + x0 / K, top + y0 / K, g.x0 + x1 / K, top + y1 / K)})

    s = 0
    for pn, r, nsize, fill in notes:
        pg = d[pn]
        inner = fitz.Rect(r.x0 + 4, r.y0 + 0.5, r.x1 - 1, r.y1 - 0.5) if lang != 'ar' else fitz.Rect(r.x0 + 1, r.y0 + 0.5, r.x1 - 4, r.y1 - 0.5)
        pg.add_redact_annot(inner, fill=False)
        pg.apply_redactions(images=0, graphics=0, text=0)
        rtl = lang == 'ar'
        s = nsize
        while True:
            nb = f'<div style="display:flex;gap:7px;padding:{3}px 8px;font-weight:700"><span style="color:#b8860b;font-size:{s+2.5}pt">{"↲" if rtl else "↳"}</span><span>{t["note"]}</span></div>'
            pdfb, h, _ = page_maker(html(lang, inner.width * K, nb, s), inner.width * K)
            if h / K <= inner.height or s < 6.5: break
            s -= 0.2
        assert h / K <= inner.height + 1, (base, 'приписка', h / K, inner.height)
        f = fitz.open('pdf', pdfb)
        y = inner.y0 + max(0, (inner.height - f[0].rect.height) / 2)
        pg.show_pdf_page(fitz.Rect(inner.x0, y, inner.x0 + inner.width, y + f[0].rect.height), f, 0)
    d.save(dst, garbage=4, deflate=True)
    return round(size, 1), round(s, 1)


def main():
    a, b = sys.argv[1], sys.argv[2]; os.makedirs(b, exist_ok=True)
    only = sys.argv[3] if len(sys.argv) > 3 else ''
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=['--no-sandbox']); pg = br.new_page()

        def make(doc, w):
            pg.set_viewport_size({'width': int(w) + 1, 'height': 600}); pg.set_content(doc); pg.wait_for_load_state('load'); pg.evaluate('document.fonts.ready')
            h = pg.evaluate('document.body.getBoundingClientRect().height')
            boxes = pg.evaluate('[...document.querySelectorAll("[data-k]")].map(e=>{const r=e.getBoundingClientRect();return [e.dataset.k,r.left,r.top,r.right,r.bottom]})')
            return pg.pdf(width=f'{w}px', height=f'{int(h) + 2}px', print_background=True), h, boxes

        bad = 0
        for f in sorted(glob.glob(os.path.join(a, f'*{only}*.pdf'))):
            try:
                print(os.path.basename(f), *run(f, os.path.join(b, os.path.basename(f)), make))
            except AssertionError as e:
                bad += 1; print('FAIL', os.path.basename(f), e)
        br.close()
    print('SOFT_DONE fails=%d' % bad)


main()
