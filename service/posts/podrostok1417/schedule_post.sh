#!/bin/bash
# Подготовка отложенного выпуска статьи «14–17»: файлы на сервер, самопроверка, задание cron. Сама статья НЕ публикуется.
# Без команд остановки сессии.
echo "START_SCHEDULE"
D=/root/posts/podrostok1417
SLUG=zagranpasport-podrostku-14-17-za-granitsej
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
mkdir -p $D
cp /root/cl/service/posts/podrostok1417/article.txt /root/cl/service/posts/podrostok1417/patch_links.py /root/cl/service/posts/podrostok1417/run_post.sh $D/ && echo "FILES_OK"
chmod +x $D/run_post.sh
cp /root/cl/service/posts/podrostok1417/$SLUG.png /var/www/consulembassy/images/blog/$SLUG.png && chmod a+r /var/www/consulembassy/images/blog/$SLUG.png && echo "COVER_OK"
echo "md5 cover: $(md5sum /var/www/consulembassy/images/blog/$SLUG.png | cut -c1-8) (ожидается e218a566)"
python3 -c "import ast;ast.parse(open('$D/patch_links.py').read())" && echo "SYNTAX_OK"
python3 $D/patch_links.py --selftest | tail -1
bash -n $D/run_post.sh && echo "RUN_SYNTAX_OK"
head -8 $D/article.txt | cut -c1-90
ls -l /var/www/consulembassy/blog/publish_post.py | cut -c1-60
(crontab -l 2>/dev/null | grep -v '# run_p1417'; echo "0 8 28 12 * $D/run_post.sh >> $D/run.log 2>&1 # run_p1417") | crontab - && echo "CRON_SET"
crontab -l
echo "TIME_NOW $(date -u '+%F %T UTC') ; выпуск 2026-12-28 08:00 UTC = 10:00 Бейрут"
echo "ОТМЕНА ВЫПУСКА: (crontab -l | grep -v '# run_p1417') | crontab -"
echo "SCHEDULE_DONE"
