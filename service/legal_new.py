#!/usr/bin/env python3
# Оферта, соглашение, политика, возврат (и offer-en) в оформлении нового сайта, 19.12.2026.
# Текст документа переносится дословно: берётся содержимое <main class="doc"> старой страницы.
import re, os, sys, shutil
WEB = os.environ.get('WEB', '/var/www/consulembassy')
SRC = os.environ.get('NEWSRC', '/root/cl/preview/newlive')
BAK = os.environ.get('BAK', '/root/backups/legal-old')
os.makedirs(BAK, exist_ok=True)

sys.path.insert(0, os.environ.get('SITEDIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')))
PAIR = {'offer': ('offer', 'offer-en'), 'terms': ('terms', 'terms-en'), 'privacy': ('privacy', 'privacy-en'),
        'refund': ('refund', 'refund-en'), 'offer-en': ('offer', 'offer-en'), 'terms-en': ('terms', 'terms-en'),
        'privacy-en': ('privacy', 'privacy-en'), 'refund-en': ('refund', 'refund-en')}

def rd(p): return open(p, encoding='utf-8').read()
def grab(h, a, b):
    i = h.index(a); j = h.index(b, i); return h[i:j + len(b)]

ref = {l: rd(SRC + ('/checklists/index.html' if l == 'ru' else '/checklists/%s/index.html' % l)) for l in ('ru', 'en')}
css_link = re.search(r'<link rel="stylesheet" href="(/assets/pages\.css\?v=[0-9a-f]+)">', ref['ru']).group(1)
sitejs = re.search(r'<script src="(/assets/site\.js\?v=[0-9a-f]+)"></script>', ref['ru']).group(1)
logo = re.search(r'<img src="(/assets/img/[0-9a-f]+\.jpg)"', ref['ru']).group(1)
HOME = {'ru': '/', 'en': '/en/'}

def bar(l, name=None):
    h = ref[l]
    nav = re.search(r'<nav class="np__nav">(.*?)</nav>', h, re.S).group(1).replace(' class="on"', '')
    cta = re.search(r'<a class="np__cta" href="([^"]+)">(.*?)</a>', h, re.S)
    title = re.search(r'<a href="[^"]+" class="np__logo"><img [^>]*title="([^"]*)"', h).group(1)
    return ('<a href="%s" class="np__logo"><img src="%s" alt="Consulembassy" width="48" height="48" title="%s"></a>\n      '
            '<nav class="np__nav">%s</nav>\n      <a class="np__cta" href="%s">%s</a>%s') % (HOME[l], logo, title, nav, cta.group(1), cta.group(2), switch(l, name))

def switch(l, name):
    if not name or name not in PAIR: return ''
    ru, en = PAIR[name]
    if l == 'ru':
        return '\n      <div class="np__lang"><span class="on">RU</span><a href="/%s.html" hreflang="en">EN</a></div>' % en
    return '\n      <div class="np__lang"><a href="/%s.html?lang=ru" hreflang="ru">RU</a><span class="on">EN</span></div>' % ru

def redirect(name):
    ru, en = PAIR[name]
    return ('<script>(function(){try{if(/[?&]lang=ru/.test(location.search))return;var l=localStorage.getItem("language");'
            'if(l==="en"||l==="ar")location.replace("/%s.html"+location.search+location.hash)}catch(e){}})();</script>') % en

def foot(l):
    f = grab(ref[l], '<footer class="sfoot">', '</footer>')
    if l == 'en':
        for n in ('offer', 'terms', 'privacy', 'refund'):
            f = f.replace('https://consulembassy.ru/%s.html"' % n, 'https://consulembassy.ru/%s-en.html"' % n)
    return f

METRIKA = '''<!-- Yandex.Metrika counter -->
<script type="text/javascript">(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,"script","https://mc.yandex.ru/metrika/tag.js?id=113812211","ym");ym(113812211,"init",{ssr:true,clickmap:true,referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true});</script>
<noscript><div><img src="https://mc.yandex.ru/watch/113812211" style="position:absolute;left:-9999px;" alt=""/></div></noscript>
<!-- /Yandex.Metrika counter -->'''

def head_extra(name, lang):
    ru, en = PAIR[name]
    x = ('\n<link rel="alternate" hreflang="ru" href="https://consulembassy.ru/%s.html">'
         '\n<link rel="alternate" hreflang="en" href="https://consulembassy.ru/%s.html">') % (ru, en)
    if lang == 'ru': x += '\n' + redirect(name)
    return x

def convert(name, lang):
    live = '%s/%s.html' % (WEB, name)
    bak = '%s/%s.html' % (BAK, name)
    if name in ('terms-en', 'privacy-en', 'refund-en') and not os.path.exists(bak):
        import build_legal_en
        open(bak, 'w', encoding='utf-8').write(build_legal_en.render(name))
        print('GENERATED', name)
    if not os.path.exists(live) and not os.path.exists(bak):
        print('SKIP_MISSING', name); return
    if not os.path.exists(bak):
        shutil.copy(live, bak)
    h = rd(bak)
    m = re.search(r'<main\b[^>]*>(.*)</main>', h, re.S)
    if not m:
        print('NO_MAIN', name); return
    body = m.group(1)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
    if not h1:
        print('NO_H1', name); return
    title_h1 = h1.group(1)
    body = body.replace(h1.group(0), '', 1)
    title = re.search(r'<title>(.*?)</title>', h, re.S)
    desc = re.search(r'<meta\s+name="description"\s+content="(.*?)"', h, re.S)
    canon = re.search(r'<link rel="canonical"[^>]*>', h)
    robots = re.search(r'<meta name="robots"[^>]*>', h)
    ym = re.search(r'<!-- Yandex\.Metrika counter -->.*?<!-- /Yandex\.Metrika counter -->', h, re.S)
    goals = re.search(r'<!-- ym-goals-v1 -->.*?</script>', h, re.S)
    out = '''<!DOCTYPE html>
<html lang="%s" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
%s
%s
%s
<link rel="icon" href="favicon.svg?v=dde21b5b" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&amp;family=Caveat:wght@700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="%s">
<link rel="stylesheet" href="legal-new.css?v=lg1">
%s
</head>
<!-- legal-new-v1 -->
<body class="np">
<a href="#doc" class="skip-link">%s</a>
<div class="np__wrap" id="top">
  <header class="np__hero">
    <div class="np__bar">
      %s
    </div>
    <h1>%s</h1>
  </header>
  <main class="np__main" id="doc">
    <article class="article"><div class="article__body doc-new">%s</div></article>
  </main>
%s
</div>
<script src="%s"></script>
%s
</body>
</html>
''' % (lang, title.group(1) if title else title_h1,
       ('<meta name="description" content="%s">' % desc.group(1)) if desc else '',
       canon.group(0) if canon else '', robots.group(0) if robots else '',
       css_link, (ym.group(0) if ym else METRIKA) + head_extra(name, lang),
       'Skip to content' if lang == 'en' else 'Перейти к содержимому',
       bar(lang, name), title_h1, body, foot(lang), sitejs, goals.group(0) if goals else '')
    open(live, 'w', encoding='utf-8').write(out)
    print('CONVERTED', name, len(out))

for n, l in (('offer', 'ru'), ('terms', 'ru'), ('privacy', 'ru'), ('refund', 'ru'), ('offer-en', 'en'),
             ('terms-en', 'en'), ('privacy-en', 'en'), ('refund-en', 'en')):
    convert(n, l)
