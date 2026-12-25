#!/bin/bash
# Шаг 1 уборки: журналы системы (оставить последние 200 МБ) и безымянные неиспользуемые образы Docker.
# НЕ трогает: сайт, /root/backups, данные и заявки, образы с именами (latest, backup-*), работающие контейнеры.
export LC_ALL=C.UTF-8 PYTHONIOENCODING=utf-8
BK=${BK_DIR:-/root/backups}; fr() { df -Pm / | tail -n 1 | awk '{print $4}'; }
A=$(fr); journalctl --vacuum-size=200M >/dev/null 2>&1; B=$(fr); docker image prune -f >/dev/null 2>&1; C=$(fr)
clear 2>/dev/null
echo "БЫЛО свободно $A МБ, СТАЛО $C МБ"
echo "журналы: +$((B-A)) МБ, образы: +$((C-B)) МБ"
echo "копии: $(du -sm $BK | cut -f1) МБ, файлов $(ls $BK | wc -l)"
python3 -I - "$BK" <<'P'
import os, re, sys
b = sys.argv[1]; g = {}
for n in os.listdir(b):
    p = os.path.join(b, n)
    s = sum(os.lstat(os.path.join(r, f)).st_size for r, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else os.lstat(p).st_size
    k = (re.split(r'[-._]?20\d{6}', n)[0] or n)[:22]; x = g.setdefault(k, [0, 0]); x[0] += s; x[1] += 1
for k, x in sorted(g.items(), key=lambda i: -i[1][0])[:5]: print('  %s: %d МБ, %d шт' % (k, x[0] >> 20, x[1]))
P
echo "образов-копий: $(docker images --format '{{.Tag}}' 2>/dev/null | grep -c '^backup')"
echo "слоёв: бот $(docker image inspect -f '{{len .RootFS.Layers}}' consul111bot-bot:latest 2>/dev/null), форма $(docker image inspect -f '{{len .RootFS.Layers}}' consul111bot-intake:latest 2>/dev/null) (предел 127)"
docker ps --format '{{.Names}} {{.Status}}' 2>/dev/null
echo CLEAN1_DONE
