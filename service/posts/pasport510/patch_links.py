#!/usr/bin/env python3
# Ссылки в теле статьи (блог их не поддерживает): ставятся после publish_post.py. Идемпотентно, якорь строго один раз.
import sys, os, shutil
SLUG = "zagranpasport-5-ili-10-let-za-granitsej"
CL = "/checklists/zagranpasport-vzroslyj/"
RC = "/r/zagranpasport-vzroslyj/"
P14 = "/blog/zagranpasport-rebenku-do-14-za-granitsej/"
P1417 = "/blog/zagranpasport-podrostku-14-17-za-granitsej/"
def a(url, text): return '<a href="%s">%s</a>' % (url, text)
RULES = [
 ("указано в бесплатном чек-листе.", "указано в " + a(CL, "бесплатном чек-листе") + "."),
 ("собраны в маршрутной карте:", "собраны в " + a(RC, "маршрутной карте") + ":"),
 ("Загранпаспорт за границей, взрослый (от 18 лет).", a(RC, "Загранпаспорт за границей, взрослый (от 18 лет).")),
 ("оформила паспорт сыну", a(P14, "оформила паспорт сыну")),
 ("документами дочери", a(P1417, "документами дочери")),
 ("с сыном до 14 лет", "с " + a(P14, "сыном до 14 лет")),
 ("с дочерью от 14 до 17", "с " + a(P1417, "дочерью от 14 до 17")),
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
        t = ("<p>Анна из Аммана уже оформила паспорт сыну и разобралась с документами дочери.</p>"
             "<p>... указано в бесплатном чек-листе. Скачайте.</p><p>... собраны в маршрутной карте:</p>"
             "<ul><li>Загранпаспорт за границей, взрослый (от 18 лет).</li></ul>"
             "<p>Анна уже прошла этот путь с сыном до 14 лет и с дочерью от 14 до 17.</p>")
        d = tempfile.mkdtemp(); p = os.path.join(d, "index.html")
        open(p, "w", encoding="utf-8").write(t)
        r1 = patch(p); r2 = patch(p)
        out = open(p, encoding="utf-8").read()
        print("SELFTEST_OK" if (r1 and r2 and out.count("<a href=") == 7) else "SELFTEST_FAIL %d" % out.count("<a href="))
    else:
        path = sys.argv[1] if len(sys.argv) > 1 else "/var/www/consulembassy/blog/%s/index.html" % SLUG
        patch(path)
