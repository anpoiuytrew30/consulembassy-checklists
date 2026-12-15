#!/bin/bash
# Каталоги чек-листов и карт: вся строка нажимается. Правятся только сами страницы каталогов (точечная вставка стиля).
R=/root/cl
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/site-catalog-click-$TS.tar.gz -C /var/www consulembassy && echo BACKUP_OK
python3 $R/service/patch_catalog_click.py $WEBROOT
echo "ЕСТЬ НОВЫЙ СТИЛЬ (карты): $(curl -sk -H 'Host: consulembassy.ru' https://127.0.0.1/r/cards/ | grep -c 'cl-name::after')"
echo "ЕСТЬ НОВЫЙ СТИЛЬ (чек-листы): $(curl -sk -H 'Host: consulembassy.ru' https://127.0.0.1/checklists/ | grep -c 'cl-name::after')"
for u in /checklists/ /r/cards/ /checklists/en/ /r/ar/cards/ /; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
echo INSTALL_DONE
echo "Откат: tar -xzf /root/backups/site-catalog-click-$TS.tar.gz -C /var/www"
