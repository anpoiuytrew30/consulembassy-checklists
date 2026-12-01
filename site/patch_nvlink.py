import os, sys
root = os.environ["SITE"]
p = os.path.join(root, "index.html")
t = open(p, encoding="utf-8").read()
if "data-nvlink" in t:
    print("NVLINK_ALREADY"); sys.exit(0)
old = '<a href="/checklists/">Чек-листы</a>'
if t.count(old) != 1:
    print("STOP: якорь меню", t.count(old)); print("PATCH_FAIL"); sys.exit(0)
if t.count("</body>") != 1:
    print("STOP: </body>", t.count("</body>")); print("PATCH_FAIL"); sys.exit(0)
new = ('<a href="/checklists/" data-nvlink="cl">Чек-листы</a>\n                '
       '<a href="/navigator/" data-nvlink="nv">Какая виза нужна?</a>')
t = t.replace(old, new).replace("</body>", '<script src="nvlink.js?v=nl1"></script>\n</body>')
open(p, "w", encoding="utf-8").write(t)
print("NVLINK_OK")
