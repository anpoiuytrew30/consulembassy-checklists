import os,shutil,subprocess,sys
R='/home/claude/anpoiuytrew30/consulembassy-checklists'
PRE=''; ROOT='/home/claude/newsite/live'; OUT=ROOT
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
# ссылки на старые адреса статей /blog/(en|ar)/slug/ -> новые страницы .html
for dp,_,fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); t=open(p,encoding='utf-8').read()
        n=re.sub(r'(href=")'+re.escape(PRE)+r'/blog/(en|ar)/([a-z0-9-]+)/(?=")',lambda m:m.group(1)+PRE+'/blog/'+m.group(2)+'/'+m.group(3)+'.html',t)
        n=re.sub(r'(href=")'+re.escape(PRE)+r'/blog/(?!en/|ar/|ru/)([a-z0-9-]+)/(?=")',lambda m:m.group(1)+PRE+'/blog/ru/'+m.group(2)+'.html',n)
        if n!=t: open(p,'w',encoding='utf-8').write(n)
# --- язык сохраняется по всему сайту; подвал и флаги (18.12.2026) ---
import posixpath as _pp, glob as _g2
_ALLS=set(os.path.relpath(f,OUT).replace(os.sep,'/') for f in _g2.glob(OUT+'/**/*.html',recursive=True))
def _plang(p):
    if p.startswith(('en/','ar/')): return p[:2]
    m=re.match(r'(?:blog|checklists|navigator|proverka|reviews|support|r|cards)/(en|ar|ru)/',p)
    return m.group(1) if m else 'ru'
def _exists(rel):
    if rel=='' or rel.endswith('/'): return rel+'index.html' in _ALLS
    return rel in _ALLS or rel+'/index.html' in _ALLS
def _cands(rel,L):
    segs=[x for x in rel.split('/') if x!='']
    tail='/' if (rel=='' or rel.endswith('/')) else ''
    out=[]
    if segs and segs[0]=='blog' and len(segs)>1 and segs[1]=='ru': out.append('/'.join(['blog',L]+segs[2:])+tail)
    out.append('/'.join([L]+segs)+tail)
    if segs: out.append('/'.join([segs[0],L]+segs[1:])+tail)
    return out
def _fix_links(page,t,L):
    d=_pp.dirname(page)
    def tag(m):
        a=m.group(0)
        if 'hreflang' in a: return a
        h=re.search(r'href="([^"]+)"',a)
        if not h: return a
        h=h.group(1)
        if h.startswith(('http','//','mailto','tel','#','javascript','data:')): return a
        base=re.split(r'[#?]',h)[0]; suf=h[len(base):]
        if h.startswith('/'):
            if PRE and not (base+'/').startswith(PRE+'/'): return a
            rel=base[len(PRE):].lstrip('/')
            if base.endswith('/') and rel and not rel.endswith('/'): rel+='/'
        else:
            if not base: return a
            rel=_pp.normpath(_pp.join(d,base))
            if rel=='.': rel=''
            elif base.endswith('/'): rel+='/'
        if rel.startswith(('assets/','checklists/pdf')) or _plang(rel)!='ru' or not _exists(rel): return a
        for c in _cands(rel,L):
            if c!=rel and _plang(c)==L and _exists(c):
                return a.replace('href="'+h+'"','href="'+PRE+'/'+c+suf+'"',1)
        return a
    parts=re.split(r'(<div class="lang">.*?</div>)',t,flags=re.S)
    for i in range(0,len(parts),2):
        parts[i]=re.sub(r'<a [^>]*>',tag,parts[i])
    return ''.join(parts)
