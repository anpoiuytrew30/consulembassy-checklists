# -*- coding: utf-8 -*-
# Премиальные блоки главной (19.12.2026): «Как это работает», слайдер ошибок, сравнение. RU/EN/AR.
import re
CONSUL='https://t.me/Consul3_bot?start=consul'
TX={
'ru':{
 'how_k':'просто и прозрачно','how_h':'Как это работает',
 'steps':[('Выбираете услугу','Начните с бесплатного навигатора или чек-листа. Не уверены, что Вам нужно, напишите консулу, он подскажет'),
          ('Присылаете документы','На сайте или в Telegram. Цена видна до оплаты, данные защищены'),
          ('Получаете результат','Готово за сутки, срочно за 5 часов. Вопросы по результату можно задать консулу напрямую')],
 'g':[('Опыт работы в консульских учреждениях',''),('Цена видна до оплаты',''),('Защита данных','privacy'),('Условия возврата','refund')],
 'sl_k':'проверьте себя','sl_h':'Где чаще всего ошибаются','sl_s':'Условный пример визовой анкеты. Переключайте: как подают и как должно быть',
 'bad':'Так подают','good':'Так должно быть',
 'rows':[('Фамилия и имя','IVANOF IVAN','IVANOV IVAN','в паспорте IVANOV, в анкете IVANOF'),('Номер паспорта','AB12O456','AB120456','буква O вместо нуля'),('Даты поездки','с 10.01.2027 по 05.01.2027','с 10.01.2027 по 25.01.2027','конец раньше начала')],
 'sl_note':'В настоящей проверке мы находим такие расхождения до подачи, когда их ещё можно исправить','sl_btn':'Проверить мои документы',
 'w_k':'сравните сами','w_h':'Почему с консульским экспертом надёжнее',
 'w_l':'Обычные сервисы по заполнению анкет','w_r':'Консульский эксперт',
 'wl':['Заполняют поля по Вашим данным, не зная, как документ потом проверят','Нет опыта работы в консульстве: ошибку замечают только после отказа','Нестандартный вопрос: шаблонный ответ или молчание','Не понимают, как это работает изнутри, поэтому не могут предупредить о подводных камнях'],
 'wr':['Годы работы в консульских учреждениях: знаем, на что смотрит консул','Проверяем документы так, как это делает консульство, до подачи','Нестандартная ситуация: разбор лично консулом, цену называем заранее','Объясняем простыми словами, что и зачем нужно, и где обычно ломается'],
 'w_n':'Окончательное решение всегда принимает консульство. Мы помогаем подать документы так, чтобы к ним не было вопросов',
 'btn':'✍ Написать консулу'},
'en':{
 'how_k':'simple and transparent','how_h':'How it works',
 'steps':[('Choose a service','Start with the free navigator or checklist. Not sure what you need? Write to the consul, he will advise'),
          ('Send your documents','On the website or in Telegram. The price is shown before payment, your data is protected'),
          ('Get the result','Ready within a day, urgent in 5 hours. You can ask the consul directly about the result')],
 'g':[('Experience in consular offices',''),('Price shown before payment',''),('Data protection','privacy'),('Refund terms','refund')],
 'sl_k':'check yourself','sl_h':'Where mistakes happen most','sl_s':'A sample visa application. Switch between how it is often filed and how it should be',
 'bad':'How it is often filed','good':'How it should be',
 'rows':[('Surname and name','IVANOF IVAN','IVANOV IVAN','passport says IVANOV, the form says IVANOF'),('Passport number','AB12O456','AB120456','letter O instead of zero'),('Travel dates','10.01.2027 to 05.01.2027','10.01.2027 to 25.01.2027','end date before the start')],
 'sl_note':'In a real check we find such discrepancies before filing, while they can still be fixed','sl_btn':'Check my documents',
 'w_k':'compare for yourself','w_h':'Why a consular expert is more reliable',
 'w_l':'Typical form-filling services','w_r':'Consular expert',
 'wl':['They fill in the fields with your data without knowing how the document will be checked','No consular experience: mistakes are noticed only after a refusal','A non-standard question gets a template reply or silence','They do not understand how it works from the inside, so they cannot warn about pitfalls'],
 'wr':['Years of work in consular offices: we know what the consul looks at','We check documents the way the consulate does, before filing','A non-standard situation is reviewed personally by the consul, price named in advance','We explain in plain words what is needed and why, and where it usually goes wrong'],
 'w_n':'The final decision is always made by the consulate. We help you file documents so that there are no questions about them',
 'btn':'✍ Write to the consul'},
'ar':{
 'how_k':'بسيط وشفاف','how_h':'كيف تعمل الخدمة',
 'steps':[('اختاروا الخدمة','ابدأوا بالمرشد المجاني أو القائمة المرجعية. وإذا لم تكونوا متأكدين مما تحتاجونه، اكتبوا للقنصل وسيرشدكم'),
          ('أرسلوا مستنداتكم','عبر الموقع أو تيليجرام. السعر يظهر قبل الدفع وبياناتكم محمية'),
          ('استلموا النتيجة','جاهزة خلال يوم، وعاجلًا خلال 5 ساعات. ويمكنكم سؤال القنصل مباشرة عن النتيجة')],
 'g':[('خبرة في العمل بالمؤسسات القنصلية',''),('السعر قبل الدفع',''),('حماية البيانات','privacy'),('شروط الاسترداد','refund')],
 'sl_k':'اختبروا أنفسكم','sl_h':'أين يخطئ الناس أكثر','sl_s':'مثال توضيحي لاستمارة تأشيرة. بدّلوا بين ما يُقدَّم غالبًا وما يجب أن يكون',
 'bad':'هكذا يُقدَّم غالبًا','good':'هكذا يجب أن يكون',
 'rows':[('الاسم واللقب','IVANOF IVAN','IVANOV IVAN','في الجواز IVANOV وفي الاستمارة IVANOF'),('رقم الجواز','AB12O456','AB120456','حرف O بدل الصفر'),('تواريخ السفر','من 10.01.2027 إلى 05.01.2027','من 10.01.2027 إلى 25.01.2027','النهاية قبل البداية')],
 'sl_note':'في الفحص الفعلي نكتشف هذه التناقضات قبل التقديم، عندما يمكن تصحيحها','sl_btn':'افحصوا مستنداتي',
 'w_k':'قارنوا بأنفسكم','w_h':'لماذا خبير القنصلية أكثر موثوقية',
 'w_l':'خدمات تعبئة الاستمارات المعتادة','w_r':'خبير قنصلي',
 'wl':['يملؤون الحقول ببياناتكم دون معرفة كيف ستُفحص المستندات','لا خبرة قنصلية: يُلاحَظ الخطأ بعد الرفض فقط','السؤال غير المعتاد يلقى ردًّا جاهزًا أو صمتًا','لا يفهمون آلية العمل من الداخل ولذلك لا يستطيعون التحذير من المزالق'],
 'wr':['سنوات من العمل في المؤسسات القنصلية: نعرف ما ينظر إليه القنصل','نفحص المستندات كما تفعل القنصلية، قبل التقديم','الحالة غير المعتادة يدرسها القنصل شخصيًا ونحدد السعر مسبقًا','نشرح بكلمات بسيطة ما المطلوب ولماذا وأين يقع الخطأ عادةً'],
 'w_n':'القرار النهائي دائمًا للقنصلية. ونحن نساعد في تقديم المستندات بحيث لا تُثار حولها أسئلة',
 'btn':'✍ اكتبوا للقنصل'}}
