#!/bin/bash
# Добавляет в продажу маршрутную карту «Загранпаспорт за границей, взрослый» (RU, EN, AR; цены по действующей таблице) и делит каталог /r/cards/ на «Визы» и «Загранпаспорта».
# Платёжный код (cards.py, цены, Продамус, Робокасса) НЕ меняется: обновляются только список карт (cards_catalog.json) и страницы витрины.
# Требует PDF на сервере: /opt/consul111bot/data/cards/files/zagranpasport-vzroslyj.ru.pdf (кладёт fetch_cards_files.py с токеном GH).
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
if [ ! -f "$PDF" ]; then echo "СТОП: нет файла $PDF. Сначала загрузите его (fetch_cards_files.py). Ничего не изменено."; else
  for L in en ar; do [ -f $FILES/zagranpasport-vzroslyj.$L.pdf ] && echo "есть $L" || echo "НЕТ $L"; done
  echo "md5 файла: $(md5sum $PDF | cut -c1-32) (ожидается 63ef35f56c9dabcfa64a8c41b8d5c7bc)"
  tar -czf /root/backups/cards-pass-$TS.tar.gz -C / opt/consul111bot/consulembassy/cards_catalog.json var/www/consulembassy/r var/www/consulembassy/cards && echo BACKUP_OK
  rm -rf /tmp/cardsp && mkdir -p /tmp/cardsp/out
  OUT=/tmp/cardsp/out python3 $R/site/build_site.py | tail -1
  OUT=/tmp/cardsp/out python3 $R/site/build_cards.py | tail -1
  python3 - <<'PY' > /tmp/cardsp/check.log
import json, os
d = json.load(open('/root/cl/service/cards_catalog.json', encoding='utf-8'))
ok = 'zagranpasport-vzroslyj' in d and d['zagranpasport-vzroslyj']['ready'] and len(d) == 13
page = open('/tmp/cardsp/out/r/cards/index.html', encoding='utf-8').read()
ok = ok and 'Загранпаспорта' in page and os.path.exists('/tmp/cardsp/out/r/zagranpasport-vzroslyj/index.html')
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
    curl -s -m 10 -o /dev/null -w "страница карты: %{http_code}\n" "http://127.0.0.1/r/zagranpasport-vzroslyj/" -H "Host: consulembassy.ru"
    echo INSTALL_OK
    echo "Откат: tar -xzf /root/backups/cards-pass-$TS.tar.gz -C / ; docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json ; docker restart consul111bot-intake-1"
  else
    echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено"
  fi
fi
