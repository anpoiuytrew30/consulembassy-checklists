#!/usr/bin/env python3
"""Скачивает PDF карт из приватного репозитория kanal на сервер (токен только на чтение, в переменной GH).
Проверяет md5 каждого файла. Пишет в DEST (по умолчанию /opt/consul111bot/data/cards/files)."""
import hashlib, os, sys, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.environ.get("DEST", "/opt/consul111bot/data/cards/files")
GH = os.environ.get("GH", "")
if not GH and os.path.exists("/root/.gh_read"):
    GH = open("/root/.gh_read").read().strip()
if GH and not GH.isascii():
    print("ТОКЕН ВВЕДЁН НЕВЕРНО (есть не латинские символы), вставьте настоящий токен"); sys.exit(0)
if not GH:
    print("НЕТ ТОКЕНА GH"); sys.exit(0)
os.makedirs(DEST, exist_ok=True)
ok = bad = 0
for line in open(os.path.join(HERE, "cards_files.tsv"), encoding="utf-8"):
    name, md5, path = line.rstrip("\n").split("\t")
    dst = os.path.join(DEST, name)
    if os.path.exists(dst) and hashlib.md5(open(dst, "rb").read()).hexdigest() == md5:
        ok += 1; continue
    url = "https://api.github.com/repos/anpoiuytrew30/kanal/contents/" + urllib.parse.quote(path)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + GH, "Accept": "application/vnd.github.raw", "User-Agent": "cards-fetch"})
    try:
        data = urllib.request.urlopen(req, timeout=300).read()
    except Exception as e:
        print("ОШИБКА", name, e); bad += 1; continue
    if hashlib.md5(data).hexdigest() != md5:
        print("MD5 НЕ СОВПАЛ", name); bad += 1; continue
    open(dst + ".part", "wb").write(data); os.replace(dst + ".part", dst); ok += 1
    print("ok", name, len(data))
print("FETCH_RESULT ok=%d bad=%d" % (ok, bad))
print("FETCH_OK" if bad == 0 and ok == len(open(os.path.join(HERE, "cards_files.tsv"), encoding="utf-8").read().splitlines()) else "FETCH_INCOMPLETE")
