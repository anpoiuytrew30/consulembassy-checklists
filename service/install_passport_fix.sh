#!/bin/bash
# 26.12.2026: шаг «Чек-лист» и ссылки на паспортные чек-листы; «Анкета на загранпаспорт» -> «Заявление на загранпаспорт» (сайт, форма, бот). Цены и код оплаты не меняются.
export PYTHONIOENCODING=utf-8 LC_ALL=C.UTF-8
R=${PKG_ROOT:-/root/cl}; SITE=${SITE_ROOT:-/var/www/consulembassy}; OPT=${OPT_DIR:-/opt/consul111bot}; NP=${NP_DIR:-/root/posts/np}; BK=${BK_DIR:-/root/backups}; W=${WORK_DIR:-/root/af-work}
S=$R/service; TS=$(date +%Y%m%d-%H%M%S); OK=1; rm -rf "$W"; mkdir -p "$W/site" "$BK"
FREE=$(df -Pm "$BK" | tail -1 | awk '{print $4}'); echo "PF_START $TS свободно_МБ=$FREE"
[ "$FREE" -ge 600 ] || { echo "PF_STOP мало места, ничего не изменено"; OK=0; }
put() {
  for l in "" en/ ar/; do for d in "checklists/${l}zagranpasport"; do mkdir -p $1/$d && cp $R/preview/newlive/$d/index.html $1/$d/index.html; done; done
  python3 -I $S/rename_passport_app.py site $1; python3 -I $S/patch_passport_links.py $1; python3 -I $S/audit_fix.py $1 | grep -E 'SEO|FIX|MISS|Trace'
}
if [ $OK = 1 ]; then
  tar -czf $BK/pf-site-$TS.tar.gz --exclude="*.mp4" --exclude="*.tar.gz" --exclude="$(basename $SITE)/new" --exclude="$(basename $SITE)/new-home" -C "$(dirname $SITE)" "$(basename $SITE)" && tar -czf $BK/pf-code-$TS.tar.gz -C $OPT consulembassy && tar -xzf $BK/pf-site-$TS.tar.gz -C $W/site --strip-components=1 && cmp -s $W/site/index.html $SITE/index.html && echo BACKUP_OK || { echo "PF_STOP копия не создана, ничего не изменено"; OK=0; }
fi
good() { grep -q '^RN_SITE_OK' $1 && grep -q '^AUDIT_FIX_OK' $1 && ! grep -qE 'LINKS_FAIL|NO_FILE|НЕТ_ФАЙЛА|Traceback|No space' $1; }
if [ $OK = 1 ]; then
  put $W/site > $W/s.log 2>&1; cat $W/s.log
  if good $W/s.log; then echo SITE_CHECK_OK; put $SITE > $W/l.log 2>&1; chmod -R a+rX $SITE/checklists $SITE/zagranpasport $SITE/blog $SITE/*.html $SITE/services.json $SITE/sitemap.xml; cp $S/posts/np/audit_fix.py $NP/audit_fix.py
    good $W/l.log && echo SITE_OK || { echo "SITE_FAIL выполните откат"; OK=0; }
  else echo "SITE_STOP сайт не изменён"; OK=0; fi
fi
if [ $OK = 1 ]; then # форма и бот
  mkdir -p $W/a $W/b; cp -r $OPT/consulembassy $W/a/; cp -r $OPT/consulembassy $W/b/
  (cd $W/a && python3 -m consulembassy.flow_export $W/a.json >/dev/null 2>$W/ea)
  python3 -I $S/rename_passport_app.py bot $W/b/consulembassy | tee $W/b.log
  (cd $W/b && python3 -m consulembassy.flow_export $W/b.json >/dev/null 2>$W/eb)
  python3 -I $S/rename_passport_app.py check $W/a.json $W/b.json 2>&1 | tee $W/c.log
  for c in consul111bot-bot-1 consul111bot-intake-1; do mkdir -p $W/$c; docker cp $c:/app/consulembassy $W/$c/ >/dev/null && python3 -I $S/rename_passport_app.py bot $W/$c/consulembassy > $W/$c.log 2>&1; grep -q RN_BOT_OK $W/$c.log || OK=0; done
  if [ $OK = 1 ] && grep -q RN_BOT_OK $W/b.log && grep -q RN_CHECK_OK $W/c.log; then
    docker tag consul111bot-bot:latest consul111bot-bot:backup-$TS && docker tag consul111bot-intake:latest consul111bot-intake:backup-$TS
    grep '^ИЗМЕНЁН ' $W/b.log | cut -d' ' -f2 | while read f; do cp $W/b/consulembassy/$f $OPT/consulembassy/$f; done
    for c in consul111bot-bot-1 consul111bot-intake-1; do grep '^ИЗМЕНЁН ' $W/$c.log | cut -d' ' -f2 | while read f; do docker cp $W/$c/consulembassy/$f $c:/app/consulembassy/$f >/dev/null; done; done
    cp $W/b.json $OPT/site/flows.json; cp $W/b.json $SITE/flows.json; chmod a+r $SITE/flows.json
    docker restart consul111bot-bot-1 consul111bot-intake-1 >/dev/null; sleep 8; docker ps --format '{{.Names}} {{.Status}}' | grep consul111bot
    if docker exec consul111bot-bot-1 python3 -c "import consulembassy.services" && docker exec consul111bot-intake-1 python3 -c "import consulembassy.web_intake"; then docker commit consul111bot-bot-1 consul111bot-bot:latest >/dev/null && docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo BOT_OK; else echo "BOT_FAIL выполните откат"; fi
  else echo "ГДЕ_ТЕКСТ:"; grep -rnoE ".{0,40}22:00 (по Москве|Moscow time).{0,12}" $W/b/consulembassy --include="*.py" | sed "s#$W/b/##" | cut -c1-170 | head -12; tail -n 2 $W/ea; tail -n 2 $W/eb; echo "BOT_STOP бот и форма не изменены, сайт обновлён"; fi
  echo "ОТКАТ: tar -xzf $BK/pf-site-$TS.tar.gz -C $(dirname $SITE) && tar -xzf $BK/pf-code-$TS.tar.gz -C $OPT && docker tag consul111bot-bot:backup-$TS consul111bot-bot:latest && docker tag consul111bot-intake:backup-$TS consul111bot-intake:latest && cd $OPT && docker compose up -d --force-recreate bot intake"
fi
rm -rf "$W"; echo PF_DONE
