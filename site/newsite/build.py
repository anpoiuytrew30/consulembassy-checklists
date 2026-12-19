import re,os,sys,shutil,glob
PRE=sys.argv[1] if len(sys.argv)>1 else ''   # префикс адреса: '' для боевого, '/new/home' для пробного
SRC='src'; OUT='out'
IMG={os.path.splitext(f)[0]:f for f in os.listdir('img')}
LANGS=['ru','en','ar']
def lp(l): return PRE+('/' if l=='ru' else f'/{l}/')
def vp(l): return PRE+('/visa/' if l=='ru' else f'/{l}/visa/')
def body(h):
    i=h.find('</helmet>')+len('</helmet>'); j=h.rfind('</x-dc>')
    return h[i:j]
def helm(h):
    m=re.search(r'<helmet>(.*?)</helmet>',h,re.S); return m.group(1)
def suffix_ids(s,suf):
    ids=set(re.findall(r'\bid="([^"]+)"',s))
    for x in ids:
        s=s.replace(f'id="{x}"',f'id="{x}{suf}"').replace(f'href="#{x}"',f'href="#{x}{suf}"').replace(f'url(#{x})',f'url(#{x}{suf})').replace(f"url('#{x}')",f"url('#{x}{suf}')")
    return s
def blobs(s):
    def r(m):
        i=m.group(1); f=IMG.get(i); return f'{PRE}/assets/img/{f}' if f else m.group(0)
    return re.sub(r'/_blob/([0-9a-f]{32})',r,s)
def langlinks(s,l):
    def r(m):
        t=m.group(2); tl={'RU':'ru','EN':'en','AR':'ar'}[t]
        return f'<a href="{lp(tl)}" hreflang="{tl}"{m.group(1)}>{t}</a>'
    return re.sub(r'<span([^>]*)>(RU|EN|AR)</span>',r,s)
def site_links(s):
    # абсолютные адреса живого сайта остаются как есть (страницы живут там же)
    return s
MENU={
'ru':dict(t='куда пойдём?',items=[('Виза в Россию','#visa'),('Загранпаспорт','#passport'),('Гражданство','#citizenship','Скоро'),('Доверенности и учёт','#docs'),('Блог','https://consulembassy.ru/blog/'),('Отзывы','https://consulembassy.ru/reviews/')],cta='✍ Написать консулу',soc='Telegram · YouTube · RuTube · Facebook',label='Меню',close='Закрыть меню'),
'en':dict(t='where to?',items=[('Russian visa','#visa'),('Foreign passport','#passport'),('Citizenship','#citizenship','Soon'),('Powers of attorney and registration','#docs'),('Blog','https://consulembassy.ru/blog/en/'),('Reviews','https://consulembassy.ru/reviews/')],cta='✍ Write to the consul',soc='Telegram · YouTube · RuTube · Facebook',label='Menu',close='Close menu'),
'ar':dict(t='إلى أين؟',items=[('التأشيرة إلى روسيا','#visa'),('جواز السفر','#passport'),('الجنسية','#citizenship','قريباً'),('التوكيلات والتسجيل القنصلي','#docs'),('المدونة','https://consulembassy.ru/blog/ar/'),('التقييمات','https://consulembassy.ru/reviews/')],cta='✍ اكتب إلى القنصل',soc='تيليغرام · يوتيوب · روتيوب · فيسبوك',label='القائمة',close='إغلاق القائمة')}
def menu_html(l,page):
    M=MENU[l]; its=''
    if page=='visa': its+=f'<a href="{lp(l)}" class="mn__i"><span>{NAVT[l][0]}</span><i>›</i></a>'
    for it in M['items']:
        href=it[1]
        if PRE and href.startswith('https://consulembassy.ru/blog/'): href=PRE+'/blog/'+l+'/'
        elif PRE and href=='https://consulembassy.ru/reviews/': href=PRE+'/reviews/'
        if href=='#visa': href=vp(l)
        elif href.startswith('#'): href=(href+'-m') if page=='main' else lp(l)+href   # на главной — якоря мобильной копии; со страницы «Виза» — на главную
        badge=f'<em class="mn__b">{it[2]}</em>' if len(it)>2 else ''
        its+=f'<a href="{href}" class="mn__i"><span>{it[0]}{badge}</span><i>›</i></a>'
    pills=''.join(f'<a href="{lp(x)}" class="mn__l{" on" if x==l else ""}" hreflang="{x}">{x.upper()}</a>' for x in LANGS)
    return f'''<button type="button" class="mn__btn" aria-label="{M['label']}" aria-expanded="false" aria-controls="mn"><i></i><i></i><i></i></button>
<div class="mn" id="mn" role="dialog" aria-modal="true" aria-label="{M['label']}" hidden><div class="mn__p"><div class="mn__h"><a href="https://t.me/Consul3_bot?start=consul" class="mn__av"><img src="{PRE}/assets/img/82fa593bc8850922eb131097ce2a0160.jpg" alt="" width="48" height="48"></a><button type="button" class="mn__x" aria-label="{M['close']}">×</button></div><div class="hand mn__t">{M['t']}</div><nav>{its}</nav><div class="mn__ls">{pills}</div><a class="mn__cta" href="https://t.me/Consul3_bot?start=consul">{M['cta']}</a><p class="mn__s">{M['soc']}</p></div></div>'''
def mob_burger_injection(s):
    # в мобильных файлах кнопка-меню уже вставлена в макете как пустой круг; заменяем её рабочей
    return s
ANK='https://consulembassy.ru/anketa.html?service='
SVC={'main':[None,'invitation_check','visa','situation_check','passport','situation_check','passport_status','registration','poa','poa',None],
     'visa':['invitation_check','visa','situation_check',None]}
def svc_links(s,page):
    """Услуги ведут на анкету с выбором «на сайте или в Telegram», а не сразу в Telegram."""
    order=SVC[page]; it=iter(order); n=[0]
    def r(m):
        v=next(it,None); n[0]+=1
        return m.group(0) if v is None else m.group(0).replace('https://t.me/Consul111bot',ANK+v,1).replace(' target="_blank" rel="noopener"','',1)
    out=re.sub(r'<a href="https://t\.me/Consul111bot"[^>]*>',r,s)
    assert n[0]==len(order),(page,n[0])
    return out
NAVT={'ru':['Главная','Блог','Чек-листы','Какая виза нужна?','Маршрутные карты'],
 'en':['Home','Blog','Checklists','Which visa?','Route cards'],
 'ar':['الرئيسية','المدونة','قوائم التحقق','أي تأشيرة؟','بطاقات المسار']}
