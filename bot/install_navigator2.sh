# Квиз «Какая виза мне нужна?» в @Consul3_bot по новой схеме сайта (nv-v2). Сайт не трогает.
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
Q=/opt/consul111bot-quiz; C=consul111bot-quiz
cp $Q/quizbot.py /root/backups/quizbot.py.$TS-nv2 && echo BAK_OK
rm -rf /tmp/nv2x && mkdir -p /tmp/nv2x && cp $Q/quizbot.py /tmp/nv2x/quizbot.py
python3 /root/cl/bot/patch_navigator2.py /tmp/nv2x/quizbot.py | tee /tmp/nv2x/log
python3 -m py_compile /tmp/nv2x/quizbot.py && echo COMPILE_OK
grep -o '^def [a-zA-Z_0-9]*' $Q/quizbot.py | sort > /tmp/nv2x/f_old; grep -o '^def [a-zA-Z_0-9]*' /tmp/nv2x/quizbot.py | sort > /tmp/nv2x/f_new
LOST=$(comm -23 /tmp/nv2x/f_old /tmp/nv2x/f_new | grep -v '^def nv_' | wc -l)
echo "LOST_FUNCS=$LOST"
if [ "$LOST" != "0" ]; then echo "ПОТЕРЯНЫ ФУНКЦИИ, бот не изменён:"; comm -23 /tmp/nv2x/f_old /tmp/nv2x/f_new | grep -v '^def nv_'; elif grep -q NAVIGATOR2_PATCH_OK /tmp/nv2x/log; then
  cp /tmp/nv2x/quizbot.py $Q/quizbot.py
  MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
  case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; *) BIND=0;; esac
  DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
  if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo COPIED; fi
  docker restart $C >/dev/null && sleep 8
  OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
  echo "STARTED_COUNT=$OKN"
  if [ "$OKN" = "0" ]; then
    cp /root/backups/quizbot.py.$TS-nv2 $Q/quizbot.py
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
    docker restart $C >/dev/null; echo ROLLED_BACK
  else
    echo BOT_OK
  fi
else
  echo "БОТ НЕ ИЗМЕНЁН: $(cat /tmp/nv2x/log)"
fi
echo "Откат: cp /root/backups/quizbot.py.$TS-nv2 $Q/quizbot.py; docker restart $C"
