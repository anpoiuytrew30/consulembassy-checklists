#!/usr/bin/env python3
"""Страница навигатора «Какая виза мне нужна?»: /navigator/, /navigator/en/, /navigator/ar/. Идемпотентен."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site as B
import navigator_data as D

E = B.E
BOT = "https://t.me/Consul3_bot?start=navigator_%s"
PROVERKA = {"ru": "/proverka/", "en": "/proverka/en/", "ar": "/proverka/ar/"}

JS = r"""
(function(){
var D=__DATA__, X=__X__, root=document.getElementById("nv"), a=[];
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e;}
function link(h,c,x){var e=el("a",c,x);e.href=h;return e;}
function resolve(a){
 var c=a[0],p=a[1],i=a[2],pl=a[3],r=a[4],cx=(p===9||p===10),notes=[],extra=[],main=null;
 if(r===0){notes.push("refusal");extra.push("otkaz-v-vize");}
 if(!cx){
  if(p===0){main=(c===0)?"turisticheskaya-viza-13-stran":"turisticheskaya-viza";}else{main=D.slugs[p];}
  if(p===0&&c===0){extra.push("turisticheskaya-viza");}
  extra.push("pasport-dlya-vizy","foto-na-vizu","vizovaya-anketa");
  if(p===0&&i<=3){notes.push("tour_inv");}
  if(p===0&&c===2){notes.push("tour_13");}
  if(p===1&&(i>=1&&i<=4)){notes.push("rel_inv");}
  if(p===4&&i===4){notes.push("work_inv");}
  if((p!==0&&i===5)||(p!==0&&p!==1&&i===3)){notes.push("inv_unknown");}
  if(p===7){notes.push("rvp");}
  if(pl===1){notes.push(p===1?"place_rel":"place");}
 }
 return {complex:cx,main:main,card:main,extra:extra,notes:notes};
}
window.__nvResolve=resolve;
function btn(txt,fn,cls){var b=el("button","btn"+(cls?" "+cls:""),txt);b.type="button";b.onclick=fn;return b;}
function nav(box){
 var row=el("p","cl-actions");
 if(a.length>0&&a.length<5){row.appendChild(btn(D.t.back,function(){a.pop();draw();}));}
 if(a.length>=5){row.appendChild(btn(D.t.restart,function(){a=[];draw();}));}
 row.appendChild(link(X.home,"btn",D.t.home));
 box.appendChild(row);
}
function question(){
 var n=a.length,q=D.t.q[n];
 root.appendChild(el("p","",D.t.step.replace("%d",n+1)));
 root.appendChild(el("h2","",q.t));
 if(n===0){root.appendChild(el("p","",D.t.intro));}
 if(q.hint){root.appendChild(el("p","",q.hint));}
 var box=el("div","cl-list");
 q.o.forEach(function(o,k){var li=el("div");li.appendChild(btn(o,function(){a.push(k);draw();}));box.appendChild(li);});
 root.appendChild(box);
 nav(root);
}
function ul(items){var u=el("ul");items.forEach(function(x){u.appendChild(el("li","",x));});return u;}
function cl(slug){return X.cl+slug+"/";}
function result(){
 var r=resolve(a),t=D.t;
 root.appendChild(el("h2","",r.complex?t.complex_h:t.res_head));
 if(r.complex){
  root.appendChild(el("p","",t.complex));
 }else{
  var p=el("p","cl-actions");
  p.appendChild(link(cl(r.main),"btn btn--primary",t.main.replace("%s",D.titles[r.main])));
  root.appendChild(p);
  var cp=el("p","cl-actions");
  cp.appendChild(link(cl(r.card),"btn",D.ready[r.card]?t.card_ready:t.card_soon));
  root.appendChild(cp);
  if(r.notes.length){
   root.appendChild(el("h3","",t.notes_h));
   root.appendChild(ul(r.notes.map(function(k){return t.notes[k];})));
  }
 }
 if(r.complex&&r.extra.length){
  var up=el("p","cl-actions");
  up.appendChild(link(cl(r.extra[0]),"btn",D.titles[r.extra[0]]));
  root.appendChild(up);
 }else if(r.extra.length){
  root.appendChild(el("h3","",t.extra_h));
  var ex=el("ul");
  r.extra.forEach(function(s){var li=el("li");li.appendChild(link(cl(s),"",D.titles[s]));ex.appendChild(li);});
  root.appendChild(ex);
 }
 var box=el("div","cl-box");
 box.appendChild(el("p","",t.check_text));
 var bp=el("p");bp.appendChild(link(X.order,"btn btn--primary",t.check_btn));
 box.appendChild(bp);root.appendChild(box);
 root.appendChild(el("p","",t.disc));
 nav(root);
}
function draw(){
 root.textContent="";
 if(a.length<5){question();}else{result();}
 try{root.scrollIntoView({behavior:"smooth",block:"start"});}catch(e){}
}
draw();
})();
"""


def build(lang):
    manifest = json.load(open(B.ROOT + "/manifest.json", encoding="utf-8"))
    by = {e["slug"]: e for e in manifest}
    titles = {s: B.cap(by[s]["title"][lang]) for s in by}
    ready = {s: by[s].get("card", {}).get("status") == "ready" for s in by}
    t = D.NV[lang]
    data = {"t": {k: v for k, v in t.items() if k in ("intro", "step", "back", "home", "restart", "q", "res_head", "main",
                                                      "extra_h", "card_ready", "card_soon", "check_btn", "check_text",
                                                      "complex_h", "complex", "notes_h", "notes", "disc")},
            "titles": titles, "ready": ready,
            "slugs": {str(k): v for k, v in D.SLUG_BY_PURPOSE.items()}}
    x = {"home": "/", "cl": B.base(lang),
         "order": B.SITE + "/anketa.html?service=situation_check&utm_source=navigator&utm_medium=button&lang=" + lang}
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__X__", json.dumps(x, ensure_ascii=False))
    title = "%s — %s" % (t["title"], B.T[lang]["logo"])
    desc = t["intro"]
    alts = {l: path(l) for l in B.LANGS}
    body = ('        <div id="nv"></div>\n'
            '        <noscript><p><a href="%s">%s</a></p></noscript>\n'
            '        <p class="cl-actions"><a class="btn" href="%s">%s</a> <a class="btn" href="%s">%s</a></p>\n'
            '        <script>%s</script>\n') % (
        E(B.base(lang)), E(t["open_catalog"]), E(BOT % lang), E(t["open_bot"]), E(B.base(lang)), E(t["open_catalog"]), js)
    html = B.page(lang, title, desc, path(lang), alts, t["title"], desc, body)
    html = re.sub(r'\s*<nav class="breadcrumbs breadcrumbs--bottom">.*?</nav>', "", html, flags=re.S)
    return html


def path(lang):
    return "/navigator/" if lang == "ru" else "/navigator/%s/" % lang


def main():
    n = 0
    for lang in B.LANGS:
        B.write(B.OUT + path(lang) + "index.html", build(lang)); n += 1
    sp = B.OUT + "/sitemap.xml"
    if os.path.exists(sp):
        import datetime
        s = open(sp, encoding="utf-8").read()
        add = ""
        for lang in B.LANGS:
            loc = B.SITE + path(lang)
            if "<loc>%s</loc>" % loc not in s:
                add += "  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (loc, datetime.date.today().isoformat())
        if add:
            open(sp, "w", encoding="utf-8").write(s.replace("</urlset>", add + "</urlset>"))
    print("NAVIGATOR_OK", n)


if __name__ == "__main__":
    main()
