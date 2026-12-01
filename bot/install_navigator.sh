# Навигатор «Какая виза мне нужна?»: бот @Consul3_bot + страницы /navigator/ (RU/EN/AR) + ссылка в шапке страниц чек-листов
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
Q=/opt/consul111bot-quiz; C=consul111bot-quiz
cp $Q/quizbot.py /root/backups/quizbot.py.$TS-nv && echo BAK_OK
tar -czf /root/backups/site-nv-$TS.tar.gz -C /var/www/consulembassy checklists r proverka sitemap.xml && echo SITE_BAK_OK
rm -rf /tmp/nvx && mkdir -p /tmp/nvx && cp $Q/quizbot.py /tmp/nvx/quizbot.py
python3 /root/cl/bot/patch_navigator.py /tmp/nvx/quizbot.py | tee /tmp/nvx/log
python3 -m py_compile /tmp/nvx/quizbot.py && echo COMPILE_OK
if grep -q NAVIGATOR_PATCH_OK /tmp/nvx/log; then
  cp /tmp/nvx/quizbot.py $Q/quizbot.py
  MOUNTS=$(docker inspect -f '{{range .Mounts}}{{.Source}}:{{.Destination}} {{end}}' $C 2>/dev/null)
  case "$MOUNTS" in *"$Q/quizbot.py:"*|*"$Q:"*) BIND=1;; *) BIND=0;; esac
  DEST=$(docker exec $C sh -c 'for p in /app/quizbot.py /quizbot.py /opt/consul111bot-quiz/quizbot.py; do if [ -f $p ]; then echo $p; break; fi; done' 2>/dev/null)
  if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST && echo COPIED; fi
  docker restart $C >/dev/null && sleep 8
  OKN=$(docker logs --since 25s $C 2>&1 | grep -c "started as")
  echo "STARTED_COUNT=$OKN"
  if [ "$OKN" = "0" ]; then
    cp /root/backups/quizbot.py.$TS-nv $Q/quizbot.py
    if [ "$BIND" = "0" ] && [ -n "$DEST" ]; then docker cp $Q/quizbot.py $C:$DEST; fi
    docker restart $C >/dev/null; echo ROLLED_BACK
  else
    echo BOT_OK
  fi
else
  echo "БОТ НЕ ИЗМЕНЁН: $(cat /tmp/nvx/log)"
fi
python3 /root/cl/site/build_site.py | tail -1
python3 /root/cl/site/build_proverka.py
python3 /root/cl/site/build_navigator.py
for u in navigator/ navigator/en/ navigator/ar/; do
  test -f /var/www/consulembassy/$u/index.html && echo "FILE_OK $u" || echo "НЕТ ФАЙЛА $u"
done
grep -c "navigator" /var/www/consulembassy/sitemap.xml || true
grep -c 'href="/navigator/' /var/www/consulembassy/checklists/index.html /var/www/consulembassy/proverka/index.html || true
echo "Откат бота: cp /root/backups/quizbot.py.$TS-nv $Q/quizbot.py; docker restart $C"
echo "Откат сайта: tar -xzf /root/backups/site-nv-$TS.tar.gz -C /var/www/consulembassy; rm -rf /var/www/consulembassy/navigator"