_nfix=0
for _p in sorted(_ALLS):
    _f=OUT+'/'+_p; _t=open(_f,encoding='utf-8').read(); _o=_t; _L=_plang(_p)
    # подвал: колонка соцсетей видна везде, строка реквизитов мелким серым как на «Визе»
    _t=_t.replace('display:none;flex-direction:column;gap:10px;grid-column:1 / -1"><span style="','display:grid;grid-template-columns:1fr 1fr;gap:2px 14px;grid-column:1 / -1"><span style="grid-column:1 / -1;')
    _t=_t.replace('display:flex;flex-direction:column;gap:10px;grid-column:1 / -1"><span style="','display:grid;grid-template-columns:1fr 1fr;gap:2px 14px;grid-column:1 / -1"><span style="grid-column:1 / -1;')
    # цены по центру в карточках мобильной раскладки (карточки с центрированным текстом)
    _k=_t.find('class="mob"')
    if _k>0:
        _t=_t[:_k]+re.sub(r'(</p>)<span style="margin-top:auto;align-self:flex-start;',r'\1<span style="margin-top:auto;align-self:center;',_t[_k:])
    _t=_t.replace('<span>© Consulembassy.','<span style="font-size:10px;line-height:1.4;color:#8d97b2">© Consulembassy.')
    if PRE:  # ссылки на готовые страницы без приставки пробной папки
        _t=re.sub(r'href="/((?:cards|blog)/[^"#?]*)"',lambda m:('href="'+PRE+'/'+m.group(1)+'"') if _exists(m.group(1)) else m.group(0),_t)
    # переключатель языка на «Визе» ведёт на «Визу» нужного языка
    if _p in ('visa/index.html','en/visa/index.html','ar/visa/index.html'):
        _t=re.sub(r'<a href="[^"]*" hreflang="(ru|en|ar)"',lambda m:'<a href="'+PRE+('/' if m.group(1)=='ru' else '/'+m.group(1)+'/')+'visa/" hreflang="'+m.group(1)+'"',_t)
    # флаги в арабской версии: бегущая строка не должна уезжать (направление ltr и у обёртки)
    if _L=='ar':
        _t=_t.replace('direction:ltr;flex:1;min-width:0;overflow:hidden;','flex:1;min-width:0;overflow:hidden;')
        _t=re.sub(r'overflow:hidden;-webkit-mask-image:linear-gradient\(to left,transparent 0,#000 4%,#000 96%,transparent 100%\);mask-image:linear-gradient\(to left,transparent 0,#000 4%,#000 96%,transparent 100%\)','direction:ltr;overflow:hidden;-webkit-mask-image:linear-gradient(to right,transparent 0,#000 4%,#000 96%,transparent 100%);mask-image:linear-gradient(to right,transparent 0,#000 4%,#000 96%,transparent 100%)',_t)
    if _L in ('en','ar'): _t=_fix_links(_p,_t,_L)
    if _t!=_o: open(_f,'w',encoding='utf-8').write(_t); _nfix+=1
print('ЯЗЫК_ИСПРАВЛЕНО страниц',_nfix)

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
            _n=_re.sub(r'site\.js\?v=\d+','site.js?v=20261219',_t)
            if _n!=_t: open(_q,'w',encoding='utf-8').write(_n)
# блог: цвета тем по единой палитре, кнопка «Написать консулу» морская
def _blogpal():
    G={'visa':('#c9a85c','#10285c','#3a3a2a','#10285c','#eef1f7','#10285c','#4a5675','#2f7a4f'),
       'pass':('#5c1a28','#ffffff','#e8d5da','#c9a85c','#eef1f7','#10285c','#4a5675','#1b4388'),
       'poa':('#1b4388','#ffffff','#c9d3ea','#c9a85c','#eef1f7','#10285c','#4a5675','#8a6a24'),
       'reg':('#1f5f5b','#ffffff','#cfe5e2','#c9a85c','#eef1f7','#10285c','#4a5675','#2f7f86'),
       'cit':('#4b3f72','#ffffff','#ddd7ee','#c9a85c','#eef1f7','#10285c','#4a5675','#7a2e3e'),
       'cons':('#10285c','#ffffff','#c9d3ea','#c9a85c','#eef1f7','#10285c','#4a5675','#4a5675')}
    for lg in ('ru','en','ar'):
        f=OUT+'/blog/%s/index.html'%lg
        if not os.path.exists(f): continue
        t=open(f,encoding='utf-8').read()
        def card(m):
            c=m.group(0); g=m.group(1)
            if g not in G: return c
            ob,ot,om,oa,nb,nt,nm,na=G[g]
            c=c.replace('background:%s;color:%s;--mu:%s;--ac:%s'%(ob,ot,om,oa),'background:%s;color:%s;--mu:%s;--ac:%s;border-top:6px solid %s'%(nb,nt,nm,na,na),1)
            c=c.replace('style="color:%s"'%om,'style="color:%s"'%nm)
            c=c.replace('stroke="%s"'%ot,'stroke="%s"'%nt).replace('fill="%s"'%ot,'fill="%s"'%nt)
            c=c.replace('border-color:%s'%oa,'border-color:%s'%na)
            return c
        t=re.sub(r'<a class="card[^"]*"[^>]*data-g="([a-z]+)"[^>]*>.*?</a>',card,t,flags=re.S)
        def chip(m):
            c=m.group(0); g=m.group(1)
            if g not in G: return c
            ob,ot,om,oa,nb,nt,nm,na=G[g]
            c=re.sub(r'style="background:#[0-9a-f]{6};color:#[0-9a-f]{3,6}"','style="background:%s;color:%s;border:1.5px solid #d8deec;border-bottom:3px solid %s"'%(nb,na,na),c,1)
            return c.replace('stroke="%s"'%ot,'stroke="%s"'%na)
        t=re.sub(r'<button type="button" class="chip[^"]*" data-g="([a-z]+)".*?</button>',chip,t,flags=re.S)
        open(f,'w',encoding='utf-8').write(t)
    for css in ('list.css','new.css'):
        q=OUT+'/blog/'+css
        if os.path.exists(q):
            x=open(q,encoding='utf-8').read()
            x=re.sub(r'\.navcta\{[^}]*\}','.navcta{background:#0f6b6b;color:#fff!important;border:2px solid #fff;box-shadow:0 4px 12px rgba(0,0,0,.25);padding:8px 16px;border-radius:999px;font-weight:800;font-size:14px;text-decoration:none!important;white-space:nowrap}',x)
            x+='\n.chip{opacity:.88}.chip.on{opacity:1}\n.help,.help--g{background:#0f6b6b!important;color:#fff!important;box-shadow:0 10px 26px rgba(15,107,107,.3)!important}.help *{color:#fff!important}.help__b{background:#fff!important;color:#0f4a4a!important;border:2px solid #fff!important;box-shadow:none!important}\n'
            open(q,'w',encoding='utf-8').write(x)
