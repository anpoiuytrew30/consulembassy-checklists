#!/bin/bash
# Только чтение: что занимает место на сервере. Ничего не удаляет и не меняет.
export LC_ALL=C.UTF-8 PYTHONIOENCODING=utf-8
BK=${BK_DIR:-/root/backups}
echo "== ДИСК"; df -Pm / | tail -n 1 | awk '{print "всего "$2" МБ, занято "$3", свободно "$4" ("$5")"}'
echo "== КРУПНЫЕ ПАПКИ, МБ"
du -xm -d1 / 2>/dev/null | sort -rn | sed -n '2,8p' | awk '{print $1, $2}'
echo "-- внутри"; du -xsm /root/backups /root/cl /root/cl.tgz /root/posts /var/www/consulembassy /var/www/consulembassy/new /var/www/consulembassy/new-home /opt/consul111bot/data /opt/consul111bot-quiz /var/lib/docker /var/lib/containerd /var/log /var/cache/apt /tmp 2>/dev/null | sort -rn
echo "== КОПИИ В $BK"
python3 -I - "$BK" <<'P'
import os, re, sys, time
b = sys.argv[1]; g = {}; d = {}; al = []
for n in os.listdir(b):
    p = os.path.join(b, n)
    s = sum(os.lstat(os.path.join(r, f)).st_size for r, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else os.lstat(p).st_size
    t = os.lstat(p).st_mtime; al.append((s, t, n))
    k = re.split(r'[-._]?20\d{6}', n)[0] or n
    x = g.setdefault(k, [0, 0, 9e12, 0]); x[0] += s; x[1] += 1; x[2] = min(x[2], t); x[3] = max(x[3], t)
    m = d.setdefault(time.strftime('%Y-%m-%d', time.localtime(t)), [0, 0]); m[0] += s; m[1] += 1
f = lambda t: time.strftime('%d.%m', time.localtime(t))
print('всего файлов %d, %d МБ' % (len(al), sum(a[0] for a in al) >> 20))
print('-- по видам (МБ, штук, даты)')
for k, x in sorted(g.items(), key=lambda i: -i[1][0])[:16]: print('%5d %3d  %s-%s  %s' % (x[0] >> 20, x[1], f(x[2]), f(x[3]), k))
print('-- по дням (МБ, штук)')
print('; '.join('%s: %d/%d' % (k[5:], v[0] >> 20, v[1]) for k, v in sorted(d.items())))
P
echo "== DOCKER"; docker system df 2>/dev/null | cut -c1-70
echo "-- образы-копии: штук и даты"
docker images --format '{{.Repository}} {{.Tag}}' 2>/dev/null | awk '$2 ~ /^backup/ {c[$1]++; if(!($1 in a)||$2<a[$1])a[$1]=$2; if($2>z[$1])z[$1]=$2} END{for(k in c)print k, c[k], a[k], "...", z[k]}'
for i in consul111bot-bot consul111bot-intake; do echo "слоёв у $i: $(docker image inspect -f '{{len .RootFS.Layers}}' $i:latest 2>/dev/null) из 127"; done
docker images -f dangling=true -q 2>/dev/null | wc -l | sed 's/^/без имени (хвосты): /'
journalctl --disk-usage 2>/dev/null | grep -oE '[0-9.]+[KMG]' | head -n 1 | sed 's/^/журналы системы: /'
echo DISK_REPORT_DONE
