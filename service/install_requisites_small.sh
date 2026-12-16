#!/bin/bash
# Реквизиты в подвале живого сайта: шрифт 10px, цвет #8d97b2 (утверждено Александром 16.12.2026)
R=/root/cl
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/site-requisites-$TS.tar.gz -C /var/www consulembassy && echo BACKUP_OK
python3 $R/service/patch_requisites_small.py $WEBROOT
echo "ЕСТЬ В СТИЛЯХ: $(grep -c 'req10-v1' $WEBROOT/styles.css || true)"
echo "ВЕРСИЯ В ГЛАВНОЙ: $(grep -o 'styles.css?v=[A-Za-z0-9]*' $WEBROOT/index.html | head -1 || true)"
for u in / /anketa.html /offer.html /blog/ /styles.css; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
echo INSTALL_DONE
echo "Откат: tar -xzf /root/backups/site-requisites-$TS.tar.gz -C /var/www"
