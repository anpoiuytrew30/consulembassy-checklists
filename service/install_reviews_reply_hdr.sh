#!/bin/bash
# 20.12.2026: ответ владельца под отзывом + страница модерации с полем ответа; кнопка в шапке главной меньше и золотая.
# Платёжный код не затрагивается.
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEB=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/rvreply-$TS.tar.gz -C / opt/consul111bot/consulembassy/feedback.py var/www/consulembassy && echo BACKUP_OK
docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-rv && echo IMAGE_TAG_OK
# проверка на копии
rm -rf /tmp/rvt && mkdir -p /tmp/rvt/en /tmp/rvt/ar /tmp/rvt/reviews/en /tmp/rvt/reviews/ar
cp $WEB/index.html /tmp/rvt/index.html; cp $WEB/en/index.html /tmp/rvt/en/index.html; cp $WEB/ar/index.html /tmp/rvt/ar/index.html
cp $WEB/reviews/index.html /tmp/rvt/reviews/index.html; cp $WEB/reviews/en/index.html /tmp/rvt/reviews/en/index.html; cp $WEB/reviews/ar/index.html /tmp/rvt/reviews/ar/index.html
ROOT=/tmp/rvt python3 $SVC/patch_reviews_reply_hdr.py 2>&1 | tee /tmp/rvt/log
cp $SVC/feedback.py /tmp/rvt/feedback.py
python3 -m py_compile /tmp/rvt/feedback.py && echo COMPILE_OK > /tmp/rvt/comp
if grep -q "^PATCH_OK" /tmp/rvt/log && grep -q COMPILE_OK /tmp/rvt/comp; then
  echo CHECK_OK
  ROOT=$WEB python3 $SVC/patch_reviews_reply_hdr.py | tail -2
  cp $SVC/feedback.py $CODE/feedback.py
  docker cp $CODE/feedback.py consul111bot-intake-1:/app/consulembassy/feedback.py
  docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
  sleep 6
  docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
  echo "reviews api: $(curl -s -m 10 https://consulembassy.ru/api/feedback/reviews | cut -c1-120)"
  echo "moderate page: $(curl -s -m 10 -o /dev/null -w '%{http_code}' https://consulembassy.ru/moderate/)"
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
  echo INSTALL_OK
  echo "Откат: tar -xzf /root/backups/rvreply-$TS.tar.gz -C / && docker tag consul111bot-intake:backup-$TS-rv consul111bot-intake:latest && docker restart consul111bot-intake-1"
else
  echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено:"; cat /tmp/rvt/log
fi
