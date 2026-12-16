#!/usr/bin/env python3
"""Страница навигатора «Какая виза мне нужна?»: /navigator/, /navigator/en/, /navigator/ar/. Идемпотентен."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_site as B
import navigator_data as D

E = B.E
BOT = "https://t.me/Consul3_bot?start=navigator_%s"
PROVERKA = {"ru": "/proverka/", "en": "/proverka/en/", "ar": "/proverka/ar/"}

NVCSS = """        <style>
        .nv-step{display:inline-block;margin:0 0 10px;padding:4px 14px;border-radius:999px;background:#c9a85c;color:#10285c;font-weight:700;font-size:14px}
        .nv-q{font-size:30px;line-height:1.2;color:#10285c;margin:4px 0 14px}
        .nv-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:18px 0 8px}
        .nv-opts .btn{width:100%%;min-height:56px;justify-content:flex-start;text-align:start;border-radius:16px;padding:12px 18px;line-height:1.25}
        .nv-opts .btn:hover{border-color:#c9a85c;background:#fbf6ea}
        .nv-nav{margin-top:26px;padding-top:18px;border-top:1px solid #d8deec;display:flex;flex-wrap:wrap;gap:12px}
        .nv-nav .btn{color:#fff!important;border-color:transparent}
        .nv-back{background:#1b4388!important}.nv-home{background:#1f6b4f!important}.nv-tg{background:#229ed9!important}
        .nv-nav .btn:hover{filter:brightness(1.1)}
        .btn--check{background:#5c1a28!important;color:#fff!important;border-color:#5c1a28!important}
        .btn--check:hover{background:#7a2436!important}
        @media(max-width:700px){.nv-opts{grid-template-columns:1fr}.nv-q{font-size:24px}}
        </style>
"""

JS = r"""
(function(){
var D=__DATA__, X=__X__, root=document.getElementById("nv"), S=[];
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e;}
function link(h,c,x){var e=el("a",c,x);e.href=h;return e;}
function btn(txt,fn,cls){var b=el("button","btn"+(cls?" "+cls:""),txt);b.type="button";b.onclick=fn;return b;}
function cl(slug){return X.cl+slug+"/";}
var KEYS=D.keys, N=D.n2;
// шаги: S = [ключ цели, ответ2 (если есть), место]
function needQ2(p){return p==="tour"||p==="biz"||p==="work"||p==="study"||p==="hum"||p==="rel";}
function total(){var p=S[0];if(p===undefined)return 3;if(p==="other")return 1;return needQ2(p)?3:2;}
function nav(box,first,last){
 var row=el("p","cl-actions nv-nav");
 if(S.length>0&&!last){row.appendChild(btn(D.t.back,function(){S.pop();draw();},"nv-back"));}
 if(last){row.appendChild(btn(D.t.restart,function(){S=[];draw();},"nv-back"));}
 row.appendChild(link(X.home,"btn nv-home",D.t.home));
 if(first||last){row.appendChild(link(X.bot,"btn nv-tg",D.t.open_bot));}
 box.appendChild(row);
}
function ask(title,opts,onpick,hint){
 var t=total(),n=S.length+1;
 root.appendChild(el("p","nv-step",D.t.step.replace("%d",n).replace("%d",t)));
 root.appendChild(el("h2","nv-q",title));
 if(n===1){root.appendChild(el("p","",D.t.intro));}
 if(hint){root.appendChild(hint);}
 var box=el("div","nv-opts");
 opts.forEach(function(o,k){box.appendChild(btn(o,function(){onpick(k);},"nv-opt"));});
 root.appendChild(box);
 nav(root,n===1,false);
}
function push(v){S.push(v);draw();}
function step(){
 var p=S[0];
 if(S.length===0){ask(D.t.purpose_t,D.t.purpose,function(k){push(KEYS[k]);});return;}
 if(p==="other"){result();return;}
 if(S.length===1&&needQ2(p)){
  if(p==="tour"){var h=el("p","");h.appendChild(document.createTextNode(D.t.tour_h+" "));h.appendChild(link(cl(D.t13),"",D.titles[D.t13]));
   ask(D.t.tour_t,D.t.tour_o,function(k){push(k===0?"c13":"cx");},h);}
  else if(p==="rel"){ask(D.t.rel_t,D.t.rel_o,function(k){push(k===0?"yes":"no");});}
  else{ask(D.t.inv_t,D.t.inv_o,function(k){push(["mvd","mid","no"][k]);});}
  return;
 }
 if(S.length===(needQ2(p)?2:1)){ask(D.t.place_t,D.t.place_o,function(k){push(k===0?"home":"res");});return;}
 result();
}
function ul(items){var u=el("ul");items.forEach(function(x){u.appendChild(el("li","",x));});return u;}
function result(){
 var p=S[0],q2=needQ2(p)?S[1]:null,pl=S[S.length-1];
 if(p==="other"){
  root.appendChild(el("h2","nv-q",D.t.complex_h));
  root.appendChild(el("p","",D.t.complex));
  var b0=el("div","cl-box");b0.appendChild(el("p","",D.t.check_text));var bp0=el("p");bp0.appendChild(link(X.order,"btn btn--check",D.t.check_btn));b0.appendChild(bp0);root.appendChild(b0);
  root.appendChild(el("p","",D.t.disc));nav(root,false,true);return;
 }
 var main=p==="tour"?(q2==="c13"?D.t13:"turisticheskaya-viza"):D.slugs[p];
 var notes=[],extra=[];
 if(p==="tour"&&q2==="c13"){extra.push("turisticheskaya-viza");}
 extra.push("pasport-dlya-vizy","foto-na-vizu","vizovaya-anketa");
 if(q2==="no"){notes.push(p==="rel"?"rel_no":"inv_no");}
 if(p==="rvp"){notes.push("rvp");}
 if(pl==="res"){notes.push(p==="rel"?"place_rel":"place");}
 root.appendChild(el("h2","nv-q",D.t.res_head));
 var m=el("p","cl-actions");m.appendChild(link(cl(main),"btn btn--primary",D.t.main.replace("%s",D.titles[main])));root.appendChild(m);
 var c=el("p","cl-actions");c.appendChild(link(cl(main),"btn",D.ready[main]?D.t.card_ready:D.t.card_soon));root.appendChild(c);
 if(notes.length){root.appendChild(el("h3","",D.t.notes_h));root.appendChild(ul(notes.map(function(k){return N[k];})));}
 root.appendChild(el("h3","",D.t.extra_h));
 var ex=el("ul");extra.forEach(function(s){var li=el("li");li.appendChild(link(cl(s),"",D.titles[s]));ex.appendChild(li);});
 var old=el("li");old.appendChild(document.createTextNode(D.t.extra_old+": "));old.appendChild(link(cl("otkaz-v-vize"),"",D.titles["otkaz-v-vize"]));ex.appendChild(old);
 root.appendChild(ex);
 var box=el("div","cl-box");box.appendChild(el("p","",D.t.check_text));
 var bp=el("p");bp.appendChild(link(X.order,"btn btn--check",D.t.check_btn));box.appendChild(bp);root.appendChild(box);
 root.appendChild(el("p","",D.t.disc));
 nav(root,false,true);
}
function draw(){
 root.textContent="";step();
 try{root.scrollIntoView({behavior:"smooth",block:"start"});}catch(e){}
}
draw();
})();
"""


def build(lang):
    manifest = json.load(open(B.ROOT + "/manifest.json", encoding="utf-8"))
    by = {e["slug"]: e for e in manifest}
    titles = {s: B.cap(by[s]["title"][lang]) for s in by}
    import build_cards as BC
    ready = {c["slug"]: bool(c["ready"]) for c in BC.CARDS}
    t = D.NV[lang]
    import navigator2_data as D2
    n2 = D2.NV2[lang]
    t2 = dict(n2); t2.pop("n")
    t2.update({k: t[k] for k in ("back", "home", "restart", "open_bot", "res_head", "main", "extra_h", "card_ready", "card_soon",
                                 "check_btn", "check_text", "complex_h", "complex", "notes_h", "disc")})
    t2["notes_h"] = t["notes_h"]
    data = {"t": t2, "n2": n2["n"], "keys": D2.KEYS, "titles": titles, "ready": ready, "slugs": D2.SLUG, "t13": "turisticheskaya-viza-13-stran"}
    x = {"home": "/", "bot": BOT % lang, "cl": B.base(lang),
         "order": B.SITE + "/anketa.html?service=situation_check&utm_source=navigator&utm_medium=button&lang=" + lang}
    js = JS.replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__X__", json.dumps(x, ensure_ascii=False))
    title = "%s — %s" % (t["title"], B.T[lang]["logo"])
    desc = n2["intro"]
    alts = {l: path(l) for l in B.LANGS}
    body = (NVCSS + '        <div id="nv"></div>\n'
            '        <noscript><p><a href="%s">%s</a></p></noscript>\n'
            '        <script>%s</script>\n') % (
        E(B.base(lang)), E(t["open_catalog"]), js)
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
