/* Окно «Сообщить, когда выйдет»: выбор Telegram или e-mail; меню на телефоне */
(function(){
var T={ru:{h:'Сообщить, когда выйдет?',s:'Напишем один раз, когда материал будет готов',tg:'В Telegram',em:'По e-mail',h2:'Куда написать?',lab:'Ваш e-mail',con:'Даю согласие на обработку адреса только для этого уведомления и принимаю политику конфиденциальности',go:'Сообщить мне',h3:'Проверьте почту',s3:'Мы отправили письмо со ссылкой. Нажмите её, чтобы подтвердить адрес',ok:'Хорошо',bad:'Не получилось. Проверьте адрес и отметьте согласие',x:'Закрыть',menu:'Меню'},
en:{h:'Let us know when it is out?',s:'We will write once, when the material is ready',tg:'In Telegram',em:'By e-mail',h2:'Where should we write?',lab:'Your e-mail',con:'I agree to the processing of my address only for this notice and accept the privacy policy',go:'Notify me',h3:'Check your mail',s3:'We have sent a message with a link. Click it to confirm your address',ok:'OK',bad:'Failed. Check the address and tick the consent',x:'Close',menu:'Menu'},
ar:{h:'هل نخبرك عند صدوره؟',s:'سنكتب لك مرة واحدة عندما تصبح المادة جاهزة',tg:'عبر تيليغرام',em:'عبر البريد الإلكتروني',h2:'أين نكتب لك؟',lab:'بريدك الإلكتروني',con:'أوافق على معالجة عنواني لهذا الإشعار فقط وأقبل سياسة الخصوصية',go:'أخبرني',h3:'تحقق من بريدك',s3:'أرسلنا رسالة تحتوي على رابط. اضغط عليه لتأكيد عنوانك',ok:'حسناً',bad:'تعذّر الإرسال. تحقق من العنوان وضع علامة الموافقة',x:'إغلاق',menu:'القائمة'}};
var lang=(document.documentElement.lang||'ru').slice(0,2);if(!T[lang])lang='ru';var t=T[lang];
function el(h){var d=document.createElement('div');d.innerHTML=h;return d.firstChild}
function close(){var o=document.getElementById('wl');if(o)o.remove();document.body.style.overflow=''}
function open(href,topic){close();document.body.style.overflow='hidden';
var o=el('<div id="wl" class="wl" role="dialog" aria-modal="true" aria-labelledby="wlh"><div class="wl__b"><button type="button" class="wl__x" aria-label="'+t.x+'">×</button><div class="wl__p"></div></div></div>');
document.body.appendChild(o);var p=o.querySelector('.wl__p');
function step1(){p.innerHTML='<h2 id="wlh">'+t.h+'</h2><p>'+t.s+'</p><a class="wl__btn" href="'+href+'" target="_blank" rel="noopener">'+t.tg+'</a><button type="button" class="wl__btn wl__btn--o" id="wle">'+t.em+'</button>';p.querySelector('#wle').onclick=step2;p.querySelector('.wl__btn').focus()}
function step2(){p.innerHTML='<h2 id="wlh">'+t.h2+'</h2><form><label for="wlm">'+t.lab+'</label><input id="wlm" type="email" required autocomplete="email" placeholder="name@example.com"><input type="text" name="hp" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"><label class="wl__c"><input type="checkbox" id="wlc"> <span>'+t.con+'</span></label><p class="wl__e" id="wle2" role="alert"></p><button class="wl__btn" type="submit">'+t.go+'</button></form>';
var f=p.querySelector('form');p.querySelector('#wlm').focus();
f.onsubmit=function(e){e.preventDefault();var b=f.querySelector('button');b.disabled=true;
fetch('/api/wait/email',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:f.querySelector('#wlm').value,topic:topic,lang:lang,consent:f.querySelector('#wlc').checked,hp:f.querySelector('[name=hp]').value})}).then(function(r){return r.json().catch(function(){return{}}).then(function(j){return[r.ok,j]})}).then(function(a){if(a[0]&&a[1].ok!==false)step3(f.querySelector('#wlm').value);else{b.disabled=false;p.querySelector('#wle2').textContent=t.bad}}).catch(function(){b.disabled=false;p.querySelector('#wle2').textContent=t.bad})}}
function step3(m){p.innerHTML='<h2 id="wlh">'+t.h3+'</h2><p><b></b></p><p>'+t.s3+'</p><button type="button" class="wl__btn" id="wlo">'+t.ok+'</button>';p.querySelector('b').textContent=m;p.querySelector('#wlo').onclick=close;p.querySelector('#wlo').focus()}
step1();o.querySelector('.wl__x').onclick=close;o.onclick=function(e){if(e.target===o)close()}}
document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="Consul3_bot?start=wait_"],a[href*="Consul3_bot?start=notify_"]');if(!a)return;var m=a.href.match(/start=wait_([a-z0-9_]+?)_(ru|en|ar)$/i),tp;if(m)tp=m[1];else{m=a.href.match(/start=notify_([a-z0-9-]+?)_(ru|en|ar)$/i);if(!m)return;tp=('n_'+m[1]).slice(0,20)}e.preventDefault();open(a.href,tp)});
})();

