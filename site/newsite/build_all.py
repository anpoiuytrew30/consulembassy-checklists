import json,re,html,os
exec(open('build_new.py',encoding='utf-8').read().split("os.makedirs('ru'")[0].split('def cardbox')[0])
SRC='/home/claude/blogx/blog'
LANG={
'ru':dict(gen_c='',gen_m='',dir='ltr',nav=['Главная','Блог','Чек-листы','Маршрутные карты'],back='← Все статьи',ins='Взгляд изнутри',toc='Содержание',
 pill='Работаем со всеми<br>типами виз',next='Что делать дальше',nsub='Проверьте себя по чек-листу и возьмите карту с готовым маршрутом',
 lc='Бесплатный чек-лист',lm='Маршрутная карта',sc='Бесплатный чек-лист по теме',sm='Маршрутная карта по теме',dl='Скачать PDF →',pr='от 790 ₽, PDF →',
 soon='Скоро',soons='Сообщим, когда выйдет',soonb='Сообщить, когда выйдет',soonside='Скоро · сообщить →',allc='Все чек-листы',allm='Все маршрутные карты',cat='Откроется общий каталог',catb='Открыть',catside='Открыть каталог →',
 subc='Пройдите по пунктам перед подачей и проверьте себя',subm='Подробный гид с нюансами и образцами',pc='Бесплатно, PDF',pm='от 790 ₽, PDF',bc='Скачать',bm='Выбрать карту',
 hb='Нужна помощь с документами?',hs='Анкеты, проверки и маршрутные карты: Вы выбираете, где продолжить, на сайте или в Telegram',hl='Проверка документов →',
 t1i='нестандартный вопрос?',t1b='Разбор Вашей ситуации',t1s='Если Ваш вопрос не подходит под обычные услуги, им займётся команда консула. Цену называем после оценки вопроса',t1a='✍ Написать консулу',
 t2i='лично с консулом',t2b='Личная консультация',t2s='На Ваш вопрос ответит лично консул. Цена <span style="white-space:nowrap">от 5 000 до 15 000 ₽</span>, назовём заранее',t2a='Записаться к консулу',rel='Читайте также',
 tg='Новые разборы выходят сначала в Telegram-канале <a href="https://t.me/consulembassy">«Консульская жизнь»</a>',tgb='Подписаться',blog='/blog/',months=MON),
'en':dict(gen_c='Checklist on this topic',gen_m='Route map on this topic',dir='ltr',nav=['Home','Blog','Checklists','Route maps'],back='← All articles',ins='Inside view',toc='Contents',
 pill='We work with all<br>visa types',next='What to do next',nsub='Check yourself with the checklist and take a map with a ready route',
 lc='Free checklist',lm='Route map',sc='Free checklist on this topic',sm='Route map on this topic',dl='Download PDF →',pr='from 790 ₽, PDF →',
 soon='Soon',soons='We will tell you when it is out',soonb='Notify me',soonside='Soon · notify me →',allc='All checklists',allm='All route maps',cat='The general catalog opens',catb='Open',catside='Open catalog →',
 subc='Go through the items before you apply and check yourself',subm='A detailed guide with nuances and samples',pc='Free, PDF',pm='from 790 ₽, PDF',bc='Download',bm='Choose a map',
 hb='Need help with your documents?',hs='Forms, checks and route maps: you choose where to continue, on the site or in Telegram',hl='Document check →',
 t1i='non-standard question?',t1b='Review of your situation',t1s="If your question does not fit the usual services, the consul's team will take it. We name the price after assessing the question",t1a='✍ Write to the consul',
 t2i='in person with the consul',t2b='Personal consultation',t2s='The consul will answer your question personally. Price <span style="white-space:nowrap">from 5,000 to 15,000 ₽</span>, named in advance',t2a='Book the consul',rel='Read also',
 tg='New articles appear first in the Telegram channel <a href="https://t.me/consulembassy">«Consular Life»</a>',tgb='Subscribe',blog='/blog/en/',months=None),
'ar':dict(gen_c='قائمة تحقق حول هذا الموضوع',gen_m='خريطة مسار حول هذا الموضوع',dir='rtl',nav=['الرئيسية','المدونة','قوائم التحقق','خرائط المسار'],back='→ جميع المقالات',ins='نظرة من الداخل',toc='المحتويات',
 pill='نعمل مع جميع<br>أنواع التأشيرات',next='ماذا تفعل بعد ذلك',nsub='تحقق من نفسك بقائمة التحقق وخذ خريطة بمسار جاهز',
 lc='قائمة تحقق مجانية',lm='خريطة المسار',sc='قائمة تحقق مجانية حول الموضوع',sm='خريطة المسار حول الموضوع',dl='تحميل PDF ←',pr='من 790 ₽، PDF ←',
 soon='قريباً',soons='سنخبرك عند صدورها',soonb='أخبرني عند الصدور',soonside='قريباً · أخبرني ←',allc='جميع قوائم التحقق',allm='جميع خرائط المسار',cat='سيُفتح الدليل العام',catb='فتح',catside='فتح الدليل ←',
 subc='اطّلع على البنود قبل التقديم وتحقق من نفسك',subm='دليل مفصّل مع التفاصيل الدقيقة والنماذج',pc='مجاناً، PDF',pm='من 790 ₽، PDF',bc='تحميل',bm='اختيار خريطة',
 hb='هل تحتاج مساعدة في وثائقك؟',hs='الاستمارات والفحوصات وخرائط المسار: تختار أين تواصل، على الموقع أو في تيليغرام',hl='فحص المستندات ←',
 t1i='سؤال غير معتاد؟',t1b='دراسة حالتك',t1s='إذا لم يناسب سؤالك الخدمات المعتادة فسيتولاه فريق القنصل. نحدد السعر بعد تقييم السؤال',t1a='✍ اكتب إلى القنصل',
 t2i='مع القنصل شخصياً',t2b='استشارة شخصية',t2s='سيجيب القنصل عن سؤالك شخصياً. السعر <span style="white-space:nowrap">من 5000 إلى 15000 ₽</span>، نحدده مسبقاً',t2a='احجز موعداً مع القنصل',rel='اقرأ أيضاً',
 tg='تصدر المقالات الجديدة أولاً في قناة تيليغرام <a href="https://t.me/consulembassy">«الحياة القنصلية»</a>',tgb='اشترك',blog='/blog/ar/',months=None)}
