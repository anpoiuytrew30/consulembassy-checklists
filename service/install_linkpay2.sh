# linkpay-v2: копия уведомлений prodamus_result для постоянных ссылок. Меняется ТОЛЬКО linkpay.py, файлы оплаты не трогаем.
SVC=/root/cl/service; CODE=/opt/consul111bot/consulembassy; I=consul111bot-intake-1
TS=$(date +%Y%m%d-%H%M%S); B=/root/backups/linkpay.py.$TS; mkdir -p /root/backups
ask() { curl -s -m 10 -o /dev/null -w '%{http_code}' -X POST -H 'Sign: 00' -d 'order_num=&payment_status=check' http://127.0.0.1:8081/api/prodamus_result; }
sums() { docker exec $I sh -c 'cd /app/consulembassy && md5sum web_intake.py payment_handler.py prodamus.py cards.py pricing.py 2>/dev/null' | md5sum; }
docker cp $I:/app/consulembassy/linkpay.py $B && echo BACKUP_OK
N=$(docker exec $I grep -c 'linkpay-v1' /app/consulembassy/web_intake.py)
if [ "$N" = "2" ] && [ -s $B ] && python3 -m py_compile $SVC/linkpay.py; then
  A1=$(ask); S1=$(sums)
  docker cp $SVC/linkpay.py $I:/app/consulembassy/linkpay.py
  docker restart $I >/dev/null; sleep 8
  A2=$(ask); S2=$(sums); L=$(curl -s -m 10 http://127.0.0.1:8081/api/linkpay)
  echo "ответ прежнего адреса до/после: $A1 / $A2"
  if [ "$L" = "linkpay:ready" ] && [ "$A1" = "$A2" ] && [ "$S1" = "$S2" ]; then
    echo PAYMENT_CODE_UNCHANGED
    cp $SVC/linkpay.py $CODE/linkpay.py
    docker commit $I consul111bot-intake:latest >/dev/null && echo INSTALL_OK
    docker exec $I python3 -c "from consulembassy import linkpay; linkpay.selftest()"
  else
    docker cp $B $I:/app/consulembassy/linkpay.py; docker restart $I >/dev/null; echo ROLLED_BACK
  fi
else
  echo "ОШИБКА: ничего не изменено (меток $N)"
fi
echo "Откат: docker cp $B $I:/app/consulembassy/linkpay.py; docker restart $I"
echo LP2_DONE