/* масштаб страницы-макета под ширину экрана и меню на телефоне */
(function(){
function fit(){var w=document.documentElement.clientWidth;var mob=w<=820;
 document.querySelectorAll('.dsk>div,.mob>div').forEach(function(n){var base=+n.parentNode.getAttribute('data-w');var z=1;
  if(n.parentNode.classList.contains('dsk')){if(w<base)z=w/base}else{z=Math.min(w/base,1.35)}
  n.style.zoom=z===1?'':z;if(!n.parentNode.classList.contains('dsk'))n.style.width=Math.round(w/z)+'px'});}
fit();window.addEventListener('resize',fit);
var mn=document.getElementById('mn');if(mn){document.body.appendChild(mn);
 var b=document.querySelector('.mn__btn');
 function op(){mn.hidden=false;document.body.style.overflow='hidden';b.setAttribute('aria-expanded','true')}
 function cl(){mn.hidden=true;document.body.style.overflow='';b.setAttribute('aria-expanded','false')}
 b.onclick=op;mn.querySelector('.mn__x').onclick=cl;mn.onclick=function(e){if(e.target===mn||e.target.closest('a'))cl()};
 document.addEventListener('keydown',function(e){if(e.key==='Escape')cl()})}
})();

/* плашки целиком кликабельны: если все ссылки-кнопки плашки ведут на одну страницу, клик по любому месту плашки открывает её */
(function(){
  function init(){
    var cards=document.querySelectorAll('div[style*="border-radius"]');
    for(var i=0;i<cards.length;i++){
      (function(c){
        var r=parseInt(c.style.borderRadius,10);
        if(!(r>=24)||/url\(/.test(c.getAttribute('style')||'')) return;
        var links=c.querySelectorAll('a[href]');
        if(!links.length||links.length>2) return;
        var path=links[0].pathname,all=true;
        for(var k=0;k<links.length;k++){
          if(!/border-radius:\s*999px/.test(links[k].getAttribute('style')||'')||links[k].pathname!==path||links[k].host!==links[0].host) all=false;
        }
        if(!all) return;
        var a=links[0];
        if(c.getAttribute('role')==='status') return; c.style.cursor='pointer';
        c.addEventListener('click',function(e){
          if(e.target.closest('a')||e.target.closest('[role=status]')) return;
          if(/Consul3_bot\?start=consul(_me|_team)?$/.test(a.href)){a.click();return;}if(a.target==='_blank'){window.open(a.href,'_blank','noopener');}else{location.href=a.href;}
        });
      })(cards[i]);
    }
  }
  if(document.readyState!=='loading') init(); else document.addEventListener('DOMContentLoaded',init);
})();

/* Плашка «мы только запускаемся» (18.12.2026): внизу, закрывается крестиком, один раз */
(function(){
try{
var K='ce_launch_bar_v1';
try{if(localStorage.getItem(K))return;}catch(e){}
var lg=(document.documentElement.lang||'ru').slice(0,2);
var T={
ru:{t:'Мы только запускаемся и тестируем оплату, поэтому цены сейчас минимальные.',b:'Выбрать услугу',x:'Закрыть'},
en:{t:'We are just getting started and testing payments, so prices are at their lowest for now.',b:'Choose a service',x:'Close'},
ar:{t:'نحن في بداية الطريق ونختبر الدفع، لذلك الأسعار الآن في أدنى مستوى لها.',b:'اختر الخدمة',x:'إغلاق'}
}[lg]||null;
if(!T)return;
var m=location.pathname.match(/^(.*?\/new-home)(\/|$)/);var base=m?m[1]:'';
var home=base+(lg==='ru'?'/':'/'+lg+'/');
var el=document.getElementById('services')||document.getElementById('visa');
var onHome=(location.pathname===home||location.pathname===home+'index.html');var href=onHome?'#top':home;
var d=document.createElement('div');
d.setAttribute('role','status');
d.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:1100px;margin:0 auto;background:#fff2bf;color:#10285c;border-radius:26px;padding:clamp(14px,3vw,22px) 52px clamp(14px,3vw,22px) clamp(16px,3vw,28px);display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px;box-shadow:0 10px 30px rgba(16,40,92,.3);border:2px solid #ecd27a;font:600 clamp(15px,3.8vw,20px)/1.4 Manrope,Arial,sans-serif';
d.innerHTML='<span style="flex:1 1 320px">'+T.t+'</span><a href="'+href+'" style="background:#0f6b6b;color:#fff;border-radius:999px;padding:11px 24px;font-weight:800;font-size:clamp(15px,3.6vw,18px);text-decoration:none;white-space:nowrap">'+T.b+'</a><button type="button" aria-label="'+T.x+'" style="position:absolute;top:12px;'+(lg==='ar'?'left':'right')+':16px;background:none;border:0;color:#10285c;font-size:34px;line-height:1;cursor:pointer;padding:4px 10px">\u00d7</button>';
d.querySelector('button').onclick=function(){d.remove();try{localStorage.setItem(K,'1');}catch(e){}};
d.querySelector('a').onclick=function(ev){try{localStorage.setItem(K,'1');}catch(e){}if(onHome){ev.preventDefault();window.scrollTo({top:0,behavior:'smooth'});d.remove();}};
document.body.appendChild(d);
}catch(e){}
})();

/* Самолёт с консулом и карточка «документы за сутки, срочно за 5 часов» (19.12.2026): один раз */
(function(){
try{
var K='ce_urgent_card_v1';
try{if(localStorage.getItem(K))return;}catch(e){}
var lg=(document.documentElement.lang||'ru').slice(0,2);
var T={
ru:{k:'Ваш консул на связи',h:'Документы за сутки, срочно за 5 часов',a:'Обычный режим',at:'Документы и подробные ответы на запрос «проверки документов» будут готовы в течение суток после оплаты.',b:'Срочный тариф',bt:'За 5 часов, в 2 раза дороже. Возможен только пн–пт, с 8:00 до 22:00 по Москве.',x:'Закрыть',p:'Срочно за 5 часов'},
en:{k:'Your consul is here',h:'Documents in a day, urgent in 5 hours',a:'Standard',at:'Documents and detailed answers to a “document check” request will be ready within a day after payment.',b:'Urgent rate',bt:'Within 5 hours, twice the price. Only Mon–Fri, 8:00–22:00 Moscow time.',x:'Close',p:'Urgent in 5 hours'},
ar:{k:'قنصلكم على تواصل معكم',h:'المستندات خلال يوم، وعاجلًا خلال 5 ساعات',a:'الوضع العادي',at:'ستكون المستندات والإجابات المفصلة على طلب «مراجعة المستندات» جاهزة خلال يوم واحد بعد الدفع.',b:'التعرفة العاجلة',bt:'خلال 5 ساعات وبضعف السعر. متاح فقط من الاثنين إلى الجمعة، من 8:00 حتى 22:00 بتوقيت موسكو.',x:'إغلاق',p:'عاجل خلال 5 ساعات'}
}[lg]||null;
if(!T)return;
var rtl=lg==='ar';
var m=location.pathname.match(/^(.*?\/new-home)(\/|$)/);var base=m?m[1]:'';
var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
var S=rtl?'left':'right';
function card(){
  if(document.getElementById('ce-urgent'))return;
  var d=document.createElement('div');d.id='ce-urgent';d.setAttribute('role','status');
  d.style.cssText='box-sizing:border-box;position:fixed;bottom:16px;'+S+':16px;z-index:9998;width:min(390px,calc(100vw - 24px));background:#fff;color:#1a1a1a;border:1.5px solid #d8deec;border-radius:24px;padding:16px 18px 18px;box-shadow:0 16px 40px rgba(16,40,92,.32);font:500 14px/1.45 Onest,system-ui,sans-serif;opacity:0;transform:translateY(-30px) scale(.9);transform-origin:top '+S+';transition:opacity .5s ease,transform .6s cubic-bezier(.2,1.1,.3,1.15)'+(rtl?';direction:rtl':'');
  d.innerHTML='<div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;padding-inline-end:26px"><img src="'+base+'/assets/consul_avatar.jpg" alt="" width="62" height="62" style="flex:none;width:62px;height:62px;border-radius:50%;object-fit:cover;border:3px solid #c9a85c;box-shadow:0 4px 12px rgba(16,40,92,.3)" onerror="this.style.display=\'none\'"><div><div style="font-family:Caveat,cursive;font-weight:700;font-size:21px;line-height:1;color:#8a6a24;margin-bottom:3px">'+T.k+'</div><div style="font-weight:800;font-size:16px;line-height:1.25;color:#c4283c">'+T.h+'</div></div></div><div style="border-top:1.5px solid #e4e8f1;padding-top:10px"><div style="margin-bottom:6px"><b>'+T.a+'.</b> '+T.at+'</div><div><b>'+T.b+'.</b> '+T.bt+'</div></div><button type="button" aria-label="'+T.x+'" style="position:absolute;top:8px;'+S+':10px;background:none;border:0;font-size:26px;line-height:1;color:#4a5675;cursor:pointer;padding:4px 8px">×</button>';
  d.querySelector('button').onclick=function(){d.style.opacity='0';d.style.transform='translateY(30px) scale(.95)';setTimeout(function(){d.remove();},500);try{localStorage.setItem(K,'1');}catch(e){}};
  document.body.appendChild(d);
  setTimeout(function(){d.style.opacity='1';d.style.transform='none';},30);
}
function plane(){
  try{localStorage.setItem(K,'1');}catch(e){}
  if(calm||!document.body.animate){card();return;}
  var w=document.createElement('div');w.setAttribute('aria-hidden','true');
  w.style.cssText='position:fixed;z-index:9997;left:0;bottom:262px;pointer-events:none;display:flex;align-items:center;direction:ltr;filter:drop-shadow(0 10px 14px rgba(16,40,92,.28));'+(rtl?'flex-direction:row-reverse;':'');
  var ban='<div style="display:flex;align-items:center"><div style="background:#10285c;border:1.5px solid #c9a85c;border-radius:3px;padding:7px 16px;font:700 15px/1 Onest,system-ui,sans-serif;letter-spacing:.04em;color:#e8c987;white-space:nowrap;box-shadow:inset 0 0 0 2px #10285c,inset 0 0 0 3px rgba(201,168,92,.55)">'+T.p+'</div><div style="width:34px;height:1.5px;background:#10285c"></div></div>';
  var fl=rtl?'transform:scaleX(-1);':'';
  var pl='<svg width="210" height="64" viewBox="0 0 200 60" style="display:block;'+fl+'"><path d="M24 31 L12 5 L27 5 L56 27Z" fill="#10285c"/><path d="M12 5 L27 5 L25 9 L14 9Z" fill="#c9a85c"/><path d="M30 34 L14 44 L27 44 L50 36Z" fill="#1b4388" stroke="#10285c" stroke-width="1.2"/><path d="M18 30 C26 22 110 21 168 25 C184 27 195 31 197 34 C195 37 186 39 170 40 L34 40 C23 40 14 36 18 30Z" fill="#ffffff" stroke="#10285c" stroke-width="2"/><path d="M96 35 L66 56 L86 56 L128 38Z" fill="#e3e8f2" stroke="#10285c" stroke-width="1.8"/><ellipse cx="103" cy="45" rx="11" ry="4.6" fill="#10285c"/><ellipse cx="94" cy="45" rx="3" ry="3.6" fill="#c9a85c"/><path d="M22 35 L192 35.5" stroke="#c9a85c" stroke-width="2.2" fill="none"/><path d="M174 27 L187 30 L177 31Z" fill="#10285c"/><g fill="#10285c"><circle cx="58" cy="29" r="1.7"/><circle cx="67" cy="29" r="1.7"/><circle cx="76" cy="29" r="1.7"/><circle cx="85" cy="29" r="1.7"/><circle cx="94" cy="29" r="1.7"/><circle cx="103" cy="29" r="1.7"/><circle cx="112" cy="29" r="1.7"/><circle cx="121" cy="29" r="1.7"/><circle cx="130" cy="29" r="1.7"/><circle cx="139" cy="29" r="1.7"/><circle cx="148" cy="29" r="1.7"/></g></svg>';
  w.innerHTML=(rtl?pl+ban:ban+pl);
  document.body.appendChild(w);
  var vw=window.innerWidth,wid=w.offsetWidth||360,dur=10500;
  var from=rtl?vw+10:-wid-10,to=rtl?-wid-10:vw+10;
  var an=w.animate([{transform:'translate('+from+'px,34px)'},{transform:'translate('+(from+(to-from)*.3)+'px,-4px)',offset:.3},{transform:'translate('+(from+(to-from)*.62)+'px,6px)',offset:.62},{transform:'translate('+to+'px,-26px)'}],{duration:dur,easing:'cubic-bezier(.3,.1,.5,1)',fill:'forwards'});
  setTimeout(card,dur*.55);
  an.onfinish=function(){w.remove();};
}
function ready(){
  var t=setInterval(function(){
    if(document.querySelector('[role=status]:not(#ce-urgent)'))return;
    clearInterval(t);setTimeout(plane,2000);
  },700);
}
if(document.readyState==='complete')setTimeout(ready,1500);else window.addEventListener('load',function(){setTimeout(ready,1500);});
}catch(e){}
})();

/* Слайдер ошибок, плавное появление блоков и нижняя кнопка на телефоне (19.12.2026) */
(function(){
try{
var lg=(document.documentElement.lang||'ru').slice(0,2);
document.querySelectorAll('.pb-cmp').forEach(function(c){
  var touched=false;
  function set(s){c.setAttribute('data-s',s);c.querySelectorAll('.pb-tab').forEach(function(b){var on=b.getAttribute('data-s')===s;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');});}
  c.querySelectorAll('.pb-tab').forEach(function(b){b.addEventListener('click',function(){touched=true;set(b.getAttribute('data-s'));});});
  if('IntersectionObserver' in window){var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){o.disconnect();setTimeout(function(){if(!touched)set('good');},2800);}});},{threshold:.6});o.observe(c);}
});
if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)&&'IntersectionObserver' in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},{threshold:.08});
  document.querySelectorAll('.pb,[id=visa],[id=visa-m],[id=passport],[id=passport-m],[id=citizenship],[id=citizenship-m],[id=docs],[id=docs-m]').forEach(function(el){
    var r=el.getBoundingClientRect();
    if(r.top>window.innerHeight*0.9){el.classList.add('rv');io.observe(el);}
  });
}
var L={ru:'✍ Написать консулу',en:'✍ Write to the consul',ar:'✍ اكتبوا للقنصل'}[lg];
if(L&&document.querySelector('.mob,.sfoot,footer,.hero')){
  var a=document.createElement('a');a.id='ce-sticky';a.href='https://t.me/Consul3_bot?start=consul';a.target='_blank';a.rel='noopener';a.textContent=L;
  document.body.appendChild(a);
  function upd(){
    var busy=document.querySelector('[role=status]');
    var on=window.scrollY>420&&!busy;
    a.classList.toggle('on',on);
  }
  window.addEventListener('scroll',upd,{passive:true});setInterval(upd,600);upd();
}
}catch(e){}
})();

