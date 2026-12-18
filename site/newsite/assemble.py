import os,shutil,subprocess,sys
R='/home/claude/anpoiuytrew30/consulembassy-checklists'
PRE='/new-home'; ROOT='/home/claude/newsite/all'; OUT=ROOT+PRE
shutil.rmtree(ROOT,ignore_errors=True); os.makedirs(OUT)
env=dict(os.environ,OUT=OUT,NEWPRE=PRE)
for g in ['build_site','build_cards','build_navigator','build_proverka','build_feedback']:
    r=subprocess.run([sys.executable,R+'/site/'+g+'.py'],env=env,capture_output=True,text=True,cwd=R+'/site'); print(g,r.stdout.strip()[-80:],r.stderr.strip()[-200:])
# PDF на пробной папке не нужны: ссылки ведут на живые файлы
shutil.rmtree(OUT+'/checklists/pdf',ignore_errors=True)
# главная и «Виза»
subprocess.run([sys.executable,'build.py',PRE],check=True,capture_output=True)
shutil.copytree('out'+PRE,OUT,dirs_exist_ok=True)
for f in ['pages.css','globe.svg']: shutil.copy(f,OUT+'/assets/'+f)
print('files',sum(len(f) for _,_,f in os.walk(OUT)))

# --- блог в новом виде кладём внутрь пробной папки и переводим ссылки на пробные страницы ---
import re
B=OUT+'/blog'; shutil.copytree(R+'/preview/newblog',B)
import json as _json
BL='/home/claude/blogx/blog'
SLUGMAP={}
for d in os.listdir(BL):
    p=f'{BL}/{d}/index.html'
    if os.path.isfile(p) and d not in('en','ar'):
        t=open(p,encoding='utf-8').read()
        for l in ('en','ar'):
            m=re.search(r'hreflang="%s" href="https://consulembassy.ru/blog/%s/([a-z0-9-]+)/"'%(l,l),t)
            if m: SLUGMAP[(l,d)]=m.group(1)
M13={'chego-konsul-ne-udostoverit':'what-a-consul-will-not-certify','doverennost-peredacha-v-rossiyu':'sending-a-power-of-attorney-to-russia','doverennost-v-konsulstve':'power-of-attorney-at-the-consulate','kak-ustroeno-konsulstvo-iznutri':'how-a-consulate-works-inside','konsulskiy-uchet-chem-ne-pomozhet':'consular-registration-what-it-wont-do','konsulskiy-uchet-kak-podat-pravilno':'consular-registration-how-to-apply','konsulskiy-uchet-vzglyad-iznutri':'consular-registration-inside-view','otkaz-v-prieme-dokumentov-na-zagranpasport':'passport-application-refused-what-to-do','pismo-v-konsulstvo-deti-za-rubezhom':'letter-to-consulate-children-abroad','rukoprikladchik-doverennost-v-konsulstve':'signatory-on-power-of-attorney-consulate','skolko-stoit-doverennost-v-konsulstve':'power-of-attorney-cost-at-consulate','svidetelstvo-na-vozvrashchenie':'certificate-of-return-lost-passport','zagranpasport-vzglyad-iznutri':'passport-expired-abroad-inside-view'}
for k,v in M13.items():
    for l in ('en','ar'): SLUGMAP.setdefault((l,k),v)
def fix(text,lang):
    def art(m):
        slug=m.group(1)
        if slug in('en','ar') or slug=='': return m.group(0)
        tgt=slug if lang=='ru' else SLUGMAP.get((lang,slug),slug)
        return '%s/blog/%s/%s.html'%(PRE,lang,tgt)
    text=re.sub(r'https://consulembassy\.ru/blog/([a-z0-9-]+)/',art,text)
    text=re.sub(r'(["\'=(])/(checklists|r|navigator|proverka|reviews|support)/(?!pdf/)',lambda m:m.group(1)+PRE+'/'+m.group(2)+'/',text)
    text=re.sub(r'https://consulembassy\.ru/(checklists|r|navigator|proverka|reviews|support)/(?!pdf/)',PRE+r'/\1/',text)
    text=re.sub(r'https://consulembassy\.ru/blog/(en|ar)/',PRE+r'/blog/\1/',text)
    text=text.replace('https://consulembassy.ru/blog/',PRE+'/blog/'+lang+'/').replace('href="/blog/"','href="%s/blog/%s/"'%(PRE,lang))
    text=text.replace('href="/#uslugi"','href="%s/"'%(PRE+('' if lang=='ru' else '/'+lang))).replace('href="/"','href="%s/%s"'%(PRE,'' if lang=='ru' else lang+'/'))
    text=re.sub(r'(<a href="'+PRE+r'/[^"]*") target="_blank" rel="noopener"',r'\1',text)   # внутренние ссылки открываются в той же вкладке: кнопка «Назад» работает
    return text
