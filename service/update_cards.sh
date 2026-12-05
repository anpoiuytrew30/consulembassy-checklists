#!/bin/bash
# Обновляет cards.py на сервере (бэкап, копирование, перезапуск). Аргумент test создаёт тестовую цену 10 руб на 2 часа.
CODE=/opt/consul111bot/consulembassy
TS=$(date +%Y%m%d-%H%M)
cp $CODE/cards.py /root/backups/cards.py.$TS && echo BACKUP_OK
python3 -m py_compile /root/cl/service/cards.py && echo COMPILE_OK
cp /root/cl/service/cards.py $CODE/cards.py
docker cp $CODE/cards.py consul111bot-intake-1:/app/consulembassy/cards.py
cp /var/www/consulembassy/payment-success.html /root/backups/payment-success.html.$TS
cp /var/www/consulembassy/payment-failed.html /root/backups/payment-failed.html.$TS
PAGE=/var/www/consulembassy/payment-success.html KIND=success python3 /root/cl/service/patch_return.py
PAGE=/var/www/consulembassy/payment-failed.html KIND=failed python3 /root/cl/service/patch_return.py
OUT=/var/www/consulembassy python3 /root/cl/site/build_site.py | tail -1
OUT=/var/www/consulembassy python3 /root/cl/site/build_cards.py | tail -1
docker restart consul111bot-intake-1 >/dev/null && echo RESTART_OK
sleep 6
docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo COMMIT_OK
curl -s -m 10 http://127.0.0.1:8081/api/health; echo
if [ "$1" = "test" ]; then
  CODE_T=$(openssl rand -hex 3)
  python3 -c "import json,time,sys;json.dump({'code':sys.argv[1],'price':10,'until':time.time()+7200},open('/opt/consul111bot/data/cards/test_price.json','w'))" $CODE_T
  echo "ТЕСТОВАЯ ЦЕНА 10 руб включена на 2 часа. Введите в поле контакта на витрине слово: $CODE_T"
fi
echo UPDATE_OK
