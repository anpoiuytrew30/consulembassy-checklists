#!/bin/bash
# Выкладка страницы «Загранпаспорт» и навигатора, живые ссылки на главной. Без set -e и exit (серийная консоль).
# Повторный запуск безопасен. Откат: bash /root/rollback_passport_live.sh
WEB=${WEB:-/var/www/consulembassy}
SRC=${SRC:-/root/cl}
BK=${BK:-/root/backups}
ROLL=${ROLL:-/root/rollback_passport_live.sh}
NEW=$SRC/preview/newlive
TS=$(date +%Y%m%d-%H%M%S)
mkdir -p "$BK"
if [ ! -f "$NEW/zagranpasport/index.html" ] || [ ! -f "$WEB/index.html" ]; then
  echo "ERROR_NO_FILES ничего не изменено"
else
  LIST=""
  for f in index.html en/index.html ar/index.html visa/index.html zagranpasport/index.html navigator/zagranpasport/index.html assets/img/passport-10-cut.png assets/img/passport-5-cut.png assets/img/passport-card-fan.png assets/img/passport-compare.jpg assets/img/passport-consul.jpg assets/img/82fa593bc8850922eb131097ce2a0160.jpg assets/img/baa8be0306076d689db024ea1250786f.jpg; do
    [ -f "$WEB/$f" ] && LIST="$LIST $f"
  done
  if tar -czf "$BK/passport-live-$TS.tar.gz" -C "$WEB" $LIST; then
    echo "BACKUP_OK $BK/passport-live-$TS.tar.gz"
    # откат: вернуть прежние файлы; новые страницы убрать (только если их не было)
    {
      echo '#!/bin/bash'
      [ -f "$WEB/zagranpasport/index.html" ] || echo "rm -f '$WEB/zagranpasport/index.html'"
      [ -f "$WEB/navigator/zagranpasport/index.html" ] || echo "rm -f '$WEB/navigator/zagranpasport/index.html'"
      echo "tar -xzf '$BK/passport-live-$TS.tar.gz' -C '$WEB' && echo ROLLBACK_OK"
    } > "$ROLL"
    mkdir -p "$WEB/zagranpasport" "$WEB/navigator/zagranpasport" "$WEB/assets/img"
    for f in passport-10-cut.png passport-5-cut.png passport-card-fan.png passport-compare.jpg passport-consul.jpg; do
      cp -f "$NEW/assets/img/$f" "$WEB/assets/img/$f" || echo "COPY_ERR $f"
    done
    for f in 82fa593bc8850922eb131097ce2a0160.jpg baa8be0306076d689db024ea1250786f.jpg; do
      [ -f "$WEB/assets/img/$f" ] || cp "$NEW/assets/img/$f" "$WEB/assets/img/$f" || echo "COPY_ERR $f"
    done
    cp -f "$NEW/zagranpasport/index.html" "$WEB/zagranpasport/index.html" && echo "PAGE_OK"
    cp -f "$NEW/navigator/zagranpasport/index.html" "$WEB/navigator/zagranpasport/index.html" && echo "NAVIGATOR_OK"
    # версии стилей и скриптов берём те, что стоят на живой главной и живом навигаторе виз
    for n in site.css site.js pages.css; do
      V=$(cat "$WEB/index.html" "$WEB/navigator/index.html" 2>/dev/null | grep -o "$n?v=[0-9a-z]*" | head -1)
      [ -n "$V" ] && sed -i "s/$n?v=[0-9a-z]*/$V/g" "$WEB/zagranpasport/index.html" "$WEB/navigator/zagranpasport/index.html"
    done
    python3 -I "$SRC/service/patch_passport_live.py" "$WEB" --metrika || echo "APPLY_ERR"
    chmod -R a+rX "$WEB/zagranpasport" "$WEB/navigator" "$WEB/assets/img"
    for u in / /en/ /ar/ /visa/ /zagranpasport/ /navigator/zagranpasport/ /checklists/ /r/cards/ /r/zagranpasport-deti-do14/ /r/zagranpasport-deti-14-18/ /r/zagranpasport-vzroslyj/ /assets/img/passport-consul.jpg; do
      echo "$u -> $(curl -s -k -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u)"
    done
    echo "WAIT_LINKS_ON_HOME: $(grep -o 'start=wait_passport' "$WEB/index.html" | wc -l)"
    echo "INSTALL_DONE  откат: bash $ROLL"
  else
    echo "ERROR_BACKUP ничего не изменено"
  fi
fi
