# -*- coding: utf-8 -*-
# Страница «О нас» (19.12.2026): блок убирается с главной и становится отдельной страницей RU/EN/AR.
import re,os,html
IMG='dc4a92f48b34fd056d51381f70031311.jpg'
TT={'ru':('О нас','Кто мы и зачем','Команда консульских специалистов: кто мы, чем занимаемся и почему нам можно доверить документы.','Полезные материалы','О нас'),
    'en':('About us','Who we are and why','A team of consular specialists: who we are, what we do and why you can trust us with your documents.','Useful materials','About us'),
    'ar':('من نحن','من نحن ولماذا','فريق من المتخصصين القنصليين: من نحن وماذا نفعل ولماذا يمكنكم الوثوق بنا في مستنداتكم.','مواد مفيدة','من نحن')}
def _end(s,i):
    d=0
    for m in re.finditer(r'<(/?)div\b[^>]*>',s[i:]):
        d+=-1 if m.group(1) else 1
        if d==0: return i+m.end()
    return len(s)
def extract_and_remove(s):
    """вернуть (новый html, первый найденный блок)"""
    first=None
    while True:
        k=s.find('/assets/img/'+IMG)
        found=False
        for m in re.finditer(r'<div style="background:linear-gradient\((?:90deg|270deg|180deg),rgba\(16,40,92,0\.[0-9]+\) 0%[^"]*?url\([^)]*'+IMG+r'\)[^"]*"',s):
            a=m.start(); e=_end(s,a); blk=s[a:e]
            if 'О нас' in blk or 'About us' in blk or 'من نحن' in blk:
                if first is None or len(blk)>len(first): first=blk
                s=s[:a]+s[e:]; found=True; break
        if not found: break
    return s,first
def parse(blk):
    t=re.sub(r'<br\s*/?>',' ',blk); t=re.sub(r'<[^>]+>','|',t); t=html.unescape(t)
    toks=[x.strip() for x in t.split('|') if x.strip()]
    href=re.findall(r'href="(https://t\.me/consulembassy[^"]*)"',blk); ch=href[0] if href else 'https://t.me/consulembassy'
    return toks,ch
def page(toks,ch,l,shell,pre):
    kick,title,p1=toks[0],toks[1],toks[2]
    chips=[x for x in toks[3:] if x.startswith('✕')][:3]
    i2=toks.index(chips[-1])+1 if chips else 3
    p2=toks[i2]; btn=toks[i2+1]; tg=toks[i2+2]
    stats=[(toks[i2+3+2*k],toks[i2+4+2*k]) for k in range(3) if i2+4+2*k<len(toks)]
    photo=pre+'/assets/img/'+IMG
    ch_html=''.join('<span class="ab-chip">%s</span>'%html.escape(x) for x in chips)
    st_html=''.join('<div class="ab-st"><b>%s</b><span>%s</span></div>'%(html.escape(a),html.escape(b)) for a,b in stats)
    body=('<section class="about"><div class="ab-grid"><div class="ab-txt"><span class="ab-k">%s</span><p class="ab-lead">%s</p><div class="ab-chips">%s</div><p>%s</p>'
          '<div class="ab-btns"><a class="btn btn--gold" href="https://t.me/Consul3_bot?start=consul" target="_blank" rel="noopener">%s</a><a class="btn btn--ghost" href="%s" target="_blank" rel="noopener">%s</a></div></div>'
          '<figure class="ab-ph"><img src="%s" alt="%s" loading="lazy"></figure></div><div class="ab-stats">%s</div></section>')%(html.escape(kick),html.escape(p1),ch_html,html.escape(p2),html.escape(btn),ch,html.escape(tg),photo,html.escape(TT[l][0]),st_html)
    body=_vid(l,pre)+body
    h=shell
    t=TT[l]
    h=re.sub(r'<title>.*?</title>','<title>%s — Консул-бот</title>'%html.escape(t[1]),h,count=1,flags=re.S)
    h=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%html.escape(t[2]),h,count=1)
    h=re.sub(r'<h1>.*?</h1>','<h1>%s</h1>'%html.escape(t[0]),h,count=1,flags=re.S)
    h=re.sub(r'<p class="np__lede">.*?</p>','<p class="np__lede">%s</p>'%html.escape(t[1]),h,count=1,flags=re.S)
    a=h.find('<article class="article">'); e=h.find('</article>')
    h=h[:a]+'<article class="article">'+body+h[e:]
    h=re.sub(r'<nav class="breadcrumbs breadcrumbs--bottom">.*?</nav>','',h,count=1,flags=re.S)
    h=h.replace('<article class="article"><section','<article class="article ab-art"><section')
    return h