_blogpal()

_nc=OUT+'/blog/new.css'
if os.path.exists(_nc) and 'статья: цвета услуг' not in open(_nc,encoding='utf-8').read():
    open(_nc,'a',encoding='utf-8').write('\n/* статья: цвета услуг по единой палитре (18.12.2026) */\n.sd--f,.dc--n{background:#d8ee82!important;border:1.5px solid #b9d04d!important;color:#2d4700!important}\n.sd--f .sd__i{background:#bcd850!important;color:#2d4700!important}\n.sd--f em{color:#4a6a00!important}\n.dc--n .dc__f{border-top-color:#8fa82a!important}\n.dc--n .dc__f a{background:#2d4700!important;color:#fff!important}\n.sd--p,.dc--w{background:linear-gradient(135deg,#163670,#1b4388)!important;color:#fff!important}\n.sd--p .sd__i{background:#fff!important;color:#10285c!important}\n.sd--p em{color:#cfe0ff!important}\n.dc--w .dc__f{border-top-color:#fff!important}\n.dc--w .dc__f a{background:#fff!important;color:#10285c!important}\n.t1{background:#b5287f!important;color:#fff!important}\n.t1 i{color:#ffd9ef!important}\n.t1 span{color:#ffe6f4!important}\n.t1 a{background:#fff!important;color:#7a1a57!important;border:0!important;box-shadow:none!important}\n.t2{background:#163670!important;color:#fff!important}\n.t2 i{color:#ffd98a!important}\n.t2 span{color:#c9d3ea!important}\n.t2 a{background:#fff!important;color:#163670!important}\n')


# блог: кнопка «Написать консулу» внизу справа, читаемый заголовок, содержание и карточки над статьёй (18.12.2026)
_bcss2="""
/* блог: шапка и верх статьи */
.hero{padding-bottom:84px}
.hero .nav{position:static!important;padding-inline-end:150px}
.hero .nav a.navcta{position:absolute;inset-inline-end:24px;bottom:22px;z-index:4}
.hero .lang{z-index:5!important}
@media(min-width:701px){.hero h1{max-width:66%}.hero__c{width:340px;-webkit-mask-image:linear-gradient(to left,#000 40%,transparent 100%);mask-image:linear-gradient(to left,#000 40%,transparent 100%)}[dir=rtl] .hero__c{-webkit-mask-image:linear-gradient(to right,#000 40%,transparent 100%);mask-image:linear-gradient(to right,#000 40%,transparent 100%)}}
@media(max-width:700px){.hero{padding-bottom:78px}.hero .nav{padding-inline-end:118px}}
.row{flex-direction:column!important}
.side{order:-1;width:100%!important;position:static!important;display:grid;grid-template-columns:1.3fr 1fr;gap:14px 16px;align-items:stretch}
.side .toc{grid-row:1 / span 2}
.side .toc:only-child{grid-column:1 / -1}
.side .sd{align-self:stretch}
@media(max-width:700px){.side{grid-template-columns:1fr}.side .toc{grid-row:auto}}
"""
if os.path.exists(_nc) and '/* блог: шапка и верх статьи */' not in open(_nc,encoding='utf-8').read():
    open(_nc,'a',encoding='utf-8').write(_bcss2)


# главная и «Виза» (мобильная раскладка): меню рядом с эмблемой, «Написать консулу» справа под переключателем языка
import glob as _g
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    if 'class="mn__pos"' not in _t: continue
    _o=_t
    _t=_t.replace('class="mn__pos" style="position:absolute;right:181px;top:20px','class="mn__pos" style="position:absolute;left:76px;top:20px')
    _t=_t.replace('class="mn__pos" style="position:absolute;left:181px;top:20px','class="mn__pos" style="position:absolute;right:76px;top:20px')
    _t=_t.replace('position:absolute;top:80px;display:flex;gap:14px;align-items:center;z-index:3;left:16px','position:absolute;top:70px;display:flex;gap:14px;align-items:center;z-index:3;right:14px')
    _t=_t.replace('position:absolute;top:80px;display:flex;gap:14px;align-items:center;z-index:3;right:16px','position:absolute;top:70px;display:flex;gap:14px;align-items:center;z-index:3;left:14px')
    if _t!=_o: open(_f,'w',encoding='utf-8').write(_t)