def _blk_end(s,i,tag='div'):
    d=0
    for m in re.finditer(r'<(/?)'+tag+r'\b[^>]*>',s[i:]):
        d+=-1 if m.group(1) else 1
        if d==0: return i+m.end()
    return len(s)
def how(l,pre):
    t=TX[l]; ex='https://consulembassy.ru'
    chips=''
    for n,k in t['g']:
        href={'privacy':ex+'/privacy.html','refund':ex+'/refund.html'}.get(k)
        chips+=('<a class="pb-chip" href="%s">%s</a>'%(href,n)) if href else '<span class="pb-chip">%s</span>'%n
    st=''.join('<div class="pb-step"><span class="pb-num">%d</span><h3>%s</h3><p>%s</p></div>'%(i+1,a,b) for i,(a,b) in enumerate(t['steps']))
    return '<div class="pb pb-how" id="how%s"><div class="pb-hd"><span class="pb-k">%s</span><h2>%s</h2></div><div class="pb-steps">%s</div><div class="pb-chips">%s</div></div>'
def build_how(l,suf):
    t=TX[l]; ex='https://consulembassy.ru'
    chips=''
    for n,k in t['g']:
        href={'privacy':ex+'/privacy.html','refund':ex+'/refund.html'}.get(k)
        chips+=('<a class="pb-chip" href="%s">%s</a>'%(href,n)) if href else '<span class="pb-chip">%s</span>'%n
    st=''.join('<div class="pb-step"><span class="pb-num">%d</span><h3>%s</h3><p>%s</p></div>'%(i+1,a,b) for i,(a,b) in enumerate(t['steps']))
    return '<div class="pb pb-how" id="how%s"><div class="pb-hd"><span class="pb-k">%s</span><h2>%s</h2></div><div class="pb-steps">%s</div><div class="pb-chips">%s</div></div>'%(suf,t['how_k'],t['how_h'],st,chips)
