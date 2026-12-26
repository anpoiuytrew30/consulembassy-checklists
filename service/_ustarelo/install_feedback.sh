#!/bin/bash
# Отзывы с модерацией, сообщения о проблемах, меню на телефонах. Платёжный код не меняется.
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/feedback-code-site-$TS.tar.gz -C / opt/consul111bot/consulembassy var/www/consulembassy && echo BACKUP_OK
docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS 2>/dev/null && echo IMAGE_TAG_OK
rm -rf /tmp/fbw && mkdir -p /tmp/fbw/out
cp $CODE/web_intake.py /tmp/fbw/web_intake.py
cp $SVC/feedback.py /tmp/fbw/feedback.py
cp $WEBROOT/index.html /tmp/fbw/index.html
cp $WEBROOT/styles.css /tmp/fbw/styles.css
WEB=/tmp/fbw/web_intake.py python3 $SVC/patch_feedback.py 2>&1 | tee /tmp/fbw/log
INDEX=/tmp/fbw/index.html CSS=/tmp/fbw/styles.css python3 $SVC/patch_menu_mobile.py 2>&1 | tee /tmp/fbw/menu.log
python3 -m py_compile /tmp/fbw/web_intake.py /tmp/fbw/feedback.py && echo COMPILE_OK > /tmp/fbw/comp
OUT=/tmp/fbw/out python3 $R/site/build_feedback.py | tail -1
if grep -q FEEDBACK_PATCH_OK /tmp/fbw/log && grep -q MOBILE_MENU_OK /tmp/fbw/menu.log && grep -q COMPILE_OK /tmp/fbw/comp 2>/dev/null && [ -f /tmp/fbw/out/reviews/index.html ]; then
  echo CHECK_OK
  cp /tmp/fbw/feedback.py $CODE/feedback.py
  cp /tmp/fbw/web_intake.py $CODE/web_intake.py
  cp /tmp/fbw/index.html $WEBROOT/index.html
  cp /tmp/fbw/styles.css $WEBROOT/styles.css
  cp $R/site/nvlink.js $WEBROOT/nvlink.js
  OUT=$WEBROOT python3 $R/site/build_feedback.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_site.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_cards.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_proverka.py | tail -1
  OUT=$WEBROOT python3 $R/site/build_navigator.py | tail -1
  docker cp $CODE/feedback.py consul111bot-intake-1:/app/consulembassy/feedback.py
  docker cp $CODE/web_intake.py consul111bot-intake-1:/app/consulembassy/web_intake.py
  docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
  sleep 6
  docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
  curl -s -m 10 http://127.0.0.1:8081/api/health; echo
  echo "reviews api (локально): $(curl -s -m 10 http://127.0.0.1:8081/api/feedback/reviews)"
  echo "reviews api (через сайт): $(curl -s -m 10 https://consulembassy.ru/api/feedback/reviews)"
  echo "cards api: $(curl -s -m 10 -o /dev/null -w '%{http_code}' 'http://127.0.0.1:8081/api/cards/order?t=x')"
  docker logs --tail 5 consul111bot-intake-1 2>&1 | cut -c1-160
  echo INSTALL_OK
  echo "Откат: tar -xzf /root/backups/feedback-code-site-$TS.tar.gz -C / && docker tag consul111bot-intake:backup-$TS consul111bot-intake:latest && cd /opt/consul111bot && docker compose up -d --force-recreate intake"
else
  echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено:"; cat /tmp/fbw/log /tmp/fbw/menu.log
fi
