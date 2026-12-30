import cv2, base64, sys, json
from playwright.sync_api import sync_playwright
T={}
T['ru']=dict(dir='ltr',font='"Fira Sans",sans-serif',size=12.2,
 title='Чек-лист: приглашение для визы в Россию',
 sub='Александр, консульский эксперт, канал «Консульская жизнь». Распечатайте и пройдите по пунктам до визита.',
 L1=[(1,'Какое приглашение мне нужно',[
  'Основание для визы (частной, гостевой, деловой, гуманитарной): электронное приглашение МВД или МИД',
  'Письмо, заявление или «приглашение в гости» от знакомого, фирмы или депутата основанием не является',
  'Приглашает близкий родственник гражданина РФ: приглашение МВД не нужно, нужно заявление приглашающего',
  'Письмо на имя посла бывает редко, решение за послом: рассчитывать на него нельзя']),
  (2,'Кто приглашает',[
  'МВД оформляет по ходатайству гражданина РФ, иностранца с видом на жительство в РФ или организации (в МВД или через Госуслуги)',
  'МИД оформляет по запросу госорганов, посольств, международных организаций; частным лицам не оформляет'])],
 R1=[(3,'Данные в приглашении',[
  'Фамилия и имя совпадают с моим паспортом до буквы',
  'Дата рождения, гражданство и номер паспорта верны',
  'Приглашение оформлено на мой действующий паспорт',
  'Страна подачи указана верно: приглашение для Каира не подойдёт для подачи в Дубае']),
  (4,'Цель, кратность и срок',[
  '«Частная»: срочное лечение, тяжёлая болезнь или смерть близких, другие личные обстоятельства',
  '«Гостевая»: поездка к гражданину РФ или иностранцу с видом на жительство',
  '«Деловая»: переговоры, выставки, конференции',
  '«Гуманитарная»: научные, культурные, спортивные и религиозные контакты, паломничество, благотворительность',
  'Однократная и двукратная виза: до 3 месяцев',
  'Многократная: до 1 года',
  'Срок и число въездов в приглашении подходят под мою поездку']),
  (5,'Как консульство проверяет',[
  'Приглашение приходит в консульство в электронном виде, консульство проверяет его в своей базе',
  'Копия на руки приходит не всегда: уточняю у приглашающего, что именно оформлено'])],
 L2=[(6,'Подаю не в стране гражданства',[
  'Мой документ даёт право проживать в стране подачи более 180 дней (п. 9(1) Положения № 335); 180 дней должны пройти до подачи',
  'Приглашает близкий родственник, гражданин РФ: документ не нужен']),
  (7,'Сроки',[
  'Виза: до 20 рабочих дней со дня подачи всех правильно оформленных документов',
  'Срочно, за 3 рабочих дня: при оплате повышенного консульского сбора (ст. 7 Постановления № 889)',
  'Приглашает близкий родственник гражданина РФ: однократная и двукратная срочно только в экстренном случае, многократная срочно не бывает'])],
 R2=[(8,'Нашёл ошибку в приглашении',[
  'Не подаю документы с ошибкой в приглашении: сначала исправляю',
  'Приглашающий обращается в орган, оформивший приглашение (МВД или МИД)',
  'Сомневаюсь: уточняю условия в консульстве страны подачи до записи']),
  (9,'Если отказали',[
  'Отказ в приёме: чего-то не хватает, исправляю и прихожу снова, ничего не потеряно',
  'Отказ в выдаче: документы приняты и рассмотрены, причины консульство не обязано объяснять'])],
 note='Это не конец пути. Если не знаю, что делать дальше, обращаюсь к консультантам «Консульской жизни»',
 itog=['<b>Итог:</b> Если Вы ответили на все пункты, которые Вас касаются, Вы готовы: смело подавайтесь.',
  'Остались невыполненные пункты или сомнения, всё ещё непонятно? Тогда Вам точно нужна <span class="map">МАРШРУТНАЯ КАРТА consulembassy.ru</span>: все образцы с пометками, пояснения по каждому пункту, ссылки на нормы и пошаговый маршрут. С ней вопросов не останется.'],
 qr='Наведите камеру: маршрутная карта', nxt='Что дальше',
 cards=[('Проверьте себя в боте','За пару минут покажет, готовы ли Вы к подаче документов','@Consul3_bot в Телеграме'),('Маршрутная карта','Образцы, пояснения, нормы и шаги на одном маршруте','consulembassy.ru'),('Проверка Вашей ситуации','Разберём Ваш случай индивидуально и подскажем, что делать именно Вам','consulembassy.ru')],
 foot='consulembassy.ru · Телеграм-канал «Консульская жизнь»: t.me/consulembassy')
