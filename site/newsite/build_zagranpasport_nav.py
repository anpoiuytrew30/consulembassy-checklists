#!/usr/bin/env python3
"""Навигатор «Загранпаспорт»: 4 вопроса, ответ определяет случай, а не выдаёт содержание карты.
Оболочка берётся у страницы /navigator/ (визы). Запуск: python3 -I build_zagranpasport_nav.py <папка сайта>"""
import sys, os, re, json
root = sys.argv[1] if len(sys.argv) > 1 else 'preview/newlive'
s = open(os.path.join(root, 'navigator/index.html'), encoding='utf-8').read()

CARD = 'https://consulembassy.ru/r/zagranpasport-vzroslyj/'
CHECK = 'https://consulembassy.ru/proverka-pasporta/'
WAIT = 'https://t.me/Consul3_bot?start=wait_passport_ru'

# N мест, где чаще всего возвращают документы: [срок, утрачен, испорчен, данные, впервые] x [10 лет, 5 лет, не знаю]
# Черновые значения для проверки Александром.
NTAB = [[2, 2, 2], [3, 3, 3], [2, 1, 2], [3, 2, 3], [2, 1, 2]]

D = {
 'q': [
  {'t': 'Для кого оформляется загранпаспорт?', 'o': ['Для меня (18 лет и старше)', 'Для ребёнка до 14 лет', 'Для подростка 14–17 лет']},
  {'t': 'Что у Вас случилось?', 'o': ['Срок действия истёк или скоро истечёт', 'Паспорт утрачен или украден', 'Паспорт испорчен',
                                       'Изменились фамилия или другие данные', 'Оформляю впервые']},
  {'t': 'Какой паспорт Вам нужен?', 'o': ['На 10 лет, с чипом (биометрический)', 'На 5 лет, старого образца', 'Пока не знаю']},
  {'t': 'Когда Вам нужен паспорт?', 'o': ['Не спешу', 'Нужен как можно скорее']},
 ],
 'who': ['для взрослого (от 18 лет)', 'для ребёнка до 14 лет', 'для подростка 14–17 лет'],
 'why': ['срок действия истёк или скоро истечёт', 'паспорт утрачен или украден', 'паспорт испорчен',
         'изменились фамилия или другие данные', 'оформление впервые'],
 'typ': ['На 10 лет, с чипом', 'На 5 лет, старого образца', 'Тип паспорта уточним по карте'],
 'ntab': NTAB,
}

HEAD_OLD = s[:s.find('<div class="np__bar">')]
bar_start = s.find('<div class="np__bar">')
bar_end = s.find('<h1>')
bar = s[bar_start:bar_end]
bar = bar.replace(' class="on"', '').replace('/navigator/en/', '#').replace('/navigator/ar/', '#')
foot_start = s.find('</article>')
tail = s[foot_start:]

