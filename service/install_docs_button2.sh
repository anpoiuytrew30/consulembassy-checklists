# Кнопка загрузки в проверке приглашения и доверенностях: «Продолжить» (19.12.2026). Код оплаты не затрагивается.
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-db2.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-db2.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-db2 && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-db2 && echo IMAGES_OK
rm -rf /tmp/ce_db2 && mkdir -p /tmp/ce_db2 && cp -r /opt/consul111bot/consulembassy /tmp/ce_db2/consulembassy
python3 - <<'PY'
n=0
for f in ('invitation_check','poa'):
    p='/tmp/ce_db2/consulembassy/services/%s.py'%f
    s=open(p,encoding='utf-8').read()
    for a,b in [('«Загрузка завершена»','«Продолжить»'),('Загрузка завершена','Продолжить'),('“Upload complete”','“Continue”'),('Upload complete','Continue'),('«اكتمل الرفع»','«متابعة»'),('اكتمل الرفع','متابعة')]:
        n+=s.count(a); s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
print('REPLACED',n)
PY
cd /tmp/ce_db2 && python3 -m py_compile consulembassy/services/invitation_check.py consulembassy/services/poa.py && echo COMPILE_OK
cd /tmp/ce_db2 && python3 -m consulembassy.flow_export /tmp/ce_db2/flows.json && echo FLOWS_OK
python3 - <<'PY' | tee /tmp/ce_db2/check.log
import json
s=json.dumps(json.load(open('/tmp/ce_db2/flows.json')),ensure_ascii=False)
print('OLD_LEFT',s.count('Загрузка завершена'),s.count('Upload complete'),s.count('اكتمل الرفع'))
print('CHECK_OK' if 'Продолжить без документов' in s else 'CHECK_FAIL')
PY
if grep -q CHECK_OK /tmp/ce_db2/check.log; then
  CE0=/opt/consul111bot/consulembassy
  cp /tmp/ce_db2/consulembassy/services/invitation_check.py $CE0/services/invitation_check.py
  cp /tmp/ce_db2/consulembassy/services/poa.py $CE0/services/poa.py
  cp /tmp/ce_db2/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_db2/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    docker cp $CE0/services/invitation_check.py $c:/app/consulembassy/services/invitation_check.py
    docker cp $CE0/services/poa.py $c:/app/consulembassy/services/poa.py
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-db2.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-db2.tar.gz -C /var/www ; затем docker restart consul111bot-bot-1 consul111bot-intake-1"