# --- единые шапка/подвал/плашки на страницах, кроме главной и «Визы» (17.12) ---
def extract_footer(lang):
    h=open(OUT+('' if lang=='ru' else '/'+lang)+'/index.html',encoding='utf-8').read(); d=h[:h.find('<div class="mob"')]
    mk='<div style="padding:0 8px 32px;display:flex;flex-direction:column;gap:20px;font-size:14px;color:#4a5675">'
    i=d.find(mk); assert i>=0
    depth=0
    for m in re.finditer(r'<div\b|</div>',d[i:]):
        depth+=1 if m.group(0)!='</div>' else -1
        if depth==0: return d[i:i+m.end()]
    raise SystemExit('footer not balanced')
FOOT={l:extract_footer(l) for l in ('ru','en','ar')}
NAVT={'ru':['Главная','Блог','Чек-листы','Какая виза нужна?','Маршрутные карты'],'en':['Home','Blog','Checklists','Which visa?','Route cards'],'ar':['الرئيسية','المدونة','قوائم التحقق','أي تأشيرة؟','بطاقات المسار']}
CTAT={'ru':'✍ Написать консулу','en':'✍ Write to the consul','ar':'✍ اكتب إلى القنصل'}
HELPQ={'ru':('С какими документами Вам помочь?','Нужна помощь'),'en':('Which documents do you need help with?','Need help'),'ar':('ما المستندات التي تحتاج إلى مساعدة فيها؟','أحتاج مساعدة')}
def navpaths(l):
    return [PRE+('/' if l=='ru' else f'/{l}/'),PRE+f'/blog/{l}/',PRE+('/checklists/' if l=='ru' else f'/checklists/{l}/'),PRE+('/navigator/' if l=='ru' else f'/navigator/{l}/'),PRE+('/r/cards/' if l=='ru' else f'/r/{l}/cards/')]
def standardize(t,lang):
    t=t.replace('new.css?v=2','new.css?v=3').replace('list.css?v=2','list.css?v=3')
    t=re.sub(r'<footer class="(?:np__foot|foot)">.*?</footer>','<footer class="sfoot">'+FOOT[lang]+'</footer>',t,count=1,flags=re.S)
    if '<nav class="nav">' in t:   # страницы блога
        def nv(m):
            logo=re.search(r'<img class="logo"[^>]*>',m.group(0)).group(0)
            P=navpaths(lang); T=NAVT[lang]
            its=''.join('<a href="%s"%s>%s</a>'%(P[i],' class="cur"' if i==1 else '',T[i]) for i in range(5))
            return '<nav class="nav"><a class="lg" href="%s">%s</a>%s<a class="navcta" href="https://t.me/Consul3_bot?start=consul">%s</a></nav>'%(P[0],logo,its,CTAT[lang])
        t=re.sub(r'<nav class="nav">.*?</nav>',nv,t,count=1,flags=re.S)
        def hp(m):
            q,b=HELPQ[lang]
            return '<a class="help help--g" href="%s"><div><b>%s</b><span>%s</span></div><span class="help__b">%s</span></a>'%(navpaths(lang)[0],q,m.group(2),b)
        t=re.sub(r'<div class="help[^"]*"><div><b>(.*?)</b><span>(.*?)</span></div><a href="[^"]*">(.*?)</a></div>',hp,t,count=1,flags=re.S)
    return t
BLOGCSS='''
/* 17.12: единый подвал, шапка и плашки-ссылки в блоге */
.sfoot{margin-top:8px}.sfoot a{text-decoration:none}.sfoot a:hover{text-decoration:underline}
@media(max-width:760px){.sfoot [style*="repeat(3,1fr)"]{grid-template-columns:1fr!important}}
.nav a.lg{display:flex;text-decoration:none}
.nav a.navcta{background:#c9a85c;color:#10285c!important;border:2px solid #8a6a24;box-shadow:0 4px 12px rgba(0,0,0,.25);padding:8px 16px;border-radius:999px;font-weight:800;font-size:14px;text-decoration:none!important;white-space:nowrap}
a.help.help--g{display:flex;background:#e2f0e4;border:0;box-shadow:0 8px 24px rgba(16,40,92,.10);color:#10285c;text-decoration:none;padding:34px 40px;border-radius:30px;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap;cursor:pointer}
a.help.help--g b{font-size:28px;line-height:1.15;color:#10285c}
a.help.help--g div span{color:#4a5675;font-size:17px;line-height:1.5}
a.help.help--g .help__b{background:#c9a85c;color:#10285c;border:2px solid #8a6a24;box-shadow:0 4px 12px rgba(138,106,36,.35);padding:15px 30px;border-radius:999px;font-weight:800;font-size:17px;white-space:nowrap}
.dc,.t1,.t2,.tg{position:relative}.t2>a{position:static}
.dc a::after,.t1 a::after,.t2 a::after,.tg .tgb::after{content:"";position:absolute;inset:0;border-radius:inherit}
'''
for _c in ('new.css','list.css'):
    open(B+'/'+_c,'a',encoding='utf-8').write(BLOGCSS)
for dp,_,fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); t=open(p,encoding='utf-8').read()
        m=re.search(r'<html[^>]*lang="(ru|en|ar)"',t); lang=m.group(1) if m else 'ru'
        t=standardize(t,lang)
        if '/blog/' in p.replace(OUT,'') or p.startswith(OUT+'/index') or True:
            n=fix(t,lang)
            if n!=t: open(p,'w',encoding='utf-8').write(n)