style = '''<style>
.np__hero{background:linear-gradient(135deg,#4a0f1d 0%,#7a1b2e 100%)!important}
.np__globe{display:none!important}.np__lede{color:#f3dde2!important}
#nv{background:#f6f1e7;border-radius:22px;padding:26px 30px}
.nv-step{display:inline-block;margin:0 0 10px;padding:4px 14px;border-radius:999px;background:#c9a85c;color:#4a0f1d;font-weight:700;font-size:14px}
.nv-q{font-size:30px;line-height:1.2;color:#5c1426;margin:4px 0 14px}
.nv-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:18px 0 8px}
.nv-opts .btn{width:100%;min-height:56px;justify-content:flex-start;text-align:start;border-radius:16px;padding:12px 18px;line-height:1.25;background:#fff}
.nv-opts .btn:hover{border-color:#c9a85c;background:#fbf6ea}
.nv-nav{margin-top:26px;padding-top:18px;border-top:1px solid #e3d6c0;display:flex;flex-wrap:wrap;gap:12px}
.nv-nav .btn{color:#fff!important;border-color:transparent}
.nv-back{background:#8a1f33!important}.nv-home{background:#1f6b4f!important}.nv-tg{background:#229ed9!important}
.nv-nav .btn:hover{filter:brightness(1.1)}
.zp-res{background:#f6e3e6;border-radius:22px;padding:24px 28px;margin:4px 0 18px;border-inline-start:8px solid #c9a85c;display:flex;flex-direction:column;gap:8px}
.zp-res__lead{color:#5c1a28;font-weight:700;font-size:16px}
.zp-res__t{color:#5c1426;font-size:30px;line-height:1.18}
.zp-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}.zp-chip{background:#fff;border:1.5px solid #c9a85c;border-radius:999px;padding:5px 14px;font-weight:700;font-size:14px;color:#5c1426}
.zp-hook{background:#fbf3dc;border:1.5px solid #c9a85c;border-radius:18px;padding:18px 22px;margin:0 0 18px;display:flex;gap:18px;align-items:center}
.zp-hook__n{flex:none;width:64px;height:64px;border-radius:50%;background:#8a1f33;color:#fff;font-weight:800;font-size:34px;display:flex;align-items:center;justify-content:center}
.zp-hook b{display:block;color:#5c1426;font-size:20px;line-height:1.3;margin-bottom:4px}.zp-hook p{margin:0;color:#4a3a2a}
.zp-card{background:#fff;border:1.5px solid #e3d6c0;border-radius:18px;padding:18px 22px;margin:0 0 14px;display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.zp-card b{color:#5c1426;font-size:18px;display:block}.zp-card span{color:#4a3a2a;font-size:15px}.zp-card .zp-price{color:#fff}.np__lang{background:#8a1f33!important}.np__cta{background:#c9a85c!important;color:#4a0f1d!important}.cta--ask{background:#5c1426!important}
.zp-price{display:inline-block;background:#2f8f5b;color:#fff;border-radius:999px;padding:3px 12px;font-weight:800;margin-inline-start:6px}
.zp-check{background:#5c1426;color:#fff;border-radius:18px;padding:20px 24px;margin:0 0 6px;display:flex;gap:18px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.zp-check b{display:block;font-size:19px;margin-bottom:4px}.zp-check span{color:#f3dde2;font-size:15px}.zp-check em{font-style:normal;color:#e3c27a;font-weight:700}
.zp-urg{background:#fff1d6;border:1.5px solid #e0a43a;border-radius:14px;padding:12px 16px;margin:0 0 14px;color:#5a3b00;font-weight:600}
.zp-note{color:#4a3a2a;margin:0 0 14px}
@media(max-width:700px){.nv-opts{grid-template-columns:1fr}.nv-q{font-size:24px}.zp-res__t{font-size:24px}.zp-hook{flex-direction:column;align-items:flex-start}}
</style>'''

