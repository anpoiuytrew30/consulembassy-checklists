#!/bin/bash
# Ставит 7 статей в расписание (07:00 UTC = 10:00 МСК). Сейчас ничего не публикует: проверка идёт на копии сайта.
R=$(cd "$(dirname "$0")/../../.." && pwd); D=/root/posts/np7; W=/var/www/consulembassy; T=/root/np7_test
rm -rf $D && mkdir -p $D && cp -r $R/service/posts/np7/* $D/ && echo "FILES_OK"
rm -rf $T && mkdir -p $T/consulembassy && cp -r $W/blog $W/sitemap.xml $T/consulembassy/
BAD=0
for f in $D/src/*.md; do S=$(basename $f .md)
  python3 -I $D/newpost7.py $S $T/consulembassy | grep -q "NP7_OK" && echo "TEST_OK $S" || { echo "TEST_FAIL $S"; BAD=1; }
done
rm -rf $T
if [ $BAD = 0 ]; then
  C=$(crontab -l 2>/dev/null | grep -v '# np7_')
  N=$(for f in $D/src/*.md; do S=$(basename $f .md); d=$(sed -n 's/^date: //p' $f); echo "0 7 $((10#${d:8:2})) $((10#${d:5:2})) * $D/run_np7.sh $S >> $D/run.log 2>&1 # np7_$S"; done)
  printf '%s\n%s\n' "$C" "$N" | crontab - && chmod +x $D/run_np7.sh && echo "CRON_SET $(crontab -l | grep -c '# np7_')"
  crontab -l | grep '# np7_' | awk '{print $4"."$3, $NF}'
  bash $R/service/check_newlook.sh $W
  echo "ZONE $(date +%Z)"; echo "NP7_DONE"
else echo "NP7_NOT_INSTALLED"; fi
