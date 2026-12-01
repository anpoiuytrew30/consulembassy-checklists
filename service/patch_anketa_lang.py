import os, re, sys
path = os.environ["ANK"]
t = open(path, encoding="utf-8").read()
if "ce-lang-param" in t:
    print("ALREADY_PATCHED"); sys.exit(0)
ms = list(re.finditer(r'<script\b', t))
if not ms:
    print("STOP: нет тегов script"); print("PATCH_FAIL"); sys.exit(0)
i = ms[0].start()
snip = ('<script>/* ce-lang-param */try{var cl=new URLSearchParams(location.search).get("lang");'
        'if(cl==="ru"||cl==="en"||cl==="ar"){localStorage.setItem("language",cl);}}catch(e){}</script>\n    ')
t = t[:i] + snip + t[i:]
open(path, "w", encoding="utf-8").write(t)
print("LANGPARAM_OK")