T['en']=dict(dir='ltr',font='"Fira Sans",sans-serif',size=12.0,
 title='Checklist: invitation for a Russian visa',
 sub='Alexander, consular expert, the “Consular Life” channel. Print it and go through the items before your visit.',
 L1=[(1,'Which invitation I need',[
  'Basis for a visa (private, guest, business, humanitarian): an electronic invitation from the Ministry of Internal Affairs or the Foreign Ministry',
  'A letter, an application or an “invitation to visit” from an acquaintance, a company or a deputy is not a basis',
  'Invited by a close relative who is a Russian citizen: an Interior Ministry invitation is not needed, the inviting person’s application is needed',
  'A letter addressed to the ambassador is a rare exception and the ambassador decides: do not count on it']),
  (2,'Who invites',[
  'The Interior Ministry issues it at the request of a Russian citizen, a foreigner with a residence permit in Russia or an organization (to the Ministry or via Gosuslugi)',
  'The Foreign Ministry issues it at the request of state bodies, embassies and international organizations; it does not issue it to private persons'])],
 R1=[(3,'Data in the invitation',[
  'Surname and name match my passport letter for letter',
  'Date of birth, citizenship and passport number are correct',
  'The invitation is issued for my valid passport',
  'The country of application is correct: an invitation for Cairo will not do for applying in Dubai']),
  (4,'Purpose, entries and term',[
  '“Private”: urgent treatment, serious illness or death of close relatives, other personal circumstances',
  '“Guest”: a trip to a citizen of Russia or to a foreigner with a residence permit',
  '“Business”: negotiations, exhibitions, conferences',
  '“Humanitarian”: scientific, cultural, sports and religious contacts, pilgrimage, charity',
  'Single and double entry: up to 3 months',
  'Multiple entry: up to 1 year',
  'The term and number of entries in the invitation fit my trip']),
  (5,'How the consulate checks',[
  'The invitation arrives at the consulate electronically and the consulate checks it in its database',
  'A copy does not always reach me: I ask the inviting person what exactly was issued'])],
 L2=[(6,'I apply outside my country of citizenship',[
  'My document gives me the right to reside in the country of application for more than 180 days (para. 9(1) of Regulation No. 335); the 180 days must have passed before I apply',
  'Invited by a close relative who is a Russian citizen: the document is not needed']),
  (7,'Processing time',[
  'Visa: up to 20 working days from the day all properly prepared documents are submitted',
  'Urgent, within 3 working days: with the increased consular fee paid (Art. 7 of Government Resolution No. 889)',
  'Invited by a close relative of a Russian citizen: single and double entry urgent only in an emergency, multiple entry is never urgent'])],
 R2=[(8,'I found a mistake in the invitation',[
  'I do not submit documents with a mistake in the invitation: I fix it first',
  'The inviting person contacts the body that issued the invitation (Ministry of Internal Affairs or Foreign Ministry)',
  'In doubt: I clarify the conditions with the consulate of the country of application before booking']),
  (9,'If refused',[
  'Refusal to accept documents: something is missing, I fix it and come again, nothing is lost',
  'Refusal to issue a visa: documents were accepted and reviewed, the consulate is not obliged to explain the reasons'])],
 note='This is not the end of the road. If I do not know what to do next, I turn to the “Consular Life” consultants',
 itog=['<b>Result:</b> If you have answered all the items that apply to you, you are ready: go ahead and apply.',
  'Unfinished items or doubts, still unclear? Then you definitely need a <span class="map">ROUTE CARD consulembassy.ru</span>: all samples with notes, an explanation of every item, references to the rules and a step-by-step route. With it, no questions will be left.'],
 qr='Scan with your camera: route card', nxt='What’s next',
 cards=[('Check yourself in the bot','In a couple of minutes it shows whether you are ready to submit documents','@Consul3_bot on Telegram'),('Route card','Samples, explanations, rules and steps on one route','consulembassy.ru'),('Review of your situation','We will review your case individually and tell you what exactly to do','consulembassy.ru')],
 foot='consulembassy.ru · Telegram channel “Consular Life”: t.me/consulembassy')