script = '''<script>
(function(){
var D=%s;
var CARD=%s,CHECK=%s,WAIT=%s;
var root=document.getElementById("nv"),S=[];
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e;}
function link(h,c,x){var e=el("a",c,x);e.href=h;return e;}
function btn(x,fn,c){var b=el("button","btn"+(c?" "+c:""),x);b.type="button";b.onclick=fn;return b;}
function nav(last){
 var r=el("p","cl-actions nv-nav");
 if(S.length>0)r.appendChild(btn("Назад",function(){S.pop();draw();},"nv-back"));
 if(last)r.appendChild(btn("Пройти заново",function(){S=[];draw();},"nv-back"));
 r.appendChild(link("/zagranpasport/","btn nv-home","На страницу загранпаспорта"));
 r.appendChild(link("https://t.me/Consul3_bot?start=consul","btn nv-tg","Написать консулу"));
 root.appendChild(r);
}
function ask(){
 var n=S.length,q=D.q[n];
 root.appendChild(el("p","nv-step","Вопрос "+(n+1)+" из 4"));
 root.appendChild(el("h2","nv-q",q.t));
 var box=el("div","nv-opts");
 q.o.forEach(function(o,k){box.appendChild(btn(o,function(){S.push(k);draw();},"nv-opt"));});
 root.appendChild(box);nav(false);
}
function place(n){return n===1?"место":"места";}
function result(){
 var who=S[0],why=S[1],typ=S[2],when=S[3];
 var n=D.ntab[why][typ];if(who>0)n=Math.min(3,n+1);
 var rc=el("div","zp-res");rc.appendChild(el("span","zp-res__lead","Ваш случай:"));
 var t=D.who[who];t=t.charAt(0).toUpperCase()+t.slice(1);
 rc.appendChild(el("b","zp-res__t","Загранпаспорт "+D.who[who]+": "+D.why[why]));
 var ch=el("div","zp-chips");ch.appendChild(el("span","zp-chip",D.typ[typ]));
 if(when>0)ch.appendChild(el("span","zp-chip","Нужен как можно скорее"));
 rc.appendChild(ch);root.appendChild(rc);
 var hk=el("div","zp-hook");hk.appendChild(el("div","zp-hook__n",String(n)));
 var hb=el("div");hb.appendChild(el("b","","В Вашем случае есть "+n+" "+place(n)+", где чаще всего возвращают документы"));
 var hp=el("p","");hp.appendChild(document.createTextNode("Они разобраны в "));hp.appendChild(link(who===0?CARD:WAIT,"",who===0?"маршрутной карте":"маршрутной карте (для Вашего случая она готовится)"));
 hp.appendChild(document.createTextNode(". А чтобы быть уверенным, что всё сделано правильно, мы можем "));hp.appendChild(link(CHECK,"","проверить Ваши документы"));hp.appendChild(document.createTextNode(" до подачи."));hb.appendChild(hp);
 hk.appendChild(hb);root.appendChild(hk);
 if(typ===2)root.appendChild(el("p","zp-note","Какой паспорт у Вас или нужен, видно по обложке: у биометрического на обложке есть значок чипа. Подробности в карте."));
 var cd=el("div","zp-card"),cb=el("div");
 if(who===0){
  cb.appendChild(el("b","","Маршрутная карта «Загранпаспорт за границей, взрослый (от 18 лет)»"));
  var sp=el("span","","Весь путь до паспорта и все подводные камни в одном файле. PDF, 17 стр.");sp.appendChild(el("span","zp-price","790 ₽"));cb.appendChild(sp);
  cd.appendChild(cb);cd.appendChild(link(CARD,"btn btn--gold","Открыть карту"));
 }else{
  cb.appendChild(el("b","","Маршрутная карта для этого случая готовится"));
  cb.appendChild(el("span","","Оставьте контакт, и мы сообщим, когда она будет готова. Проверка документов доступна уже сейчас."));
  cd.appendChild(cb);cd.appendChild(link(WAIT,"btn btn--gold","Сообщить, когда будет готова"));
 }
 root.appendChild(cd);
 if(when>0){root.appendChild(el("p","zp-urg","Если паспорт нужен как можно скорее, не откладывайте подачу: оформление паспорта занимает время."));}
 var ck=el("div","zp-check"),cc=el("div");cc.appendChild(el("b","","Проверка документов на паспорт: 1 499 ₽ / 17 $"));
 var s2=el("span","","Проверим Ваш комплект до подачи и скажем, что исправить. ");s2.appendChild(el("em","","Срочная проверка у нас за 5 часов."));cc.appendChild(s2);
 ck.appendChild(cc);ck.appendChild(link(CHECK,"btn btn--gold","Проверить мои документы"));root.appendChild(ck);
 nav(true);
}
function draw(){root.textContent="";if(S.length<4)ask();else result();try{root.scrollIntoView({behavior:"smooth",block:"start"});}catch(e){}}
draw();
})();
</script>''' % (json.dumps(D, ensure_ascii=False), json.dumps(CARD), json.dumps(CHECK), json.dumps(WAIT))

page = '''<!DOCTYPE html>
<html lang="ru" dir="ltr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Навигатор по загранпаспорту — Консул-бот</title>
<meta name="description" content="Ответьте на 4 коротких вопроса, и мы определим Ваш случай и подскажем, какая маршрутная карта по загранпаспорту Вам подойдёт.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&amp;family=Caveat:wght@700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="%s">
</head>
<body class="np">
<a href="#top" class="skip-link">Перейти к содержимому</a>
<div class="np__wrap" id="top">
  <header class="np__hero"><img class="np__globe" src="/assets/globe.svg" alt="">
    %s
    <h1>Навигатор по загранпаспорту</h1>
    <p class="np__lede">Ответьте на 4 коротких вопроса, и мы определим Ваш случай и подскажем, какая маршрутная карта Вам подойдёт. Бесплатно, без регистрации.</p>
  </header>
  <main class="np__main">
    <article class="article"><div class="article__body">
        %s
        <div id="nv"></div>
        <noscript><p><a href="/checklists/">Все чек-листы</a></p></noscript>
        %s
    </div>''' % (re.search(r'href="(/assets/pages\.css[^"]*)"', s).group(1), bar, style, script)
out = page + tail
os.makedirs(os.path.join(root, 'navigator/zagranpasport'), exist_ok=True)
open(os.path.join(root, 'navigator/zagranpasport/index.html'), 'w', encoding='utf-8').write(out)
print('OK', len(out))