def navpaths(l):
    return [lp(l),PRE+'/blog/'+l+'/',PRE+('/checklists/' if l=='ru' else f'/checklists/{l}/'),PRE+('/navigator/' if l=='ru' else f'/navigator/{l}/'),PRE+('/r/cards/' if l=='ru' else f'/r/{l}/cards/')]
def navstrip(l,mobile=False):
    its=''.join(f'<a href="{h}" style="padding:{"8px 12px" if mobile else "9px 16px"};border-radius:999px;font-size:{"14" if mobile else "16"}px;font-weight:700;color:#10285c;text-decoration:none;white-space:nowrap">{t}</a>' for i,(h,t) in enumerate(zip(navpaths(l),NAVT[l])))
    return f'<nav class="vnav" style="display:flex;flex-wrap:wrap;gap:{6 if mobile else 8}px;align-items:center;justify-content:{"flex-start" if mobile else "center"};background:#ffffff;border-radius:{20 if mobile else 999}px;padding:{"8px" if mobile else "8px 12px"}">{its}</nav>'
def tg_try(s):
    # подпись-ссылка внизу карточки с переходом в Telegram → голубая кнопка
    def r(m):
        a=m.group(0)
        return re.sub(r'<span style="margin-top:auto;font-size:\d+px;font-weight:800;color:#1b4388">(.*?)</span></a>$',
                      r'<span style="margin-top:auto;align-self:flex-start;background:#229ed9;color:#ffffff;padding:10px 18px;border-radius:999px;font-size:14px;font-weight:800">\1</span></a>',a,1,flags=re.S)
    return re.sub(r'<a href="https://t\.me/[^"]*"[^>]*>(?:(?!</a>).)*?</a>',r,s,flags=re.S)
def ask_green(s):
    # плашки «Остались вопросы? Напишите консулу»: светло-зелёный фон, золотая кнопка с рамкой — одинаково по всему сайту
    out=[];pos=0
    for m in re.finditer(r'<a href="https://t\.me/Consul3_bot\?start=consul"[^>]*style="background:#c9a85c;color:#10285c;padding:15px 26px[^"]*">',s):
        a=s.rfind('<div style="background:#10285c;color:#ffffff;border-radius:',0,m.start())
        if a<0 or m.start()-a>700 or a<pos: continue
        seg=s[a:m.end()]
        if 'class="hand"' not in seg: continue
        seg=seg.replace('background:#10285c;color:#ffffff;border-radius:','background:#e2f0e4;color:#10285c;border-radius:',1)
        seg=re.sub(r'(class="hand" style="[^"]*)color:#c9a85c',r'\1color:#5c1a28',seg,1)
        seg=seg.replace('background:#c9a85c;color:#10285c;padding:15px 26px','background:#c9a85c;color:#10285c;border:2px solid #8a6a24;box-shadow:0 4px 12px rgba(138,106,36,.35);padding:13px 24px',1)
        out.append(s[pos:a]);out.append(seg);pos=m.end()
    out.append(s[pos:]);return ''.join(out)
def _blk_end(s,i,tag):
    d=0
    for m in re.finditer(r'<(/?)'+tag+r'\b[^>]*>',s[i:]):
        d+=-1 if m.group(1) else 1
        if d==0: return i+m.end()
    return len(s)
def route_blue(s):
    """Маршрутные карты везде синие (как страница карты), цена яркая зелёная, кнопка белая"""
    out=[];pos=0
    for m in re.finditer(r'<(div|a) [^>]*background:#f3dde1;',s):
        i=m.start()
        if i<pos: continue
        e=_blk_end(s,i,m.group(1)); seg=s[i:e]
        seg=seg.replace('background:#10285c;color:#ffffff;padding','background:#ffffff;color:#10285c;padding')
        seg=seg.replace('background:#f3dde1;','background:linear-gradient(135deg,#163670,#1b4388);',1)
        if re.search(r'border-radius:(40|26)px',seg[:160]):
            seg=seg.replace('<h2 style="','<h2 style="color:#ffffff;',1).replace('color:#5c1a28','color:#e8c987')
        seg=seg.replace('color:#10285c','color:#ffffff').replace('color:#4a5675','color:#d8deec')
        seg=seg.replace('color: rgb(27, 67, 136)','color: #ffffff;text-decoration:underline').replace('color:#5c1a28','color:#e8c987')
        seg=seg.replace('background:#ffffff;color:#ffffff;padding','background:#ffffff;color:#10285c;padding')
        pill='margin-top:auto;align-self:flex-start;background:#3fcf7a;color:#0a3b20;padding:5px 14px;border-radius:999px;font-size:14px;font-weight:800'
        seg=re.sub(r'<span style="margin-top:auto;[^"]*color:#1b4388[^"]*">((?:от )?790 ₽[^<]*)</span>',lambda x:f'<span style="{pill}">{x.group(1)}</span>',seg)
        seg=re.sub(r'<span style="(?:font-size:\d+px;font-weight:800;)color:#1b4388(?:;min-width:0)?">((?:от )?790 ₽[^<]*)</span>',lambda x:f'<span style="{pill}">{x.group(1)}</span>',seg)
        out.append(s[pos:i]);out.append(seg);pos=e
    out.append(s[pos:]);return ''.join(out)
def tg_label(s):
    """ярлык «Telegram-бот» на карточке бота — голубая пилюля, как кнопка «Попробовать»"""
    return re.sub(r'(<a href="https://t\.me/Consul3_bot"[^>]*>)<span class="hand" style="font-size:\d+px;color:#8a6a24">([^<]*)</span>',
        lambda m:m.group(1)+'<span style="align-self:flex-start;background:#229ed9;color:#ffffff;padding:5px 14px;border-radius:999px;font-size:14px;font-weight:800">'+m.group(2)+'</span>',s)

def cl_green(s):
    """всё про чек-листы — светло-зелёное (шаг 2 пути, блок бесплатных чек-листов, плашка в навигаторе)"""
    def card(m):
        return m.group(0)
    out=[];pos=0
    for m in re.finditer(r'>2</span><h3',s):
        a=max(s.rfind('<div ',0,m.start()),s.rfind('<a ',0,m.start()))
        if m.start()-a>700: continue
        t=s[a:m.start()]
        if 'background:#dfe8f6' in t:
            out.append(s[pos:a]);out.append(t.replace('background:#dfe8f6','background:#e2f0e4',1));pos=m.start()
    out.append(s[pos:]);s=''.join(out)
    def box(m):
        seg=m.group(0)
        return seg.replace('background:#eef1f7','background:#d8ee82',1) if re.search(r'чек-лист|[Cc]hecklist|قوائم التحقق',s[m.end():m.end()+500]) else seg
    return re.sub(r'<div style="background:#eef1f7;border-radius:(?:40|26)px;[^"]*">',box,s)