def parse(lang,slug):
    s=open(f"{SRC}/{lang}/{slug}/index.html",encoding='utf-8').read()
    g=lambda p:re.search(p,s,re.S).group(1)
    ru=re.search(r'blog/([a-z0-9-]+)/">(?:Русский|الروسية|Russian)',s)
    ru=re.search(r'href="https://consulembassy.ru/blog/([a-z0-9-]+)/">\s*(?:Русский|[^<]*(?:روسية|Russian))',s)
    meta=g(r'<p class="article__meta">\s*([^<]*?)\s*</p>')
    return dict(ru=ru.group(1) if ru else None,title=g(r'<h1>(.*?)</h1>'),desc=g(r'<p class="article__lede">(.*?)</p>'),meta=meta,
      cover=g(r'class="article__cover" src="([^"]+)"'),body=g(r'<div class="article__body">(.*?)</div>\s*(?:<aside|\n\s*<aside)'),slug=slug)
FOOT={'ru': ('Публичная оферта', 'Политика конфиденциальности', 'Возврат', 'Условия использования', '«Консул-бот» — частный сервис. Самозанятый Фёдоров Андрей Андреевич, ИНН 672604772766, г. Сафоново. Почта consul1428@ya.ru'), 'en': ('Public offer', 'Privacy policy', 'Refunds', 'Terms of use', '“Consul-Bot” is a private service. Self-employed Fedorov Andrey Andreevich, TIN 672604772766, Safonovo. E-mail consul1428@ya.ru'), 'ar': ('العرض العام', 'سياسة الخصوصية', 'الاسترداد', 'شروط الاستخدام', '«قنصل-بوت» خدمة خاصة. العامل لحسابه الخاص فيودوروف أندريه أندرييفيتش، رقم التعريف الضريبي 672604772766، سافونوفو. البريد consul1428@ya.ru')}
def foot(lang):
    a,b,c,d,r=FOOT[lang]
    off='/offer-en.html' if lang=='en' else '/offer.html'
    return f'<footer class="foot"><nav><a href="{off}">{a}</a><a href="/privacy.html">{b}</a><a href="/refund.html">{c}</a><a href="/terms.html">{d}</a></nav><p>{r}</p></footer><script src="../site.js?v=2"></script>'


import json as _j
from openpyxl import load_workbook as _lw
_M={x['title']['ru'].lower():x['slug'] for x in _j.load(open('/home/claude/anpoiuytrew30/consulembassy-checklists/manifest.json',encoding='utf-8'))}
_R=list(_lw('/home/claude/Чек-листы и карты к статьям блога.xlsx').active.iter_rows(min_row=2,values_only=True))
_CARD=[('образцы документов','obrazcy-dokumentov'),('обыкновенная частная','chastnaya-viza'),('частная виза в россию к близким','viza-rodstvenniku'),('деловая','delovaya-viza'),('туристическая виза в россию для граждан 13','turisticheskaya-viza-13-stran'),('туристическая виза в россию (обычный','turisticheskaya-viza'),('учебная','uchebnaya-viza'),('рабочая','rabochaya-viza'),('гуманитарная','gumanitarnaya-viza'),('перенос','perenos-vizy')]
def real_url(i,paid,lg):
    r=_R[i-1]; v=str(r[5] if paid else r[4]).lower().strip()
    if paid:
        slug=next((s for p,s in _CARD if v.startswith(p)),None)
        return None if not slug else ('/r/%s/'%slug if lg=='ru' else '/r/%s/%s/'%(lg,slug))
    slug=_M.get(v)
    return None if not slug else ('/checklists/%s/'%slug if lg=='ru' else '/checklists/%s/%s/'%(lg,slug))