T['ar']=dict(dir='rtl',font='"DejaVu Sans",sans-serif',size=10.6,
 title='قائمة تحقق: الدعوة لتأشيرة روسيا',
 sub='ألكسندر، خبير قنصلي، قناة «الحياة القنصلية». اطبعها وراجع البنود قبل زيارتك.',
 L1=[(1,'أي دعوة أحتاج',[
  'أساس التأشيرة (خاصة، ضيافة، تجارية، إنسانية): دعوة إلكترونية من وزارة الداخلية أو الخارجية',
  'رسالة أو طلب أو «دعوة زيارة» من صديق أو شركة أو نائب ليست أساساً',
  'الدعوة من قريب مقرّب لمواطن روسي: لا حاجة إلى دعوة وزارة الداخلية، بل يلزم طلب الداعي',
  'الرسالة الموجهة إلى السفير استثناء نادر والقرار للسفير: لا أعتمد عليها']),
  (2,'من يدعو',[
  'تصدرها وزارة الداخلية بطلب من مواطن روسي أو أجنبي مقيم في روسيا أو جهة اعتبارية (في الوزارة أو عبر «غوسوسلوغي»)',
  'تصدرها وزارة الخارجية بطلب من الجهات الحكومية والسفارات والمنظمات الدولية، ولا تصدرها للأفراد'])],
 R1=[(3,'البيانات في الدعوة',[
  'اللقب والاسم مطابقان لجواز سفري حرفاً بحرف',
  'تاريخ الميلاد والجنسية ورقم الجواز صحيحة',
  'الدعوة صادرة على جواز سفري الساري',
  'بلد التقديم صحيح: دعوة للقاهرة لا تصلح للتقديم في دبي']),
  (4,'الغرض وعدد مرات الدخول والمدة',[
  '«خاصة»: علاج عاجل، مرض خطير أو وفاة أقارب، ظروف شخصية أخرى',
  '«ضيافة»: السفر إلى مواطن روسي أو أجنبي مقيم',
  '«تجارية»: مفاوضات ومعارض ومؤتمرات',
  '«إنسانية»: اتصالات علمية وثقافية ورياضية ودينية، حج وزيارات دينية، عمل خيري',
  'لمرة أو لمرتين: حتى 3 أشهر',
  'متعددة: حتى سنة',
  'المدة وعدد مرات الدخول في الدعوة تناسب رحلتي']),
  (5,'كيف تتحقق القنصلية',[
  'تصل الدعوة إلى القنصلية إلكترونياً وتتحقق منها في قاعدة بياناتها',
  'النسخة لا تصلني دائماً: أسأل الداعي عمّا صدر بالضبط'])],
 L2=[(6,'أقدّم في غير بلد جنسيتي',[
  'وثيقتي تمنحني إقامة في بلد التقديم أكثر من 180 يوماً (البند 9(1) من اللائحة 335)؛ يجب أن تمرّ 180 يوماً قبل التقديم',
  'الدعوة من قريب مقرّب مواطن روسي: الوثيقة غير مطلوبة']),
  (7,'مدة المعالجة',[
  'التأشيرة: حتى 20 يوم عمل من تقديم كل الوثائق المعدّة بشكل صحيح',
  'عاجل، خلال 3 أيام عمل: بدفع الرسم القنصلي المرتفع (المادة 7 من القرار رقم 889)',
  'الدعوة من قريب مقرّب لمواطن روسي: العاجل لمرة أو لمرتين في حالة طارئة فقط، والمتعددة لا تكون عاجلة'])],
 R2=[(8,'وجدت خطأً في الدعوة',[
  'لا أقدّم الوثائق وفي الدعوة خطأ: أصحّحها أولاً',
  'يتواصل الداعي مع الجهة التي أصدرت الدعوة (وزارة الداخلية أو الخارجية)',
  'عند الشك: أستوضح الشروط لدى قنصلية بلد التقديم قبل حجز الموعد']),
  (9,'إذا رُفض الطلب',[
  'رفض استلام الوثائق: ينقص شيء ما، أصحّحه وأعود مرة أخرى، ولا شيء ضاع',
  'رفض منح التأشيرة: قُبلت الوثائق ودُرست، والقنصلية غير ملزمة بشرح الأسباب'])],
 note='هذه ليست نهاية الطريق. وإن لم أعرف ما أفعل بعد ذلك، أتواصل مع مستشاري «الحياة القنصلية»',
 itog=['<b>الخلاصة:</b> إذا أجبتَ عن كل البنود التي تخصّك فأنت جاهز: تقدّم بثقة.',
  'بقيت بنود غير منجزة أو شكوك، أو ما زال الأمر غير واضح؟ عندها تحتاج بالتأكيد إلى <span class="map">خريطة المسار consulembassy.ru</span>: كل النماذج مع الملاحظات، وشرح لكل بند، وروابط إلى الأنظمة، ومسار خطوة بخطوة. ومعها لن تبقى لديك أسئلة.'],
 qr='وجّه الكاميرا: خريطة المسار', nxt='ماذا بعد؟',
 cards=[('اختبر نفسك في البوت','في دقيقتين يبيّن لك هل أنت جاهز لتقديم الوثائق','@Consul3_bot على تيليغرام'),('خريطة المسار','نماذج وشروحات وأنظمة وخطوات في مسار واحد','consulembassy.ru'),('دراسة حالتك','سندرس حالتك بشكل فردي ونخبرك ماذا تفعل بالضبط','consulembassy.ru')],
 foot='consulembassy.ru · قناة «الحياة القنصلية» على تيليغرام: t.me/consulembassy')