# ---------- ЕДИНАЯ ПАЛИТРА (утверждена Александром 18.12.2026) ----------
PAL={ # ключ: (фон, текст, приглушённый текст, цвет цифры/подписи)
 'check':('#b8452a','#ffffff','#f6dcd2','#ffd98a'),
 'anketa':('#fde3c4','#3a1c00','#6b3a0a','#a8590a'),
 'invite':('#f6d3c9','#6b2312','#8a4a3a','#b8452a'),
 'uchet':('#a6e3df','#0c4a47','#2c6b68','#0c4a47'),
 'poa':('#e6d9fb','#36226b','#5b4a8f','#36226b'),
 'consent':('#cfd8fb','#22306b','#4a5a99','#22306b'),
 'cl':('#d8ee82','#2d4700','#4d6a10','#2d4700'),
 'map':('linear-gradient(135deg,#163670,#1b4388)','#ffffff','#d8deec','#e8c987'),
}
PILL='margin-top:auto;align-self:flex-start;white-space:nowrap;background:#3fcf7a;color:#0a3b20;padding:5px 12px;border-radius:999px;font-size:13px;font-weight:800'
BGRE=r'background:\s*(?:linear-gradient\([^;]*\)|#[0-9a-fA-F]{3,8}|rgb\([^)]*\)|transparent)'
def _paint(seg,key,pill=True):
    bg,fg,mu,num=PAL[key]
    j=seg.find('>'); op,rest=seg[:j+1],seg[j+1:]
    keep=[]
    def _save(x): keep.append(x.group(0)); return '@@K%d@@'%(len(keep)-1)
    rest=re.sub(r'<span style="[^"]*background:#5c1a28[^"]*">[^<]*</span>',_save,rest)
    rest=re.sub(r'<(span|a)\b[^>]*style="[^"]*background:[^"]*"[^>]*>[^<]*</\1>',_save,rest)
    if re.search(BGRE,op): op=re.sub(BGRE,'background:'+bg,op,1)
    else: op=op.replace('style="','style="background:'+bg+';',1)
    if re.search(r'(?<![-a-z])color:#[0-9a-fA-F]{6}',op): op=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:'+fg,op,1)
    else: op=op.replace('style="','style="color:'+fg+';',1)
    op=re.sub(r'box-shadow:[^;"]*rgba\(16,40,92,0\.35\)','box-shadow:0 14px 34px rgba(0,0,0,0.25)',op)
    rest=re.sub(r'(?<![-a-z])color:#(?:10285c|ffffff|1b4388)',lambda m:'color:'+fg,rest) if key!='map' else rest
    rest=re.sub(r'(?<![-a-z])color:#(?:4a5675|d8deec)','color:'+mu,rest)
    rest=re.sub(r'(class="hand" style="[^"]*?)color:#(?:c9a85c|5c1a28|8a6a24)',lambda m:m.group(1)+'color:'+num,rest)
    if pill:
        pl=lambda x:f'<span style="{PILL}">{x.group(1)}</span>'
        rest=re.sub(r'<span style="margin-top:auto;[^"]*">((?:от )?[\d&nbsp; ]+(?:&nbsp;)?₽[^<]*)</span>',pl,rest)
        rest=re.sub(r'<span style="font-size:\d+px;font-weight:800;color:#[0-9a-fA-F]{6}(?:;min-width:0)?">((?:от |from |من )?[\d&nbsp;, ]+(?:&nbsp;)?(?:₽|RUB|\$)[^<]*)</span>',lambda x:'<span style="'+PILL.replace('margin-top:auto;align-self:flex-start;','')+'">'+x.group(1)+'</span>',rest)
        rest=re.sub(r'<span style="margin-top:auto;[^"]*">((?:from |من )?[\d&nbsp;, ]+(?:&nbsp;)?(?:₽|RUB|\$)[^<]*)</span>',pl,rest)
    if key=='map': rest=re.sub(r'(?<![-a-z])color:#1b4388','color:#ffffff',rest)
    rest=re.sub(r'@@K(\d+)@@',lambda x:keep[int(x.group(1))],rest)
    return op+rest
def _classify(op,h3):
    m=re.search(r'service=(\w+)',op)
    if m:
        k=m.group(1)
        return {'situation_check':'check','invitation_check':'invite','passport_status':'invite','visa':'anketa','passport':'anketa','registration':'uchet','poa':'poa'}.get(k) if not re.match(r'(Согласие|Consent|موافقة)',h3) else 'consent'
    if re.match(r'(Чек-лист|Checklist|قائمة تحقق|قائمة التحقق)',h3): return 'cl'
    if re.match(r'(Маршрутная карта|Route card|خريطة المسار|بطاقة المسار)',h3): return 'map'
    if re.match(r'(Проверка приглашения|Invitation check|التحقق من وجود دعوة|Проверка готовности|Passport readiness|Check your passport|التحقق من جاهزية)',h3): return 'invite'
    if re.match(r'(Проверка документов|Review of your documents|مراجعة المستندات|مراجعة مستنداتكم|فحص مستندات)',h3): return 'check'
    if re.match(r'(Анкета на|Visa application|Application form|استمارة)',h3): return 'anketa'
    return None
def palette(s,page):
    out=[];pos=0
    for m in re.finditer(r'<(a|div) [^>]*style="[^"]*"[^>]*>',s):
        i=m.start()
        if i<pos: continue
        op=m.group(0)
        if not re.search(r'border-radius:\s*(?:24|28)px',op) or 'flex-direction:column' not in op: continue
        e=_blk_end(s,i,m.group(1)); seg=s[i:e]
        h=re.search(r'<h3[^>]*>([^<]*)</h3>',seg)
        k=_classify(op,(h.group(1) if h else '').strip())
        if not k: continue
        out.append(s[pos:i]); out.append(_paint(seg,k)); pos=e
    out.append(s[pos:]); s=''.join(out)
    return s

PAGE='main'
def swap_passport(s):
    """в пути «Загранпаспорт» меняем местами шаги 4 и 5 (проверка документов <-> проверка готовности паспорта)"""
    out=[];pos=0
    for m in re.finditer(r'<div id="passport(?:-m)?"[^>]*>',s):
        i=m.start(); e=_blk_end(s,i,'div'); seg=s[i:e]
        a=[x for x in re.finditer(r'<a href="[^"]*service=(situation_check|passport_status)"[^>]*>',seg)]
        if len(a)!=2: continue
        ends=[_blk_end(seg,x.start(),'a') for x in a]
        s1=seg[a[0].start():ends[0]]; s2=seg[a[1].start():ends[1]]
        mid=seg[ends[0]:a[1].start()]
        def num(t,n): return re.sub(r'(<span class="hand" style="[^"]*">)\d(</span>)',lambda x:x.group(1)+str(n)+x.group(2),t,1)
        new=seg[:a[0].start()]+num(s2,4)+mid+num(s1,5)+seg[ends[1]:]
        out.append(s[pos:i]);out.append(new);pos=e
    out.append(s[pos:]);return ''.join(out)

