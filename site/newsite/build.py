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
    for it in M['items']:
        href=it[1]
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
def build(page,l):
    suf={'ru':'','en':'En','ar':'Ar'}[l]
    dn='Main9' if page=='main' else 'Visa10'; mn='Mobile9' if page=='main' else 'MobileVisa'
    d=open(f'{SRC}/{dn}{suf}.html',encoding='utf-8').read(); m=open(f'{SRC}/{mn}{suf}.html',encoding='utf-8').read()
    hd=helm(d)
    title=re.search(r'<title>(.*?)</title>',d).group(1)
    bd=body(d).replace('<a href="#visa"',f'<a href="{vp(l)}"',1) if page=='main' else body(d)
    bm=body(m).replace('<a href="#visa"',f'<a href="{vp(l)}"',1) if page=='main' else body(m)
    D=blobs(langlinks(bd,l)); M=blobs(langlinks(suffix_ids(bm,'-m'),l))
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
{alts}<link rel="preconnect" href="https://fonts.googleapis.com">{fonts}<style>{css}</style><link rel="stylesheet" href="{PRE}/assets/site.css?v=1"></head><body>
<div class="dsk" data-w="1280">{D}</div><div class="mob" data-w="390">{M}</div>
<script src="{PRE}/assets/site.js?v=2"></script></body></html>'''
    od=OUT+PRE+path; os.makedirs(od,exist_ok=True); open(od+'/index.html','w',encoding='utf-8').write(html)
    return od
if os.path.exists(OUT): shutil.rmtree(OUT)
for p in ['main','visa']:
    for l in LANGS: print(build(p,l))
ad=OUT+PRE+'/assets'; os.makedirs(ad+'/img',exist_ok=True)
for f in os.listdir('img'): shutil.copy('img/'+f,ad+'/img/'+f)
shutil.copy('site.css',ad+'/site.css'); shutil.copy('site.js',ad+'/site.js')