def _href(key,paid,lg,default):
    try: i=int(key.split('_')[1])
    except Exception: return default
    return real_url(i,paid,lg) or default

def cardbox(L,paid,st,val,key='',lg='ru'):
    lab=L['lm'] if paid else L['lc']
    if st=='ok': t=val if L['dir']=='ltr' and L['back'].startswith('← Все') else L['gen_m' if paid else 'gen_c']; sub=L['subm'] if paid else L['subc']; price=L['pm'] if paid else L['pc']; btn=L['bm'] if paid else L['bc']; href=_href(key,paid,lg,'/r/cards/' if paid else '/checklists/')
    elif st=='soon': t=L['soon']; sub=L['soons']; price=L['soon']; btn=L['soonb']; href='https://t.me/Consul3_bot?start=wait_%s_%s'%(key,lg)
    else: t=L['allm'] if paid else L['allc']; sub=L['cat']; price='—'; btn=L['catb']; href='/r/cards/' if paid else '/checklists/'
    return f'<div class="dc {"dc--w" if paid else "dc--n"}"><span class="dc__l">{lab}</span><span class="dc__t">{E_(t)}</span><span class="dc__s">{sub}</span><span class="dc__f"><b>{price}</b><a href="{href}">{btn}</a></span></div>'
def side(L,paid,st,val,key='',lg='ru'):
    lab=L['sm'] if paid else L['sc']
    if st not in ('ok','soon'): lab={'ru':('Маршрутные карты','Чек-листы'),'en':('Route maps','Checklists'),'ar':('خرائط المسار','قوائم التحقق')}[lg][0 if paid else 1]
    if st=='ok': act=L['pr'] if paid else L['dl']; href=_href(key,paid,lg,'/r/cards/' if paid else '/checklists/')
    elif st=='soon': act=L['soonside']; href='https://t.me/Consul3_bot?start=wait_%s_%s'%(key,lg)
    else: act=L['catside']; href='/r/cards/' if paid else '/checklists/'
    return f'<a class="sd {"sd--p" if paid else "sd--f"}" href="{href}"><span class="sd__i">{"★" if paid else "✓"}</span><span>{lab}<br><em>{act}</em></span></a>'
data={}
for lang in ['ru','en','ar']:
    data[lang]={}
    for p in posts if lang=='ru' else []:
        pass
for i,p in enumerate(posts,1):
    s=open(f"{SRC}/{p['slug']}/index.html",encoding='utf-8').read()
    data['ru'][p['slug']]=dict(ru=p['slug'],title=p['title'],desc=p['description'],meta=None,cover=p['og_image'],slug=p['slug'],
        body=re.search(r'<div class="article__body">(.*?)</div>\s*<aside',s,re.S).group(1))
for lang in ['en','ar']:
    for slug in sorted(d for d in os.listdir(f'{SRC}/{lang}') if os.path.isdir(f'{SRC}/{lang}/{slug}' if False else f'{SRC}/{lang}/{d}')):
        try:
            r=parse(lang,slug)
            if r['ru']: data[lang][r['ru']]=r
            else: print('noru',lang,slug)
        except Exception as e: print('ERR',lang,slug,e)
