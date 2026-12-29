#!/bin/bash
# EN и AR двух статей о визе: 13.01 и 17.02, 07:02 UTC (сразу после русских). Сейчас ничего не публикует: проверка на копии.
R=$(cd "$(dirname "$0")/../../.." && pwd); D=/root/posts/np8; W=/var/www/consulembassy; T=/root/np8_test
rm -rf $D && mkdir -p $D && cp -r $R/service/posts/np8/* $D/ && echo "FILES_OK"
rm -rf $T && mkdir -p $T/consulembassy && cp -r $W/blog $W/sitemap.xml $W/checklists $W/r $T/consulembassy/
BAD=0
for f in $D/src/*.en.md; do S=$(basename $f .en.md)
  python3 -I $D/newpost8.py $S $T/consulembassy | grep -q "NP8_OK" && echo "TEST_OK $S" || { echo "TEST_FAIL $S"; BAD=1; }
done
rm -rf $T
if [ $BAD = 0 ]; then
  C=$(crontab -l 2>/dev/null | grep -v '# np8_')
  N=$(for f in $D/src/*.en.md; do S=$(basename $f .en.md); d=$(sed -n 's/^date: //p' $f); echo "2 7 $((10#${d:8:2})) $((10#${d:5:2})) * $D/run_np8.sh $S >> $D/run.log 2>&1 # np8_$S"; done)
  printf '%s\n%s\n' "$C" "$N" | crontab - && chmod +x $D/run_np8.sh && echo "CRON_SET $(crontab -l | grep -c '# np8_') (np7: $(crontab -l | grep -c '# np7_'))"
  crontab -l | grep '# np8_' | awk '{print $4"."$3, $2":"$1, $NF}'
  bash $R/service/check_newlook.sh $W | tail -n 2
  echo "NP8_DONE"
else echo "NP8_NOT_INSTALLED"; fi
