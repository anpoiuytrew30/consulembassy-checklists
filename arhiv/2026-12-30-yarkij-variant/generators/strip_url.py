#!/usr/bin/env python3
"""Убирает надпись «consulembassy.ru» у маршрутной карты в чек-листах (абзац «Итог» и колонка «Маршрутная карта»)
и записывает зоны для ссылки на словосочетание «маршрутная карта» (zones.json). Запуск: strip_url.py <папка_pdf> <папка_результата> [подстрока_имени]"""
import glob, json, logging, os, sys
import pikepdf
import pdfplumber
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdfdec import cmap
logging.disable(logging.CRITICAL)
PHR = {"МАРШРУТНАЯ КАРТА", "ROUTE CARD", "رﺎﺴﻤﻟا", "ﺔﻄﻳﺮﺧ", "رﺎﺴﻤﻟا ﺔﻄﻳﺮﺧ"}
URL = "consulembassy.ru"


def widths(font):
    if "/DescendantFonts" not in font: return lambda c: 500.0
    d = font.DescendantFonts[0]; dw = float(d.get("/DW", 1000)); w = {}
    arr = d.get("/W", []); i = 0
    while i < len(arr):
        a = int(arr[i])
        if isinstance(arr[i + 1], pikepdf.Array):
            for k, v in enumerate(arr[i + 1]): w[a + k] = float(v)
            i += 2
        else:
            for k in range(a, int(arr[i + 1]) + 1): w[k] = float(arr[i + 2])
            i += 3
    return lambda c: w.get(c, dw)


def parse_blocks(pg):
    ops = [(list(o), str(op)) for o, op in pikepdf.parse_content_stream(pg)]
    fr = pg.get("/Resources", {}).get("/Font", {})
    cms = {n: cmap(f) for n, f in fr.items()}; wf = {n: widths(f) for n, f in fr.items()}
    bl = []; i = 0
    while i < len(ops):
        if ops[i][1] == "BT":
            j = i
            while ops[j][1] != "ET": j += 1
            b = dict(s=i, e=j, font=None, size=None, tm=None, gl=[], tds=[], wf=None)
            for k in range(i, j):
                o, op = ops[k]
                if op == "Tf": b["font"], b["size"] = str(o[0]), float(o[1])
                elif op == "Tm": b["tm"] = [float(x) for x in o]; b["tmk"] = k
                elif op == "Tj":
                    by = bytes(o[0]); code = int.from_bytes(by, "big") if by else 0
                    b["gl"].append((k, code, cms.get(b["font"], {}).get(code, "?")))
                elif op == "Td": b["tds"].append((k, float(o[0])))
            b["wf"] = wf.get(b["font"], lambda c: 500.0)
            b["text"] = "".join(g[2] for g in b["gl"])
            b["x"] = b["tm"][4]; b["y"] = b["tm"][5]
            b["width"] = (sum(t for _, t in b["tds"]) + b["wf"](b["gl"][-1][1]) / 1000 * b["size"]) if b["gl"] else 0
            bl.append(b); i = j
        i += 1
    return ops, bl


def gw(b, idx):  # ширина глифа idx блока b
    return b["wf"](b["gl"][idx][1]) / 1000 * b["size"]