print({k:len(v) for k,v in data.items()})
def build(lang,i,p):
    L=LANG[lang]; d=data[lang].get(p['slug'])
    if not d: return None
    n=[0]; toc=[]
    def hid(m):
        n[0]+=1; t=re.sub('<[^>]+>','',m.group(1)); t=re.sub(r'^\s*\d+\.\s*','',t); toc.append((n[0],t)); return f'<h2 id="s{n[0]}"><span class="num">{n[0]}.</span> {t}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',hid,d['body'],flags=re.S).replace('src="/images/','src="../images/')
    bg,fg,mu=TH[p['category']]
    if lang=='ru':
        y,m,dd=p['date'].split('-'); dh=f"{int(dd)} {MON[int(m)-1]} {y}"
    else: dh=d['meta'].split('·')[0].strip()
    c=link('c',i); k=link('m',i)
    if lang=='ru': cv=c[1]; kv=k[1]
    else: cv=c[1]; kv=k[1]
    tocl=''.join(f'<a href="#s{a}"><span>{a}</span>{E_(b)}</a>' for a,b in toc)
    mq=''.join(f'<img src="../assets/v{j}.jpg" alt="">' for j in list(range(1,7))*4)
    rel=[q for q in posts if q['category']==p['category'] and q['slug']!=p['slug'] and q['slug'] in data[lang]][:2]
    relh=''.join(f'<a class="rl" href="{data[lang][q["slug"]]["slug"]}.html"><b>{E_(re.sub("<[^>]+>","",data[lang][q["slug"]]["title"]))}</b><span>{re.sub("<[^>]+>","",data[lang][q["slug"]]["desc"])}</span></a>' for q in rel)
    cover=d['cover'].replace('/images/','../images/')
    cat=d['meta'].split('·')[-1].strip() if lang!='ru' else p['category']
    sw=''.join(f'<a class="{"on" if l==lang else ""}" href="../{l}/{data[l][p["slug"]]["slug"]}.html">{l.upper()}</a>' if p['slug'] in data[l] else f'<span>{l.upper()}</span>' for l in ['ru','en','ar'])
    arrow='' 
    return f'''<!DOCTYPE html><html lang="{lang}" dir="{L['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{re.sub("<[^>]+>","",d['title'])} — Consul-Bot</title><meta name="description" content="{E_(re.sub("<[^>]+>","",d['desc']))}">
<link rel="stylesheet" href="../new.css?v=2"></head><body>
<div class="page"><section class="hero" style="background:{bg};color:{fg}">
<img class="hero__g" src="../assets/globe.svg" alt=""><img class="hero__c" src="../assets/consul_write.jpg" alt="">
<div class="lang">{sw}</div>
<nav class="nav"><img class="logo" src="../assets/logo.jpg" alt="Consulembassy"><a href="/">{L['nav'][0]}</a><a href="{L['blog']}" class="cur">{L['nav'][1]}</a><a href="/checklists/">{L['nav'][2]}</a><a href="/r/cards/">{L['nav'][3]}</a></nav>
<a class="back" href="{L['blog']}">{L['back']}</a>
<p class="topic" style="color:{mu}">{E_(cat)} · {L['ins']}</p>
<h1>{d['title']}</h1><p class="meta" style="color:{mu}">{dh}</p></section>
<div class="pill"><div class="pill__l"><span>{L['pill']}</span><b>{'←' if lang=='ar' else '→'}</b></div><div class="mq"><div class="mq__t">{mq}</div></div></div>
<div class="row"><article class="art"><p class="lede">{d['desc']}</p><img class="cover" src="{cover}" alt=""><div class="body">{body}</div></article>
<aside class="side"><div class="toc"><div class="toc__h">{L['toc']}</div>{tocl}</div>{side(L,False,*c,key=f'cl_{i}',lg=lang)}{side(L,True,*k,key=f'map_{i}',lg=lang)}</aside></div>
<div class="next"><b>{L['next']}</b><span>{L['nsub']}</span></div>
<div class="dcs">{cardbox(L,False,*c,key=f'cl_{i}',lg=lang)}{cardbox(L,True,*k,key=f'map_{i}',lg=lang)}</div>
<div class="help help--l"><div><b>{L['hb']}</b><span>{L['hs']}</span></div><a href="{ {'ru':'/proverka/','en':'/proverka/en/','ar':'/proverka/ar/'}[lang] }">{L['hl']}</a></div>
<div class="two"><div class="t1"><i>{L['t1i']}</i><b>{L['t1b']}</b><span>{L['t1s']}</span><a href="https://t.me/Consul3_bot?start=consul">{L['t1a']}</a></div>
<div class="t2"><img src="../assets/consul_plaque.jpg" alt=""><i>{L['t2i']}</i><b>{L['t2b']}</b><span>{L['t2s']}</span><a href="https://t.me/Consul3_bot?start=consul">{L['t2a']}</a></div></div>
<div class="rlw"><b>{L['rel']}</b><div class="rls">{relh}</div></div>
<div class="tg"><span>{L['tg']}</span><a class="tgb" href="https://t.me/consulembassy">{L['tgb']}</a></div>
{foot(lang)}</div></body></html>'''
for lang in ['ru','en','ar']:
    os.makedirs(lang,exist_ok=True); cnt=0
    for i,p in enumerate(posts,1):
        try:
            h=build(lang,i,p)
            if h: open(f"{lang}/{data[lang][p['slug']]['slug']}.html",'w',encoding='utf-8').write(h); cnt+=1
        except Exception as e: print('ERR',lang,p['slug'],repr(e))
    print(lang,cnt)
