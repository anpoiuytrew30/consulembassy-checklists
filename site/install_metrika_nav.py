import os, sys, shutil, time
ROOT = os.environ.get("OUT", "/var/www/consulembassy")
rd = lambda p: open(p, encoding="utf-8").read()
blog = rd(ROOT + "/blog/index.html")
i = blog.find("mc.yandex.ru/metrika/tag.js"); j = blog.find("mc.yandex.ru/watch")
if i < 0 or j < 0:
    print("STOP no counter in blog"); sys.exit(0)
a = blog.rfind("<script", 0, i); b = blog.find("</script>", i) + 9
c = blog.rfind("<noscript", 0, j); d = blog.find("</noscript>", j) + 11
if min(a, c) < 0 or b < 9 or d < 11:
    print("STOP parse"); sys.exit(0)
snip = "\n" + blog[a:b] + "\n" + blog[c:d] + "\n"
n = 0
for dp, dn, fn in os.walk(ROOT + "/checklists"):
    if "index.html" in fn:
        p = dp + "/index.html"; t = rd(p)
        if "mc.yandex.ru" not in t and t.count("</body>") == 1:
            open(p, "w", encoding="utf-8").write(t.replace("</body>", snip + "</body>")); n += 1
print("METRIKA_PAGES", n)
p = ROOT + "/index.html"; t = rd(p)
old = '<a href="/blog/" data-i18n="nav.blog">Блог</a>\n'
if 'href="/checklists/"' in t:
    print("NAV_ALREADY")
elif t.count(old) == 1:
    shutil.copy(p, "/root/backups/index.html.%s-cl" % time.strftime("%Y%m%d-%H%M")) if os.path.isdir("/root/backups") else None
    new = old + '                <a href="/checklists/">Чек-листы</a>\n'
    open(p, "w", encoding="utf-8").write(t.replace(old, new)); print("NAV_ADDED")
else:
    print("STOP nav anchor", t.count(old))
