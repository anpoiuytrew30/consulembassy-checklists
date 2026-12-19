# 19.12.2026: светлее плашки маршрутных карт, кнопка выше, без блока «Бесплатные чек-листы» в каталоге карт
import re,os,glob,hashlib
CSS='''
/* правки 19.12.2026: плашки карт светлее, PDF читаемо, кнопка шапки выше */
.cl-item:has(.cl-badge--price){background:linear-gradient(135deg,#3068c2,#4f8be0)!important;border-color:#3068c2!important}
.cl-item:has(.cl-badge--price) .cl-badge--ok{background:#f3fad0!important;border-color:#b9d04d!important;color:#2d4700!important}
@media(min-width:821px){.np__cta{bottom:46px!important}
body:has(.ab-art) .np__cta{bottom:auto!important;top:96px!important}
body:has(.ab-art) .np__hero{min-height:0!important;padding-bottom:30px!important}}
.cl-item:has(.cl-badge--price) .cl-name{color:#fff!important}
'''
CSS2='''
/* правки 19.12.2026 (2): кнопка ниже к краю шапки, шапка короче, плашки карт как были */
@media(min-width:821px){
.np__cta{bottom:22px!important}
.np__hero{padding-bottom:22px!important;min-height:0!important}
body:has(.np__globe) .np__cta{inset-inline-end:236px!important}
body:has(.np__globe) .np__globe{top:62px!important}
}
.cl-item:has(.cl-badge--price){background:linear-gradient(135deg,#163670,#1b4388)!important;border-color:#163670!important}
'''+'''
@media(min-width:821px){body:has(.np__globe) .np__lede{max-width:590px!important}body:has(.np__globe) .np__cta{inset-inline-end:226px!important}}
'''
def fix(OUT):
    p=OUT+'/assets/pages.css'; s=open(p,encoding='utf-8').read()
    if 'body:has(.ab-art) .np__cta' not in s: open(p,'a',encoding='utf-8').write(CSS)
    s=open(p,encoding='utf-8').read()
    if '/* правки 19.12.2026 (2)' not in s: open(p,'a',encoding='utf-8').write(CSS2)
    for f in (OUT+'/r/cards/index.html',OUT+'/r/en/cards/index.html',OUT+'/r/ar/cards/index.html'):
        if not os.path.exists(f): continue
        t=open(f,encoding='utf-8').read()
        n=re.sub(r'\s*<div class="cl-box cl-box--free">.*?</div>','',t,count=1,flags=re.S)
        if n!=t: open(f,'w',encoding='utf-8').write(n); print('removed free box',f[-24:])
    vf={'new.css':'blog/new.css','list.css':'blog/list.css','pages.css':'assets/pages.css','site.css':'assets/site.css','site.js':'assets/site.js'}
    vv={k:hashlib.md5(open(OUT+'/'+q,'rb').read()).hexdigest()[:8] for k,q in vf.items() if os.path.exists(OUT+'/'+q)}
    rx=re.compile(r'(new\.css|list\.css|pages\.css|site\.css|site\.js)\?v=[A-Za-z0-9]+')
    for f in glob.glob(OUT+'/**/*.html',recursive=True):
        t=open(f,encoding='utf-8').read(); n=rx.sub(lambda m:m.group(1)+'?v='+vv.get(m.group(1),'1'),t)
        if n!=t: open(f,'w',encoding='utf-8').write(n)
if __name__=='__main__':
    import sys
    for r in sys.argv[1:]: fix(r)
