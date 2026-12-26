#!/bin/bash
# Ставит в продажу 3 маршрутные карты по загранпаспорту (взрослый, ребёнок до 14, подростки 14–17) на RU, EN, AR = 9 файлов (цена по действующей таблице).
# Платёжный код (cards.py, цены, Продамус, Робокасса) НЕ меняется: обновляются только список карт (cards_catalog.json) и страницы витрины.
# Требует 9 PDF на сервере в /opt/consul111bot/data/cards/files/ (кладёт fetch_cards_files.py с токеном GH).
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
FILES=/opt/consul111bot/data/cards/files
PDF=$FILES/zagranpasport-vzroslyj.ru.pdf
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
if [ -n "$GH" ]; then python3 $SVC/fetch_cards_files.py | tail -3; fi
echo "TS=$TS"
MISS=0
for S in vzroslyj deti-do14 deti-14-18; do for L in ru en ar; do [ -f $FILES/zagranpasport-$S.$L.pdf ] || { echo "НЕТ zagranpasport-$S.$L.pdf"; MISS=$((MISS+1)); }; done; done
echo "MISS=$MISS"
if [ "$MISS" != "0" ]; then echo "СТОП: не хватает файлов (запустите загрузку с токеном GH). Ничего не изменено."; else
  echo "файлы: 9 из 9"
  tar -czf /root/backups/cards-pass9-$TS.tar.gz -C / opt/consul111bot/consulembassy/cards_catalog.json var/www/consulembassy/r var/www/consulembassy/cards && echo BACKUP_OK
  rm -rf /tmp/cardsp && mkdir -p /tmp/cardsp/out
  OUT=/tmp/cardsp/out python3 $R/site/build_site.py | tail -1
  OUT=/tmp/cardsp/out python3 $R/site/build_cards.py | tail -1
  python3 - <<'PY' > /tmp/cardsp/check.log
import json, os
d = json.load(open('/root/cl/service/cards_catalog.json', encoding='utf-8'))
ok = all(k in d and d[k]['ready'] for k in ('zagranpasport-vzroslyj','zagranpasport-deti-do14','zagranpasport-deti-14-18')) and len(d) >= 15
page = open('/tmp/cardsp/out/r/cards/index.html', encoding='utf-8').read()
ok = ok and 'Загранпаспорта' in page and all(os.path.exists('/tmp/cardsp/out/r/%s/index.html' % k) for k in ('zagranpasport-vzroslyj','zagranpasport-deti-do14','zagranpasport-deti-14-18'))
print('CHECK_OK' if ok else 'CHECK_FAIL')
PY
  cat /tmp/cardsp/check.log
  if grep -q CHECK_OK /tmp/cardsp/check.log; then
    cp $SVC/cards_catalog.json $CODE/cards_catalog.json
    OUT=$WEBROOT python3 $R/site/build_site.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_cards.py | tail -1
    docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json
    docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
    sleep 6
    docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
    curl -s -m 10 http://127.0.0.1:8081/api/health; echo
    for S in vzroslyj deti-do14 deti-14-18; do curl -s -m 10 -o /dev/null -w "карта $S: %{http_code}\n" "http://127.0.0.1/r/zagranpasport-$S/" -H "Host: consulembassy.ru"; done
    echo INSTALL_OK
    echo "Откат: tar -xzf /root/backups/cards-pass9-$TS.tar.gz -C / ; docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json ; docker restart consul111bot-intake-1"
  else
    echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено"
  fi
fi