/* Окно «Написать команде консула»: на сайте или в Telegram (19.12.2026) */
(function(){
var T={ru:{h:'Где Вам удобнее написать?',s:'Команда консула ответит там, где Вам удобно',tg:'В Telegram',st:'На сайте',x:'Закрыть'},
en:{h:'Where would you like to write?',s:'The consul\u2019s team will reply wherever suits you',tg:'In Telegram',st:'On the website',x:'Close'},
ar:{h:'أين تفضّل أن تكتب؟',s:'سيرد فريق القنصل حيث يناسبك',tg:'عبر تيليغرام',st:'على الموقع',x:'إغلاق'}};
var lang=(document.documentElement.lang||'ru').slice(0,2);if(!T[lang])lang='ru';var t=T[lang];
function close(){var o=document.getElementById('wc');if(o)o.remove();document.body.style.overflow=''}
function open(href){close();document.body.style.overflow='hidden';
var o=document.createElement('div');o.id='wc';o.className='wl';o.setAttribute('role','dialog');o.setAttribute('aria-modal','true');
o.innerHTML='<div class="wl__b"><button type="button" class="wl__x" aria-label="'+t.x+'">\u00d7</button><div class="wl__p"><h2>'+t.h+'</h2><p>'+t.s+'</p><a class="wl__btn" target="_blank" rel="noopener"></a><a class="wl__btn wl__btn--o" id="wcs"></a></div></div>';
document.body.appendChild(o);var b=o.querySelectorAll('a');b[0].href=href;b[0].textContent=t.tg;b[1].href='/anketa.html?service=other&go=site&lang='+lang;b[1].textContent=t.st;b[0].focus();
o.querySelector('.wl__x').onclick=close;o.onclick=function(e){if(e.target===o)close()};b[0].onclick=function(){setTimeout(close,300)}}
document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href$="Consul3_bot?start=consul"],a[href$="Consul3_bot?start=consul_me"],a[href$="Consul3_bot?start=consul_team"]');if(!a||document.getElementById('wl'))return;e.preventDefault();open(a.href)});
})();