# проверка внутренних ссылок
bad=set(); tot=0
for dp,_,fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.html'): continue
        t=open(os.path.join(dp,f),encoding='utf-8').read()
        for h in re.findall(r'(?:href|src)="([^"#?]+)',t):
            if h.startswith(PRE+'/'):
                tot+=1; q=ROOT+h.split('?')[0]
                if q.endswith('/'): q+='index.html'
                if not os.path.exists(q): bad.add(h)
print('внутренних ссылок',tot,'битых',len(bad),sorted(bad)[:25])

# --- скрины карт на страницах магазина карт ---
COVER={'ru':{'turisticheskaya-viza':'2b7c6207','viza-rodstvenniku':'75e04e4a','delovaya-viza':'88794972','turisticheskaya-viza-13-stran':'b6f6627e','rabochaya-viza':'cec055fb','chastnaya-viza':'f72c6bca'},
 'en':{'viza-rodstvenniku':'0f21c577','chastnaya-viza':'3578770f','turisticheskaya-viza-13-stran':'59680ad1','turisticheskaya-viza':'92473e59','delovaya-viza':'b0113238','rabochaya-viza':'c9854138'},
 'ar':{'chastnaya-viza':'4036bcc8','viza-rodstvenniku':'4450eacc','delovaya-viza':'6783f7c5','turisticheskaya-viza-13-stran':'7d334950','turisticheskaya-viza':'acebbaa6','rabochaya-viza':'c68b1273'}}
import shutil as _sh
for _s in ('uchebnaya-viza','gumanitarnaya-viza','perenos-vizy','obrazcy-dokumentov'):
    for _l in ('ru','en','ar'):
        _n='cover_%s_%s.jpg'%(_s,_l); _sh.copy('/home/claude/newsite/covers/cover_%s_%s-01.jpg'%(_s,_l),OUT+'/assets/img/'+_n)
        COVER[_l][_s]=_n
INSIDE={'ru':['8deb7db3','b9cd3a9f','10fac805'],'en':['fdff4158','4ff70df2','ea1d1cb5'],'ar':['ef0c8bf4','2e5dcf5b','cc93ca78']}
ALT={'ru':('Обложка маршрутной карты','Страница карты'),'en':('Route card cover','Route card page'),'ar':('غلاف بطاقة المسار','صفحة من البطاقة')}
FULL={}
for _p in os.listdir(OUT+'/assets/img'):
    FULL[_p[:8]]=_p; FULL[_p]=_p
cnt=0
for lang in ('ru','en','ar'):
    for slug,cv in COVER[lang].items():
        f=OUT+('/r/%s/'%slug if lang=='ru' else '/r/%s/%s/'%(lang,slug))+'index.html'
        if not os.path.exists(f): print('NOCARD',f); continue
        t=open(f,encoding='utf-8').read()
        mark='<div class="cl-box" id="cx-buy">'
        if mark not in t or 'mapshots' in t: continue
        im=lambda k,a:'<img src="%s/assets/img/%s" alt="%s" loading="lazy">'%(PRE,FULL[k],a)
        d,st,er=INSIDE[lang]
        vis=('<div class="buy__vis"><div class="buyvis"><img class="buyvis__c" src="%s/assets/img/%s" alt="%s">'
             '<img class="buyvis__p p1" src="%s/assets/img/%s" alt="%s"><img class="buyvis__p p3" src="%s/assets/img/%s" alt="%s"><img class="buyvis__p p2" src="%s/assets/img/%s" alt="%s"></div></div>\n        ')%(
             PRE,FULL[cv],ALT[lang][0],PRE,FULL[st],ALT[lang][1],PRE,FULL[er],ALT[lang][1],PRE,FULL[d],ALT[lang][1])
        i=t.index(mark); j=t.index('</div>\n        <h2>',i)
        t=t[:i]+'<div class="buy">'+vis+mark+t[i+len(mark):j]+'</div></div>'+t[j+6:]
        open(f,'w',encoding='utf-8').write(t); cnt+=1
print('gallery pages',cnt)
# плашка «мы только запускаемся» и в blog/site.js (старая копия скрипта)
_sj=open('site.js',encoding='utf-8').read(); _bar=_sj[_sj.find('/* Плашка «мы только запускаемся»'):]
_p=OUT+'/blog/site.js'
if os.path.exists(_p) and 'ce_launch_bar_v1' not in open(_p,encoding='utf-8').read():
    open(_p,'a',encoding='utf-8').write('\n'+_bar)
# сброс кэша скрипта (nginx отдаёт .js на 30 дней)
import re as _re
for _r,_d,_fs in os.walk(OUT):
    for _f in _fs:
        if _f.endswith('.html'):
            _q=os.path.join(_r,_f); _t=open(_q,encoding='utf-8').read()
            _n=_re.sub(r'site\.js\?v=\d+','site.js?v=20261218',_t)
            if _n!=_t: open(_q,'w',encoding='utf-8').write(_n)