def build_slider(l,suf,vurl):
    t=TX[l]
    def pane(cls):
        rows=''
        for r in t['rows']:
            v=r[1] if cls=='bad' else r[2]
            note='<em>%s</em>'%r[3] if cls=='bad' else '<em class="ok">✓</em>'
            rows+='<div class="pb-row"><span>%s</span><b>%s</b>%s</div>'%(r[0],v,note)
        return '<div class="pb-pane pb-%s">%s</div>'%(cls,rows)
    tabs='<div class="pb-tabs" role="tablist"><button type="button" class="pb-tab pb-tb on" data-s="bad" aria-pressed="true">%s</button><button type="button" class="pb-tab pb-tg" data-s="good" aria-pressed="false">%s</button></div>'%(t['bad'],t['good'])
    return ('<div class="pb pb-sl" id="demo%s"><div class="pb-hd"><span class="pb-k">%s</span><h2>%s</h2><p>%s</p></div>'
            '<div class="pb-cmp" data-s="bad">%s<div class="pb-stack">%s%s</div></div>'
            '<p class="pb-note">%s</p><a class="pb-btn" href="%s">%s</a></div>')%(suf,t['sl_k'],t['sl_h'],t['sl_s'],tabs,pane('good'),pane('bad'),t['sl_note'],CONSUL,{'✍ Написать консулу':'✍ Написать команде консула','✍ Write to the consul':'✍ Write to the consul\u2019s team','✍ اكتبوا للقنصل':'✍ اكتبوا لفريق القنصل'}.get(t['btn'],t['btn']))
def build_why(l,suf):
    t=TX[l]
    li=lambda xs,c:''.join('<li class="%s">%s</li>'%(c,x) for x in xs)
    return ('<div class="pb pb-why" id="why%s"><div class="pb-hd"><span class="pb-k">%s</span><h2>%s</h2></div><div class="pb-cols">'
            '<div class="pb-col pb-l"><h3>%s</h3><ul>%s</ul></div><div class="pb-col pb-r"><h3>%s</h3><ul>%s</ul></div></div>'
            '<p class="pb-note">%s</p><a class="pb-btn pb-gold" href="%s" target="_blank" rel="noopener">%s</a></div>')%(suf,t['w_k'],t['w_h'],t['w_l'],li(t['wl'],'x'),t['w_r'],li(t['wr'],'v'),t['w_n'],CONSUL,t['btn'])
def inject(s,l,pre):
    vurl=pre+('/visa/' if l=='ru' else '/%s/visa/'%l)
    if 'class="pb pb-how"' in s: return s
    for suf,idv,idd in (('','visa','docs'),('-m','visa-m','docs-m')):
        a=s.find('<div id="%s"'%idv)
        if a>=0: s=s[:a]+build_how(l,suf)+s[a:]
        a=s.find('<div id="%s"'%idd)
        if a>=0:
            e=_blk_end(s,a); s=s[:e]+build_slider(l,suf,vurl)+build_why(l,suf)+s[e:]
    return s
