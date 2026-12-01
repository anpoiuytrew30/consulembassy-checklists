import os, re, sys
root = "/var/www/consulembassy"
js_path = os.path.join(root, "script.js")
ix_path = os.path.join(root, "index.html")
js = open(js_path, encoding="utf-8").read()
ix = open(ix_path, encoding="utf-8").read()
if "situation_check\" + (lang" in js:
    print("ALREADY_PATCHED"); sys.exit(0)
anchor = 'var priceNodes = document.querySelectorAll("[data-price]");'
if js.count(anchor) != 1:
    print("STOP: якорь найден", js.count(anchor), "раз"); sys.exit(0)
add = ('var scImg = document.querySelector(\'img.card__image[src*="situation_check"]\');\n'
       '        if (scImg) { scImg.src = "images/services/situation_check" + (lang === "ru" ? "" : "_" + lang) + ".jpg"; }\n'
       '        ')
js = js.replace(anchor, add + anchor)
m = re.findall(r'script\.js\?v=([A-Za-z0-9_]+)', ix)
if len(m) == 1:
    ix = ix.replace("script.js?v=" + m[0], "script.js?v=" + m[0] + "sc1")
    note = "VERSION_BUMPED"
else:
    note = "NO_VERSION_PARAM(" + str(len(m)) + ")"
compile("1", "x", "eval")
open(js_path, "w", encoding="utf-8").write(js)
open(ix_path, "w", encoding="utf-8").write(ix)
print(note); print("LANGIMG_OK")
