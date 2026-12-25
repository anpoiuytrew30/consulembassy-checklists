#!/bin/bash
# Замена трёх старых пакетов выхода RU-статей на выход RU+EN+AR в новом виде сайта. Статьи НЕ публикуются, только расписание.
echo "START_NP"
D=/root/posts/np
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
rm -rf $D && mkdir -p $D && cp -r /root/cl/service/posts/np/* $D/ && chmod +x $D/run_np.sh && echo "FILES_OK"
python3 -I -c "import ast;ast.parse(open('$D/newpost.py').read())" && echo "SYNTAX_OK"
bash -n $D/run_np.sh && echo "RUN_SYNTAX_OK"
ls $D/img/ru $D/img/en $D/img/ar | head -30
# проверка на копии сайта: ничего не меняет на боевом
T=/root/np_test; rm -rf $T && mkdir -p $T && cp -r /var/www/consulembassy/blog $T/blog && cp /var/www/consulembassy/sitemap.xml $T/sitemap.xml 2>/dev/null
for k in do14 podrostok1417 pasport510; do SITE_ROOT=$T PKG_DIR=$D python3 -I $D/newpost.py $k 2>&1 | tail -2; done
rm -rf $T
(crontab -l 2>/dev/null | grep -v '# run_do14' | grep -v '# run_p1417' | grep -v '# run_p510'; \
 echo "0 8 27 12 * $D/run_np.sh do14 run_do14 >> $D/run.log 2>&1 # run_do14"; \
 echo "0 8 28 12 * $D/run_np.sh podrostok1417 run_p1417 >> $D/run.log 2>&1 # run_p1417"; \
 echo "0 8 29 12 * $D/run_np.sh pasport510 run_p510 >> $D/run.log 2>&1 # run_p510") | crontab - && echo "CRON_SET"
crontab -l
echo "TIME_NOW $(date -u '+%F %T UTC'); выход 27.12, 28.12, 29.12 в 08:00 UTC = 10:00 Бейрут"
echo "ОТМЕНА: (crontab -l | grep -v '# run_do14' | grep -v '# run_p1417' | grep -v '# run_p510') | crontab -"
echo "NP_DONE"