# мобильная раскладка: «Скоро», цены и кнопки в карточках по центру
import re as _re2
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    _i=_t.find('class="mob"')
    if _i<0: continue
    _h,_m=_t[:_i],_t[_i:]
    _o=_m
    _m=_m.replace('margin-top:auto;display:flex;align-items:center;gap:10px;flex-wrap:wrap','margin-top:auto;display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap')
    _m=_re2.sub(r'(<a [^>]*?)align-self:flex-start([^>]*>(?:✍ Написать консулу|Сообщить, когда выйдет|[^<]*?Notify me[^<]*|[^<]*?Write to the consul[^<]*))',r'\1align-self:center\2',_m)
    _m=_re2.sub(r'(<a [^>]*?)align-self:flex-start([^>]*>[^<]*(?:اكتبوا|أبلغ|أعلمو)[^<]*)',r'\1align-self:center\2',_m)
    if _m!=_o: open(_f,'w',encoding='utf-8').write(_h+_m)


# сброс кэша стилей блога
for _f in _g.glob(OUT+'/blog/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    _n=_t.replace('new.css?v=3','new.css?v=20261218b').replace('list.css?v=3','list.css?v=20261218b')
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)


# сброс кэша pages.css на всех страницах
import re as _re3
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    _n=_re3.sub(r'pages\.css\?v=[A-Za-z0-9]+','pages.css?v=20261218b',_t)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)


# 18.12 (23:00): блог — «Написать консулу» на уровне поиска / даты; главная — кнопка в одну строку с меню и языками
_bcss3="""
/* блог: кнопка на уровне поиска и даты */
@media(min-width:701px){
.hero{padding-bottom:44px}
.hero .nav a.navcta{bottom:42px;inset-inline-end:44px}
.hero.hero--blog{min-height:0!important;padding-bottom:44px!important}
.hero--blog .search{max-width:396px;height:52px;box-sizing:border-box;padding-top:0;padding-bottom:0}
.hero--blog .nav a.navcta{bottom:44px;height:52px;box-sizing:border-box;display:inline-flex;align-items:center;padding:0 26px;font-size:16px}
}
"""
if os.path.exists(_nc) and '/* блог: кнопка на уровне поиска и даты */' not in open(_nc,encoding='utf-8').read():
    open(_nc,'a',encoding='utf-8').write(_bcss3)

# блог: цвета как на главной, без плашки «С какими документами помочь», «Читайте также» на белом (19.12.2026)
_bcss4="""
/* блог: пастель как на главной */
.t1{background:#e3d6f7!important;color:#3a1f6e!important}.t1 i{color:#6a3fb0!important}.t1 span{color:#3a1f6e!important}.t1 a{background:#ffffff!important;color:#3a1f6e!important}
.help,.help--g{display:none!important}
.t1{background:#eef1f7!important;color:#10285c!important}.t1 i{color:#8a6a24!important}.t1 span{color:#4a5675!important}.t1 a{background:#1b4388!important;color:#fff!important}
.t2{background:#163670!important}
.sd--p,.dc--w,.t1{background:#eef1f7!important;border:1.5px solid #d8deec!important;border-top:6px solid #2f8f5b!important;color:#10285c!important;box-shadow:none!important}
.sd--p .sd__i{background:#dfe5f0!important;color:#2f7a4f!important}.sd--p em{color:#4a5675!important}
.dc--w .dc__f{border-top-color:#c8d0e0!important}.dc--w .dc__f a{background:#1b4388!important;color:#fff!important}
.dc--w .dc__l,.dc--w .dc__t,.dc--w .dc__s{color:#10285c!important}.dc--w .dc__s{opacity:.85}
.sd--f,.dc--n{background:#eef1f7!important;border:1.5px solid #d8deec!important;border-top:6px solid #2f8f5b!important;color:#10285c!important}.sd--f .sd__i{background:#dfe5f0!important;color:#2f7a4f!important}.sd--f em{color:#4a5675!important}.dc--n .dc__f{border-top-color:#c8d0e0!important}.dc--n .dc__f a{background:#1b4388!important;color:#fff!important}
.hero .back,.hero .topic,.hero .meta,.hero .meta *,.hero .pill{color:#10285c!important}.hero .topic{opacity:.8}
.rl{background:#ffffff!important;border:1.5px solid #d8deec!important}.rl b{color:#10285c!important}.rl span{color:#4a5675!important}
"""
if os.path.exists(_nc) and '/* блог: пастель как на главной */' not in open(_nc,encoding='utf-8').read():
    open(_nc,'a',encoding='utf-8').write(_bcss4)
