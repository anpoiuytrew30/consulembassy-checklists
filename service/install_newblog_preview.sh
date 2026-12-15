#!/bin/bash
# Пробная версия нового блога: только новая папка /var/www/consulembassy/new/ (живой сайт не меняется)
echo "START_PREVIEW"
TS=$(date +%Y%m%d-%H%M)
DST=/var/www/consulembassy/new
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
if [ -d /root/cl/preview/newblog/ru ]; then
  if [ -d "$DST" ]; then mkdir -p /root/backups && tar -czf /root/backups/new-preview-$TS.tar.gz -C /var/www/consulembassy new && echo "OLD_PREVIEW_SAVED"; fi
  rm -rf "$DST" && mkdir -p "$DST" && cp -r /root/cl/preview/newblog/. "$DST"/ && chmod -R a+rX "$DST" && echo "COPY_OK"
  echo "FILES: $(find $DST -type f | wc -l)"
  for u in /new/ru/index.html /new/en/index.html /new/ar/index.html /new/new.css /new/site.js; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
  echo "LIVE_HOME -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1/ -k)"
  echo "PREVIEW_DONE"
else
  echo "DOWNLOAD_FAIL: нет папки preview/newblog"
fi
echo "Откат (убрать пробную версию): rm -rf $DST"