def passport_pills(s):
    """белые пилюли «начните с бесплатного» -> цвет чек-листов, ведут в каталог чек-листов"""
    def f(m):
        seg=m.group(0)
        seg=seg.replace('background:#ffffff;color:#10285c','background:#d8ee82;color:#2d4700;border:1.5px solid #b9d04d')
        return seg
    return re.sub(r'<a href="[^"]*(?:zagranpasport|otkaz-v-prieme)[^"]*"[^>]*background:#ffffff;color:#10285c[^>]*>',f,s)

def soon_links(s):
    """карточки «Чек-лист» и «Маршрутная карта» со значком «Скоро» (загранпаспорт, гражданство) -> предзапись в боте"""
    out=[];pos=0
    for sec in ('passport','citizenship'):
        for m in re.finditer(r'<div id="%s(?:-m)?"[^>]*>'%sec,s):
            i=m.start(); e=_blk_end(s,i,'div'); seg=s[i:e]
            res=[];p=0
            for c in re.finditer(r'<div style="[^"]*dashed[^"]*">|<div style="[^"]*border:[^"]*dashed[^>]*>',seg):
                a=c.start()
                if a<p: continue
                b=_blk_end(seg,a,'div'); card=seg[a:b]
                h=re.search(r'<h3[^>]*>([^<]*)</h3>',card)
                if not h or 'Скоро' not in card and 'Soon' not in card and 'قريب' not in card: continue
                t=h.group(1)
                if re.search(r'[\u0600-\u06FF]',t): lg='ar'
                elif re.search(r'[A-Za-z]',t): lg='en'
                else: lg='ru'
                kind='cl' if re.search(r'Чек-лист|Checklist|قائمة',t) else 'map' if re.search(r'Маршрутн|Route|خريطة',t) else None
                if not kind: continue
                res.append(seg[p:a]); res.append('<a href="https://t.me/Consul3_bot?start=wait_%s_%s" style="display:contents;color:inherit;text-decoration:none">'%(sec,lg)+card+'</a>'); p=b
            res.append(seg[p:])
            new=''.join(res)
            if new!=seg: out.append(s[pos:i]); out.append(new); pos=e
    out.append(s[pos:]); return ''.join(out)

TEAL='#0f6b6b'
def _sub_bg(op,bg):
    return re.sub(BGRE,'background:'+bg,op,1) if re.search(BGRE,op) else op.replace('style="','style="background:'+bg+';',1)
def _teal_btn(tag,on_teal):
    """кнопка «Написать консулу»: на тёмно-морской плашке белая, везде иначе морская с белой каймой"""
    if on_teal:
        t=re.sub(BGRE,'background:#ffffff',tag,1); t=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:#0f4a4a',t,1)
        t=re.sub(r'border:[^;"]*;?','',t); t=re.sub(r'box-shadow:[^;"]*;?','',t)
        return t.replace('style="','style="border:2px solid #ffffff;',1)
    t=re.sub(BGRE,'background:'+TEAL,tag,1); t=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:#ffffff',t,1)
    t=re.sub(r'border:[^;"]*;?','',t)
    return t.replace('style="','style="border:2px solid #ffffff;box-shadow:0 4px 12px rgba(15,107,107,.4);',1)
