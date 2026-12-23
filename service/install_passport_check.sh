# Установка услуги «Проверка документов на паспорт» (бот, каталог, цена, страница на сайте)
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-pc.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-pc.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-pc && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-pc && echo IMAGES_OK
rm -rf /tmp/ce_pc && mkdir -p /tmp/ce_pc/site && cp -r /opt/consul111bot/consulembassy /tmp/ce_pc/consulembassy
for f in anketa.js services.json; do cp /var/www/consulembassy/$f /tmp/ce_pc/site/$f; done
CE=/tmp/ce_pc/consulembassy SITE=/tmp/ce_pc/site SRC=/root/cl/service python3 /root/cl/service/patch_passport_check.py | tee /tmp/ce_pc/patch.log
cd /tmp/ce_pc && python3 -m consulembassy.flow_export /tmp/ce_pc/flows.json && echo FLOWS_OK
python3 /root/cl/service/check_passport.py /tmp/ce_pc/flows.json | tee /tmp/ce_pc/check.log
if grep -q PATCH_OK /tmp/ce_pc/patch.log && grep -q CHECK_OK /tmp/ce_pc/check.log; then
  CE0=/opt/consul111bot/consulembassy; N=/tmp/ce_pc/consulembassy
  for f in services/passport_check.py services/__init__.py pricing.py i18n.py catalog.py; do cp $N/$f $CE0/$f; done
  cp /tmp/ce_pc/site/anketa.js /var/www/consulembassy/anketa.js
  cp /tmp/ce_pc/site/services.json /var/www/consulembassy/services.json
  sed -i 's#anketa\.js?v=\([A-Za-z0-9_]*\)#anketa.js?v=\1pc1#' /var/www/consulembassy/anketa.html
  cp /tmp/ce_pc/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_pc/flows.json /var/www/consulembassy/flows.json
  OUT=/var/www/consulembassy python3 /root/cl/site/build_proverka_pasporta.py | tail -1
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    for f in services/passport_check.py services/__init__.py pricing.py i18n.py catalog.py; do docker cp $CE0/$f $c:/app/consulembassy/$f; done
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
  docker logs --tail 5 consul111bot-bot-1 2>&1 | tail -5
  cd /opt/consul111bot && python3 -m consulembassy.catalog | tail -3
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-pc.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-pc.tar.gz -C /var/www ; затем docker restart consul111bot-bot-1 consul111bot-intake-1"
