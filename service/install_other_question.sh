# Установка: форма «Другой вопрос» — описание ситуации, документы, контакт (19.12.2026). Код оплаты не затрагивается.
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-oq.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-oq.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-oq && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-oq && echo IMAGES_OK
rm -rf /tmp/ce_oq && mkdir -p /tmp/ce_oq && cp -r /opt/consul111bot/consulembassy /tmp/ce_oq/consulembassy
cp /root/cl/service/other_question_new.py /tmp/ce_oq/consulembassy/services/other_question.py
cd /tmp/ce_oq && python3 -m py_compile consulembassy/services/other_question.py && echo COMPILE_OK
cd /tmp/ce_oq && python3 -m consulembassy.flow_export /tmp/ce_oq/flows.json && echo FLOWS_OK
python3 - <<'PY' | tee /tmp/ce_oq/check.log
import json
d=json.load(open('/tmp/ce_oq/flows.json'))
s=json.dumps(d,ensure_ascii=False)
ok=('счёт на оплату' in s) and ('Загрузка завершена' in s) and ('WhatsApp' in s) and ('Upload complete' in s) and ('اكتمل الرفع' in s)
print('CHECK_OK' if ok else 'CHECK_FAIL')
PY
if grep -q CHECK_OK /tmp/ce_oq/check.log; then
  CE0=/opt/consul111bot/consulembassy
  cp /tmp/ce_oq/consulembassy/services/other_question.py $CE0/services/other_question.py
  cp /tmp/ce_oq/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_oq/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    docker cp $CE0/services/other_question.py $c:/app/consulembassy/services/other_question.py
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
  docker logs --tail 5 consul111bot-bot-1 2>&1 | tail -5
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-oq.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-oq.tar.gz -C /var/www ; затем docker restart consul111bot-bot-1 consul111bot-intake-1"
