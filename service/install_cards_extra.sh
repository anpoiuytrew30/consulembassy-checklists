#!/bin/bash
# Страница «Проверка готовности паспорта» (/status-pasporta/) и две карты в статусе «Готовится» с подпиской:
# «Смена данных и написание латиницей» (/r/zagranpasport-utrata/) и «Недействительный загранпаспорт» (/r/zagranpasport-nedejstvitelnyj/).
# Платёжный код, цены и услуга passport_status не меняются: обновляются только cards_catalog.json и страницы.
# Ставить ПОСЛЕ install_cards_passport9.sh.
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
echo "TS=$TS"
tar -czf /root/backups/cards-extra-$TS.tar.gz -C / opt/consul111bot/consulembassy/cards_catalog.json var/www/consulembassy/r var/www/consulembassy/cards var/www/consulembassy/sitemap.xml && echo BACKUP_OK
rm -rf /tmp/cardsx && mkdir -p /tmp/cardsx/out
OUT=/tmp/cardsx/out python3 $R/site/build_site.py | tail -1
OUT=/tmp/cardsx/out python3 $R/site/build_cards.py | tail -1
OUT=/tmp/cardsx/out python3 $R/site/build_status_pasporta.py | tail -1
python3 - <<'PY' > /tmp/cardsx/check.log
import json, os
d = json.load(open('/root/cl/service/cards_catalog.json', encoding='utf-8'))
need = ('zagranpasport-vzroslyj', 'zagranpasport-deti-do14', 'zagranpasport-deti-14-18')
ok = all(d[k]['ready'] for k in need) and d['zagranpasport-utrata']['ready'] is False and d['zagranpasport-nedejstvitelnyj']['ready'] is False and len(d) == 17
for p in ('r/zagranpasport-utrata', 'r/zagranpasport-nedejstvitelnyj', 'r/en/zagranpasport-utrata', 'r/ar/zagranpasport-nedejstvitelnyj', 'status-pasporta', 'status-pasporta/en', 'status-pasporta/ar'):
    ok = ok and os.path.exists('/tmp/cardsx/out/%s/index.html' % p)
print('CHECK_OK' if ok else 'CHECK_FAIL')
PY
cat /tmp/cardsx/check.log
if grep -q CHECK_OK /tmp/cardsx/check.log; then
  cp $SVC/cards_catalog.json $CODE/cards_catalog.json
  OUT=$WEBROOT python3 $R/site/build_site.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_cards.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_status_pasporta.py | tail -1
  docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json
  docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
  sleep 6
  docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
  curl -s -m 10 http://127.0.0.1:8081/api/health; echo
  for P in status-pasporta/ r/zagranpasport-utrata/ r/zagranpasport-nedejstvitelnyj/ r/cards/; do curl -s -m 10 -o /dev/null -w "$P: %{http_code}\n" "http://127.0.0.1/$P" -H "Host: consulembassy.ru"; done
  echo INSTALL_OK
  echo "Откат: tar -xzf /root/backups/cards-extra-$TS.tar.gz -C / ; docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json ; docker restart consul111bot-intake-1"
else
  echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено"
fi
