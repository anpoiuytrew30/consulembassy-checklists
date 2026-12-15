# Лист ожидания: приём e-mail на сайте (waitlist.py) + запись в @Consul3_bot (wl-v1). Платёжный код и @Consul111bot не меняются.
R=/root/cl; SVC=$R/service
CODE=/opt/consul111bot/consulembassy; DATA=/opt/consul111bot/data
Q=/opt/consul111bot-quiz; C=consul111bot-quiz; I=consul111bot-intake-1
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp $Q/quizbot.py /root/backups/quizbot.py.$TS-wl && echo BAK_BOT_OK
cp $CODE/web_intake.py /root/backups/web_intake.py.$TS-wl && echo BAK_WEB_OK
tar -czf /root/backups/wait-data-$TS.tar.gz -C /opt/consul111bot data && echo BAK_DATA_OK
docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS-wl && echo IMAGE_TAG_OK
mkdir -p $DATA/wait
if [ ! -s $DATA/wait/key ]; then openssl rand -hex 16 > $DATA/wait/key; fi
chmod 600 $DATA/wait/key
KEY=$(cat $DATA/wait/key)
ADM=$(docker exec $I env 2>/dev/null | grep -E '^[A-Z_]*CHAT_ID=-?[0-9]+$' | cut -d= -f2 | sort -u | tr '\n' ',' | sed 's/,$//')
NP=$(echo "$ADM" | tr ',' '\n' | grep -vc '^-' || true)
NG=$(echo "$ADM" | tr ',' '\n' | grep -c '^-' || true)
if [ -n "$ADM" ]; then echo "ADMIN_FOUND: личных чатов $NP, групп $NG"; else echo "ADMIN_НЕ_НАЙДЕН (бот не будет изменён)"; fi
rm -rf /tmp/wlx && mkdir -p /tmp/wlx
cp $CODE/web_intake.py /tmp/wlx/web_intake.py
cp $SVC/waitlist.py $SVC/wait_titles.json /tmp/wlx/
WEB=/tmp/wlx/web_intake.py python3 $SVC/patch_waitlist_web.py 2>&1 | tee /tmp/wlx/weblog
python3 -m py_compile /tmp/wlx/web_intake.py /tmp/wlx/waitlist.py && echo COMPILE_WEB_OK
cp $Q/quizbot.py /tmp/wlx/quizbot.py
python3 $R/bot/patch_waitlist_bot.py /tmp/wlx/quizbot.py "$ADM" "$KEY" $SVC/wait_titles.json 2>&1 | tee /tmp/wlx/botlog
python3 -m py_compile /tmp/wlx/quizbot.py && echo COMPILE_BOT_OK
WEB_OK=0
if grep -q WAITLIST_WEB_OK /tmp/wlx/weblog && python3 -m py_compile /tmp/wlx/web_intake.py 2>/dev/null; then
  echo CHECK_WEB_OK
  cp /tmp/wlx/waitlist.py $CODE/waitlist.py
  cp /tmp/wlx/wait_titles.json $CODE/wait_titles.json
  cp /tmp/wlx/web_intake.py $CODE/web_intake.py
  docker cp $CODE/waitlist.py $I:/app/consulembassy/waitlist.py
  docker cp $CODE/wait_titles.json $I:/app/consulembassy/wait_titles.json
  docker cp $CODE/web_intake.py $I:/app/consulembassy/web_intake.py
  docker restart $I >/dev/null && echo RESTART_WEB_OK
  sleep 7
  ST=$(curl -s -m 10 -H "X-Wait-Key: $KEY" http://127.0.0.1:8081/api/wait/stats)
  echo "stats (локально): $ST"
  case "$ST" in *'"ok": true'*|*'"ok":true'*) WEB_OK=1; docker commit $I consul111bot-intake:latest >/dev/null && echo COMMIT_WEB_OK;; esac
  echo "через сайт без ключа (ждём 403): $(curl -s -m 10 -o /dev/null -w '%{http_code}' https://consulembassy.ru/api/wait/stats)"
  echo "health: $(curl -s -m 10 http://127.0.0.1:8081/api/health)"
  if [ "$WEB_OK" = "0" ]; then
    cp /root/backups/web_intake.py.$TS-wl $CODE/web_intake.py
    docker cp $CODE/web_intake.py $I:/app/consulembassy/web_intake.py
    docker restart $I >/dev/null; echo WEB_ROLLED_BACK
  fi
else
  echo "САЙТ НЕ ИЗМЕНЁН: $(cat /tmp/wlx/weblog)"
fi
if [ "$WEB_OK" = "1" ] && [ -n "$ADM" ] && grep -q WAITLIST_BOT_OK /tmp/wlx/botlog && python3 -m py_compile /tmp/wlx/quizbot.py 2>/dev/null; then
  echo CHECK_BOT_OK
  cp /tmp/wlx/quizbot.py $Q/quizbot.py
  MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
  case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; *) BIND=0;; esac
  DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
  if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo COPIED; fi
  docker restart $C >/dev/null && sleep 8
  OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
  echo "STARTED_COUNT=$OKN"
  if [ "$OKN" = "0" ]; then
    cp /root/backups/quizbot.py.$TS-wl $Q/quizbot.py
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
    docker restart $C >/dev/null; echo BOT_ROLLED_BACK
  else
    echo BOT_OK
  fi
else
  echo "БОТ НЕ ИЗМЕНЁН (нужны: сайт-часть OK, ADMIN, патч)"
fi
echo "Откат сайта: cp /root/backups/web_intake.py.$TS-wl $CODE/web_intake.py; docker cp $CODE/web_intake.py $I:/app/consulembassy/web_intake.py; docker restart $I"
echo "Откат бота: cp /root/backups/quizbot.py.$TS-wl $Q/quizbot.py; docker restart $C (или docker cp, если файл не примонтирован)"
echo INSTALL_DONE
