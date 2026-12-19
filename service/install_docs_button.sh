# Переименование кнопки шага с документами (19.12.2026). Код оплаты не затрагивается.
cd /opt/consul111bot && TS=$(date +%Y%m%d-%H%M) && mkdir -p /root/backups && echo "TS=$TS"
tar -czf /root/backups/code-$TS-db.tar.gz -C /opt/consul111bot consulembassy && echo CODE_BACKUP_OK
tar -czf /root/backups/site-$TS-db.tar.gz -C /var/www consulembassy && echo SITE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-db && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-db && echo IMAGES_OK
rm -rf /tmp/ce_db && mkdir -p /tmp/ce_db && cp -r /opt/consul111bot/consulembassy /tmp/ce_db/consulembassy
cp /root/cl/service/other_question_new.py /tmp/ce_db/consulembassy/services/other_question.py
python3 - <<'PY'
p='/tmp/ce_db/consulembassy/services/situation_check.py'
s=open(p,encoding='utf-8').read()
n=0
for a,b in [('"docs_done": "Загрузка завершена"','"docs_done": "Продолжить"'),('"docs_done": "Upload complete"','"docs_done": "Continue"'),('"docs_done": "اكتمل الرفع"','"docs_done": "متابعة"')]:
    n+=s.count(a); s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s)
print('SC_REPLACED',n)
PY
cd /tmp/ce_db && python3 -m py_compile consulembassy/services/other_question.py consulembassy/services/situation_check.py && echo COMPILE_OK
cd /tmp/ce_db && python3 -m consulembassy.flow_export /tmp/ce_db/flows.json && echo FLOWS_OK
python3 - <<'PY' | tee /tmp/ce_db/check.log
import json
s=json.dumps(json.load(open('/tmp/ce_db/flows.json')),ensure_ascii=False)
ok=('Продолжить без документов' in s) and ('Continue without documents' in s) and ('Загрузка завершена' not in s) and ('Upload complete' not in s) and ('اكتمل الرفع' not in s)
print('CHECK_OK' if ok else 'CHECK_FAIL')
PY
if grep -q CHECK_OK /tmp/ce_db/check.log; then
  CE0=/opt/consul111bot/consulembassy
  cp /tmp/ce_db/consulembassy/services/other_question.py $CE0/services/other_question.py
  cp /tmp/ce_db/consulembassy/services/situation_check.py $CE0/services/situation_check.py
  cp /tmp/ce_db/flows.json /opt/consul111bot/site/flows.json && cp /tmp/ce_db/flows.json /var/www/consulembassy/flows.json
  for c in consul111bot-bot-1 consul111bot-intake-1; do
    docker cp $CE0/services/other_question.py $c:/app/consulembassy/services/other_question.py
    docker cp $CE0/services/situation_check.py $c:/app/consulembassy/services/situation_check.py
  done
  docker restart consul111bot-bot-1 consul111bot-intake-1 && sleep 6
  docker commit consul111bot-bot-1 consul111bot-bot:latest && docker commit consul111bot-intake-1 consul111bot-intake:latest && echo INSTALL_OK
  docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
else
  echo "НЕ УСТАНОВЛЕНО: проверка не прошла, ничего не изменено"
fi
echo "Откат: tar -xzf /root/backups/code-$TS-db.tar.gz -C /opt/consul111bot ; tar -xzf /root/backups/site-$TS-db.tar.gz -C /var/www ; затем docker restart consul111bot-bot-1 consul111bot-intake-1"