CSS='''
/* премиальные блоки (19.12.2026) */
.pb{box-sizing:border-box;background:#fff;border:1.5px solid #d8deec;border-radius:40px;display:flex;flex-direction:column;gap:22px;color:#10285c}
.dsk .pb{padding:44px 48px}.mob .pb{padding:26px 18px;border-radius:26px}
.pb-hd{display:flex;flex-direction:column;gap:6px}.pb-hd p{font-size:15px;line-height:1.5;color:#4a5675;max-width:720px}
.pb-k{font-family:'Caveat',cursive;font-weight:700;font-size:28px;color:#8a6a24;line-height:1}
.pb h2{font-size:38px;line-height:1.08;font-weight:800}.mob .pb h2{font-size:26px}
.pb-steps{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.mob .pb-steps{grid-template-columns:1fr}
.pb-step{background:#eef1f7;border-radius:24px;padding:22px;display:flex;flex-direction:column;gap:8px;position:relative;border-top:5px solid #c9a85c}
.pb-num{font-family:'Cormorant Garamond',Georgia,serif;font-weight:700;font-size:54px;line-height:1;color:#c9a85c}
.pb-step h3{font-size:20px;font-weight:800}.pb-step p{font-size:14px;line-height:1.55;color:#4a5675}
.pb-chips{display:flex;flex-wrap:wrap;gap:10px}
.pb-chip{display:inline-flex;align-items:center;gap:8px;background:#fff;border:1.5px solid #d8deec;border-radius:999px;padding:9px 16px;font-size:13px;font-weight:800;color:#10285c}
.pb-chip::before{content:"✓";color:#2f8f5b;font-weight:900}
a.pb-chip:hover{border-color:#1b4388}
.pb-cmp{direction:ltr;display:flex;flex-direction:column;gap:14px}
[dir=rtl] .pb-cmp{direction:rtl}
.pb-tabs{display:inline-flex;align-self:flex-start;background:#eef1f7;border:1.5px solid #d8deec;border-radius:999px;padding:4px;gap:4px}
.pb-tab{border:0;background:transparent;color:#4a5675;font:800 14px/1 Onest,system-ui,sans-serif;padding:11px 20px;border-radius:999px;cursor:pointer;transition:background .25s,color .25s}
.pb-tab.on.pb-tb{background:#c4283c;color:#fff}.pb-tab.on.pb-tg{background:#2f8f5b;color:#fff}
.pb-stack{display:grid;border-radius:26px;overflow:hidden;border:1.5px solid #d8deec}
.pb-pane{grid-area:1/1;box-sizing:border-box;padding:22px 26px;display:flex;flex-direction:column;gap:12px;min-height:200px;transition:opacity .45s ease}
.pb-good{background:#eef7f0}.pb-bad{background:#fbeff0}
.pb-cmp[data-s=bad] .pb-good,.pb-cmp[data-s=good] .pb-bad{opacity:0;pointer-events:none}
.pb-row{display:grid;grid-template-columns:150px 1fr auto;gap:12px;align-items:center;background:#fff;border-radius:14px;padding:12px 16px;font-size:14px}
.mob .pb-row{grid-template-columns:1fr;gap:6px}.mob .pb-row b{display:block;padding-bottom:6px;overflow-wrap:anywhere}
.pb-row span{color:#4a5675;font-size:12px;font-weight:700}.pb-row b{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:16px;letter-spacing:.02em}
.pb-bad .pb-row{border:1.5px solid #e9b4b9}.pb-bad .pb-row b{color:#c4283c;text-decoration:underline wavy #c4283c;text-underline-offset:5px}.pb-bad .pb-row em{font-style:normal;font-size:12px;font-weight:700;color:#c4283c}
.pb-good .pb-row{border:1.5px solid #bfe0cb}.pb-good .pb-row b{color:#1f6b42}.pb-row em.ok{font-style:normal;color:#2f8f5b;font-weight:900;font-size:18px}
.pb-note{font-size:13px;line-height:1.5;color:#4a5675}
.pb-btn{align-self:flex-start;background:#1b4388;color:#fff;border-radius:999px;padding:14px 28px;font-weight:800;font-size:16px}
.pb-gold{background:#c9a85c;color:#10285c}
.pb-why{background:#10285c;border-color:#10285c;color:#fff;background-image:repeating-radial-gradient(circle at 92% 8%,transparent 0 16px,rgba(201,168,92,.16) 17px 18px),repeating-radial-gradient(circle at 4% 96%,transparent 0 16px,rgba(201,168,92,.12) 17px 18px)}
.pb-why .pb-k{color:#e8c987}.pb-why .pb-note{color:#c9d3ea}
.pb-cols{display:grid;grid-template-columns:1fr 1fr;gap:18px}.mob .pb-cols{grid-template-columns:1fr}
.pb-col{border-radius:24px;padding:22px 24px;display:flex;flex-direction:column;gap:12px}
.pb-col h3{font-size:19px;font-weight:800}.pb-col ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:10px}
.pb-col li{position:relative;padding-inline-start:30px;font-size:14px;line-height:1.5}
.pb-l{background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.18);color:#c9d3ea}
.pb-r{background:#fff;color:#10285c;border:1.5px solid #c9a85c}
.pb-col li::before{position:absolute;inset-inline-start:0;top:0;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:900}
.pb-col li.x::before{content:"×";background:rgba(196,40,60,.2);color:#ff9aa6}.pb-col li.v::before{content:"✓";background:#2f8f5b;color:#fff}
.rv{opacity:0;transform:translateY(26px);transition:opacity .8s ease,transform .8s cubic-bezier(.2,.8,.3,1)}.rv.in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none;transition:none}}
#ce-sticky{position:fixed;left:12px;right:12px;bottom:12px;z-index:9990;display:none;background:#1b4388;color:#fff;border-radius:999px;padding:15px 24px;font:800 16px/1 Onest,system-ui,sans-serif;text-align:center;text-decoration:none;box-shadow:0 10px 26px rgba(16,40,92,.4);border:2px solid #c9a85c;opacity:0;transform:translateY(20px);transition:opacity .35s,transform .35s}
#ce-sticky.on{opacity:1;transform:none}
@media(max-width:720px){#ce-sticky{display:block}body{padding-bottom:74px}}
'''
