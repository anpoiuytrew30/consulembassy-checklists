#!/usr/bin/env python3
# Новая страница анкеты anketa.html в оформлении нового сайта (19.12.2026).
# Шапка и подвал берутся из готовых страниц чек-листов (RU/EN/AR) в preview/newlive,
# разметка самой формы (id, классы) и anketa.js остаются прежними.
import re, sys, os
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/anpoiuytrew30/consulembassy-checklists/preview/newlive'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/newsite/anketa_out'
os.makedirs(OUT, exist_ok=True)

def page(lang):
    p = SRC + ('/checklists/index.html' if lang == 'ru' else '/checklists/%s/index.html' % lang)
    return open(p, encoding='utf-8').read()

def grab(h, a, b):
    i = h.index(a); j = h.index(b, i)
    return h[i:j + len(b)]

pages = {l: page(l) for l in ('ru', 'en', 'ar')}
css_link = re.search(r'<link rel="stylesheet" href="(/assets/pages\.css\?v=[0-9a-f]+)">', pages['ru']).group(1)
sitejs = re.search(r'<script src="(/assets/site\.js\?v=[0-9a-f]+)"></script>', pages['ru']).group(1)
logo = re.search(r'<img src="(/assets/img/[0-9a-f]+\.jpg)"', pages['ru']).group(1)

home = {'ru': '/', 'en': '/en/', 'ar': '/ar/'}
bar_parts = ''
for l in ('ru', 'en', 'ar'):
    h = pages[l]
    nav = re.search(r'<nav class="np__nav">(.*?)</nav>', h, re.S).group(1)
    nav = nav.replace(' class="on"', '')
    cta = re.search(r'<a class="np__cta" href="([^"]+)">(.*?)</a>', h, re.S)
    title = re.search(r'<a href="[^"]+" class="np__logo"><img [^>]*title="([^"]*)"', h).group(1)
    bar_parts += ('<a href="%s" class="np__logo" data-v="%s"><img src="%s" alt="Consulembassy" width="48" height="48" title="%s"></a>\n      '
                  '<nav class="np__nav" data-v="%s">%s</nav>\n      '
                  '<a class="np__cta" data-v="%s" href="%s">%s</a>\n      ') % (
        home[l], l, logo, title, l, nav, l, cta.group(1), cta.group(2))

foots = ''
for l in ('ru', 'en', 'ar'):
    f = grab(pages[l], '<footer class="sfoot">', '</footer>')
    f = f.replace('<footer class="sfoot">', '<footer class="sfoot" data-v="%s">' % l, 1)
    foots += f + '\n'

TITLE_I = {'ru': 'Заполнить анкету прямо здесь'}

