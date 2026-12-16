#!/bin/bash
# Публикация EN/AR версий 13 статей блога (страницы, картинки, ссылки, списки). Бэкап до изменений. Без set -e и exit.
echo "START_ENAR"
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
cd /var/www/consulembassy && tar -czf /root/backups/articles-enar-$TS.tar.gz blog images/blog && echo "BACKUP_OK /root/backups/articles-enar-$TS.tar.gz"
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
python3 /root/cl/service/publish_articles_enar.py --check && echo "CHECK_PASSED"
python3 /root/cl/service/publish_articles_enar.py || echo "PUBLISH_ERR"
chmod -R a+rX /var/www/consulembassy/blog /var/www/consulembassy/images/blog
for u in /blog/en/what-a-consul-will-not-certify/ /blog/ar/passport-expired-abroad-inside-view/ /blog/en/ /blog/ar/ /blog/chego-konsul-ne-udostoverit/ /images/blog/en/power-of-attorney-cost-at-consulate.jpg /images/blog/ar/letter-sample.jpg; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
echo "ОТКАТ: cd /var/www/consulembassy && tar -xzf /root/backups/articles-enar-$TS.tar.gz && python3 /root/cl/service/publish_articles_enar.py --rollback"
echo "ENAR_DONE"
