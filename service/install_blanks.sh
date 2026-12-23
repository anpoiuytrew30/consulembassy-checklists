#!/bin/bash
# Бланки Word (чистые формы заявлений) для маршрутных карт: только новая папка /var/www/consulembassy/blanki/ (остальное не меняется). Без команд завершения сессии.
echo "START_BLANKS"
TS=$(date +%Y%m%d-%H%M)
DST=/var/www/consulembassy/blanki
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
if [ -f /root/cl/service/blanks/zayavlenie-o-vozvrate-sbora.docx ]; then
  if [ -d "$DST" ]; then mkdir -p /root/backups && tar -czf /root/backups/blanki-$TS.tar.gz -C /var/www/consulembassy blanki && echo "OLD_SAVED"; fi
  mkdir -p "$DST" && cp /root/cl/service/blanks/*.docx "$DST"/ && chmod -R a+rX "$DST" && echo "COPY_OK"
  rm -f "$DST"/zayavlenie-ob-utrate-prikaz-01.docx "$DST"/zayavlenie-ob-utrate-prikaz-02.docx && echo "OLD_UTRATA_REMOVED"
  if [ -f /var/www/consulembassy/robots.txt ]; then
    if grep -q '^Disallow: /blanki/' /var/www/consulembassy/robots.txt; then echo "ROBOTS_ALREADY"; else cp /var/www/consulembassy/robots.txt /root/backups/robots.txt.$TS && printf '\nUser-agent: *\nDisallow: /blanki/\n' >> /var/www/consulembassy/robots.txt && echo "ROBOTS_OK"; fi
  else
    printf 'User-agent: *\nDisallow: /blanki/\n' > /var/www/consulembassy/robots.txt && echo "ROBOTS_CREATED"
  fi
  for f in $(ls $DST); do echo "$f $(md5sum $DST/$f | cut -c1-8) -> $(curl -s -o /dev/null -w '%{http_code} %{content_type}' -H 'Host: consulembassy.ru' https://127.0.0.1/blanki/$f -k)"; done
  echo "BLANKS_DONE"
else
  echo "DOWNLOAD_FAIL: нет service/blanks"
fi
echo "Откат: rm -rf $DST"
