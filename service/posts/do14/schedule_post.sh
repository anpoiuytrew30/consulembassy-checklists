#!/bin/bash
# Подготовка отложенного выпуска статьи «до 14»: файлы на сервер, самопроверка, задание cron. Сама статья НЕ публикуется.
# Без команд остановки сессии.
echo "START_SCHEDULE"
D=/root/posts/do14
SLUG=zagranpasport-rebenku-do-14-za-granitsej
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
mkdir -p $D
cp /root/cl/service/posts/do14/article.txt /root/cl/service/posts/do14/patch_links.py /root/cl/service/posts/do14/run_post.sh $D/ && echo "FILES_OK"
chmod +x $D/run_post.sh
cp /root/cl/service/posts/do14/$SLUG.jpg /var/www/consulembassy/images/blog/$SLUG.jpg && chmod a+r /var/www/consulembassy/images/blog/$SLUG.jpg && echo "COVER_OK"
echo "md5 cover: $(md5sum /var/www/consulembassy/images/blog/$SLUG.jpg | cut -c1-8) (ожидается bcd341a3)"
python3 -c "import ast;ast.parse(open('$D/patch_links.py').read())" && echo "SYNTAX_OK"
python3 $D/patch_links.py --selftest | tail -1
bash -n $D/run_post.sh && echo "RUN_SYNTAX_OK"
head -8 $D/article.txt | cut -c1-90
ls -l /var/www/consulembassy/blog/publish_post.py | cut -c1-60
(crontab -l 2>/dev/null | grep -v '# run_do14'; echo "0 8 27 12 * $D/run_post.sh >> $D/run.log 2>&1 # run_do14") | crontab - && echo "CRON_SET"
crontab -l
echo "TIME_NOW $(date -u '+%F %T UTC') ; выпуск 2026-12-27 08:00 UTC = 10:00 Бейрут"
echo "ОТМЕНА ВЫПУСКА: (crontab -l | grep -v '# run_do14') | crontab -"
echo "SCHEDULE_DONE"
