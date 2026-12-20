"""20.12.2026: кнопка в шапке главной (меньше, золотая), ответ владельца под отзывом, страница модерации с полем ответа.
ROOT=<папка сайта> python3 patch_reviews_reply_hdr.py  — меняет только найденные строго по одному разу якоря (иначе PATCH_FAIL)."""
import os, sys, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site"))
ROOT = os.environ["ROOT"]
fails = 0

def rd(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def wr(p, t): open(os.path.join(ROOT, p), "w", encoding="utf-8").write(t)

def sub1(t, a, b, label):
    global fails
    if b in t and a not in t:
        print("ALREADY", label); return t
    if t.count(a) != 1:
        print("PATCH_FAIL", label, t.count(a)); fails += 1; return t
    return t.replace(a, b)

# 1. шапка главной
for f in ("index.html", "en/index.html", "ar/index.html"):
    t = rd(f)
    t = sub1(t, "background:#1b4388;color:#ffffff;padding:11px 6px;height:40px", "background:#c9a85c;color:#10285c;padding:11px 5px;height:40px", f + " mob color")
    t = sub1(t, "font-weight:800;font-size:9.5px", "font-weight:800;font-size:8.4px", f + " mob size")
    t = sub1(t, "background:#1b4388;color:#ffffff;padding:16px 26px;border-radius:999px;font-weight:800;font-size:17px", "background:#c9a85c;color:#10285c;padding:16px 26px;border-radius:999px;font-weight:800;font-size:17px", f + " dsk color")
    wr(f, t)

# 2. отзывы: ответ под отзывом
CSS_A = ".fb-item p{margin:8px 0 0;white-space:pre-wrap;word-break:break-word}"
CSS_B = CSS_A + "\n.fb-reply{margin:10px 0 0;padding:10px 12px;border-inline-start:3px solid #c9a85c;background:#f4f1e8;border-radius:8px}.fb-reply b{font-size:13px;color:#8a6a24}.fb-reply p{margin:4px 0 0}"
JS_A = "'<small>'+dt+'</small><p>'+esc(x.text)+'</p></li>'"
JS_B = "'<small>'+dt+'</small><p>'+esc(x.text)+'</p>'+(x.reply?'<div class=\"fb-reply\"><b>'+({ru:'Ответ консула',en:'Reply from the consul',ar:'رد القنصل'}[C.lang]||'')+'</b><p>'+esc(x.reply)+'</p></div>':'')+'</li>'"
for f in ("reviews/index.html", "reviews/en/index.html", "reviews/ar/index.html"):
    t = rd(f)
    t = sub1(t, CSS_A, CSS_B, f + " css")
    t = sub1(t, JS_A, JS_B, f + " js")
    wr(f, t)

# 3. страница модерации
import build_feedback as BF
os.makedirs(os.path.join(ROOT, "moderate"), exist_ok=True)
wr("moderate/index.html", BF.MODERATE)
print("MODERATE_WRITTEN")
print("PATCH_FAIL_COUNT", fails)
print("PATCH_OK" if fails == 0 else "PATCH_FAIL")
