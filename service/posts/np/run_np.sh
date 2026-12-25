#!/bin/bash
# Выпуск статьи в новом виде сайта (RU/EN/AR) по cron. Аргументы: ключ (do14|podrostok1417|pasport510) метка cron (run_do14...)
KEY=$1; TAG=$2; D=${PKG_DIR:-/root/posts/np}; SITE=${SITE_ROOT:-/var/www/consulembassy}
echo "RUN_START $KEY $(date -u +%F_%T)"
if [ "$(date -u +%Y)" != "2026" ]; then echo "WRONG_YEAR"; else
  TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
  tar -czf /root/backups/np-$KEY-$TS.tar.gz -C $(dirname $SITE) $(basename $SITE)/blog $(basename $SITE)/sitemap.xml && echo "BACKUP_OK /root/backups/np-$KEY-$TS.tar.gz"
  SITE_ROOT=$SITE PKG_DIR=$D python3 -I $D/newpost.py $KEY || echo "NEWPOST_ERR"
  [ -f $D/audit_fix.py ] && python3 -I $D/audit_fix.py $SITE --seo
  chmod -R a+rX $SITE/blog $SITE/sitemap.xml
  echo "ОТКАТ: cd /var/www && tar -xzf /root/backups/np-$KEY-$TS.tar.gz"
fi
(crontab -l 2>/dev/null | grep -v "# $TAG") | crontab - && echo "CRON_REMOVED"
echo "RUN_DONE $(date -u +%F_%T)"
