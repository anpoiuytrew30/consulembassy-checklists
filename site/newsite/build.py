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
        if 'border-radius:40px' in seg[:160]:
            seg=seg.replace('<h2 style="','<h2 style="color:#ffffff;',1).replace('color:#5c1a28','color:#e8c987')
        seg=seg.replace('color:#10285c','color:#ffffff').replace('color:#4a5675','color:#d8deec')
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
        return seg.replace('background:#eef1f7','background:#e2f0e4',1) if re.search(r'чек-лист|[Cc]hecklist|قوائم التحقق',s[m.end():m.end()+500]) else seg
    return re.sub(r'<div style="background:#eef1f7;border-radius:40px;[^"]*">',box,s)

def polish(s):
    s=tg_try(s); s=ask_green(s); s=route_blue(s); s=tg_label(s); s=cl_green(s)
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

def build(page,l):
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
