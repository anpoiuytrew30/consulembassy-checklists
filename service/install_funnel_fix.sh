#!/bin/bash
# 26.12.2026: правки по проверке воронки (сайт, анкета, документы, оба бота). Суммы и код оплаты не меняются.
export PYTHONIOENCODING=utf-8 LC_ALL=C.UTF-8
R=${PKG_ROOT:-/root/cl}; S=$R/service; SITE=/var/www/consulembassy; OPT=/opt/consul111bot; Q=/opt/consul111bot-quiz; NP=/root/posts/np; BK=/root/backups; W=/root/af-work
TS=$(date +%Y%m%d-%H%M%S); OK=1; rm -rf "$W"; mkdir -p "$W/site" "$BK"
FREE=$(df -Pm "$BK" | tail -n 1 | awk '{print $4}'); echo "FN_START $TS free_MB=$FREE"
[ "$FREE" -ge 600 ] || { echo "FN_STOP мало места, ничего не изменено"; OK=0; }
if [ $OK = 1 ]; then
  (cd $SITE && find . -path ./new -prune -o -path ./new-home -prune -o \( -name '*.html' -o -name 'anketa.js' \) -type f -print > $W/list && tar -czf $BK/fn-site-$TS.tar.gz -T $W/list) && tar -xzf $BK/fn-site-$TS.tar.gz -C $W/site && cmp -s $W/site/index.html $SITE/index.html && echo BACKUP_OK || { echo "FN_STOP копия не создана"; OK=0; }
fi
if [ $OK = 1 ]; then
  python3 -I $S/funnel_fix.py $W/site > $W/s.log 2>&1; grep -E 'MISS|FUNNEL|Error' $W/s.log
  if grep -q '^FUNNEL_SITE_OK' $W/s.log; then
    python3 -I $S/funnel_fix.py $SITE > $W/l.log 2>&1; grep -q '^FUNNEL_SITE_OK' $W/l.log && echo SITE_OK || echo SITE_FAIL
  else echo "SITE_STOP сайт не изменён"; fi
  bash $S/check_newlook.sh $SITE
fi
if [ $OK = 1 ]; then
  C=consul111bot-bot-1; docker cp $C:/app/consulembassy/bot.py $W/bot.py >/dev/null && cp $W/bot.py $BK/bot.py.$TS-fn
  python3 -I $S/funnel_bot.py $W/bot.py | tee $W/b.log
  if grep -q FUNNEL_BOT_OK $W/b.log; then
    docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS; docker cp $W/bot.py $C:/app/consulembassy/bot.py >/dev/null
    if docker exec $C python3 -c "import consulembassy.bot"; then
      cp $OPT/consulembassy/bot.py $BK/bot.py.$TS-fn-host; python3 -I $S/funnel_bot.py $OPT/consulembassy/bot.py >/dev/null
      docker restart $C >/dev/null; sleep 5; docker commit $C consul111bot-bot:latest >/dev/null; echo "BOT1_OK $(docker ps --format '{{.Names}} {{.Status}}' | grep $C)"
    else docker cp $BK/bot.py.$TS-fn $C:/app/consulembassy/bot.py >/dev/null; echo BOT1_ROLLED_BACK; fi
  fi
  C=consul111bot-quiz; cp $Q/quizbot.py $BK/quizbot.py.$TS-fn; cp $Q/quizbot.py $W/quizbot.py
  python3 -I $S/funnel_quiz.py $W/quizbot.py | tee $W/q.log
  if grep -q FUNNEL_QUIZ_OK $W/q.log; then
    put() { cp $1 $Q/quizbot.py; docker cp $Q/quizbot.py $C:/app/quizbot.py >/dev/null 2>&1; docker restart $C >/dev/null; sleep 8; }
    put $W/quizbot.py
    if docker logs --since 25s $C 2>&1 | grep -q "started as"; then echo BOT3_OK; else put $BK/quizbot.py.$TS-fn; echo BOT3_ROLLED_BACK; docker logs --tail 3 $C 2>&1 | cut -c1-150; fi
  fi
  echo "ОТКАТ сайта: tar -xzf $BK/fn-site-$TS.tar.gz -C $SITE"
fi
rm -rf "$W"; echo FN_DONE
