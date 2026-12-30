#!/usr/bin/env python3
"""Ставит мягкий вариант чек-листов: проверка, копия, 66 PDF, пересборка zip."""
import glob, hashlib, io, os, shutil, sys, tarfile, time, zipfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1] if len(sys.argv) > 1 else "/var/www/consulembassy/checklists/pdf"
B = sys.argv[2] if len(sys.argv) > 2 else "/root/backups"
md = lambda b: hashlib.md5(b).hexdigest()
rd = lambda p: open(p, "rb").read()
sums = lambda p: {l.split()[1]: l.split()[0] for l in open(p)}
old = sums(R + "/arhiv/2026-12-30-yarkij-variant/md5.txt")
new = sums(R + "/service/cl_soft_md5.txt")
bad = [n for n in new if md(rd(R + "/pdf/" + n)) != new[n]]
bad += [n for n in new if not os.path.exists(D + "/" + n) or md(rd(D + "/" + n)) not in (old[n], new[n])]
if bad or len(new) != 66:
    print("STOP_НИЧЕГО_НЕ_МЕНЯЛ: на сервере другие файлы:", len(new), sorted(set(bad)))
else:
    os.makedirs(B, exist_ok=True)
    bak = "%s/checklists-pdf-%s.tar.gz" % (B, time.strftime("%Y%m%d-%H%M%S"))
    with tarfile.open(bak, "w:gz") as t:
        t.add(D, arcname="pdf")
    print("BAK_OK", bak)
    for n in new:
        shutil.copyfile(R + "/pdf/" + n, D + "/" + n)
    print("PDF_OK", sum(md(rd(D + "/" + n)) == new[n] for n in new))
    byold = {v: k for k, v in old.items()}
    for z in sorted(glob.glob(D + "/*.zip")):
        out, k, other = io.BytesIO(), 0, []
        with zipfile.ZipFile(z) as a, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as b:
            for i in a.infolist():
                data = a.read(i)
                n = byold.get(md(data))
                if n:
                    data = rd(D + "/" + n)
                    k += 1
                elif md(data) not in new.values():
                    other.append(i.filename)
                b.writestr(i, data, compress_type=zipfile.ZIP_DEFLATED)
        open(z + ".new", "wb").write(out.getvalue())
        os.chmod(z + ".new", 0o644)
        os.replace(z + ".new", z)
        print("ZIP", os.path.basename(z), "заменено", k, "не опознано", other)
    print("CL_SOFT_OK")
