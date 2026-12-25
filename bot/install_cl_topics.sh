#!/bin/bash
# Бот @Consul3_bot: в чек-листы добавляются 3 паспортные темы (и «Приглашение», «Консульский учёт», если их там ещё нет); бэкап, патч, перезапуск, откат при неудаче.
R=$(cd "$(dirname "$0")/.." && pwd)
TS=$(date +%Y%m%d-%H%M)
Q=/opt/consul111bot-quiz
C=consul111bot-quiz
mkdir -p /root/backups
cp $Q/quizbot.py /root/backups/quizbot.py.$TS-cl3 && echo BAK_OK
tar -czf /root/backups/quiz-data-$TS-cl3.tar.gz -C $Q data && echo DATA_BAK_OK
MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
echo "MOUNTS: $MOUNTS"
BIND=0
case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; esac
DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
echo "BIND=$BIND DEST=$DEST"
if python3 $R/bot/patch_cl_topics.py $Q/quizbot.py $R/manifest.json; then
  if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo COPIED; fi
  docker restart $C >/dev/null && sleep 8
  OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
  echo "STARTED_COUNT=$OKN"
  docker logs --tail 6 $C 2>&1 | cut -c1-160
  if [ "$OKN" = "0" ]; then
    echo "ROLLBACK"
    cp /root/backups/quizbot.py.$TS-cl3 $Q/quizbot.py
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
    docker restart $C >/dev/null
    echo ROLLED_BACK
  else
    echo BOT_OK
  fi
else
  echo PATCH_FAILED_NOTHING_CHANGED
fi
