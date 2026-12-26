#!/bin/bash
# Переименование услуги: «Проверка Вашей ситуации» → «Проверка документов для визы в Россию» (сайт, бот, @Consul3_bot, оферта). Код оплаты не меняется.
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
Q=/opt/consul111bot-quiz; C=consul111bot-quiz
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/rename-$TS.tar.gz -C / opt/consul111bot/consulembassy var/www/consulembassy opt/consul111bot-quiz/quizbot.py && echo BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS 2>/dev/null && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS 2>/dev/null && echo IMAGE_TAG_OK
rm -rf /tmp/rn && mkdir -p /tmp/rn
cp $CODE/i18n.py /tmp/rn/i18n.py
cp $CODE/services/situation_check.py /tmp/rn/situation_check.py
cp $WEBROOT/index.html /tmp/rn/index.html
cp $WEBROOT/offer.html /tmp/rn/offer.html
cp $Q/quizbot.py /tmp/rn/quizbot.py
python3 $SVC/patch_rename.py /tmp/rn/i18n.py /tmp/rn/situation_check.py /tmp/rn/index.html /tmp/rn/offer.html /tmp/rn/quizbot.py | tee /tmp/rn/log
python3 -m py_compile /tmp/rn/i18n.py /tmp/rn/situation_check.py /tmp/rn/quizbot.py && echo COMPILE_OK > /tmp/rn/comp
OKI=$(grep -c "RENAME /tmp/rn/i18n.py: [1-9]" /tmp/rn/log); OKX=$(grep -c "RENAME /tmp/rn/index.html: [1-9]" /tmp/rn/log); OKO=$(grep -c "RENAME /tmp/rn/offer.html: [1-9]" /tmp/rn/log)
if [ "$OKI" = "1" ] && [ "$OKX" = "1" ] && [ "$OKO" = "1" ] && grep -q COMPILE_OK /tmp/rn/comp 2>/dev/null; then
  echo CHECK_OK
  cp /tmp/rn/i18n.py $CODE/i18n.py
  cp /tmp/rn/situation_check.py $CODE/services/situation_check.py
  cp /tmp/rn/index.html $WEBROOT/index.html
  cp /tmp/rn/offer.html $WEBROOT/offer.html
  cd /opt/consul111bot && python3 -m consulembassy.flow_export /tmp/rn/flows.json > /tmp/rn/export.log 2>&1
  N=$(grep -c "Проверка документов для визы в Россию" /tmp/rn/flows.json)
  echo "в flows.json: $N"
  if [ -s /tmp/rn/flows.json ] && [ "$N" -ge 1 ]; then
    cp /tmp/rn/flows.json /opt/consul111bot/site/flows.json
    cp /tmp/rn/flows.json $WEBROOT/flows.json
    for c in consul111bot-bot-1 consul111bot-intake-1; do
      docker cp $CODE/i18n.py $c:/app/consulembassy/i18n.py
      docker cp $CODE/services/situation_check.py $c:/app/consulembassy/services/situation_check.py
    done
    docker restart consul111bot-bot-1 consul111bot-intake-1 >/dev/null && echo RESTART_OK
    sleep 8
    docker commit consul111bot-bot-1 consul111bot-bot:latest >/dev/null && docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
    curl -s -m 10 http://127.0.0.1:8081/api/health; echo
    OUT=$WEBROOT python3 $R/site/build_site.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_cards.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_proverka.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_navigator.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_feedback.py | tail -1
    OUT=$WEBROOT python3 $R/site/build_offer_en.py | tail -1
    # бот @Consul3_bot
    cp /tmp/rn/quizbot.py $Q/quizbot.py
    MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
    case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; *) BIND=0;; esac
    DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo QUIZ_COPIED; fi
    docker restart $C >/dev/null && sleep 8
    OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
    echo "quiz bot started: $OKN"
    if [ "$OKN" = "0" ]; then
      cp /root/backups/rename-$TS.tar.gz /tmp/rn/ 2>/dev/null
      tar -xzf /root/backups/rename-$TS.tar.gz -C / opt/consul111bot-quiz/quizbot.py
      if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
      docker restart $C >/dev/null; echo "QUIZ_ROLLED_BACK"
    fi
    echo "остатки старого названия на сайте: $(grep -rl 'Вашей ситуации' $WEBROOT --include=*.html 2>/dev/null | wc -l) страниц"
    docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
    echo INSTALL_OK
    echo "Откат: tar -xzf /root/backups/rename-$TS.tar.gz -C / && docker tag consul111bot-bot:backup-$TS consul111bot-bot:latest && docker tag consul111bot-intake:backup-$TS consul111bot-intake:latest && cd /opt/consul111bot && docker compose up -d --force-recreate && docker restart $C"
  else
    echo "НЕ УСТАНОВЛЕНО: в flows.json нет нового названия. Возвращаю прежние файлы."
    tar -xzf /root/backups/rename-$TS.tar.gz -C / opt/consul111bot/consulembassy var/www/consulembassy
    tail -5 /tmp/rn/export.log
  fi
else
  echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено:"; cat /tmp/rn/log
fi
