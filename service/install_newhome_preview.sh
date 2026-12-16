#!/bin/bash
# Пробная версия нового сайта целиком (главная, Виза, чек-листы, навигатор, карты, проверка, отзывы, поддержка, блог; RU/EN/AR): только новая папка /var/www/consulembassy/new-home/ (живой сайт и /new/ не меняются). Без команд завершения сессии.
echo "START_NEWHOME"
TS=$(date +%Y%m%d-%H%M)
DST=/var/www/consulembassy/new-home
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
if [ -f /root/cl/preview/newhome/index.html ]; then
  if [ -d "$DST" ]; then mkdir -p /root/backups && tar -czf /root/backups/new-home-$TS.tar.gz -C /var/www/consulembassy new-home && echo "OLD_SAVED /root/backups/new-home-$TS.tar.gz"; fi
  rm -rf "$DST" && mkdir -p "$DST" && cp -r /root/cl/preview/newhome/. "$DST"/ && chmod -R a+rX "$DST" && echo "COPY_OK"
  echo "FILES: $(find $DST -type f | wc -l)"
  for u in /new-home/ /new-home/checklists/ /new-home/checklists/en/ /new-home/checklists/ar/ /new-home/navigator/ /new-home/r/cards/ /new-home/proverka/ /new-home/reviews/ /new-home/support/ /new-home/blog/ru/ /new-home/blog/en/ /new-home/blog/ar/ /new-home/en/ /new-home/ar/ /new-home/visa/ /new-home/en/visa/ /new-home/ar/visa/ /new-home/assets/site.css /new-home/assets/site.js /new-home/assets/img/82fa593bc8850922eb131097ce2a0160.jpg; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
  echo "LIVE_HOME -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1/ -k)"
  echo "NEWHOME_DONE"
else
  echo "DOWNLOAD_FAIL: нет папки preview/newhome"
fi
echo "Откат (убрать пробную версию): rm -rf $DST"