_VT={'ru':'Познакомьтесь: консул','en':'Meet the consul','ar':'تعرّفوا على القنصل'}
def _vid(l,pre):
    v=pre+'/assets/video/'
    return ('<div class="ab-vid"><video id="abv" controls preload="metadata" playsinline data-h="%svizitka_%s_h.mp4" data-v="%svizitka_%s_v.mp4" data-ph="%sposter_%s.jpg" data-pv="%sposter_%s_v.jpg" aria-label="%s"></video></div>'
            '<script>(function(){var v=document.getElementById("abv");if(!v)return;var m=matchMedia("(max-width:820px)").matches;v.poster=m?v.dataset.pv:v.dataset.ph;v.src=m?v.dataset.v:v.dataset.h;if(m)v.classList.add("vv")})()</script>')%(v,l,v,l,v,l,v,l,_VT[l])
CSS='''
/* страница «О нас» (19.12.2026) */
.ab-art{background:transparent!important;box-shadow:none!important;padding:0!important}
.about{display:flex;flex-direction:column;gap:26px;color:#10285c}
.ab-grid{display:grid;grid-template-columns:1.25fr 1fr;gap:34px;align-items:stretch}
.ab-txt{display:flex;flex-direction:column;gap:16px;background:#fff;border:1.5px solid #d8deec;border-radius:32px;padding:34px 36px}
.ab-k{font-family:'Caveat',cursive;font-weight:700;font-size:30px;color:#8a6a24;line-height:1}
.ab-lead{font-size:20px;line-height:1.55;font-weight:600}
.ab-txt p{margin:0;line-height:1.65;color:#2a3a5f}.ab-txt .ab-lead{color:#10285c}
.ab-chips{display:flex;flex-wrap:wrap;gap:10px}
.ab-chip{background:#fbeff0;color:#c4283c;border:1.5px solid #e9b4b9;border-radius:999px;padding:8px 14px;font-size:13px;font-weight:800}
.ab-btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:6px}
.btn--ghost{background:#fff;color:#10285c;border:1.5px solid #10285c}
.ab-ph{margin:0;border-radius:32px;overflow:hidden;border:3px solid #c9a85c;box-shadow:0 16px 40px rgba(16,40,92,.25);min-height:340px}
.ab-ph img{width:100%;height:100%;object-fit:cover;display:block}
.ab-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.ab-st{background:#10285c;color:#fff;border-radius:26px;padding:24px 26px;display:flex;flex-direction:column;gap:6px;border-top:5px solid #c9a85c}
.ab-st b{font-size:38px;line-height:1;color:#e8c987;font-weight:800}.ab-st span{font-size:14px;line-height:1.45;color:#c9d3ea}
@media(max-width:820px){.ab-grid,.ab-stats{grid-template-columns:1fr}.ab-ph{min-height:260px;order:-1}.ab-txt{padding:24px 20px}}

/* видео-визитка на странице «О нас» (19.12.2026) */
.ab-vid{margin:0 0 26px;border-radius:32px;overflow:hidden;border:3px solid #c9a85c;box-shadow:0 16px 40px rgba(16,40,92,.25);background:#10285c;line-height:0}
.ab-vid video{width:100%;display:block;background:#10285c}
.ab-vid .vv{display:none;max-height:80vh;margin:0 auto;width:auto;max-width:100%}
@media(max-width:820px){.ab-vid .vh{display:none}.ab-vid .vv{display:block}}

.ab-vid .vv{max-height:80vh;margin:0 auto;width:auto;max-width:100%}
.ab-grid{grid-template-columns:1.6fr 1fr!important;align-items:start!important}
.ab-ph{min-height:0!important;background:#10285c}
.ab-ph img{height:auto!important;object-fit:contain!important}
@media(max-width:820px){.ab-grid{grid-template-columns:1fr!important}}
'''
