#!/bin/bash
# @Consul111bot: убираем маршрутные карты (закон о рекламе). Сайт и код оплаты не меняются.
R=$(cd "$(dirname "$0")/.." && pwd)
TS=$(date +%Y%m%d-%H%M)
APP=/opt/consul111bot
C=consul111bot-bot-1
W=/tmp/ads2
mkdir -p /root/backups
tar -czf /root/backups/code-$TS-ads2.tar.gz -C $APP consulembassy && echo CODE_BACKUP_OK
docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS-ads2 && echo IMAGE_OK
SAME=1
for f in bot.py catalog.py waitlist.py; do
  A=$(md5sum < $APP/consulembassy/$f); B=$(docker exec $C md5sum /app/consulembassy/$f | awk '{print $1}')
  case "$A" in "$B"*) ;; *) SAME=0; echo "DIFF $f";; esac
done
echo "SAME=$SAME"
rm -rf $W && mkdir -p $W && cp -r $APP/consulembassy $W/consulembassy
mkdir -p $W/data && cp $APP/data/services.cache.json $W/data/ 2>/dev/null
if [ "$SAME" = "1" ] && python3 $R/bot/patch_ads2.py $W/consulembassy; then
  (cd $W && python3 -m consulembassy.flow_export $W/flows.json >/dev/null 2>&1)
  echo "CARD_MENTIONS_IN_TEXTS=$(grep -o 'Маршрутные карты' $W/flows.json 2>/dev/null | wc -l)"
  for f in bot.py catalog.py waitlist.py; do
    cp $W/consulembassy/$f $APP/consulembassy/$f
    docker cp $APP/consulembassy/$f $C:/app/consulembassy/$f
  done
  docker restart $C >/dev/null && sleep 8
  UP=$(docker inspect -f '{{.State.Running}} {{.RestartCount}}' $C)
  ERR=$(docker logs --since 20s $C 2>&1 | grep -c Traceback)
  echo "RUNNING=$UP TRACEBACKS=$ERR"
  if [ "${UP%% *}" = "true" ] && [ "$ERR" = "0" ]; then
    docker commit $C consul111bot-bot:latest >/dev/null && echo INSTALL_OK
  else
    tar -xzf /root/backups/code-$TS-ads2.tar.gz -C $APP
    for f in bot.py catalog.py waitlist.py; do docker cp $APP/consulembassy/$f $C:/app/consulembassy/$f; done
    docker restart $C >/dev/null && echo ROLLED_BACK
  fi
else
  echo NOTHING_CHANGED
fi
