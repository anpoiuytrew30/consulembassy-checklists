#!/bin/bash
# Продажа маршрутных карт: страницы сайта, модуль cards.py, подключение в web_intake, возврат после оплаты.
# Требует файлы PDF в /opt/consul111bot/data/cards/files (30 шт., их кладёт fetch_cards_files.py).
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
FILES=/opt/consul111bot/data/cards/files
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
N=$(ls $FILES 2>/dev/null | grep -c '\.pdf$')
echo "PDF на сервере: $N из 30"
if [ "$N" != "30" ]; then echo "СТОП: сначала загрузите файлы карт (fetch_cards_files.py). Ничего не изменено."; else
  tar -czf /root/backups/cards-code-site-$TS.tar.gz -C / opt/consul111bot/consulembassy var/www/consulembassy && echo BACKUP_OK
  docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS 2>/dev/null && echo IMAGE_TAG_OK
  rm -rf /tmp/cardsw && mkdir -p /tmp/cardsw
  rm -f /tmp/cardsw/comp
  cp $CODE/web_intake.py /tmp/cardsw/web_intake.py
  cp $WEBROOT/payment-success.html /tmp/cardsw/success.html
  cp $WEBROOT/payment-failed.html /tmp/cardsw/failed.html
  cp $SVC/cards.py $SVC/cards_catalog.json /tmp/cardsw/
  WEB=/tmp/cardsw/web_intake.py SUCCESS=/tmp/cardsw/success.html FAILED=/tmp/cardsw/failed.html python3 $SVC/patch_cards.py 2>&1 | tee /tmp/cardsw/log
  python3 -m py_compile /tmp/cardsw/web_intake.py /tmp/cardsw/cards.py && echo COMPILE_OK > /tmp/cardsw/comp
  mkdir -p /tmp/cardsw/out && OUT=/tmp/cardsw/out python3 $R/site/build_site.py | tail -1 && OUT=/tmp/cardsw/out python3 $R/site/build_cards.py | tail -1 && OUT=/tmp/cardsw/out python3 $R/site/build_proverka.py | tail -1 && OUT=/tmp/cardsw/out python3 $R/site/build_navigator.py | tail -1
  if grep -q CARDS_PATCH_OK /tmp/cardsw/log && grep -q COMPILE_OK /tmp/cardsw/comp 2>/dev/null && [ -f /tmp/cardsw/out/cards/order/index.html ]; then
    echo CHECK_OK
    cp /tmp/cardsw/cards.py /tmp/cardsw/cards_catalog.json $CODE/
    cp /tmp/cardsw/web_intake.py $CODE/web_intake.py
    cp /tmp/cardsw/success.html $WEBROOT/payment-success.html
    cp /tmp/cardsw/failed.html $WEBROOT/payment-failed.html
    OUT=$WEBROOT python3 $R/site/build_site.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_cards.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_proverka.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_navigator.py | tail -1
    cp $R/site/nvlink.js $WEBROOT/nvlink.js
    cp $WEBROOT/index.html /tmp/cardsw/index.html && INDEX=/tmp/cardsw/index.html python3 $SVC/patch_menu.py | tee /tmp/cardsw/menu.log
    if grep -q MENU_OK /tmp/cardsw/menu.log; then cp /tmp/cardsw/index.html $WEBROOT/index.html && echo MENU_INSTALLED; fi
    docker cp $CODE/cards.py consul111bot-intake-1:/app/consulembassy/cards.py
    docker cp $CODE/cards_catalog.json consul111bot-intake-1:/app/consulembassy/cards_catalog.json
    docker cp $CODE/web_intake.py consul111bot-intake-1:/app/consulembassy/web_intake.py
    docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
    sleep 6
    docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
    curl -s -m 10 http://127.0.0.1:8081/api/health; echo
    curl -s -m 10 -o /dev/null -w "cards api: %{http_code}\n" "http://127.0.0.1:8081/api/cards/order?t=x"
    docker logs --tail 5 consul111bot-intake-1 2>&1 | cut -c1-160
    echo INSTALL_OK
    echo "Откат: tar -xzf /root/backups/cards-code-site-$TS.tar.gz -C / && docker tag consul111bot-intake:backup-$TS consul111bot-intake:latest && cd /opt/consul111bot && docker compose up -d --force-recreate intake"
  else
    echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено:"; cat /tmp/cardsw/log
  fi
fi
