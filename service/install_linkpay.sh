# Уведомления об оплатах по ссылкам Продамуса в «Оплачено». Меняется только web_intake.py (две вставки) + новый linkpay.py.
R=/root/cl; SVC=$R/service; CODE=/opt/consul111bot/consulembassy; I=consul111bot-intake-1
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups; rm -rf /root/lp-work; mkdir -p /root/lp-work
B=/root/backups/web_intake.py.$TS-lp
docker cp $I:/app/consulembassy/web_intake.py $B && echo BACKUP_OK
cp $B /root/lp-work/web_intake.py
cp $SVC/linkpay.py /root/lp-work/
WEB=/root/lp-work/web_intake.py python3 $SVC/patch_linkpay.py | tee /root/lp-work/log
if grep -q LINKPAY_PATCH_OK /root/lp-work/log && python3 -m py_compile /root/lp-work/web_intake.py /root/lp-work/linkpay.py; then
  echo CHECK_OK
  docker cp /root/lp-work/linkpay.py $I:/app/consulembassy/linkpay.py
  docker cp /root/lp-work/web_intake.py $I:/app/consulembassy/web_intake.py
  docker restart $I >/dev/null; sleep 8
  LOCAL=$(curl -s -m 10 http://127.0.0.1:8081/api/linkpay)
  if [ "$LOCAL" = "linkpay:ready" ]; then
    cp /root/lp-work/linkpay.py $CODE/linkpay.py
    WEB=$CODE/web_intake.py python3 $SVC/patch_linkpay.py
    docker commit $I consul111bot-intake:latest >/dev/null && echo INSTALL_OK
    echo "снаружи: $(curl -s -m 10 https://consulembassy.ru/api/linkpay | head -c 60)"
    docker exec $I python3 -c "from consulembassy import linkpay; linkpay.selftest()"
  else
    docker cp $B $I:/app/consulembassy/web_intake.py; docker restart $I >/dev/null; echo ROLLED_BACK
  fi
else
  echo "ОШИБКА: ничего не изменено"
fi
echo "Откат: docker cp $B $I:/app/consulembassy/web_intake.py; docker restart $I"
echo LP_DONE
