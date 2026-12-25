#!/bin/bash
# Отложенный выпуск статьи «Загранпаспорт подростку 14-17 лет» (запускается cron 28.12.2026 08:00 UTC = 10:00 Бейрут).
SLUG=zagranpasport-podrostku-14-17-za-granitsej
D=/root/posts/podrostok1417
echo "RUN_START $(date -u +%F_%T)"
if [ "$(date -u +%Y)" != "2026" ]; then
  echo "WRONG_YEAR, пропуск"
else
  TS=$(date +%Y%m%d-%H%M)
  mkdir -p /root/backups
  tar -czf /root/backups/blog-before-$SLUG-$TS.tar.gz -C /var/www consulembassy/blog && echo "BACKUP_OK /root/backups/blog-before-$SLUG-$TS.tar.gz"
  python3 /var/www/consulembassy/blog/publish_post.py $D/article.txt || echo "PUBLISH_ERR"
  python3 $D/patch_links.py || echo "PATCH_ERR"
  chmod -R a+rX /var/www/consulembassy/blog /var/www/consulembassy/images/blog
  for u in /blog/$SLUG/ /blog/ /sitemap.xml /images/blog/$SLUG.png; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' --resolve consulembassy.ru:443:127.0.0.1 https://consulembassy.ru$u)"; done
  echo "links: $(curl -s --resolve consulembassy.ru:443:127.0.0.1 https://consulembassy.ru/blog/$SLUG/ | grep -c 'checklists/zagranpasport-deti-podrostok1417')"
  echo "ОТКАТ: cd /var/www && tar -xzf /root/backups/blog-before-$SLUG-$TS.tar.gz"
fi
# задание снимает себя из cron
(crontab -l 2>/dev/null | grep -v '# run_p1417') | crontab - && echo "CRON_REMOVED"
echo "RUN_DONE $(date -u +%F_%T)"