_HERO={'#c9a85c':'#2f7a4f','#5c1a28':'#1b4388','#1b4388':'#8a6a24','#1f5f5b':'#2f7f86','#4b3f72':'#7a2e3e','#10285c':'#4a5675'}
for _lg in ('ru','en','ar'):
    for _f in _g.glob(OUT+'/blog/%s/*.html'%_lg):
        if _f.endswith('index.html'): continue
        _t=open(_f,encoding='utf-8').read(); _n=_t
        _n=re.sub(r'<a class="help[^"]*"[^>]*>.*?</a>\s*','',_n,flags=re.S)
        _n=re.sub(r'(<section class="hero" style=")background:(#[0-9a-fA-F]{6});color:#[0-9a-fA-F]{3,6}(")',lambda m:m.group(1)+'background:#eef1f7;color:#10285c;border-top:8px solid '+_HERO.get(m.group(2),'#4a5675')+m.group(3),_n,count=1)
        if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
import re as _re4
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    _i=_t.find('class="mob"')
    if _i<0 or 'class="mn__pos"' not in _t: continue
    _h,_m=_t[:_i],_t[_i:]; _o=_m
    # убрать эмблему в шапке (она есть в меню), меню в угол, кнопка в строку
    _m=_re4.sub(r'<a href="https://t\.me/consulembassy"[^>]*style="position:absolute;(?:left|right):16px;top:16px;width:48px;height:48px;[^"]*"><img[^>]*></a>','',_m,count=1)
    _m=_re4.sub(r'<a href="[^"]*" title="[^"]*" style="position:absolute;(?:left|right):16px;top:16px;width:48px;height:48px;[^"]*"><img[^>]*></a>','',_m,count=1)
    _m=_m.replace('class="mn__pos" style="position:absolute;left:76px;top:20px','class="mn__pos" style="position:absolute;left:14px;top:20px')
    _m=_m.replace('class="mn__pos" style="position:absolute;right:76px;top:20px','class="mn__pos" style="position:absolute;right:14px;top:20px')
    _m=_m.replace('position:absolute;top:70px;display:flex;gap:14px;align-items:center;z-index:3;right:14px','position:absolute;top:20px;display:flex;gap:14px;align-items:center;z-index:3;left:60px')
    _m=_m.replace('position:absolute;top:70px;display:flex;gap:14px;align-items:center;z-index:3;left:14px','position:absolute;top:20px;display:flex;gap:14px;align-items:center;z-index:3;right:60px')
    _m=_m.replace('padding:12px 20px;border-radius:999px;font-weight:800;font-size:15px;box-shadow:0 0 0 6px rgba(201,168,92,0.28),0 10px 28px rgba(0,0,0,0.35)','padding:11px 9px;height:40px;box-sizing:border-box;display:flex;align-items:center;border-radius:999px;font-weight:800;font-size:12.5px;white-space:nowrap;box-shadow:0 4px 14px rgba(0,0,0,0.3)')
    _m=_m.replace('width:157px;height:40px','width:130px;height:40px').replace('padding:8px 14px;border-radius:999px;font-size:15px','padding:8px 9px;border-radius:999px;font-size:14px')
    _m=_m.replace('padding:150px 18px 26px','padding:92px 18px 26px',1)
    if _m!=_o: open(_f,'w',encoding='utf-8').write(_h+_m)

# цена маршрутной карты в статьях блога: зелёная таблетка (18.12.2026)
import re as _re, glob as _gl
_pcss="""
/* статья: ценник */
.sd--p em.pr,.dc--w .dc__f b.pr{display:inline-block;background:#3fcf7a!important;color:#0a3b20!important;padding:3px 12px;border-radius:999px;font-weight:800;font-style:normal}
"""
if os.path.exists(_nc) and '/* статья: ценник */' not in open(_nc,encoding='utf-8').read():
    open(_nc,'a',encoding='utf-8').write(_pcss)