b64=lambda p: base64.b64encode(open(p,'rb').read()).decode()
def build(lang):
    t=T[lang]
    URL=f'https://consulembassy.ru/r/{"" if lang=="ru" else lang+"/"}priglashenie/?utm_source=checklist&utm_medium=qr&utm_campaign=priglashenie&utm_content={lang}'
    q=cv2.QRCodeEncoder.create().encode(URL); q=cv2.copyMakeBorder(q,4,4,4,4,cv2.BORDER_CONSTANT,value=255)
    q=cv2.resize(q,(0,0),fx=8,fy=8,interpolation=cv2.INTER_NEAREST); cv2.imwrite(f'qr_{lang}.png',q)
    def sec(n,title,items,extra=''):
        li=''.join(f'<li><span class="cb"></span><span>{x}</span></li>' for x in items)
        return f'<div class="sec"><div class="h"><span class="n">{n}</span>{title}</div><ul>{li}</ul>{extra}</div>'
    note=f'<div class="note"><span class="ar">↳</span><b>{t["note"]}</b></div>'
    def col(secs):
        out=''
        for n,ti,it in secs: out+=sec(n,ti,it,note if n==9 else '')
        return out
    sz=t['size']; rtl=t['dir']=='rtl'
    c=t['cards']
    html=f'''<!doctype html><html lang="{lang}" dir="{t['dir']}"><meta charset="utf-8"><style>
@page{{size:A4;margin:0}} *{{box-sizing:border-box}}
body{{margin:0;font-family:{t['font']};color:#1d2a44;font-size:{sz}pt;line-height:{1.42 if rtl else 1.3}}}
.page{{width:210mm;height:297mm;padding:11mm 12mm 9mm;position:relative;overflow:hidden;page-break-after:always}}
.page:last-child{{page-break-after:auto}}
.head{{display:flex;align-items:center;gap:14px;background:linear-gradient({'260deg' if rtl else '100deg'},#0f2a5e,#1f56a8);color:#fff;border-radius:14px;padding:15px 20px;margin-bottom:20px}}
.head img{{width:62px;height:62px;border-radius:50%;border:2px solid #d4a63e}}
.head h1{{margin:0 0 4px;font-size:{sz+6.8 if not rtl else sz+5}pt;font-weight:800}}
.head p{{margin:0;font-size:{sz-1.8}pt;color:#d9e4f7}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.sec{{margin-bottom:18px}}
.h{{display:flex;align-items:center;gap:8px;font-weight:800;font-size:{sz+0.8}pt;color:#0f2a5e;margin-bottom:8px;border-bottom:2px solid #d4a63e;padding-bottom:3px}}
.n{{flex:0 0 23px;width:23px;height:23px;border-radius:50%;background:#0f2a5e;color:#fff;font-size:{sz-1.7}pt;display:inline-flex;align-items:center;justify-content:center;line-height:1}}
ul{{list-style:none;margin:0;padding:0}}
li{{display:flex;gap:9px;align-items:flex-start;margin-bottom:{6 if rtl else 8}px}}
.cb{{flex:0 0 14px;width:14px;height:14px;border:1.8px solid #0f2a5e;border-radius:3px;margin-top:{4 if rtl else 3}px}}
.note{{margin-top:6px;background:#fff7e0;border-{'right' if rtl else 'left'}:4px solid #d4a63e;border-radius:4px;padding:9px 12px;font-size:{sz-0.8}pt;display:flex;gap:7px}}
.ar{{color:#d4a63e;font-weight:800}}
.itog{{display:flex;gap:14px;align-items:center;background:#e4f4e9;border-{'right' if rtl else 'left'}:5px solid #2e8b57;border-radius:6px;padding:16px;margin:10px 0 18px}}
.itog p{{margin:0 0 7px}} .itog p:last-child{{margin:0}}
.itog .map{{color:#1a7a3c;font-weight:800}}
.qr{{text-align:center;font-size:{sz-3.8}pt;font-weight:700;color:#0f2a5e;flex:0 0 128px}}
.qr img{{width:118px;height:118px}}
.next{{border:2px solid #d4a63e;border-radius:12px;padding:12px 14px;background:#fffaf0}}
.next h3{{margin:0 0 10px;font-size:{sz+0.8}pt;color:#0f2a5e}}
.cards{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}}
.card{{border-radius:8px;padding:12px 14px;color:#fff;font-size:{sz-2}pt}}
.card b{{display:block;font-size:{sz-0.6}pt;margin-bottom:5px}}
.card i{{display:block;font-style:normal;font-weight:800;color:#f3c85b;margin-top:7px}}
.c1{{background:#0f2a5e}}.c2{{background:#1f56a8}}.c3{{background:#1a5d34}}
.foot{{position:absolute;left:0;right:0;bottom:7mm;text-align:center;font-size:9pt;color:#6b7690}}
</style><body>
<div class="page"><div class="head"><img src="data:image/png;base64,{b64('logo.png')}"><div><h1>{t['title']}</h1><p>{t['sub']}</p></div></div>
<div class="cols"><div>{col(t['L1'])}</div><div>{col(t['R1'])}</div></div></div>
<div class="page"><div class="cols"><div>{col(t['L2'])}</div><div>{col(t['R2'])}</div></div>
<div class="itog"><div><p>{t['itog'][0]}</p><p>{t['itog'][1]}</p></div><div class="qr"><img src="data:image/png;base64,{b64(f'qr_{lang}.png')}"><br>{t['qr']}</div></div>
<div class="next"><h3>{t['nxt']}</h3><div class="cards">
<div class="card c1"><b>{c[0][0]}</b>{c[0][1]}<i>{c[0][2]}</i></div>
<div class="card c2"><b>{c[1][0]}</b>{c[1][1]}<i>{c[1][2]}</i></div>
<div class="card c3"><b>{c[2][0]}</b>{c[2][1]}<i>{c[2][2]}</i></div></div></div>
<div class="foot">{t['foot']}</div></div></body></html>'''
    open(f'priglashenie.{lang}.html','w').write(html)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(); pg.goto(f'file:///home/claude/chk/priglashenie.{lang}.html'); pg.wait_for_timeout(500)
        pg.pdf(path=f'priglashenie.{lang}.pdf',format='A4',print_background=True,prefer_css_page_size=True); b.close()
for l in sys.argv[1:] or ['ru','en','ar']: build(l)
