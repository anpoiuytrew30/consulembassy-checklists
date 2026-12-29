#!/bin/bash
# Выход одной статьи по cron. Аргумент: slug. Без set -e и exit.
S=$1; D=${PKG_DIR:-/root/posts/np8}; SITE=${SITE_ROOT:-/var/www/consulembassy}; B=${BACKUPS:-/root/backups}
echo "RUN_START $S $(date -u +%F_%T)"
DUE=$(sed -n 's/^date: //p' $D/src/$S.en.md)
if [ "$(date -u +%F)" \< "$DUE" ]; then echo "TOO_EARLY $DUE"; else
  TS=$(date +%Y%m%d-%H%M); mkdir -p $B
  tar -czf $B/np8-$S-$TS.tar.gz -C $(dirname $SITE) $(basename $SITE)/blog $(basename $SITE)/sitemap.xml && echo "BACKUP_OK"
  if python3 -I $D/newpost8.py $S $SITE; then
    python3 -I $D/audit_fix.py $SITE --seo
    chmod -R a+rX $SITE/blog $SITE/sitemap.xml
    (crontab -l 2>/dev/null | grep -v "# np8_$S\$") | crontab - && echo "CRON_REMOVED"
  else echo "NEWPOST_ERR"; fi
  echo "ОТКАТ: cd $(dirname $SITE) && tar -xzf $B/np8-$S-$TS.tar.gz"
fi
echo "RUN_DONE $(date -u +%F_%T)"
