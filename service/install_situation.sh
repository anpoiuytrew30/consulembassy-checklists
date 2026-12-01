# Установка услуги Проверка Вашей ситуации
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-sc.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-sc.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-sc && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-sc && echo IMAGES_OK
rm -rf /tmp/ce_sc && mkdir -p /tmp/ce_sc/site && cp -r /opt/consul111bot/consulembassy /tmp/ce_sc/consulembassy
for f in index.html anketa.html anketa.js; do cp /var/www/consulembassy/$f /tmp/ce_sc/site/$f; done
CE=/tmp/ce_sc/consulembassy SITE=/tmp/ce_sc/site SRC=/root/cl/service IMG=/root/cl/service/images/situation_check.jpg python3 /root/cl/service/patch_situation.py | tee /tmp/ce_sc/patch.log
cd /tmp/ce_sc && python3 -m consulembassy.flow_export /tmp/ce_sc/flows.json && echo FLOWS_OK
python3 /root/cl/service/check_situation.py /tmp/ce_sc/flows.json | tee /tmp/ce_sc/check.log
if grep -q PATCH_OK /tmp/ce_sc/patch.log && grep -q CHECK_OK /tmp/ce_sc/check.log; then
  CE0=/opt/consul111bot/consulembassy; N=/tmp/ce_sc/consulembassy
  cp $N/services/situation_check.py $CE0/services/situation_check.py
  cp $N/services/__init__.py $CE0/services/__init__.py
  cp $N/pricing.py $CE0/pricing.py
  cp $N/i18n.py $CE0/i18n.py
  for f in index.html anketa.html anketa.js; do cp /tmp/ce_sc/site/$f /var/www/consulembassy/$f; done
  mkdir -p /var/www/consulembassy/images/services
  for f in situation_check situation_check_en situation_check_ar; do cp /root/cl/service/images/$f.jpg /var/www/consulembassy/images/services/$f.jpg; done
  cp /tmp/ce_sc/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_sc/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    docker cp $CE0/services/situation_check.py $c:/app/consulembassy/services/situation_check.py
    docker cp $CE0/services/__init__.py $c:/app/consulembassy/services/__init__.py
    docker cp $CE0/pricing.py $c:/app/consulembassy/pricing.py
    docker cp $CE0/i18n.py $c:/app/consulembassy/i18n.py
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
  docker logs --tail 5 consul111bot-bot-1 2>&1 | tail -5
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-sc.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-sc.tar.gz -C /var/www"
