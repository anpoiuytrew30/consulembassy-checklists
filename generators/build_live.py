# Боевая сборка = пробная (all/new-home) без префикса /new-home, без noindex, с sitemap и видео (19.12.2026).
# Запуск после assemble.py:  python3 build_live.py
import os,shutil,datetime
SRC='/home/claude/newsite/all/new-home'; OUT='/home/claude/newsite/live2'
shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(SRC,OUT)
V='/home/claude/anpoiuytrew30/consulembassy-checklists/preview/newhome/assets/video'
if os.path.isdir(V): shutil.copytree(V,OUT+'/assets/video',dirs_exist_ok=True)
for dp,dn,fn in os.walk(OUT):
    for f in fn:
        if not f.endswith(('.html','.css','.js','.json','.xml','.txt','.svg')): continue
        p=os.path.join(dp,f)
        try: t=open(p,encoding='utf-8').read()
        except Exception: continue
        o=t
        t=t.replace('/^(.*?\\/new-home)(\\/|$)/','/^()(\\/|$)/').replace('https://consulembassy.ru/new-home','https://consulembassy.ru').replace('/new-home/','/').replace('"/new-home"','"/"').replace("'/new-home'","'/'").replace('/new-home','')
        t=t.replace('<meta name="robots" content="noindex,nofollow">','')
        if t!=o: open(p,'w',encoding='utf-8').write(t)

# счётчик Яндекс.Метрики 113812211 на всех страницах боевой сборки
SNIP='''
<script type="text/javascript">(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,"script","https://mc.yandex.ru/metrika/tag.js?id=113812211","ym");ym(113812211,"init",{clickmap:true,trackLinks:true,accurateTrackBounce:true});</script>
<noscript><div><img src="https://mc.yandex.ru/watch/113812211" style="position:absolute;left:-9999px" alt=""></div></noscript>
'''
_n=0
for dp,dn,fn in os.walk(OUT):
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); t=open(p,encoding='utf-8').read()
        if 'mc.yandex.ru' not in t and t.count('</body>')==1 and 'http-equiv="refresh"' not in t:
            open(p,'w',encoding='utf-8').write(t.replace('</body>',SNIP+'</body>')); _n+=1
print('METRIKA_PAGES',_n)
urls=['/','/offer.html','/offer-en.html','/privacy.html','/terms.html','/refund.html']
for r,d,fs in os.walk(OUT):
    for f in sorted(fs):
        if not f.endswith('.html'): continue
        q=os.path.join(r,f); t=open(q,encoding='utf-8').read()
        if 'name="robots" content="noindex' in t or 'http-equiv="refresh"' in t or '/moderate' in q: continue
        u=q[len(OUT):]; u=u[:-10] if u.endswith('/index.html') else u
        urls.append(u)
urls=sorted(set(urls),key=lambda u:(u!='/',u)); today=datetime.date.today().isoformat()
open(OUT+'/sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>https://consulembassy.ru%s</loc><lastmod>%s</lastmod></url>\n'%(u,today) for u in urls)+'</urlset>\n')
print('LIVE2_DONE',len(urls))
