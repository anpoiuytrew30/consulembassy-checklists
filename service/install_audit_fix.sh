#!/bin/bash
# Пакет правок по аудиту 26.12.2026. Код оплаты и бота не трогает. Бэкап, проверка на копии, откат.
export PYTHONIOENCODING=utf-8 LC_ALL=C.UTF-8
R=${PKG_ROOT:-/root/cl}; SITE=${SITE_ROOT:-/var/www/consulembassy}; NP=${NP_DIR:-/root/posts/np}; BK=${BK_DIR:-/root/backups}; N=$R/preview/newlive
TS=$(date +%Y%m%d-%H%M%S); W=${WORK_DIR:-/root/af-work}; C=$W/site; OK=1; mkdir -p $BK; rm -rf "$W"; mkdir -p "$C"
DIRS="checklists r cards proverka-pasporta status-pasporta"
echo "AF_START $TS"
[ -f "$SITE/index.html" ] && [ -f "$R/service/audit_fix.py" ] || { echo "AF_STOP нет сайта или пакета"; OK=0; }
if [ $OK = 1 ]; then
  FREE=$(df -Pm "$BK" | tail -1 | awk '{print $4}'); FT=$(df -Pm /tmp | tail -1 | awk '{print $4}')
  echo "МЕСТО свободно_МБ диск=$FREE tmp=$FT бэкапы=$(du -sm $BK | cut -f1)"
  if [ "$FREE" -lt ${NEED_MB:-600} ]; then echo "AF_STOP мало места на диске, ничего не изменено. Самое большое:"; du -sm $BK/* 2>/dev/null | sort -rn | head -8; df -h / | tail -1; OK=0; fi
fi
if [ $OK = 1 ]; then
  tar -czf $BK/audit-$TS.tar.gz --exclude="*.mp4" --exclude="*.tar.gz" --exclude="$(basename $SITE)/new" --exclude="$(basename $SITE)/new-home" -C "$(dirname $SITE)" "$(basename $SITE)" && tar -czf $BK/audit-np-$TS.tar.gz -C "$(dirname $NP)" "$(basename $NP)" && echo "BACKUP_OK $BK/audit-$TS.tar.gz $(du -h $BK/audit-$TS.tar.gz | cut -f1)" || { echo "BACKUP_FAIL"; OK=0; }
fi
put() { # $1 = куда
  for d in $DIRS; do mkdir -p $1/$d && cp -r $N/$d/. $1/$d/; done
  mkdir -p $1/assets/img && cp $N/assets/img/*zagranpasport* $N/assets/img/og-default.jpg $1/assets/img/
  python3 -I $R/service/patch_passport_links.py $1
  python3 -I $R/service/audit_fix.py $1
}
if [ $OK = 1 ]; then
  if tar -xzf $BK/audit-$TS.tar.gz -C $C --strip-components=1 && cmp -s $C/index.html $SITE/index.html; then echo "COPY_OK"; else echo "AF_STOP копия не распаковалась (место?), сайт не изменён"; OK=0; fi
fi
if [ $OK = 1 ]; then
  put $C > $C.log 2>&1; tail -25 $C.log
  B=$(for d in $DIRS; do find $C/$d -name '*.html'; done | xargs grep -LE '113812211|http-equiv="refresh"' | wc -l)
  M=$(grep -rlE 'Методическ(ого|ое) пособи|Methodological Manual|الدليل المنهجي' $C/blog --include='*.html' | wc -l)
  L=$(python3 - $C $SITE <<'P'
import os,re,sys
w=sys.argv[1]; bad=set()
for dp,ds,fs in os.walk(w):
    ds[:]=[d for d in ds if d not in('new','new-home')]
    for f in fs:
        if not f.endswith('.html'): continue
        s=open(os.path.join(dp,f),encoding='utf-8',errors='replace').read()
        for u in re.findall(r'(?:href|src)="(/(?:checklists|r|cards|proverka-pasporta|status-pasporta|assets)/[^"#?]*)',s):
            if not any(os.path.isfile(b+u) or os.path.isfile(os.path.join(b+u,'index.html')) for b in (w,sys.argv[2])): bad.add(u)
print(len(bad)); [print('BAD_LINK',b,file=sys.stderr) for b in sorted(bad)[:10]]
P
)
  X=$(grep -cE "Traceback|No space|cannot|Cannot" $C.log); Z=$(find $C -name "*.html" -size 0 | wc -l)
  echo "CHECK без_Метрики=$B пособие=$M битых_ссылок=$L ошибок=$X пустых=$Z"
  if grep -q '^AUDIT_FIX_' $C.log && [ "$B" = 0 ] && [ "$M" = 0 ] && [ "$L" = 0 ] && [ "$X" = 0 ] && [ "$Z" = 0 ] && grep -q "^AUDIT_FIX_OK" $C.log; then echo "CHECK_OK"; else echo "CHECK_FAIL сайт не изменён"; OK=0; fi
fi
if [ $OK = 1 ]; then
  put $SITE > $C.live.log 2>&1
  for f in newpost.py run_np.sh audit_fix.py; do cp $R/service/posts/np/$f $NP/$f; done
  cp $R/service/posts/np/src/pasport510.*.md $NP/src/; chmod +x $NP/run_np.sh
  chmod -R a+rX $SITE/checklists $SITE/r $SITE/cards $SITE/proverka-pasporta $SITE/status-pasporta $SITE/assets $SITE/blog $SITE/sitemap.xml
  [ -f $SITE/blog/publish_post.py ] && chmod 600 $SITE/blog/publish_post.py
  grep -E '^(FIX|MISS|AUDIT_FIX|LINKS_)' $C.live.log
  grep -q 'двух паспортов\|обоих паспортов' $NP/src/pasport510.ru.md && echo "ARTICLE_29_OK"
  crontab -l 2>/dev/null | grep -c run_np.sh | sed 's/^/CRON_STATEY /'
  grep -q '^AUDIT_FIX_OK' $C.live.log && ! grep -qE 'Traceback|No space' $C.live.log && echo "INSTALL_OK" || echo "INSTALL_FAIL выполните откат"
  echo "ОТКАТ: tar -xzf $BK/audit-$TS.tar.gz -C $(dirname $SITE) && tar -xzf $BK/audit-np-$TS.tar.gz -C $(dirname $NP)"
fi
rm -rf "$W"; echo "AF_DONE"
