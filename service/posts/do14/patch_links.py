#!/usr/bin/env python3
# Ссылки в теле статьи (блог их не поддерживает): ставятся после publish_post.py. Идемпотентно, якорь строго один раз.
import sys, os, shutil
SLUG = "zagranpasport-rebenku-do-14-za-granitsej"
CL = "/checklists/zagranpasport-deti-do14/"
RC = "/r/zagranpasport-deti-do14/"
def a(url, text): return '<a href="%s">%s</a>' % (url, text)
RULES = [
 ("указано в бесплатном чек-листе.", "указано в " + a(CL, "бесплатном чек-листе") + "."),
 ("разобрано в маршрутной карте.", "разобрано в " + a(RC, "маршрутной карте") + "."),
 ("<p>Бесплатный чек-лист по паспорту", "<p>" + a(CL, "Бесплатный чек-лист") + " по паспорту"),
 ("собран в маршрутной карте:", "собран в " + a(RC, "маршрутной карте") + ":"),
 ("показывает чек-лист.", "показывает " + a(CL, "чек-лист") + "."),
]
def patch(path):
    h = open(path, encoding="utf-8").read()
    ok = True
    for old, new in RULES:
        if new in h:
            print("SKIP", old); continue
        n = h.count(old)
        if n != 1:
            print("PATCH_FAIL anchor x%d: %s" % (n, old)); ok = False; continue
        h = h.replace(old, new)
        print("PATCHED", old)
    if ok:
        shutil.copyfile(path, path + ".bak-links")
        open(path, "w", encoding="utf-8").write(h)
        print("PATCH_OK", path)
    else:
        print("PATCH_NOT_APPLIED")
    return ok
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        import tempfile
        t = ("<p>... указано в бесплатном чек-листе.</p><p>... разобрано в маршрутной карте.</p>"
             "<p>Бесплатный чек-лист по паспорту ...</p><p>Полный порядок действий собран в маршрутной карте: ...</p>"
             "<p>... показывает чек-лист.</p>")
        d = tempfile.mkdtemp(); p = os.path.join(d, "index.html")
        open(p, "w", encoding="utf-8").write(t)
        r1 = patch(p); r2 = patch(p)
        out = open(p, encoding="utf-8").read()
        print("SELFTEST_OK" if (r1 and r2 and out.count("<a href=") == 5) else "SELFTEST_FAIL")
    else:
        path = sys.argv[1] if len(sys.argv) > 1 else "/var/www/consulembassy/blog/%s/index.html" % SLUG
        patch(path)
