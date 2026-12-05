#!/bin/bash
# Согласие на данные других лиц в одном экране с офертой (бот и сайт, ru/en/ar). Код оплаты не меняется.
R=/root/cl
SVC=$R/service
CODE=/opt/consul111bot/consulembassy
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
cp $CODE/i18n.py /root/backups/i18n.py.$TS-consent && echo BACKUP_OK
cp /opt/consul111bot/site/flows.json /root/backups/flows.json.$TS-consent 2>/dev/null
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS 2>/dev/null && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS 2>/dev/null && echo IMAGE_TAG_OK
rm -rf /tmp/cw && mkdir -p /tmp/cw
cp $CODE/i18n.py /tmp/cw/i18n.py
I18N=/tmp/cw/i18n.py python3 $SVC/patch_consent.py 2>&1 | tee /tmp/cw/log
python3 -m py_compile /tmp/cw/i18n.py && echo COMPILE_OK > /tmp/cw/comp
if grep -q CONSENT_PATCH_OK /tmp/cw/log && grep -q COMPILE_OK /tmp/cw/comp 2>/dev/null; then
  cp /tmp/cw/i18n.py $CODE/i18n.py
  cd /opt/consul111bot && python3 -m consulembassy.flow_export /tmp/cw/flows.json > /tmp/cw/export.log 2>&1
  N1=$(grep -c "законных основаниях" /tmp/cw/flows.json)
  N2=$(grep -c "lawful basis" /tmp/cw/flows.json)
  N3=$(grep -c "على أساس قانوني" /tmp/cw/flows.json)
  echo "в flows.json: ru=$N1 en=$N2 ar=$N3"
  if [ -s /tmp/cw/flows.json ] && [ "$N1" -ge 1 ] && [ "$N2" -ge 1 ] && [ "$N3" -ge 1 ]; then
    echo CHECK_OK
    cp /tmp/cw/flows.json /opt/consul111bot/site/flows.json
    cp /tmp/cw/flows.json $WEBROOT/flows.json
    docker cp $CODE/i18n.py consul111bot-bot-1:/app/consulembassy/i18n.py
    docker cp $CODE/i18n.py consul111bot-intake-1:/app/consulembassy/i18n.py
    docker restart consul111bot-bot-1 consul111bot-intake-1 >/dev/null && echo RESTART_OK
    sleep 8
    docker commit consul111bot-bot-1 consul111bot-bot:latest >/dev/null && docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
    curl -s -m 10 http://127.0.0.1:8081/api/health; echo
    docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
    docker logs --tail 3 consul111bot-bot-1 2>&1 | cut -c1-160
    echo INSTALL_OK
    echo "Откат: cp /root/backups/i18n.py.$TS-consent $CODE/i18n.py && cp /root/backups/flows.json.$TS-consent $WEBROOT/flows.json && docker tag consul111bot-bot:backup-$TS consul111bot-bot:latest && docker tag consul111bot-intake:backup-$TS consul111bot-intake:latest && cd /opt/consul111bot && docker compose up -d --force-recreate"
  else
    echo "НЕ УСТАНОВЛЕНО: в flows.json нет нового текста. Возвращаю прежний i18n.py."
    cp /root/backups/i18n.py.$TS-consent $CODE/i18n.py
    cat /tmp/cw/export.log | tail -5
  fi
else
  echo "НЕ УСТАНОВЛЕНО (проверка не прошла), ничего не изменено:"; cat /tmp/cw/log
fi