for _f in _gl.glob(OUT+'/blog/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read(); _o=_t
    _t=_re.sub(r'(<a class="sd sd--p"[^>]*>.*?<br>)<em>([^<]*\d{3}[^<]*)</em>',r'\1<em class="pr">\2</em>',_t,flags=_re.S)
    _t=_re.sub(r'(<div class="dc dc--w">.*?<span class="dc__f">)<b>([^<]*\d{3}[^<]*)</b>',r'\1<b class="pr">\2</b>',_t,flags=_re.S)
    if _t!=_o: open(_f,'w',encoding='utf-8').write(_t)


# версии стилей и скрипта — по содержимому файла (кэш браузера и nginx сбрасывается сам)
# пастельная палитра (19.12.2026): финальный проход по главной и «Визе» RU/EN/AR
_bsrc=open('build.py',encoding='utf-8').read()
exec(_bsrc[_bsrc.index('def _blk_end'):_bsrc.index('def route_blue')])
exec(_bsrc[_bsrc.index('# ---- пастельная палитра'):_bsrc.index('def build(page,l)')])
for _f in [OUT+'/index.html',OUT+'/visa/index.html']+[OUT+'/%s/%sindex.html'%(_l,_p) for _l in ('en','ar') for _p in ('','visa/')]:
    if os.path.exists(_f):
        _t=open(_f,encoding='utf-8').read(); _n=soften(_t)
        if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
_pcss="""
/* строгая гамма страниц (19.12.2026) */
.cl-item{background:#eef1f7!important;border-color:#d8deec!important;border-top:5px solid #2f8f5b!important}
.cl-dl{background:#eef1f7!important;color:#10285c!important;border-top:6px solid #2f8f5b;box-shadow:0 8px 24px rgba(16,40,92,.12)!important}
.cl-badge--ok.cl-pdf,.nv-pl--cl,.cl-box--free{background:#ffffff!important;border-color:#d8deec!important;color:#10285c!important}
.cl-item a.cl-name,.cl-item .cl-name{color:#10285c!important}
.cl-box--free h2,.cl-box--free p,.cl-box--free a{color:#10285c}
.cl-badge--ok:not(.cl-pdf){background:#1b4388!important;border-color:#1b4388!important;color:#fff!important}
.article:has(#fb-list){background:#eef1f7!important}
.btn--check,.cta--check{background:#7a2e3e!important;border-color:#7a2e3e!important;color:#fff!important;box-shadow:none!important}
"""
_pp=OUT+'/assets/pages.css'
if os.path.exists(_pp) and '/* строгая гамма страниц' not in open(_pp,encoding='utf-8').read():
    open(_pp,'a',encoding='utf-8').write(_pcss)
try:
    from PIL import Image as _Im
    _im=_Im.open(OUT+'/blog/assets/consul_plaque.jpg').convert('RGB').crop((130,0,750,620)).resize((220,220),_Im.LANCZOS)
    _im.save(OUT+'/assets/consul_avatar.jpg',quality=86)
except Exception as _e: print('AVATAR_FAIL',_e)
# премиальные блоки главной (19.12.2026)
import premium as _pm
for _l,_f in (('ru',OUT+'/index.html'),('en',OUT+'/en/index.html'),('ar',OUT+'/ar/index.html')):
    if os.path.exists(_f):
        _t=open(_f,encoding='utf-8').read(); _n=_pm.inject(_t,_l,PRE)
        if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
_sc=OUT+'/assets/site.css'
if os.path.exists(_sc) and '/* премиальные блоки' not in open(_sc,encoding='utf-8').read():
    open(_sc,'a',encoding='utf-8').write(_pm.CSS)
# кнопки: команде консула (разбор) и лично консулу (личная консультация) (19.12.2026)
_BT={'ru':('нестандартный вопрос?','✍ Написать команде консула','Записаться лично к консулу','✍ Написать консулу'),
     'en':('non-standard question?','✍ Write to the consul’s team','Book a session with the consul','✍ Write to the consul'),
     'ar':('سؤال غير معتاد؟','✍ اكتبوا لفريق القنصل','احجزوا موعدًا شخصيًا مع القنصل','✍ اكتبوا للقنصل')}
for _lg,(_mk,_team,_old,_new) in _BT.items():
    _f=OUT+('/index.html' if _lg=='ru' else '/%s/index.html'%_lg)
    if not os.path.exists(_f): continue
    _t=open(_f,encoding='utf-8').read(); _n=_re.sub(r'(<a href="https://t\.me/Consul3_bot\?start=)consul("[^>]*>)'+_re.escape(_old)+'</a>',lambda m:m.group(1)+'consul_me'+m.group(2)+_new+'</a>',_t).replace('>'+_old+'</a>','>'+_new+'</a>')
    _o=[];_p=0
    for _m in _re.finditer(_re.escape(_mk),_n):
        _i=_n.find('<a href="https://t.me/Consul3_bot?start=consul"',_m.end())
        if _i<0 or _i<_p: continue
        _j=_n.find('>',_i)+1; _k=_n.find('</a>',_j)
        _s=_n[_p:_j]; _z=_s.rfind('start=consul"'); _o.append(_s[:_z]+'start=consul_team"'+_s[_z+len('start=consul"'):]); _o.append(_team); _p=_k
    _o.append(_n[_p:]); _n=''.join(_o)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
_BB={'ru':('✍ Написать команде консула',('Записаться к консулу',)),'en':('✍ Write to the consul’s team',('Book the consul',)),'ar':('✍ اكتب إلى فريق القنصل',('احجز موعداً مع القنصل',))}
_BN={'ru':'✍ Написать консулу','en':'✍ Write to the consul','ar':'✍ اكتب إلى القنصل'}
for _lg in ('ru','en','ar'):
    for _f in _g.glob(OUT+'/blog/%s/*.html'%_lg):
        if _f.endswith('index.html'): continue
        _t=open(_f,encoding='utf-8').read()
        _n=_re.sub(r'(<div class="t1">.*?<a [^>]*>)[^<]*(</a>)',lambda m:m.group(1).replace('start=consul"','start=consul_team"')+_BB[_lg][0]+m.group(2),_t,count=1,flags=_re.S)
        _n=_re.sub(r'(<div class="t2">.*?<a [^>]*>)[^<]*(</a>)',lambda m:m.group(1).replace('start=consul"','start=consul_me"')+_BN[_lg]+m.group(2),_n,count=1,flags=_re.S)
        if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
# страница «О нас»: блок с главной -> отдельная страница; ссылка в подвале (19.12.2026)
import about_page as _ab
_abx={}
for _l,_f in (('ru',OUT+'/index.html'),('en',OUT+'/en/index.html'),('ar',OUT+'/ar/index.html')):
    if not os.path.exists(_f): continue
    _t=open(_f,encoding='utf-8').read(); _n,_blk=_ab.extract_and_remove(_t)
    if _blk: _abx[_l]=_ab.parse(_blk)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
for _l,_shell,_dst in (('ru',OUT+'/reviews/index.html',OUT+'/about/index.html'),('en',OUT+'/reviews/en/index.html',OUT+'/about/en/index.html'),('ar',OUT+'/reviews/ar/index.html',OUT+'/about/ar/index.html')):
    if _l in _abx and os.path.exists(_shell):
        _h=_ab.page(_abx[_l][0],_abx[_l][1],_l,open(_shell,encoding='utf-8').read(),PRE)
        _h=_re.sub(r'(<div class="np__lang">.*?</div>)',lambda m:m.group(1).replace(PRE+'/reviews/en/',PRE+'/about/en/').replace(PRE+'/reviews/ar/',PRE+'/about/ar/').replace('href="'+PRE+'/reviews/"','href="'+PRE+'/about/"'),_h,count=1,flags=_re.S)
        os.makedirs(os.path.dirname(_dst),exist_ok=True); open(_dst,'w',encoding='utf-8').write(_h)
_AL={'ru':'О нас','en':'About us','ar':'من نحن'}
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    if 'ab-footlink' in _t or '/blog/' not in _t: continue
    _lg=(_re.search(r'<html[^>]*lang="(\w\w)',_t) or [0,'ru'])[1]
    _dst=PRE+'/about/'+('' if _lg=='ru' else _lg+'/')
    _n=_re.sub(r'(<a href="[^"]*/blog/(?:ru|en|ar)/" style="font-size: ?15px[^>]*>[^<]*</a>)',lambda m:m.group(1)+'<a class="ab-footlink" href="'+_dst+'" style="font-size: 15px; color: rgb(74, 86, 117)">'+_AL.get(_lg,_AL['ru'])+'</a>',_t,count=1)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
_pp2=OUT+'/assets/pages.css'
if os.path.exists(_pp2) and '/* страница «О нас»' not in open(_pp2,encoding='utf-8').read():
    open(_pp2,'a',encoding='utf-8').write(_ab.CSS)
# строгая гамма и строка про сроки у блока оплаты (19.12.2026)
_PAYN={'ru':'Документы готовим за сутки после оплаты, срочно — за 5 часов (пн–пт, 8:00–22:00 по Москве).','en':'Documents are ready within a day after payment; urgent service takes 5 hours (Mon–Fri, 8:00–22:00 Moscow time).','ar':'نجهّز المستندات خلال يوم بعد الدفع، والخدمة العاجلة خلال 5 ساعات (من الاثنين إلى الجمعة، 8:00–22:00 بتوقيت موسكو).'}
_payrx=_re.compile(r'(font-size:18px;font-weight:800;color:#10285c">[^<]*</span><div style="display:flex;flex-wrap:wrap;gap:12px">)')
for _f in _g.glob(OUT+'/**/*.html',recursive=True)+_g.glob(OUT+'/**/*.css',recursive=True):
    _t=open(_f,encoding='utf-8').read(); _n=_t.replace('#0f6b6b','#1b4388').replace('rgba(15,107,107','rgba(27,67,136')
    if _f.endswith('.html') and 'pay-note' not in _n:
        _m=_payrx.search(_n)
        if _m:
            _e=_blk_end(_n,_m.start(1)+len(_m.group(1))-len('<div style="display:flex;flex-wrap:wrap;gap:12px">'),'div')
            _lg=(_re.search(r'<html[^>]*lang="(\w\w)',_n) or [0,'ru'])[1]
            _n=_n[:_e]+'<p class="pay-note" style="font-size:13px;line-height:1.5;color:#4a5675;margin:2px 0 0">'+_PAYN.get(_lg,_PAYN['ru'])+'</p>'+_n[_e:]
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)