ASKBTN=re.compile(r'<a href="https://t\.me/Consul3_bot(?:\?start=consul)?"[^>]*style="[^"]*background:[^>]*>')
def palette2(s,page):
    s=swap_passport(s)
    s=passport_pills(s)
    s=soon_links(s)
    s=s.replace('background:#e2f0e4;color:#10285c;border-radius:32px;padding:34px 40px;','background:#e2f0e4;color:#10285c;border-radius:24px;padding:16px 28px;')
    # 1) плитки направлений в первом экране
    HERO={'visa/':('#b8e8c4','#12532a','#12532a'),'#passport':('#b02a37','#ffffff','#ffd98a'),'#docs':('#d4c0f5','#36226b','#36226b')}
    def hero(m):
        op=m.group(0); key=m.group(1)
        for k,(bg,fg,lab) in HERO.items():
            if key.endswith(k):
                op=_sub_bg(op,bg); op=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:'+fg,op,1); return op,lab
        return op,None
    out=[];pos=0
    for m in re.finditer(r'<a href="([^"]*?(?:visa/|#passport|#docs))" style="[^"]*border-radius:28px[^"]*">',s):
        i=m.start()
        if i<pos: continue
        e=_blk_end(s,i,'a'); seg=s[i:e]
        op,lab=hero(m)
        if not lab: continue
        rest=seg[len(m.group(0)):]
        rest=re.sub(r'(class="hand" style="[^"]*?)color:#(?:c9a85c|8a6a24|5c1a28)',lambda x:x.group(1)+'color:'+lab,rest)
        out.append(s[pos:i]);out.append(op+rest);pos=e
    out.append(s[pos:]);s=''.join(out)
    # 2) плашка «Документы за сутки, срочно за 5 часов» — яркий красный
    out=[];pos=0
    for m in re.finditer(r'<div style="background:#5c1a28;color:#ffffff;border-radius:(?:32|24)px;[^"]*">',s):
        i=m.start()
        if i<pos: continue
        e=_blk_end(s,i,'div'); seg=s[i:e]
        if 'stroke="#c9a85c"' not in seg: continue
        seg=seg.replace('background:#5c1a28','background:#e0283f',1).replace('stroke="#c9a85c"','stroke="#ffe9a8"').replace('color:#c9a85c','color:#ffe9a8').replace('rgba(201,168,92,0.6)','rgba(255,255,255,0.55)')
        out.append(s[pos:i]);out.append(seg);pos=e
    out.append(s[pos:]);s=''.join(out)
    # 3) плашки «Не уверены… / Остались вопросы? Напишите консулу» — глубокий морской, кнопка белая
    out=[];pos=0
    for m in re.finditer(r'<div style="background:(?:#5c1a28|#e2f0e4);color:#(?:ffffff|10285c);border-radius:24px;[^"]*">',s):
        i=m.start()
        if i<pos: continue
        e=_blk_end(s,i,'div'); seg=s[i:e]
        if not ASKBTN.search(seg) or 'Сообщить' in seg: continue
        seg=re.sub(r'^<div style="background:#[0-9a-f]{6};color:#[0-9a-f]{6}','<div style="background:'+TEAL+';color:#ffffff',seg,1)
        seg=re.sub(r'(class="hand" style="[^"]*?)color:#(?:5c1a28|c9a85c)',r'\1color:#ffe08a',seg)
        seg=ASKBTN.sub(lambda x:_teal_btn(x.group(0),True),seg)
        if 'padding:16px 28px' in seg[:200]:
            seg=seg.replace('font-size:26px','font-size:20px').replace('font-size:30px','font-size:22px')
        out.append(s[pos:i]);out.append(seg);pos=e
    out.append(s[pos:]);s=''.join(out)
    # 4) остальные кнопки «Написать консулу» — глубокий морской с белой каймой
    out=[];pos=0
    for m in ASKBTN.finditer(s):
        if m.start()<pos: continue
        e=_blk_end(s,m.start(),'a'); seg=s[m.start():e]
        if not re.search(r'Написать консулу|Write to the consul|اكتب للقنصل|اكتبوا للقنصل|اسألوا القنصل',seg): continue
        if 'background:#ffffff' in m.group(0): continue
        out.append(s[pos:m.start()]);out.append(_teal_btn(m.group(0),False)+seg[len(m.group(0)):]);pos=e
    out.append(s[pos:]);s=''.join(out)
    if page=='visa':
        s=s.replace('width:210px;height:210px;z-index:1"><svg viewBox="0 0 300 300" width="210" height="210"','width:250px;height:250px;z-index:1"><svg viewBox="0 0 300 300" width="250" height="250"')
        s=s.replace('max-width:900px;min-height:210px','max-width:840px;min-height:210px')
        s=re.sub(r'(<div [^>]*style="background:)#eadfca(;border-radius:(?:40|26)px)',r'\1#b8e8c4\2',s)
    if page=='main':
        # 5) подложки разделов: по порядку «песочных» — визы, доверенности, соцсети
        s=re.sub(r'(<div id="visa(?:-m)?" style="background:)#eadfca',r'\1#b8e8c4',s)
        s=re.sub(r'(<div id="docs(?:-m)?" style="background:)#eadfca',r'\1#d4c0f5',s)
        s=re.sub(r'(<div id="passport(?:-m)?" style="background:)#dde5f4',r'\1#f6c9cd',s)
        s=re.sub(r'(<div style="background:)#eadfca(;border-radius:(?:40|26)px)',r'\1#f3dfa4\2',s)
        # отзывы — небесный, «Разбор ситуации» — малина, личная консультация — хвойный
        def big(m):
            i=m.start(); op=m.group(0); e=_blk_end(s,i,'div'); seg=s[i:e]
            return None
        out=[];pos=0
        for m in re.finditer(r'<div style="(?:position:relative;overflow:hidden;)?background:#(?:ffffff|10285c);(?:color:#ffffff;)?border-radius:(?:40|26)px;[^"]*">',s):
            i=m.start()
            if i<pos: continue
            e=_blk_end(s,i,'div'); seg=s[i:e]
            if '★★★★★' in seg[:1800]:
                seg=seg.replace('background:#ffffff','background:#bfe3f7',1)
                seg=re.sub(r'<div style="border:1\.5px solid #d8deec;','<div style="background:#ffffff;border:1.5px solid #d8deec;',seg,1)
                seg=re.sub(r'(class="hand" style="[^"]*?)color:#5c1a28',r'\1color:#0d3a56',seg,1)
            elif 'Consul3_bot?start=consul' in seg and 'background:#ffffff' in seg[:60] and '★' not in seg:
                seg=seg.replace('background:#ffffff;','background:#b5287f;color:#ffffff;',1)
                seg=re.sub(r'(class="hand" style="[^"]*?)color:#5c1a28',r'\1color:#ffd1ea',seg,1)
                seg=re.sub(r'(?<![-a-z])color:#4a5675','color:#fbe3f1',seg)
                seg=ASKBTN.sub(lambda x:_teal_btn(x.group(0),False),seg)
            elif 'overflow:hidden' in seg[:60] and 'background:#10285c' in seg[:90] and len(seg)<3500:
                seg=seg.replace('background:#10285c','background:#1f4a3a',1)
            else: continue
            out.append(s[pos:i]);out.append(seg);pos=e
        out.append(s[pos:]);s=''.join(out)
    return s

def polish(s):
    s=tg_try(s); s=ask_green(s); s=route_blue(s); s=tg_label(s); s=cl_green(s)
    s=palette(s,PAGE); s=palette2(s,PAGE)
    s=s.replace('display:flex;gap:12px;flex-wrap:wrap;align-items:center"><span class="hand" style="font-size:24px;color:#5c1a28"','display:flex;gap:12px;flex-wrap:wrap;align-items:center"><span class="hand" style="flex:0 0 100%;font-size:24px;color:#5c1a28"')
    s=re.sub(r'(<a href="/[^"]*") target="_blank" rel="noopener"',r'\1',s)
    """Правки 16.12 (вечер): фото консула на всю высоту плашки, «Оставить отзыв» крупнее и золотой, Telegram-канал голубой."""
    s=re.sub(r'position:absolute;(right|left):0;bottom:0;width:\d+px;height:\d+px;object-fit:cover',r'position:absolute;\1:0;top:0;width:46%;height:100%;object-fit:cover',s)
    def rv(m):
        t=m.group(0)
        if 'background:#eef1f7' not in t: return t
        t=t.replace('href="'+PRE+'/reviews/"','href="'+PRE+'/reviews/#fb-form"',1) if False else t
        t=re.sub(r'href="([^"]*/reviews/)"',r'href="\1#fb-form"',t,1)
        t=t.replace('background:#eef1f7;color:#10285c','background:#c9a85c;color:#10285c',1)
        t=re.sub(r'padding:\d+px \d+px',lambda x:'padding:18px 32px',t,1)
        t=re.sub(r'font-size:1[0-9]px','font-size:17px',t,1)
        return t
    s=re.sub(r'<a href="[^"]*/reviews/"[^>]*>',rv,s)
    for x,y in (('>Проверка Вашей готовности<','>Проверка документов на паспорт<'),('>Check your readiness<','>Passport document check<'),('>التحقق من جاهزيتكم<','>فحص مستندات جواز السفر<')):
        s=s.replace(x,y)
    s=re.sub(r'(<a href="https://t\.me/consulembassy"[^>]*style=")background:rgba\(255,255,255,0\.14\);color:#ffffff',r'\1background:#229ed9;color:#ffffff',s)
    return s
NAVBTN={'ru':('Открыть бесплатный навигатор →','начните отсюда','Проверка документов для визы в Россию'),
        'en':('Open the free navigator →','start here','Review of your documents for a Russian visa'),
        'ar':('افتح المرشد المجاني ←','ابدؤوا من هنا','مراجعة مستنداتكم لتأشيرة روسيا')}