html = '''<!DOCTYPE html>
<html lang="ru" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Заявка на сайте — Консул-бот</title>
<meta name="description" content="Заполните анкету на консульские документы прямо на сайте: те же вопросы, что в Telegram-боте. Готовые документы — в течение суток после оплаты.">
<link rel="canonical" href="https://consulembassy.ru/anketa.html">
<meta name="robots" content="noindex, follow">
<meta name="theme-color" content="#10285c">
<link rel="icon" href="favicon.svg?v=dde21b5b" type="image/svg+xml">
<script>/* ce-lang-param */try{var cl=new URLSearchParams(location.search).get("lang");if(cl==="ru"||cl==="en"||cl==="ar"){localStorage.setItem("language",cl);}}catch(e){}try{var sl=localStorage.getItem("language");if(sl==="ru"||sl==="en"||sl==="ar"){document.documentElement.lang=sl;document.documentElement.dir=sl==="ar"?"rtl":"ltr";}}catch(e){}</script>
<script>document.documentElement.classList.add("js");</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&amp;family=Caveat:wght@700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="@CSS@">
<link rel="stylesheet" href="anketa-new.css?v=ax2">
<!-- Yandex.Metrika counter -->
<script type="text/javascript">
(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=113812211','ym');
ym(113812211,'init',{ssr:true,clickmap:true,referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true});
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/113812211" style="position:absolute;left:-9999px;" alt=""/></div></noscript>
<!-- /Yandex.Metrika counter -->
</head>
<body class="np">
<a href="#anketa" class="skip-link" data-i18n="nav.skip">Перейти к анкете</a>
<div class="np__wrap" id="top">
  <header class="np__hero">
    <div class="np__bar">
      @BAR@<div class="np__lang"><button class="lang-btn" type="button" data-lang="ru">RU</button><button class="lang-btn" type="button" data-lang="en">EN</button><button class="lang-btn" type="button" data-lang="ar">AR</button></div>
    </div>
    <h1 id="ax-h1">Оформить заявку на сайте</h1>
  </header>
  <main class="np__main" id="anketa">
    <article class="article"><div class="article__body ax">
      <p id="loading">Загружаем анкету…</p>

      <div class="picker" id="picker" hidden></div>

      <form id="wizard-form" novalidate>
        <div id="wizard" hidden>
          <h2 id="wizard-title"></h2>

          <div class="progress">
            <div id="wizard-progress" role="progressbar" aria-label="Заполнение анкеты" aria-valuemin="1" aria-valuemax="1" aria-valuenow="1">
              <span class="progress__track" aria-hidden="true">
                <span class="progress__bar" id="progress-bar"></span>
              </span>
            </div>
            <span class="progress__text" id="progress-text" aria-hidden="true"></span>
          </div>

          <div id="step-host"></div>
        </div>

        <!-- Ловушка для роботов: человек этого поля не видит -->
        <div class="sr-only" aria-hidden="true">
          <label for="company-site">Не заполняйте это поле</label>
          <input id="company-site" name="company_site" type="text" tabindex="-1" autocomplete="off">
        </div>
      </form>

      <div id="done" hidden>
        <h2 id="done-title" tabindex="-1"></h2>
        <p class="field__hint" id="done-subtitle"></p>
        <p id="done-actions"></p>
      </div>

      <template id="consent-text">Я согласен на&nbsp;обработку моих персональных данных Фёдоровым А.&nbsp;А. в&nbsp;объёме, перечисленном выше, ради подготовки консульских документов и&nbsp;связи со&nbsp;мной. Я прочитал <a href="privacy.html">политику обработки персональных данных</a> и&nbsp;<a href="offer.html">оферту</a>, знаю, что заявка и&nbsp;файлы хранятся на&nbsp;сервере в&nbsp;России и&nbsp;за&nbsp;границу не&nbsp;передаются, данные родственников передаю с&nbsp;их ведома и&nbsp;могу отозвать согласие письмом на&nbsp;consul1428@ya.ru.</template>
    </div></article>
  </main>
@FOOTS@</div>
<script src="anketa.js?v=ax2"></script>
<script>/* ax-lang-v1: шапка, подвал и направление письма по языку */(function(){function v(){var l=document.documentElement.lang||"ru";if(l!=="en"&&l!=="ar"){l="ru";}document.documentElement.dir=l==="ar"?"rtl":"ltr";var n=document.querySelectorAll("[data-v]");for(var i=0;i<n.length;i++){n[i].hidden=n[i].getAttribute("data-v")!==l;}var H={ru:"Оформить заявку на сайте",en:"Submit your request online",ar:"تقديم الطلب عبر الموقع"},h=document.getElementById("ax-h1");if(h){h.textContent=H[l];}var b=document.querySelectorAll(".np__lang .lang-btn");for(var j=0;j<b.length;j++){b[j].classList.toggle("on",b[j].getAttribute("data-lang")===l);}}v();new MutationObserver(v).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});document.addEventListener("DOMContentLoaded",v);})();</script>
<script src="@SITEJS@"></script>
<script>/* ax-back-v1: кнопка «назад» мыши и браузера делает шаг назад в форме */(function(){try{var on=true;function btn(){var l=document.querySelectorAll(".wizard__actions button,.wizard__actions a");for(var i=0;i<l.length;i++){var b=l[i],t=(b.textContent||"").trim();if(b.offsetParent!==null&&/^(Назад|Back|رجوع|السابق)$/i.test(t))return b}return null}history.pushState({axw:1},"");window.addEventListener("popstate",function(){if(!on)return;var b=btn();if(b){b.click();history.pushState({axw:1},"")}else{on=false;history.back()}})}catch(e){}})();</script>
<!-- ym-goals-v1 --><script>(function(){try{document.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a"):null;if(!a)return;var h=a.getAttribute("href")||"",g=null;if(/t\\.me\\/consul111bot/i.test(h))g="bot_click";else if(/t\\.me\\/consulembassy/i.test(h))g="channel_click";else if(/prodamus|robokassa/i.test(h))g="pay_click";else if(/anketa/i.test(h))g="anketa_click";if(g&&window.ym)ym(113812211,"reachGoal",g);}, true);}catch(x){}})();</script>
</body>
</html>
'''
html = (html.replace('@CSS@', css_link).replace('@SITEJS@', sitejs)
            .replace('@BAR@', bar_parts).replace('@FOOTS@', foots))
open(OUT + '/anketa.html', 'w', encoding='utf-8').write(html)
print('anketa.html', len(html))