# единые подписи: везде «команде консула», кроме личной консультации (start=consul_me) (19.12.2026)
_TEAM=[('Написать консулу','Написать команде консула'),('Write to the consul’s team','Write to the consul’s team'),('اكتب إلى القنصل','اكتب إلى فريق القنصل'),('اكتبوا للقنصل','اكتبوا لفريق القنصل')]
_PERS=[('Написать команде консула','Написать консулу'),('Write to the consul’s team','Write to the consul'),('اكتب إلى فريق القنصل','اكتب إلى القنصل'),('اكتبوا لفريق القنصл','اكتبوا للقنصل')]
_PERS[3]=('اكتبوا لفريق القنصل','اكتبوا للقنصل')
_anc=_re.compile(r'(<a\b[^>]*>)((?:(?!</a>).)*?)(</a>)',_re.S)
def _fix_a(m):
    _h,_b,_c=m.groups()
    if 'Consul3_bot' not in _h and 'consul' not in _h.lower() and '✍' not in _b: return m.group(0)
    if 'start=consul_me' in _h:
        for _a,_z in _PERS: _b=_b.replace(_a,_z)
    elif '✍' in _b or 'Consul3_bot?start=consul' in _h:
        _b=_re.sub(r'Write to the consul(?!’s)','Write to the consul’s team',_b)
        for _a,_z in _TEAM[:1]+_TEAM[2:]: _b=_b.replace(_a,_z)
        _b=_b.replace('Написать команде команде','Написать команде')
    return _h+_b+_c
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    if 'Consul3_bot' not in _t: continue
    _n=_anc.sub(_fix_a,_t)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