def visa_fix(s,l,mobile):
    btn,lab,chk=NAVBTN[l]
    # 1) четыре карточки «Начните отсюда» -> одна кнопка навигатора
    st=('<div style="display:flex;gap:10px;flex-direction:column;align-items:stretch;order:4">' if mobile else '<div style="display:flex;gap:14px"><div style="flex:1;min-width:0;background:#ffffff')
    i=s.find(st); assert i>0,'4cards'
    j=s.find('href="#steps',i); e=s.find('</a></div></div>',j)+len('</a></div></div>')
    blk=s[i:e]; href=re.search(r"href=\"([^\"]*navigator[^\"]*)\"",blk).group(1)
    one=f'<div style="display:flex;{"order:4;" if mobile else ""}"><a href="{href}" style="background:#c9a85c;color:#10285c;border:2px solid #8a6a24;box-shadow:0 4px 12px rgba(138,106,36,.35);padding:{"14px 22px" if mobile else "16px 32px"};border-radius:999px;font-weight:800;font-size:{"15" if mobile else "17"}px">{btn}</a></div>'
    s=s[:i]+one+s[e:]
    # 2) метка на шаге 1
    pat=re.compile(r'<span class="hand" style="(font-size:\d+px;line-height:1;color:#c9a85c)">1</span>')
    assert pat.search(s),'step1'
    s=pat.sub(lambda m:f'<div style="display:flex;align-items:baseline;gap:12px"><span class="hand" style="{m.group(1)}">1</span><span class="hand" style="font-size:24px;color:#5c1a28">{lab}</span></div>',s,1)
    # 3) шаг 6: бордовый, как плашка проверки на картах; название единое
    k=s.find('>6</span><h3'); assert k>0,'step6'
    a=s.rfind('<div style="background:#10285c;color:#ffffff;border-radius:24px;',0,k); assert a>0 and k-a<600
    h3=re.compile(r'(>6</span><h3[^>]*>)[^<]*(</h3>)')
    seg=s[a:k+400].replace('background:#10285c;color:#ffffff','background:#5c1a28;color:#ffffff',1).replace('rgba(16,40,92,0.35)','rgba(92,26,40,0.35)',1)
    seg=h3.sub(lambda m:m.group(1)+chk+m.group(2),seg,1)
    s=s[:a]+seg+s[k+400:]
    # 4) бордовая плашка «Не уверены…» -> светло-зелёная
    pb=re.compile(r'<div style="background:#5c1a28;color:#ffffff;border-radius:24px;(padding:(?:22px 30px|18px 18px)[^"]*)">(.*?)</a></div>',re.S)
    def g(m):
        body=m.group(2).replace('background:#c9a85c;color:#10285c;padding:14px 24px','background:#c9a85c;color:#10285c;border:2px solid #8a6a24;box-shadow:0 4px 12px rgba(138,106,36,.35);padding:12px 22px',1)
        return f'<div style="background:#e2f0e4;color:#10285c;border-radius:24px;{m.group(1)}">{body}</a></div>'
    assert pb.search(s),'bordo'
    return pb.sub(g,s,1)


# ---- пастельная палитра (19.12.2026): плитки шагов белые, яркие плашки мягче ----
def _each(s,pat,fn):
    out=[];pos=0
    for m in re.finditer(pat,s):
        i=m.start()
        if i<pos: continue
        tag=re.match(r'<(\w+)',m.group(0)).group(1)
        e=_blk_end(s,i,tag); out.append(s[pos:i]); out.append(fn(s[i:e])); pos=e
    out.append(s[pos:]); return ''.join(out)

def _plate(seg):
    m=re.match(r'<a href="[^"]*" style="([^"]*)">',seg)
    if not m or 'border-radius:24px' not in m.group(1) or 'min-width:0' not in m.group(1): return seg
    if not re.match(r'<span class="hand"',seg[m.end():m.end()+30]): return seg
    st=m.group(1)
    st=re.sub(r'background:[^;]+;','background:#ffffff;',st,1)
    st=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:#10285c',st,1)
    st=re.sub(r'box-shadow:[^;]+;?','',st)
    st=re.sub(r'dashed #[0-9a-fA-F]{6}','dashed #c9a85c',st)
    head='<a href="%s" style="%s">'%(re.match(r'<a href="([^"]*)"',seg).group(1),st)
    rest=seg[m.end():]
    rest=re.sub(r'(<span class="hand" style="[^"]*?)color:#[0-9a-fA-F]{6}',r'\1color:#c9a85c',rest,1)
    rest=re.sub(r'(<p style="[^"]*?)color:#[0-9a-fA-F]{6}',r'\1color:#4a5675',rest)
    rest=rest.replace('color:#2d4700">','color:#1b4388">')
    return head+rest


def _dplate(seg):
    m=re.match(r'<div style="([^"]*)">',seg)
    st=m.group(1)
    st=re.sub(r'background:[^;]+;','background:#ffffff;',st,1)
    st=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6}','color:#10285c',st,1)
    if not re.search(r'(?<![-a-z])color:',st): st='color:#10285c;'+st
    rest=seg[m.end():]
    rest=re.sub(r'(<span class="hand" style="[^"]*?)color:#[0-9a-fA-F]{6}',r'\1color:#c9a85c',rest,1)
    rest=re.sub(r'(<p style="[^"]*?)color:#[0-9a-fA-F]{6}',r'\1color:#4a5675',rest)
    rest=rest.replace('color:#2d4700">','color:#1b4388">')
    return '<div style="%s">%s'%(st,rest)


def _vplate(seg):
    m=re.match(r'<div style="([^"]*)">',seg)
    st=m.group(1)
    st=re.sub(r'background:[^;]+;','background:#ffffff;',st,1)
    st=re.sub(r'(?<![-a-z])color:#[0-9a-fA-F]{6};?','color:#10285c;',st,1)
    st=re.sub(r'box-shadow:[^;]+;?','',st)
    rest=seg[m.end():]
    rest=re.sub(r'(<span class="hand" style="[^"]*?)color:#[0-9a-fA-F]{6}',r'\1color:#c9a85c',rest,1)
    rest=re.sub(r'color:#(?:4d6a10|8a4a3a|6b3a0a|d8deec|e6e9f2|b9c4dc|f6dcd2|f3cfc2|ffe9d9)',r'color:#4a5675',rest)
    rest=rest.replace('color:#2d4700"','color:#1b4388"').replace('color:#ffffff;opacity','color:#4a5675;opacity')
    rest=rest.replace('background:#ffffff;color:#10285c;padding:10px 18px','background:#10285c;color:#ffffff;padding:10px 18px')
    return '<div style="%s">%s'%(st,rest)

def _redbar(seg):
    return ''  # плашка «за сутки» теперь выезжающая карточка (site.js)

