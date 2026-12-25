#!/bin/bash
# Шаг 2: лишние копии. Только пять видов архивов, у каждого остаются свежие и самая старая точка. Без слова УДАЛИТЬ лишь показывает план.
export LC_ALL=C.UTF-8 PYTHONIOENCODING=utf-8
BK=${BK_DIR:-/root/backups}; clear 2>/dev/null
python3 -I - "$BK" "$1" <<'P'
import gzip, os, re, sys
b, go = sys.argv[1], sys.argv[2:3] == ['УДАЛИТЬ']
KEEP = {'site': (2, 1), 'pre-switch': (1, 1), 'new-home': (1, 0), 'cards-files': (1, 0), 'pf-site': (2, 0)}  # свежих, самых старых
def ok(p):
    try:
        with gzip.open(p) as f:
            while f.read(1 << 20): pass
        return True
    except Exception: return False
tot = n = 0
for k, (new, old) in KEEP.items():
    a = sorted((os.lstat(os.path.join(b, f)).st_mtime, f) for f in os.listdir(b)
               if re.fullmatch(re.escape(k) + r'-20\d{6}-\d{4,6}[\w.-]*\.(tar\.gz|tgz)', f) and os.path.isfile(os.path.join(b, f)) and not os.path.islink(os.path.join(b, f)))
    f = [x[1] for x in a]; keep = set(f[-new:]) | set(f[:old]); drop = [x for x in f if x not in keep]
    bad = [x for x in keep if drop and not ok(os.path.join(b, x))]
    if bad: print('%s: ПРОПУСК, оставляемая копия не читается: %s' % (k, bad[0])); continue
    s = sum(os.path.getsize(os.path.join(b, x)) for x in drop)
    if go: [os.remove(os.path.join(b, x)) for x in drop]
    tot += s; n += len(drop)
    print('%s: %s %d шт, %d МБ' % (k, 'удалено' if go else 'к удалению', len(drop), s >> 20)); [print('   остаётся', x) for x in f if x in keep]
print('ИТОГО %s: %d шт, %d МБ' % ('удалено' if go else 'к удалению', n, tot >> 20))
P
echo "свободно: $(df -Pm / | tail -n 1 | awk '{print $4}') МБ, копии: $(du -sm $BK | cut -f1) МБ"
echo CLEAN2_DONE