import hashlib as _hl, re as _re5
_vf={'new.css':OUT+'/blog/new.css','list.css':OUT+'/blog/list.css','pages.css':OUT+'/assets/pages.css','site.css':OUT+'/assets/site.css','site.js':OUT+'/assets/site.js'}
_vv={}
for _k,_p in _vf.items():
    if os.path.exists(_p): _vv[_k]=_hl.md5(open(_p,'rb').read()).hexdigest()[:8]
_rx=_re5.compile(r'(new\.css|list\.css|pages\.css|site\.css|site\.js)\?v=[A-Za-z0-9]+')
for _f in _g.glob(OUT+'/**/*.html',recursive=True):
    _t=open(_f,encoding='utf-8').read()
    _n=_rx.sub(lambda m: m.group(1)+'?v='+_vv.get(m.group(1),'1'),_t)
    if _n!=_t: open(_f,'w',encoding='utf-8').write(_n)
print('VERSIONS',_vv)
import hdrfix as _hf
_hf.fix(OUT)
_pp3=OUT+'/assets/pages.css'
if os.path.exists(_pp3) and '.wl__b' not in open(_pp3,encoding='utf-8').read():
    open(_pp3,'a',encoding='utf-8').write('\n'+open('wlcss.txt',encoding='utf-8').read()+'\n')
import cardsfix as _cf
_cf.fix(OUT)
# боевая сборка: снять запрет индексации с новых страниц (старые noindex-страницы, где только "noindex", остаются)
for _r,_d,_fs in os.walk(OUT):
    for _f in _fs:
        if _f.endswith('.html'):
            _q=os.path.join(_r,_f); _t=open(_q,encoding='utf-8').read()
            _n=_t.replace('<meta name="robots" content="noindex,nofollow">','')
            if _n!=_t: open(_q,'w',encoding='utf-8').write(_n)
print('LIVE_BUILD_DONE', sum(len(f) for _,_,f in os.walk(OUT)))
# sitemap.xml нового сайта: все индексируемые страницы + юридические страницы, которые остаются на месте
import datetime as _dt
_urls=['/','/offer.html','/offer-en.html','/privacy.html','/terms.html','/refund.html']
for _r,_d,_fs in os.walk(OUT):
    for _f in sorted(_fs):
        if not _f.endswith('.html'): continue
        _q=os.path.join(_r,_f); _t=open(_q,encoding='utf-8').read()
        if 'name="robots" content="noindex' in _t or 'http-equiv="refresh"' in _t or '/moderate' in _q: continue
        _u=_q[len(OUT):].replace('\\','/')
        if _u.endswith('/index.html'): _u=_u[:-10]
        _urls.append(_u)
_urls=sorted(set(_urls),key=lambda u:(u!='/',u))
_today=_dt.date.today().isoformat()
open(OUT+'/sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>https://consulembassy.ru%s</loc><lastmod>%s</lastmod></url>\n'%(u,_today) for u in _urls)+'</urlset>\n')
print('SITEMAP',len(_urls))
