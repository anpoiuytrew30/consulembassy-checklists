# Срочный приём: пн-пт 8:00-22:00 МСК
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-uh.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-uh.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-uh && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-uh && echo IMAGES_OK
rm -rf /tmp/ce_uh && mkdir -p /tmp/ce_uh/site && cp -r /opt/consul111bot/consulembassy /tmp/ce_uh/consulembassy
cp /var/www/consulembassy/anketa.js /var/www/consulembassy/anketa.html /tmp/ce_uh/site/
CE=/tmp/ce_uh/consulembassy SITE=/tmp/ce_uh/site python3 /root/cl/service/patch_urgent_hours.py | tee /tmp/ce_uh/patch.log
cd /tmp/ce_uh && python3 -m consulembassy.flow_export /tmp/ce_uh/flows.json && echo FLOWS_OK
python3 /root/cl/service/check_urgent_hours.py /tmp/ce_uh | tee /tmp/ce_uh/check.log
LEFT=$(grep -c -E "23:00|ежедневно с|daily from|يوميًا من" /tmp/ce_uh/flows.json)
echo "В flows.json осталось старых формулировок (строк): $LEFT"
if grep -q PATCH_OK /tmp/ce_uh/patch.log && grep -q CHECK_OK /tmp/ce_uh/check.log && [ "$LEFT" = "0" ]; then
  CE0=/opt/consul111bot/consulembassy; N=/tmp/ce_uh/consulembassy
  for f in pricing.py i18n.py services/__init__.py services/situation_check.py; do cp $N/$f $CE0/$f; done
  cp /tmp/ce_uh/site/anketa.js /tmp/ce_uh/site/anketa.html /var/www/consulembassy/
  cp /tmp/ce_uh/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_uh/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    for f in pricing.py i18n.py services/__init__.py services/situation_check.py; do docker cp $CE0/$f $c:/app/consulembassy/$f; done
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-uh.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-uh.tar.gz -C /var/www ; docker restart consul111bot-bot-1 consul111bot-intake-1"
