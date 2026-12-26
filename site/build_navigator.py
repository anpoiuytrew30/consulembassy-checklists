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
        #nv{background:#f6f1e7;border-radius:22px;padding:26px 30px}
        .nv-opts .btn{background:#fff}
        .nv-step{display:inline-block;margin:0 0 10px;padding:4px 14px;border-radius:999px;background:#c9a85c;color:#10285c;font-weight:700;font-size:14px}
        .nv-res{background:#dfe8f6;border-radius:22px;padding:26px 30px;margin:4px 0 18px;display:flex;flex-direction:column;gap:8px;border-inline-start:8px solid #c9a85c}
        .nv-hl{background:#fbf3dc;border:1.5px solid #c9a85c;border-radius:16px;padding:14px 18px;margin:0 0 18px}.nv-hl b{display:block;color:#8a6a24;margin-bottom:4px}.nv-hl p{margin:0;color:#10285c}
        .nv-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}.nv-chip{background:#fff;border:1.5px solid #c9a85c;border-radius:999px;padding:5px 14px;font-weight:700;font-size:14px;color:#10285c}
        .nv-res__lead{color:#5c1a28;font-weight:700;font-size:16px}
        .nv-res__t{color:#10285c;font-size:34px;line-height:1.15}
        .nv-q{font-size:30px;line-height:1.2;color:#10285c;margin:4px 0 14px}
        .nv-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:18px 0 8px}
        .nv-opts .btn{width:100%%;min-height:56px;justify-content:flex-start;text-align:start;border-radius:16px;padding:12px 18px;line-height:1.25}
        .nv-opts .btn:hover{border-color:#c9a85c;background:#fbf6ea}
        .nv-nav{margin-top:26px;padding-top:18px;border-top:1px solid #d8deec;display:flex;flex-wrap:wrap;gap:12px}
        .nv-nav .btn{color:#fff!important;border-color:transparent}
        .nv-back{background:#1b4388!important}.nv-home{background:#1f6b4f!important}.nv-tg{background:#229ed9!important}
        .nv-nav .btn:hover{filter:brightness(1.1)}
        .btn--check{background:#b8452a!important;color:#fff!important;border-color:#b8452a!important}
        .btn--check:hover{background:#9a3820!important}
        @media(max-width:700px){.nv-opts{grid-template-columns:1fr}.nv-q{font-size:24px}.nv-res__t{font-size:26px}}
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
function needQ2(p){return p==="other"||p==="tour"||p==="biz"||p==="work"||p==="study"||p==="hum"||p==="rel";}
function F(){var g=S[0];if(g===undefined)return [];if(g==="tour")return ["tour"].concat(S.slice(1));return S.slice(1);}
function elig(p){return p==="other"||p==="tour"||p==="rel"||p==="guest"||p==="biz"||p==="work"||p==="hum";}
function askStay(p){return p==="rel"||p==="guest"||p==="work";}
function total(){var g=S[0],f=F();if(g===undefined||f.length===0)return "3–5";var p=f[0];var b0=needQ2(p)?2:1,n=(g==="tour"?1:2)+(needQ2(p)?1:0)+1;if(elig(p)){n+=1;var e=f[b0];if(askStay(p)&&e!==2)n+=1;}return n;}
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
 if(S.length===0){ask(D.t.group_t,D.t.group,function(k){push(D.gkeys[k]);});return;}
 var g=S[0];
 if(g!=="tour"&&S.length===1){var r=D.t.refine[g];ask(r.t,r.o,function(k){push(r.k[k]);});return;}
 var f=F(),p=f[0];
 if(f.length===1&&needQ2(p)){
  if(p==="tour"){var h=el("p","");h.appendChild(document.createTextNode(D.t.tour_h+" "));h.appendChild(link(cl(D.t13),"",D.titles[D.t13]));
   ask(D.t.tour_t,D.t.tour_o,function(k){push(k===0?"c13":"cx");},h);}
  else if(p==="rel"){ask(D.t.rel_t,D.t.rel_o,function(k){push(k===0?"yes":"no");});}
  else{ask(D.t.inv_t,D.t.inv_o,function(k){push(["mvd","mid","no"][k]);});}
  return;
 }
 var b0=needQ2(p)?2:1;
 if(elig(p)&&f.length===b0){ask(D.t.ent_t,D.t.ent_o,function(k){push(k);});return;}
 if(elig(p)&&askStay(p)&&f[b0]!==2&&f.length===b0+1){ask(f[b0]>0?D.t.stay_tn:D.t.stay_t1,D.t.stay_o,function(k){push(k);});return;}
 if(f.length===b0+(elig(p)?(askStay(p)&&f[b0]!==2?2:1):0)){ask(D.t.place_t,D.t.place_o,function(k){push(k===0?"home":"res");});return;}
 result();
}
function checkBand(){
 var c=el("div","cta cta--check"),t=el("div","cta__t"),b=el("div","cta__b");
 t.appendChild(el("b","",D.t.check_btn.replace(" — ","\u00a0– ").replace(/[\d,. \u00a0]+(₽|RUB)( \/ \d+ \$)?|\d+ \$ \/ [\d,]+ RUB|\d+ دولارًا \/ \d+ روبلًا/g,function(m){return m.replace(/ /g,"\u00a0");})));t.appendChild(el("span","",D.t.check_text));
 b.appendChild(link(X.order,"btn btn--gold",D.t.order_note));c.appendChild(t);c.appendChild(b);return c;
}
function ul(items){var u=el("ul");items.forEach(function(x){u.appendChild(el("li","",x));});return u;}
function result(){
 var f=F(),p=f[0],q2=needQ2(p)?f[1]:null,pl=f[f.length-1],b0=needQ2(p)?2:1,ent=elig(p)?f[b0]:null,stay=(elig(p)&&askStay(p)&&f[b0]!==2)?f[b0+1]:null;
 if(p==="study")ent=0;
 if(ent!==null&&(stay===1))ent=2;
 if(p==="other"){
  root.appendChild(el("h2","nv-q",D.t.complex_h));
  root.appendChild(el("p","",D.t.complex));
  root.appendChild(checkBand());
  nav(root,false,true);return;
 }
 var main=p==="tour"?(q2==="c13"?D.t13:"turisticheskaya-viza"):D.slugs[p];
 var tk={tour:"tour",rel:"private",guest:"private",biz:"biz",work:"work",study:"study",hum:"hum"}[p];
 var notes=[],extra=[],hl=null;
 if(p==="tour"&&q2==="c13"){extra.push("turisticheskaya-viza");}
 extra.push("pasport-dlya-vizy","foto-na-vizu","vizovaya-anketa");
 if(q2==="no"){notes.push(p==="rel"?"rel_no":"inv_no");}
 if(p==="rvp"){notes.push("rvp");}
 if(stay===1&&p!=="guest"){notes.push("long");}
 if(p==="tour"&&ent===2){notes.push("tour_multi");}
 if((p==="biz"||p==="hum")&&ent===2){notes.push("multi_year");}

 if(p==="study"){notes.push("study_note");}
 if(pl==="res"){if(p==="rel"){hl=N.place_rel;}else{notes.push("place");}}
 var rc=el("div","nv-res");rc.appendChild(el("span","nv-res__lead",D.t.res_lead));rc.appendChild(el("b","nv-res__t",tk?D.t.title_fmt.replace("%a",D.t.adj[tk]).replace("%e",D.t.ent_adj[ent]):D.titles[main]));;root.appendChild(rc);
 if(hl){var hb=el("div","nv-hl");hb.appendChild(el("b","",D.t.hl_h));hb.appendChild(el("p","",hl));root.appendChild(hb);}
 if(notes.length){root.appendChild(el("h3","",D.t.notes_h));root.appendChild(ul(notes.map(function(k){return N[k];})));}
 root.appendChild(el("h3","",D.t.useful_h));
 var pr=el("div","nv-plates");pr.appendChild(link(cl(main),"nv-pl nv-pl--cl",D.t.main.replace("%s",D.titles[main])));
 var rc2=link(X.cl.replace("/checklists/","/r/")+main+"/","nv-pl nv-pl--rc","");var ct=D.ready[main]?D.t.card_ready:D.t.card_soon;var pm=ct.match(/\d[\d\s\u00a0,.]*\s?(?:₽|RUB|روبل\S*)/);
 if(D.ready[main]&&pm){var ix=ct.indexOf(pm[0]);rc2.appendChild(document.createTextNode(ct.slice(0,ix).replace(/[,،\s]+$/,"")+" "));rc2.appendChild(el("b","nv-price",pm[0]));}else{rc2.appendChild(document.createTextNode(ct));}
 pr.appendChild(rc2);root.appendChild(pr);
 var ex=el("ul");extra.forEach(function(s){var li=el("li");li.appendChild(link(cl(s),"",D.titles[s]));ex.appendChild(li);});
 var old=el("li");old.appendChild(document.createTextNode(D.t.extra_old+": "));old.appendChild(link(cl("otkaz-v-vize"),"",D.titles["otkaz-v-vize"]));ex.appendChild(old);
 root.appendChild(ex);
 root.appendChild(checkBand());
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
                                 "check_btn", "check_text", "order_note", "complex_h", "complex", "notes_h", "disc")})
    t2["notes_h"] = t["notes_h"]
    n2["n"]["long"] = n2["long"]; n2["n"]["tour_multi"] = n2["tour_multi"]
    for k_ in ("multi_year", "study_note"): n2["n"][k_] = n2[k_]
    data = {"t": t2, "n2": n2["n"], "gkeys": D2.GKEYS, "keys": D2.KEYS, "titles": titles, "ready": ready, "slugs": D2.SLUG, "t13": "turisticheskaya-viza-13-stran"}
    x = {"home": "/" if lang == "ru" else "/%s/" % lang, "bot": BOT % lang, "cl": B.base(lang),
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
    html = html.replace('<header class="np__hero">', '<header class="np__hero"><img class="np__globe" src="%s/assets/globe.svg" alt="">' % B.PRE, 1)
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
