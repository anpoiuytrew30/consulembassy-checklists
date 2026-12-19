# Лист ожидания: e-mail-подписка со страниц карт «Сообщить, когда выйдет» (темы n_...). Только waitlist.py; платёжный код и ботов не трогает.
R=/root/cl; CODE=/opt/consul111bot/consulembassy; I=consul111bot-intake-1
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp $CODE/waitlist.py /root/backups/waitlist.py.$TS-nt && echo BAK_OK
python3 -m py_compile $R/service/waitlist.py && echo COMPILE_OK
cp $R/service/waitlist.py $CODE/waitlist.py
docker cp $CODE/waitlist.py $I:/app/consulembassy/waitlist.py
docker restart $I >/dev/null && echo RESTART_OK
sleep 7
echo "health: $(curl -s -m 10 http://127.0.0.1:8081/api/health)"
ST=$(curl -s -m 10 -X POST -H 'Content-Type: application/json' -d '{"email":"","topic":"n_test","lang":"ru","consent":false}' http://127.0.0.1:8081/api/wait/email)
echo "проверка темы (ждём ошибку про e-mail или согласие, не про topic): $ST"
case "$ST" in *'"error": "topic"'*|*'"error":"topic"'*) cp /root/backups/waitlist.py.$TS-nt $CODE/waitlist.py; docker cp $CODE/waitlist.py $I:/app/consulembassy/waitlist.py; docker restart $I >/dev/null; echo ROLLED_BACK;; *) docker commit $I consul111bot-intake:latest >/dev/null && echo COMMIT_OK;; esac
echo WAITTOPICS_DONE
