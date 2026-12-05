#!/usr/bin/env python3
"""Убирает ссылки на GitHub из маршрутных карт (PDF) на месте.
perenos-vizy: ссылки «по образцу заявления» -> переход к приложению 3 внутри файла.
obrazcy-dokumentov: «раздел маршрутных карт» -> страница карт на сайте.
Запуск: DIR=/opt/consul111bot/data/cards/files python3 fix_cards_links.py   (идемпотентен, файл заменяется только если были GitHub-ссылки)."""
import glob, logging, os, sys
try:
    import pikepdf
except Exception:
    pikepdf = None
    print("НЕТ pikepdf")
logging.disable(logging.CRITICAL)
D = os.environ.get("DIR", "/opt/consul111bot/data/cards/files")
APP3 = {"ru": 11, "en": 12, "ar": 11}
changed = bad = 0
for f in ([] if pikepdf is None else sorted(glob.glob(os.path.join(D, "*.pdf")))):
    b = os.path.basename(f); slug, lang = b[:-4].rsplit(".", 1)
    try:
        pdf = pikepdf.open(f); n = 0; npages = len(pdf.pages)
        for pi, pg in enumerate(pdf.pages):
            for a in pg.get("/Annots", []):
                if a.get("/Subtype") == "/Link" and "/A" in a and "/URI" in a.A and "github.com" in str(a.A.URI):
                    if slug == "perenos-vizy":
                        del a["/A"]
                        a["/Dest"] = pikepdf.Array([pdf.pages[APP3[lang]].obj, pikepdf.Name("/FitH"), 842])
                    else:
                        pre = "/r/cards/" if lang == "ru" else "/r/%s/cards/" % lang
                        a.A.URI = pikepdf.String("https://consulembassy.ru" + pre + "?utm_source=card&utm_medium=pdf&utm_campaign=" + slug)
                    n += 1
                # ссылка нижнего колонтитула стояла у верхнего края страницы: переносим к тексту колонтитула
                elif a.get("/Subtype") == "/Link" and "/A" in a and "/URI" in a.A:
                    r = [round(float(x)) for x in a.Rect]
                    rr = [float(x) for x in a.Rect]
                    # кнопки на обложке: увеличиваем зону нажатия для пальца
                    if pi == 0 and 60 < rr[1] < 110 and (rr[3] - rr[1]) < 16:
                        a.Rect = pikepdf.Array([round(rr[0] - 10, 2), round(rr[1] - 5, 2), round(rr[2] + 10, 2), round(rr[3] + 5, 2)]); n += 1
                    elif r == [44, 812, 118, 830] and float(pg.MediaBox[3]) > 800:
                        a.Rect = pikepdf.Array([44, 10, 118, 32]); n += 1
        if n:
            tmp = f + ".new"
            pdf.save(tmp)
            chk = pikepdf.open(tmp)
            if len(chk.pages) != npages:
                print("ЧИСЛО СТРАНИЦ НЕ СОВПАЛО", b); os.remove(tmp); bad += 1; continue
            os.replace(tmp, f); changed += 1
            print("исправлен", b, n)
    except Exception as e:
        print("ОШИБКА", b, e); bad += 1
print("CARDS_LINKS_RESULT changed=%d bad=%d" % (changed, bad))
