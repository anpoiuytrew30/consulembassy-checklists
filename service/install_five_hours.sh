# Срочный срок везде 5 часов
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-5h.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-5h.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-5h && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-5h && echo IMAGES_OK
rm -rf /tmp/ce_5h && mkdir -p /tmp/ce_5h/site && cp -r /opt/consul111bot/consulembassy /tmp/ce_5h/consulembassy
cp /var/www/consulembassy/index.html /tmp/ce_5h/site/index.html
CE=/tmp/ce_5h/consulembassy SITE=/tmp/ce_5h/site python3 /root/cl/service/patch_five_hours.py | tee /tmp/ce_5h/patch.log
cd /tmp/ce_5h && python3 -m consulembassy.flow_export /tmp/ce_5h/flows.json && echo FLOWS_OK
LEFT=$(grep -c -E "3 час|3 hours|3 ساعات" /tmp/ce_5h/flows.json)
echo "В flows.json осталось упоминаний 3 часов (строк): $LEFT"
if grep -q PATCH_OK /tmp/ce_5h/patch.log && [ "$LEFT" = "0" ]; then
  CE0=/opt/consul111bot/consulembassy; N=/tmp/ce_5h/consulembassy
  cp $N/i18n.py $CE0/i18n.py
  cp $N/services/__init__.py $CE0/services/__init__.py
  cp /tmp/ce_5h/site/index.html /var/www/consulembassy/index.html
  cp /tmp/ce_5h/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_5h/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    docker cp $CE0/i18n.py $c:/app/consulembassy/i18n.py
    docker cp $CE0/services/__init__.py $c:/app/consulembassy/services/__init__.py
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
  grep -c -E "5 часов|5 hours|5 ساعات" /var/www/consulembassy/flows.json
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-5h.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-5h.tar.gz -C /var/www ; docker restart consul111bot-bot-1 consul111bot-intake-1"
