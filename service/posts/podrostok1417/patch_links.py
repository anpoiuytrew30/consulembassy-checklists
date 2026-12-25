#!/usr/bin/env python3
# Ссылки в теле статьи (блог их не поддерживает): ставятся после publish_post.py. Идемпотентно, якорь строго один раз.
import sys, os, shutil
SLUG = "zagranpasport-podrostku-14-17-za-granitsej"
CL = "/checklists/zagranpasport-deti-14-18/"
RC = "/r/zagranpasport-deti-14-18/"
PREV = "/blog/zagranpasport-rebenku-do-14-za-granitsej/"
def a(url, text): return '<a href="%s">%s</a>' % (url, text)
RULES = [
 ("указано в бесплатном чек-листе.", "указано в " + a(CL, "бесплатном чек-листе") + "."),
 ("разобрано в бесплатном чек-листе.", "разобрано в " + a(CL, "бесплатном чек-листе") + "."),
 ("расходится, показывает чек-лист.", "расходится, показывает " + a(CL, "чек-лист") + "."),
 ("какой именно, показывает чек-лист.", "какой именно, показывает " + a(CL, "чек-лист") + "."),
 ("разобран отдельно в бесплатном чек-листе.", "разобран отдельно в " + a(CL, "бесплатном чек-листе") + "."),
 ("Этот пункт разобран в бесплатном чек-листе.", "Этот пункт разобран в " + a(CL, "бесплатном чек-листе") + "."),
 ("<p>Бесплатный чек-лист по паспорту", "<p>" + a(CL, "Бесплатный чек-лист") + " по паспорту"),
 ("собран в маршрутной карте:", "собран в " + a(RC, "маршрутной карте") + ":"),
 ("Сыну она уже оформила паспорт", a(PREV, "Сыну она уже оформила паспорт")),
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
        t = ("<p>Возьмём Анну. Сыну она уже оформила паспорт, теперь дочь.</p><p>... указано в бесплатном чек-листе.</p>"
             "<p>Что делать, если времени мало, разобрано в бесплатном чек-листе.</p><p>... Что делать, если оно расходится, показывает чек-лист.</p>"
             "<p>Этот пункт разобран отдельно в бесплатном чек-листе.</p><p>Бесплатный чек-лист по паспорту ...</p>"
             "<p>Полный порядок действий собран в маршрутной карте: ...</p>"
             "<p>Нет. ... Основанием служит другой документ, какой именно, показывает чек-лист.</p>"
             "<p>Паспорт с ошибкой ... Этот пункт разобран в бесплатном чек-листе.</p>")
        d = tempfile.mkdtemp(); p = os.path.join(d, "index.html")
        open(p, "w", encoding="utf-8").write(t)
        r1 = patch(p); r2 = patch(p)
        out = open(p, encoding="utf-8").read()
        print("SELFTEST_OK" if (r1 and r2 and out.count("<a href=") == 9) else "SELFTEST_FAIL %d" % out.count("<a href="))
    else:
        path = sys.argv[1] if len(sys.argv) > 1 else "/var/www/consulembassy/blog/%s/index.html" % SLUG
        patch(path)