def process(src, dst, side):
    pdf = pikepdf.open(src); name = os.path.basename(src)
    with pdfplumber.open(src) as pl:
        for pi, pg in enumerate(pdf.pages):
            ops, bl = parse_blocks(pg)
            plp = pl.pages[pi]
            urls = [i for i, b in enumerate(bl) if b["text"] == URL]
            comb = [i for i, b in enumerate(bl) if b["text"].endswith(" " + URL) and b["text"][:-17] in PHR]
            if not urls and not comb: continue
            boxes = sorted({(round(o["x0"]), round(o["x1"])) for o in plp.curves
                            if 140 <= o["x1"] - o["x0"] <= 185 and 40 <= o["bottom"] - o["top"] <= 120 and o["top"] > 300})
            matches = sorted(plp.search(r"consulembassy\.ru"), key=lambda m: m["top"])
            dele = set(); setx = {}; zones = []; extra = {}
            def kill(b): dele.update(range(b["s"], b["e"] + 1))
            def drop_first(b, n):
                for q in range(n): dele.add(b["gl"][q][0]); dele.add(b["tds"][q][0])
                return sum(t for _, t in b["tds"][:n])
            handled = False
            for i in comb:
                b = bl[i]; n = len(b["gl"]); keep = n - 17
                for q in range(keep, n): dele.add(b["gl"][q][0])
                for q in range(keep - 1, n - 1): dele.add(b["tds"][q][0])
                nw = sum(t for _, t in b["tds"][:keep - 1]) + gw(b, keep - 1)
                nx = bl[i + 1]
                if nx["text"].startswith(":"): setx[nx["s"]] = b["x"] + nw
                m = matches[0]  # первый адрес на странице: тот же блок
                x0 = m["x0"] - 0.75 * sum(t_ for _, t_ in b["tds"][:keep]); t = m["top"]
                zones.append([round(x0 - 1, 1), round(t - 1, 1), round(x0 + 0.75 * nw + 1, 1), round(t + (m["bottom"] - m["top"]) + 1, 1)])
            for i in urls:
                u = bl[i]
                prev = bl[i - 1] if i > 0 else None
                nxt = bl[i + 1] if i + 1 < len(bl) else None
                ph = []
                rtl = any("ﹰ" <= ch <= "﻿" for b in bl[max(0, i - 3):i + 4] for ch in b["text"])
                if not rtl and prev and prev["text"] in PHR and nxt and nxt["text"].startswith(": "):
                    kill(u); d = drop_first(nxt, 2); setx[nxt["s"]] = u["x"]
                    cb = nxt
                    extra[prev["e"]] = (cb["font"], cb["size"], prev["x"] + prev["width"], prev["y"], bytes(ops[cb["gl"][0][0]][0][0]))
                    ph = [prev]
                elif not rtl and prev and prev["text"].endswith(" ") and nxt and nxt["text"].startswith(":"):
                    kill(u)
                    if prev["text"] == " ":
                        kill(prev); setx[nxt["s"]] = prev["x"]
                        ph = [b for b in bl[max(0, i - 4):i] if b["text"] in PHR]
                    else:
                        lg = len(prev["gl"]) - 1
                        dele.add(prev["gl"][lg][0]); dele.add(prev["tds"][lg - 1][0])
                        setx[nxt["s"]] = u["x"] - gw(prev, lg)
                        ph = [b for b in bl[max(0, i - 4):i] if b["text"] in PHR]
                elif rtl and nxt and prev and prev["text"].rstrip().endswith(":"):
                    kill(u)
                    if nxt["text"] == " ":
                        kill(nxt); nn = bl[i + 2]; target = nn["x"]
                    else:
                        d = drop_first(nxt, 1); setx[nxt["s"]] = nxt["x"] + d; target = nxt["x"] + d
                    setx[prev["s"]] = prev["x"] + (target - (prev["x"] + prev["width"]))
                    ph = [b for b in bl[max(0, i - 6):i + 6] if b["text"].strip() in PHR and abs(b["y"] - u["y"]) < 45] 
                elif len(boxes) == 3:
                    px = 33.75 + 0.75 * u["x"]
                    if boxes[1][0] - 2 <= px <= boxes[1][1] or abs(u["x"] - 258.6) < 1:
                        kill(u)
                if not ph and u["s"] not in dele: continue
                # калибровка зон по найденному в pdfplumber адресу
                if ph:
                    m = matches[0]
                    for b in ph:
                        x0 = m["x0"] + 0.75 * (b["x"] - u["x"]); t = m["top"] + 0.75 * (b["y"] - u["y"])
                        zones.append([round(x0 - 1, 1), round(t - 1, 1), round(x0 + 0.75 * b["width"] + 1, 1), round(t + (m["bottom"] - m["top"]) + 1, 1)])
                    handled = True
            new = []
            for k, (o, op) in enumerate(ops):
                if k in dele: continue
                new.append((o, op))
                for b in bl:
                    if b["s"] in setx and k == b["tmk"]:
                        new[-1] = ([o[0], o[1], o[2], o[3], round(setx[b["s"]], 4), o[5]], op)
                if k in extra:
                    f, sz, xe, y, gl = extra[k]
                    new += [([], "BT"), ([pikepdf.Name(f), sz], "Tf"), ([1, 0, 0, -1, round(xe, 4), y], "Tm"), ([pikepdf.String(gl)], "Tj"), ([], "ET")]
            pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream([(o, pikepdf.Operator(op)) for o, op in new]))
            side.setdefault(name, {})[pi] = zones
    pdf.save(dst)


if __name__ == "__main__":
    a, b = sys.argv[1], sys.argv[2]
    os.makedirs(b, exist_ok=True); side = {}
    for f in sorted(glob.glob(os.path.join(a, "*.pdf"))):
        if len(sys.argv) > 3 and sys.argv[3] not in f: continue
        process(f, os.path.join(b, os.path.basename(f)), side)
        print(os.path.basename(f), side.get(os.path.basename(f)))
    json.dump(side, open(os.path.join(b, "zones.json"), "w"))
