import os, sys
root = os.environ["SITE"]
TAG = '<script src="offerlink.js?v=ol1"></script>\n'
res = []
for name in ("index.html", "anketa.html"):
    p = os.path.join(root, name)
    t = open(p, encoding="utf-8").read()
    if "offerlink.js" in t:
        res.append(name + ":already"); continue
    if t.count("</body>") != 1:
        print("STOP: </body> в", name, t.count("</body>")); print("PATCH_FAIL"); sys.exit(0)
    open(p, "w", encoding="utf-8").write(t.replace("</body>", TAG + "</body>"))
    res.append(name + ":ok")
print("OFFERLINK_OK", " ".join(res))
