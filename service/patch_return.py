#!/usr/bin/env python3
"""Возврат с Робокассы на страницу «Платёж принят»: переход на страницу заказа по номеру платежа (метка cards-v2)."""
import os, re
p = os.environ["PAGE"]; kind = os.environ.get("KIND", "success")
t = open(p, encoding="utf-8").read()
if "cards-v2" in t:
    print("RETURN_ALREADY"); raise SystemExit
t = re.sub(r"<script>/\*cards-v1\*/.*?</script>\n?", "", t, flags=re.S)
if kind == "success":
    js = ("(function(){try{var q=new URLSearchParams(location.search);var inv=q.get('InvId'),sg=q.get('SignatureValue'),sm=q.get('OutSum');"
          "var o={};try{o=JSON.parse(localStorage.getItem('cardOrder')||'{}')}catch(e){}"
          "var ui=o.ui||'ru';var p=ui==='en'?'/cards/en/':ui==='ar'?'/cards/ar/':'/cards/';"
          "if(inv&&sg&&sm&&parseInt(inv,10)>=9000000){location.replace(p+'order/?inv='+encodeURIComponent(inv)+'&sum='+encodeURIComponent(sm)+'&sig='+encodeURIComponent(sg));return}"
          "if(o.t&&Date.now()-o.ts<7200000){location.replace(p+'order/')}}catch(e){}})();")
else:
    js = ("(function(){try{var o=JSON.parse(localStorage.getItem('cardOrder')||'{}');"
          "if(o.t&&Date.now()-o.ts<7200000){var p=o.ui==='en'?'/cards/en/':o.ui==='ar'?'/cards/ar/':'/cards/';location.replace(p+'cancel/')}}catch(e){}})();")
sn = "<script>/*cards-v2*/" + js + "</script>\n"
i = t.lower().rfind("</body>")
t = (t[:i] + sn + t[i:]) if i >= 0 else (t + "\n" + sn)
open(p, "w", encoding="utf-8").write(t)
print("RETURN_OK")
