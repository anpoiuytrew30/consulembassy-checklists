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
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="Consul3_bot?start=wait_"]');if(!a)return;var m=a.href.match(/start=wait_([a-z0-9_]+?)_(ru|en|ar)$/i);if(!m)return;e.preventDefault();open(a.href,m[1])});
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
          if(a.target==='_blank'){window.open(a.href,'_blank','noopener');}else{location.href=a.href;}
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
ru:{t:'Мы только запускаемся и тестируем оплату, поэтому цены сейчас минимальные: дешевле Вы вряд ли найдёте. Позже они станут выше.',b:'Выбрать услугу',x:'Закрыть'},
en:{t:'We are just getting started and testing payments, so prices are at their lowest for now: you are unlikely to find cheaper. They will go up later.',b:'Choose a service',x:'Close'},
ar:{t:'نحن في بداية الطريق ونختبر الدفع، لذلك الأسعار الآن في أدنى مستوى لها، ومن غير المرجح أن تجد أرخص منها. سترتفع لاحقًا.',b:'اختر الخدمة',x:'إغلاق'}
}[lg]||null;
if(!T)return;
var m=location.pathname.match(/^(.*?\/new-home)(\/|$)/);var base=m?m[1]:'';
var home=base+(lg==='ru'?'/':'/'+lg+'/');
var el=document.getElementById('services')||document.getElementById('visa');
var onHome=(location.pathname===home||location.pathname===home+'index.html');var href=onHome?'#top':home;
var d=document.createElement('div');
d.setAttribute('role','status');
d.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;max-width:1100px;margin:0 auto;background:#ffd84d;color:#10285c;border-radius:26px;padding:clamp(14px,3vw,22px) 52px clamp(14px,3vw,22px) clamp(16px,3vw,28px);display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px;box-shadow:0 10px 30px rgba(16,40,92,.3);border:2px solid #e0b320;font:600 clamp(15px,3.8vw,20px)/1.4 Manrope,Arial,sans-serif';
d.innerHTML='<span style="flex:1 1 320px">'+T.t+'</span><a href="'+href+'" style="background:#0f6b6b;color:#fff;border-radius:999px;padding:11px 24px;font-weight:800;font-size:clamp(15px,3.6vw,18px);text-decoration:none;white-space:nowrap">'+T.b+'</a><button type="button" aria-label="'+T.x+'" style="position:absolute;top:12px;'+(lg==='ar'?'left':'right')+':16px;background:none;border:0;color:#10285c;font-size:34px;line-height:1;cursor:pointer;padding:4px 10px">\u00d7</button>';
d.querySelector('button').onclick=function(){d.remove();try{localStorage.setItem(K,'1');}catch(e){}};
d.querySelector('a').onclick=function(ev){try{localStorage.setItem(K,'1');}catch(e){}if(onHome){ev.preventDefault();window.scrollTo({top:0,behavior:'smooth'});d.remove();}};
document.body.appendChild(d);
}catch(e){}
})();
