# Кнопки «Проверка Вашей ситуации» ведут на новую услугу: бот @Consul3_bot и страницы чек-листов
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
Q=/opt/consul111bot-quiz; C=consul111bot-quiz
cp $Q/quizbot.py /root/backups/quizbot.py.$TS-chk && echo BAK_OK
tar -czf /root/backups/checklists-$TS-chk.tar.gz -C /var/www/consulembassy checklists r && echo SITE_BAK_OK
rm -rf /tmp/chk && mkdir -p /tmp/chk && cp $Q/quizbot.py /tmp/chk/quizbot.py
python3 /root/cl/bot/patch_check_link.py /tmp/chk/quizbot.py | tee /tmp/chk/log
python3 -m py_compile /tmp/chk/quizbot.py && echo COMPILE_OK
if grep -q CHECKLINK_OK /tmp/chk/log; then
  cp /tmp/chk/quizbot.py $Q/quizbot.py
  MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
  case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; *) BIND=0;; esac
  DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
  if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo COPIED; fi
  docker restart $C >/dev/null && sleep 8
  OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
  echo "STARTED_COUNT=$OKN"
  if [ "$OKN" = "0" ]; then
    cp /root/backups/quizbot.py.$TS-chk $Q/quizbot.py
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
    docker restart $C >/dev/null; echo ROLLED_BACK
  else
    echo BOT_OK
  fi
else
  echo "БОТ НЕ ИЗМЕНЁН: $(cat /tmp/chk/log)"
fi
python3 /root/cl/site/build_site.py | tail -3
grep -o 'anketa.html?service=situation_check[^"]*' /var/www/consulembassy/checklists/pasport-dlya-vizy/index.html | head -1
grep -o 'anketa.html?service=situation_check[^"]*' /var/www/consulembassy/checklists/ar/pasport-dlya-vizy/index.html | head -1
echo "--- язык анкеты (для сверки) ---"
grep -n "URLSearchParams\|searchParams\|params.get" /var/www/consulembassy/anketa.js /var/www/consulembassy/script.js | cut -c1-160 | head
echo "Откат бота: cp /root/backups/quizbot.py.$TS-chk $Q/quizbot.py; docker restart $C"
echo "Откат сайта: tar -xzf /root/backups/checklists-$TS-chk.tar.gz -C /var/www/consulembassy"