MARK={'visa':('#2f8f5b','#2f7a4f'),'passport':('#1b4388','#1b4388'),'citizenship':('#7a2e3e','#7a2e3e'),'docs':('#b8923c','#8a6a24')}
def grey(s):
    # разделы: единый светло-серый фон, раздел отличает тонкая цветная полоса сверху
    for k,(c,tc) in MARK.items():
        for suf in ('','-m'):
            s=re.sub(r'(<div id="%s%s" style=")background:#[0-9a-fA-F]{6};'%(k,suf),lambda m:m.group(1)+'background:#eef1f7;border-top:6px solid %s;'%c,s)
    # плитки первого экрана
    tiles={'/visa/':'visa','#passport':'passport','#citizenship':'citizenship','#docs':'docs'}
    def tile(m):
        seg=m.group(0); href=m.group(1)
        key='visa' if href.endswith('/visa/') else href.lstrip('#').replace('-m','')
        c,tc=MARK[key]
        seg=re.sub(r'^(<a href="[^"]*" style=")background:#[0-9a-fA-F]{6};color:#[0-9a-fA-F]{6};',lambda q:q.group(1)+'background:#eef1f7;color:#10285c;border-top:6px solid %s;'%c,seg,1)
        seg=re.sub(r'(class="hand" style="[^"]*?)color:#[0-9a-fA-F]{6}',lambda q:q.group(1)+'color:'+tc,seg)
        return seg
    s=re.sub(r'<a href="([^"#]*?/visa/|#passport|#citizenship|#docs)(?:-m)?" style="background:#[0-9a-fA-F]{6};color:#[0-9a-fA-F]{6};[^"]*">.*?</a>',tile,s,flags=re.S)
    s=s.replace('background:#ead2d6;color:#5c1a28;border-radius:24px','background:#ffffff;border:1.5px solid #d8deec;color:#5c1a28;border-radius:24px')
    s=re.sub(r'background:#(?:b8e8c4|d8ee82);border-radius:(40|26)px',lambda m:'background:#eef1f7;border-top:6px solid #2f8f5b;border-radius:%spx'%m.group(1),s)
    s=s.replace('background:#d8ee82;color:#2d4700;border-radius:24px','background:#ffffff;color:#10285c;border:1.5px solid #d8deec;border-radius:24px')
    s=s.replace('background:#f3dfa4;border-radius:26px','background:#eef1f7;border-radius:26px')
    # разбор, соцсети, отзывы
    s=s.replace('background:#e3d6f7;color:#3a1f6e;border-radius:40px','background:#eef1f7;color:#10285c;border-radius:40px')
    s=s.replace('color:#6a3fb0','color:#8a6a24').replace('color:#3a1f6e','color:#4a5675')
    s=s.replace('background:#f3dfa4;border-radius:40px','background:#eef1f7;border-radius:40px')
    s=s.replace('background:#bfe3f7;border-radius:40px','background:#eef1f7;border-radius:40px')
    s=s.replace('color:#0d3a56','color:#8a6a24')
    s=s.replace('<span class="hand" style="font-size:30px;color:#5c1a28">будьте в курсе','<span class="hand" style="font-size:30px;color:#8a6a24">будьте в курсе')
    # личная консультация и «Написать консулу»: строгий синий вместо зелёного
    s=s.replace('#1f4a3a','#163670').replace('#d3ece0','#c9d3ea').replace('#0f6b6b','#1b4388').replace('rgba(15,107,107','rgba(27,67,136')
    return s

def soften(s):
    # плитки шагов — только внутри трёх разделов
    def sect(blk):
        return re.sub(r'<a href="[^"]*" style="[^"]*">.*?</a>',lambda m:_plate(m.group(0)) if 'class="hand"' in m.group(0)[:520] else m.group(0),blk,flags=re.S)
    s=_each(s,r'<div id="(?:visa|visa-m|passport|passport-m|citizenship|citizenship-m|docs|docs-m)"[^>]*>',sect)
    s=_each(s,r'<div id="(?:passport|passport-m|citizenship|citizenship-m)"[^>]*>',lambda blk:_each(blk,r'<div style="[^"]*min-width:0;background:[^"]*dashed[^"]*">',_dplate))
    def freepills(seg):
        seg=seg.replace('flex:0 0 100%;','flex:1 1 auto;',1).replace('font-size:24px','font-size:21px',1)
        seg=seg.replace('background:#d8ee82;color:#2d4700;border:1.5px solid #b9d04d;padding:12px 20px;border-radius:999px;font-weight:800;font-size:14px','background:#ffffff;color:#10285c;border:1.5px solid #d8deec;padding:8px 14px;border-radius:999px;font-weight:800;font-size:12px;flex:0 0 auto')
        return seg
    s=_each(s,r'<div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center"><span class="hand" style="flex:0 0 100%',freepills)
    s=_each(s,r'<div style="background:[^"]*border-radius:24px;padding:24px;display:flex;flex-direction:column;gap:10px[^"]*"><span class="hand" style="font-size:54px',_vplate)
    s=s.replace('<a href="#passport-m" style="background:#1b4388;color:#ffffff;','<a href="#passport-m" style="background:#f6c9cd;color:#6e1620;').replace('<a href="#docs-m" style="background:#c9a85c;color:#10285c;','<a href="#docs-m" style="background:#d4c0f5;color:#36226b;')
    s=re.sub(r'(<a href="#passport-m"[^>]*>\\s*<span class="hand" style="[^"]*?)color:#c9a85c',r'\\1color:#6e1620',s)
    s=s.replace('<a href="#citizenship-m" style="background:#5c1a28;color:#ffffff;','<a href="#citizenship-m" style="background:#ead2d6;color:#5c1a28;')
    s=re.sub(r'(<a href="#citizenship-m"[^>]*>\\s*<span class="hand" style="[^"]*?)color:\\s*#c9a85c',r'\\1color:#5c1a28',s)
    s=re.sub(r'(<a href="#docs-m"[^>]*>\\s*<span class="hand" style="[^"]*?)color:#5c1a28',r'\\1color:#36226b',s)
    s=_each(s,r'<div style="background:#e0283f;color:#ffffff[^"]*">',_redbar)
    # плитки направлений в первом экране
    s=s.replace('<a href="#passport" style="background:#b02a37;color:#ffffff;','<a href="#passport" style="background:#f6c9cd;color:#6e1620;')
    s=re.sub(r'(<a href="#passport"[^>]*>\s*<span class="hand" style="[^"]*?)color:#ffd98a',r'\1color:#6e1620',s)
    s=s.replace('<a href="#citizenship" style="background:#5c1a28;color:#ffffff;','<a href="#citizenship" style="background:#ead2d6;color:#5c1a28;')
    s=re.sub(r'(<a href="#citizenship"[^>]*>\s*<span class="hand" style="[^"]*?)color:\s*#c9a85c',r'\1color:#5c1a28',s)
    # бордовая плашка «Сообщим, когда выйдет»
    def bordo(seg):
        if 'Сообщ' not in seg and 'notify' not in seg.lower(): return seg
        return seg.replace('background:#5c1a28;color:#ffffff','background:#ead2d6;color:#5c1a28',1)
    s=_each(s,r'<div style="background:#5c1a28;color:#ffffff;border-radius:24px;[^"]*">',bordo)
    # «Разбор Вашей ситуации» и «Личная консультация»
    def razbor(seg):
        seg=seg.replace('background:#b5287f;color:#ffffff','background:#e3d6f7;color:#3a1f6e',1)
        seg=re.sub(r'(class="hand" style="[^"]*?)color:#ffd1ea',r'\1color:#6a3fb0',seg)
        return seg.replace('color:#fbe3f1','color:#3a1f6e')
    s=_each(s,r'<div style="[^"]*background:#b5287f[^"]*">',razbor)
    s=grey(s)
    return s

