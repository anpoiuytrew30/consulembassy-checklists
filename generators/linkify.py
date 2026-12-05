#!/usr/bin/env python3
"""Накладывает кликабельные ссылки на готовые PDF чек-листов (RU/EN/AR).
Запуск: python3 -I linkify.py <папка_с_pdf> <папка_результата>
Файлы называются <slug>.<lang>.pdf. Остальное содержимое файла не меняется."""
import glob, logging, os, sys
import json
import pikepdf
import pdfplumber

logging.disable(logging.CRITICAL)
SITE = "https://consulembassy.ru"


def urls(slug, lang):
    pre = "/r/" if lang == "ru" else "/r/%s/" % lang
    prv = "/proverka/" if lang == "ru" else "/proverka/%s/" % lang
    q = lambda med, camp: "?utm_source=checklist&utm_medium=%s&utm_campaign=%s&utm_content=%s" % (med, camp, lang)
    return dict(
        card=SITE + pre + slug + "/" + q("link", slug),
        qr=SITE + pre + slug + "/" + q("qr", slug),
        check=SITE + prv + q("link", slug),
        site=SITE + "/" + q("link", slug),
        chan="https://t.me/consulembassy",
        bot="https://t.me/Consul3_bot",
    )


def find(pg, pat):
    return sorted(pg.search(pat), key=lambda m: (round(m["top"]), m["x0"]))


SIDE = {}


def process(src, dst):
    base = os.path.basename(src)[:-4]
    slug, lang = base.rsplit(".", 1)
    U = urls(slug, lang)
    report = []
    pdf = pikepdf.open(src)
    with pdfplumber.open(src) as pl:
        for i, pg in enumerate(pl.pages):
            H = float(pg.height)
            zones = []  # (x0, top, x1, bottom, url)
            site = find(pg, r"consulembassy\.ru")
            chan = find(pg, r"t\.me/consulembassy")
            bot = find(pg, r"Consul3_bot")
            for m in chan:
                zones.append((m["x0"] - 1, m["top"] - 2, m["x1"] + 1, m["bottom"] + 2, U["chan"]))
            foot = [s for s in site if any(abs(s["top"] - c["top"]) < 4 for c in chan)]
            rest = [s for s in site if s not in foot]
            for s in foot:
                zones.append((s["x0"] - 1, s["top"] - 2, s["x1"] + 1, s["bottom"] + 2, U["site"]))
            boxes = []
            for o in pg.curves:
                w, h = o["x1"] - o["x0"], o["bottom"] - o["top"]
                if 140 <= w <= 185 and 40 <= h <= 120 and o["top"] > 300:
                    k = (round(o["x0"]), round(o["top"]))
                    if all((round(x["x0"]), round(x["top"])) != k for x in boxes):
                        boxes.append(o)
            boxes.sort(key=lambda o: o["x0"])
            inline = rest
            if len(boxes) == 3:
                order = ["check", "card", "bot"] if lang == "ar" else ["bot", "card", "check"]
                for o, key in zip(boxes, order):
                    zones.append((o["x0"], o["top"], o["x1"], o["bottom"], U[key]))
                inline = [s for s in rest if not any(o["x0"] - 2 <= s["x0"] and s["x1"] <= o["x1"] + 2 and o["top"] - 2 <= s["top"] <= o["bottom"] for o in boxes)]
            elif bot or boxes:
                report.append("p%d: блоков %d" % (i + 1, len(boxes)))
            for zz in SIDE.get(os.path.basename(src), {}).get(str(i), []):
                zones.append((zz[0], zz[1], zz[2], zz[3], U["card"]))
            for s in inline:
                zones.append((s["x0"] - 1, s["top"] - 2, s["x1"] + 1, s["bottom"] + 2, U["card"]))
            for im in pg.images:
                w = im["x1"] - im["x0"]
                if 40 <= w <= 60 and im["top"] < 120:
                    zones.append((im["x0"], im["top"], im["x1"], im["bottom"], U["site"]))
                elif 55 <= w <= 100 and im["top"] > 200 and abs((im["bottom"] - im["top"]) - w) < 3:
                    zones.append((im["x0"], im["top"], im["x1"], im["bottom"], U["qr"]))
            page = pdf.pages[i]
            keep = pikepdf.Array()
            for a in page.get("/Annots", []):
                if a.get("/Subtype") == "/Link" and "/A" in a and "/URI" in a.A:
                    continue
                keep.append(a)
            for (x0, t, x1, bt, url) in zones:
                rect = [round(x0, 2), round(H - bt, 2), round(x1, 2), round(H - t, 2)]
                keep.append(pdf.make_indirect(pikepdf.Dictionary(
                    Type=pikepdf.Name.Annot, Subtype=pikepdf.Name.Link, Rect=rect, Border=[0, 0, 0],
                    A=pikepdf.Dictionary(S=pikepdf.Name.URI, URI=pikepdf.String(url)))))
            page["/Annots"] = keep
            report.append("p%d: %d зон" % (i + 1, len(zones)))
    pdf.save(dst)
    return report


def main():
    a, b = sys.argv[1], sys.argv[2]
    zp = os.path.join(a, "zones.json")
    if os.path.exists(zp):
        SIDE.update(json.load(open(zp)))
    os.makedirs(b, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(a, "*.pdf"))):
        r = process(f, os.path.join(b, os.path.basename(f)))
        print(os.path.basename(f), "; ".join(r))
    print("LINKIFY_DONE")


if __name__ == "__main__":
    main()
