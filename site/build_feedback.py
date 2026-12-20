#!/usr/bin/env python3
"""Страницы отзывов (/reviews/) и обращений о проблемах (/support/) на трёх языках + страница модерации (/moderate/).
Оформление берётся у build_site.page. Идемпотентен. OUT= папка вывода."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site as B

E = B.E
BOT = "https://t.me/Consul111bot"
PRIV = "https://t.me/Consul_private"
SUPPORT_TG = "https://t.me/Consul3_bot?start=consul"

S = {
 "ru": dict(
  rv_title="Отзывы — Консул-бот", rv_desc="Отзывы клиентов о сервисе «Консул-бот»: анкеты, проверки, маршрутные карты. Оставьте свой отзыв.",
  rv_h1="Отзывы", rv_lede="Что пишут о сервисе. Отзыв появляется на странице после проверки.",
  sort_l="Сортировка", sorts=["Сначала новые", "Сначала старые", "Сначала высокие оценки", "Сначала низкие оценки"],
  empty="Пока нет опубликованных отзывов. Станьте первым.",
  form_h="Оставить отзыв", name="Ваше имя (как показать на сайте)", text="Ваш отзыв", rating="Оценка", order="Номер заявки или название карты (по желанию, на сайте не показывается)",
  consent="Согласен(на) на публикацию имени и текста отзыва на сайте", send="Опубликовать", ok="Отправлено на модерацию. Отзыв появится на странице после проверки.",
  e_short="Напишите хотя бы несколько слов (не менее 10 знаков).", e_consent="Отметьте согласие на публикацию.", e_limit="Слишком много отправок. Попробуйте позже.", e_gen="Не удалось отправить. Попробуйте ещё раз или напишите нам в боте.",
  sp_title="Сообщить о проблеме — Консул-бот", sp_desc="Оплатили, но карта не скачалась, не пришли документы или что-то не работает на сайте? Напишите нам: ответим в Telegram или на почту.",
  sp_h1="Сообщить о проблеме", sp_lede="Оплатили, а карта не скачалась? Не пришло письмо? Что-то не работает? Опишите, что случилось: сообщение сразу приходит владельцу сервиса.",
  contact="Как с Вами связаться (Telegram @имя, почта или телефон)", ptext="Что случилось", porder="Номер заявки (если есть)",
  psend="Отправить сообщение", pok="Спасибо. Сообщение получено, ответим в Telegram или на указанную почту.",
  pe_contact="Укажите, как с Вами связаться.", tg="Написать в Telegram", tg_note="Или напишите сразу в {tg}",
  rvlink="Оставить отзыв", splink="Сообщить о проблеме", site="Отзывы", months=""),
 "en": dict(
  rv_title="Reviews — Konsul-Bot", rv_desc="Customer reviews of Konsul-Bot: forms, document checks, route cards. Leave your own review.",
  rv_h1="Reviews", rv_lede="What people write about the service. A review appears on this page after it has been checked.",
  sort_l="Sort", sorts=["Newest first", "Oldest first", "Highest rated first", "Lowest rated first"],
  empty="No published reviews yet. Be the first.",
  form_h="Leave a review", name="Your name (as shown on the site)", text="Your review", rating="Rating", order="Order number or card name (optional, not shown on the site)",
  consent="I agree to the publication of my name and review text on the site", send="Publish", ok="Sent for moderation. Your review will appear on the page after it is checked.",
  e_short="Please write at least a few words (10 characters or more).", e_consent="Please tick the consent to publish.", e_limit="Too many submissions. Please try later.", e_gen="Could not send. Please try again or write to us in the bot.",
  sp_title="Report a problem — Konsul-Bot", sp_desc="Paid but the card did not download, documents did not arrive, or something does not work on the site? Write to us.",
  sp_h1="Report a problem", sp_lede="Paid but the card did not download? No email? Something does not work? Describe what happened: the message goes straight to the owner of the service.",
  contact="How to reach you (Telegram @name, email or phone)", ptext="What happened", porder="Order number (if any)",
  psend="Send message", pok="Thank you. We have received your message and will reply in Telegram or by email.",
  pe_contact="Please tell us how to reach you.", tg="Write in Telegram", tg_note="Or write to us right away in {tg}",
  rvlink="Leave a review", splink="Report a problem", site="Reviews", months=""),
 "ar": dict(
  rv_title="آراء العملاء — Konsul-Bot", rv_desc="آراء العملاء عن خدمة Konsul-Bot: الاستمارات وفحص المستندات وبطاقات المسار. اترك رأيك.",
  rv_h1="آراء العملاء", rv_lede="ما يكتبه الناس عن الخدمة. يظهر الرأي في هذه الصفحة بعد مراجعته.",
  sort_l="الترتيب", sorts=["الأحدث أولًا", "الأقدم أولًا", "الأعلى تقييمًا أولًا", "الأدنى تقييمًا أولًا"],
  empty="لا توجد آراء منشورة بعد. كن أول من يكتب.",
  form_h="اترك رأيك", name="اسمك (كما سيظهر في الموقع)", text="رأيك", rating="التقييم", order="رقم الطلب أو اسم البطاقة (اختياري، لا يظهر في الموقع)",
  consent="أوافق على نشر اسمي ونص رأيي في الموقع", send="نشر", ok="أُرسل إلى الإشراف. سيظهر رأيك في الصفحة بعد مراجعته.",
  e_short="اكتب بضع كلمات على الأقل (10 أحرف فأكثر).", e_consent="يرجى الموافقة على النشر.", e_limit="عدد كبير من الإرسالات. حاول لاحقًا.", e_gen="تعذّر الإرسال. حاول مرة أخرى أو راسلنا في البوت.",
  sp_title="الإبلاغ عن مشكلة — Konsul-Bot", sp_desc="دفعت ولم تُنزَّل البطاقة، أو لم تصل المستندات، أو شيء لا يعمل في الموقع؟ اكتب لنا.",
  sp_h1="الإبلاغ عن مشكلة", sp_lede="دفعت ولم تُنزَّل البطاقة؟ لم تصل الرسالة؟ شيء لا يعمل؟ صف ما حدث: تصل الرسالة مباشرة إلى صاحب الخدمة.",
  contact="كيف نتواصل معك (تيليجرام @الاسم أو البريد أو الهاتف)", ptext="ماذا حدث", porder="رقم الطلب (إن وجد)",
  psend="إرسال الرسالة", pok="شكرًا لك. وصلتنا رسالتك وسنرد عليك في تيليجرام أو بالبريد.",
  pe_contact="يرجى كتابة طريقة التواصل معك.", tg="اكتب في تيليجرام", tg_note="أو اكتب لنا مباشرة في {tg}",
  rvlink="اترك رأيك", splink="الإبلاغ عن مشكلة", site="آراء العملاء", months=""),
}

CSS = """<style>
.fb-form{display:grid;gap:12px;margin:16px 0;max-width:640px}
.fb-form label{display:grid;gap:4px;font-size:14px;color:var(--muted)}
.fb-form input[type=text],.fb-form textarea,.fb-form select{font:inherit;font-size:16px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink,#111);width:100%;box-sizing:border-box}
.fb-form textarea{min-height:130px;resize:vertical}
.fb-form .chk{display:flex;gap:8px;align-items:flex-start;font-size:14px}
.fb-form .chk input{margin-top:3px}
.fb-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.fb-btn{font:inherit;font-weight:600;padding:12px 20px;border-radius:10px;border:0;background:#16265a;color:#fff;cursor:pointer;justify-self:start}
.fb-btn:disabled{opacity:.6}
.fb-msg{padding:12px 14px;border-radius:10px;font-size:15px}
.fb-msg.ok{background:#e8f5ec;color:#1a5a2e}.fb-msg.err{background:#fdecec;color:#8a1f1f}
.fb-list{display:grid;gap:14px;margin:16px 0;padding:0;list-style:none}
.fb-item{border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.fb-item b{display:block}.fb-item .st{color:#d4a63e;letter-spacing:2px}.fb-item small{color:var(--muted)}
.fb-item p{margin:8px 0 0;white-space:pre-wrap;word-break:break-word}
.fb-reply{margin:10px 0 0;padding:10px 12px;border-inline-start:3px solid #c9a85c;background:#f4f1e8;border-radius:8px}.fb-reply b{font-size:13px;color:#8a6a24}.fb-reply p{margin:4px 0 0}
</style>"""


def review_body(lang):
    s = S[lang]
    opts = "".join('<option value="%d">%s</option>' % (i, "★" * i) for i in (5, 4, 3, 2, 1))
    cfg = json.dumps({"lang": lang, "empty": s["empty"], "sorts": s["sorts"], "ok": s["ok"], "e": {"short": s["e_short"], "consent": s["e_consent"], "limit": s["e_limit"], "gen": s["e_gen"]}}, ensure_ascii=False)
    return CSS + f"""
        <p class="fb-sort" id="fb-sort" hidden><label>{E(s['sort_l'])} <select id="fb-sortsel"></select></label></p>
        <ul class="fb-list" id="fb-list"></ul>
        <h2>{E(s['form_h'])}</h2>
        <form class="fb-form" id="fb-form" novalidate>
          <label>{E(s['name'])}<input type="text" name="name" maxlength="60" autocomplete="name"></label>
          <label>{E(s['rating'])}<select name="rating">{opts}</select></label>
          <label>{E(s['text'])}<textarea name="text" maxlength="2000" required></textarea></label>
          <label>{E(s['order'])}<input type="text" name="order" maxlength="40"></label>
          <div class="fb-hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
          <label class="chk"><input type="checkbox" name="consent"><span>{E(s['consent'])}</span></label>
          <button class="fb-btn" type="submit">{E(s['send'])}</button>
          <div id="fb-msg" role="status"></div>
        </form>
<script>(function(){{var C={cfg};
var L=document.getElementById('fb-list');
function esc(t){{var d=document.createElement('div');d.textContent=t;return d.innerHTML}}
fetch('/api/feedback/reviews',{{cache:'no-store'}}).then(function(r){{return r.json()}}).then(function(d){{
 var a=(d&&d.items)||[]; if(!a.length){{L.innerHTML='<li class="fb-item"><small>'+esc(C.empty)+'</small></li>';return}}
 var SS=document.getElementById('fb-sortsel'),SP=document.getElementById('fb-sort');
 function draw(){{var m=+SS.value,b=a.slice();
  b.sort(function(x,y){{return m===0?y.created-x.created:m===1?x.created-y.created:m===2?((y.rating||0)-(x.rating||0))||(y.created-x.created):((x.rating||0)-(y.rating||0))||(y.created-x.created)}});
  L.innerHTML=b.map(function(x){{var dt=new Date(x.created*1000).toLocaleDateString(C.lang==='ar'?'ar':C.lang==='en'?'en-GB':'ru-RU');
   return '<li class="fb-item"><b>'+esc(x.name)+'</b>'+(x.rating?'<span class="st">'+'★'.repeat(x.rating)+'</span> ':'')+'<small>'+dt+'</small><p>'+esc(x.text)+'</p>'+(x.reply?'<div class="fb-reply"><b>'+({ru:'Ответ консула',en:'Reply from the consul',ar:'رد القنصل'}[C.lang]||'')+'</b><p>'+esc(x.reply)+'</p></div>':'')+'</li>'}}).join('')}}
 SS.innerHTML=C.sorts.map(function(t,i){{return '<option value="'+i+'">'+esc(t)+'</option>'}}).join('');SS.onchange=draw;
 if(a.length>1){{SP.hidden=false}}draw();
}}).catch(function(){{}});
var F=document.getElementById('fb-form'),M=document.getElementById('fb-msg');
F.addEventListener('submit',function(ev){{ev.preventDefault();M.className='';M.textContent='';
 var f=F.elements,b={{name:f.name.value,text:f.text.value,rating:+f.rating.value,order:f.order.value,website:f.website.value,consent:f.consent.checked,lang:C.lang}};
 if(b.text.trim().length<10){{M.className='fb-msg err';M.textContent=C.e.short;return}}
 if(!b.consent){{M.className='fb-msg err';M.textContent=C.e.consent;return}}
 var btn=F.querySelector('button');btn.disabled=true;
 fetch('/api/feedback/review',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(b)}}).then(function(r){{return r.json().then(function(d){{return [r.status,d]}})}}).then(function(x){{
  btn.disabled=false;if(x[1]&&x[1].ok){{M.className='fb-msg ok';M.textContent=C.ok;F.reset()}}else{{var k=x[1]&&x[1].error;M.className='fb-msg err';M.textContent=C.e[k]||C.e.gen}}
 }}).catch(function(){{btn.disabled=false;M.className='fb-msg err';M.textContent=C.e.gen}});
}});}})();</script>"""


def support_body(lang):
    s = S[lang]
    cfg = json.dumps({"lang": lang, "ok": s["pok"], "e": {"short": s["e_short"], "contact": s["pe_contact"], "limit": s["e_limit"], "gen": s["e_gen"]}}, ensure_ascii=False)
    return CSS + f"""
        <form class="fb-form" id="sp-form" novalidate>
          <label>{E(s['contact'])}<input type="text" name="contact" maxlength="120" autocomplete="off"></label>
          <label>{E(s['ptext'])}<textarea name="text" maxlength="2000" required></textarea></label>
          <label>{E(s['porder'])}<input type="text" name="order" maxlength="40"></label>
          <div class="fb-hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
          <button class="fb-btn" type="submit">{E(s['psend'])}</button>
          <div id="sp-msg" role="status"></div>
        </form>
        <p>{E(s['tg_note']).replace('{tg}', '<a href="' + SUPPORT_TG + '">' + ('Telegram' if lang=='en' else ('تيليجرام' if lang=='ar' else 'Telegram')) + '</a>')}</p>
<script>(function(){{var C={cfg};var F=document.getElementById('sp-form'),M=document.getElementById('sp-msg');
try{{var q=new URLSearchParams(location.search).get('order');if(q)F.elements.order.value=q.slice(0,40)}}catch(e){{}}
F.addEventListener('submit',function(ev){{ev.preventDefault();M.className='';M.textContent='';var f=F.elements,b={{contact:f.contact.value,text:f.text.value,order:f.order.value,website:f.website.value,lang:C.lang}};
 if(b.contact.trim().length<3){{M.className='fb-msg err';M.textContent=C.e.contact;return}}
 if(b.text.trim().length<10){{M.className='fb-msg err';M.textContent=C.e.short;return}}
 var btn=F.querySelector('button');btn.disabled=true;
 fetch('/api/feedback/problem',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(b)}}).then(function(r){{return r.json().then(function(d){{return [r.status,d]}})}}).then(function(x){{
  btn.disabled=false;if(x[1]&&x[1].ok){{M.className='fb-msg ok';M.textContent=C.ok;F.reset()}}else{{var k=x[1]&&x[1].error;M.className='fb-msg err';M.textContent=C.e[k]||C.e.gen}}
 }}).catch(function(){{btn.disabled=false;M.className='fb-msg err';M.textContent=C.e.gen}});
}});}})();</script>"""


def p_rv(l): return "/reviews/" if l == "ru" else "/reviews/%s/" % l
def p_sp(l): return "/support/" if l == "ru" else "/support/%s/" % l


MODERATE = """<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Модерация отзыва</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:560px;margin:24px auto;padding:0 16px;color:#16213e}
.card{border:1px solid #d9dde8;border-radius:12px;padding:16px;white-space:pre-wrap;word-break:break-word}
button{font:inherit;font-weight:600;padding:12px 20px;border-radius:10px;border:0;margin:12px 8px 0 0;cursor:pointer}
.y{background:#1a7a3a;color:#fff}.n{background:#a02626;color:#fff}.s{background:#16265a;color:#fff}#r{margin-top:14px;font-weight:600}
h2{font-size:18px;margin:26px 0 6px}textarea{font:inherit;font-size:16px;width:100%;box-sizing:border-box;min-height:120px;padding:10px 12px;border:1px solid #d9dde8;border-radius:10px;resize:vertical}small{color:#5a6584}</style></head><body>
<h1>Модерация отзыва</h1><div id="c" class="card">Загрузка…</div><div id="b" hidden>
<button class="y" data-a="approve">Опубликовать</button><button class="n" data-a="reject">Отклонить</button>
<h2>Ваш ответ на отзыв</h2><textarea id="t" maxlength="1000" placeholder="Напишите ответ, он появится под отзывом на странице отзывов"></textarea>
<small>Пустое поле снимает ответ. Ответ показывается только у опубликованного отзыва.</small><br>
<button class="s" id="rs">Сохранить ответ</button></div><div id="r"></div>
<script>(function(){var p=new URLSearchParams(location.search),id=p.get('id'),k=p.get('k'),C=document.getElementById('c'),R=document.getElementById('r'),T=document.getElementById('t');
function call(a,x){var b={id:id,k:k,act:a};if(x!==undefined)b.reply=x;return fetch('/api/feedback/moderate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(function(r){return r.json()})}
var NAME={ok:'Опубликован',no:'Отклонён',new:'Ожидает решения'};
call('view').then(function(d){if(!d.ok){C.textContent='Ссылка недействительна.';return}var v=d.review;
 C.textContent=v.name+'  '+(v.rating?'★'.repeat(v.rating):'')+'\\n\\n'+v.text+(v.order?'\\n\\nЗаявка/карта: '+v.order:'')+'\\n\\nСтатус: '+NAME[d.status];T.value=v.reply||'';document.getElementById('b').hidden=false})
.catch(function(){C.textContent='Ошибка загрузки.'});
document.querySelectorAll('button[data-a]').forEach(function(b){b.addEventListener('click',function(){call(b.getAttribute('data-a')).then(function(d){R.textContent=d.ok?('Готово: '+NAME[d.status]):'Не удалось'})})});
document.getElementById('rs').addEventListener('click',function(){call('reply',T.value).then(function(d){R.textContent=d.ok?(T.value.trim()?'Ответ сохранён':'Ответ снят'):'Не удалось'})})})();</script></body></html>"""


def main():
    for lang in B.LANGS:
        s = S[lang]
        alts = {l: p_rv(l) for l in B.LANGS}
        B.write(os.path.join(B.OUT, p_rv(lang).strip("/"), "index.html"),
                B.page(lang, s["rv_title"], s["rv_desc"], p_rv(lang), alts, s["rv_h1"], s["rv_lede"], review_body(lang)))
        alts = {l: p_sp(l) for l in B.LANGS}
        B.write(os.path.join(B.OUT, p_sp(lang).strip("/"), "index.html"),
                B.page(lang, s["sp_title"], s["sp_desc"], p_sp(lang), alts, s["sp_h1"], s["sp_lede"], support_body(lang)))
    B.write(os.path.join(B.OUT, "moderate", "index.html"), MODERATE)
    print("FEEDBACK_PAGES_OK 7")


if __name__ == "__main__":
    main()