def build(page,l):
    global PAGE
    PAGE=page
    suf={'ru':'','en':'En','ar':'Ar'}[l]
    dn='Main9' if page=='main' else 'Visa10'; mn='Mobile9' if page=='main' else 'MobileVisa'
    d=open(f'{SRC}/{dn}{suf}.html',encoding='utf-8').read(); m=open(f'{SRC}/{mn}{suf}.html',encoding='utf-8').read()
    hd=helm(d)
    title=re.search(r'<title>(.*?)</title>',d).group(1)
    bd=body(d).replace('<a href="#visa"',f'<a href="{vp(l)}"',1) if page=='main' else body(d)
    bm=body(m).replace('<a href="#visa"',f'<a href="{vp(l)}"',1) if page=='main' else body(m)
    D=blobs(langlinks(bd,l)); M=blobs(langlinks(suffix_ids(bm,'-m'),l))
    D=svc_links(D,page); M=svc_links(M,page)
    if page=='visa': D=visa_fix(D,l,False); M=visa_fix(M,l,True)
    D=polish(D); M=polish(M)
    if page=='visa':
        lg=re.compile(r'<a href="https://t\.me/consulembassy" target="_blank" rel="noopener" (style="position:absolute;(left|right):\d+px;top:\d+px;width:\d+px;height:\d+px;z-index:3;display:block[^"]*")>')
        D=lg.sub(lambda m:f'<a href="{lp(l)}" title="{NAVT[l][0]}" {m.group(1)}>',D,1); M=lg.sub(lambda m:f'<a href="{lp(l)}" title="{NAVT[l][0]}" {m.group(1)}>',M,1)
        # меню рядом с логотипом в шапке; «Написать консулу» сдвигается к переключателю языков
        side='right' if l=='ar' else 'left'; opp='left' if l=='ar' else 'right'
        links=''.join(f'<a href="{h}">{t}</a>' for h,t in zip(navpaths(l),NAVT[l]))
        nav=f'<nav class="vnav" style="position:absolute;{side}:104px;top:28px;height:56px;z-index:3;display:flex;align-items:center;gap:6px 18px">{links}</nav>'
        pat=re.compile(r'(<div style="position: absolute; )(?:right|left): 811px; top: 28px(; display: flex; gap: 14px; align-items: center; z-index: 3">)')
        assert pat.search(D)
        D=pat.sub(lambda m:nav+m.group(1)+f'{opp}: 32px; bottom: 32px'+m.group(2),D,1)
    # рабочая кнопка меню вместо пустого круга из макета (только на телефоне)
    M=re.sub(r'<div style="position:absolute;(right|left):181px;top:20px[^"]*">(?:<span[^>]*></span>){3}</div>','<!--burger-->',M,count=1)
    burger=menu_html(l,page)
    M=M.replace('<!--burger-->',f'<div class="mn__pos" style="position:absolute;{"left" if l=="ar" else "right"}:181px;top:20px;z-index:4">{burger}</div>',1)
    names={'main':{'ru':'Консульские услуги онлайн для россиян за рубежом | Консул-бот','en':'Online consular services for Russians abroad | Consul-Bot','ar':'خدمات قنصلية عبر الإنترنت للروس في الخارج | قنصل-بوت'},
           'visa':{'ru':'Виза в Россию: путь по шагам | Консул-бот','en':'Russian visa: step by step | Consul-Bot','ar':'التأشيرة إلى روسيا خطوة بخطوة | قنصل-بوت'}}[page][l]
    path=('' if l=='ru' else f'/{l}')+('' if page=='main' else '/visa')
    robots='<meta name="robots" content="noindex,nofollow">' if PRE else ''
    alts='' if PRE else ''.join(f'<link rel="alternate" hreflang="{x}" href="https://consulembassy.ru{("" if x=="ru" else "/"+x)}{("" if page=="main" else "/visa")}/">' for x in LANGS)
    D=soften(D); M=soften(M)
    fonts=''.join(re.findall(r'<link href="https://fonts[^>]*>',hd))
    css=re.search(r'<style>(.*?)</style>',hd,re.S).group(1)
    dirn='rtl' if l=='ar' else 'ltr'
    html=f'''<!doctype html>
<html lang="{l}" dir="{dirn}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{names}</title>{robots}
{alts}<link rel="preconnect" href="https://fonts.googleapis.com">{fonts}<style>{css}</style><link rel="stylesheet" href="{PRE}/assets/site.css?v=2"></head><body>
<div class="dsk" data-w="1280">{D}</div><div class="mob" data-w="390">{M}</div>
<script src="{PRE}/assets/site.js?v=3"></script></body></html>'''
    od=OUT+PRE+path; os.makedirs(od,exist_ok=True); open(od+'/index.html','w',encoding='utf-8').write(html)
    return od
if os.path.exists(OUT): shutil.rmtree(OUT)
for p in ['main','visa']:
    for l in LANGS: print(build(p,l))
ad=OUT+PRE+'/assets'; os.makedirs(ad+'/img',exist_ok=True)
for f in os.listdir('img'): shutil.copy('img/'+f,ad+'/img/'+f)
shutil.copy('site.css',ad+'/site.css'); shutil.copy('site.js',ad+'/site.js')
_sj=open('site.js',encoding='utf-8').read(); _bar=_sj[_sj.find('/* Плашка «мы только запускаемся»'):]
import os as _os
for _p in (ad+'/../blog/site.js',):
    if _os.path.exists(_p):
        _t=open(_p,encoding='utf-8').read()
        if 'ce_launch_bar_v1' not in _t: open(_p,'a',encoding='utf-8').write('\n'+_bar)
