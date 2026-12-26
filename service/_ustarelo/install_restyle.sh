#!/bin/bash
# Возвращает новое оформление страницам чек-листов и маршрутных карт, паспортные ссылки ведут в паспортный раздел.
# Платёжный код, цены, PDF и бот не меняются. Без set -e и exit (серийная консоль). Повторный запуск безопасен.
# Откат: bash /root/rollback_restyle.sh
WEB=${WEB:-/var/www/consulembassy}
SRC=${SRC:-/root/cl}
BK=${BK:-/root/backups}
ROLL=${ROLL:-/root/rollback_restyle.sh}
NEW=$SRC/preview/newlive
TS=$(date +%Y%m%d-%H%M%S)
mkdir -p "$BK"
if [ ! -f "$NEW/checklists/index.html" ] || [ ! -f "$NEW/r/cards/index.html" ] || [ ! -f "$WEB/index.html" ]; then
  echo "ERROR_NO_FILES ничего не изменено"
else
  LIST=""
  for f in checklists r cards index.html en/index.html ar/index.html zagranpasport/index.html; do
    [ -e "$WEB/$f" ] && LIST="$LIST $f"
  done
  if tar -czf "$BK/restyle-$TS.tar.gz" -C "$WEB" --exclude=checklists/pdf $LIST; then
    echo "BACKUP_OK $BK/restyle-$TS.tar.gz"
    # откат всегда ведёт к состоянию до ПЕРВОГО запуска
    [ -f "$ROLL" ] || printf '#!/bin/bash\ntar -xzf %s -C %s && echo ROLLBACK_OK\n' "$BK/restyle-$TS.tar.gz" "$WEB" > "$ROLL"
    N=0
    for f in $(cd "$NEW" && find checklists r cards -name index.html); do
      mkdir -p "$WEB/$(dirname "$f")"
      cp -f "$NEW/$f" "$WEB/$f" && N=$((N+1)) || echo "COPY_ERR $f"
    done
    echo "PAGES_COPIED $N"
    # недостающие картинки и стили (существующие не трогаем)
    for a in $(cd "$NEW" && grep -rhoE '/assets/[A-Za-z0-9_./-]+\.(jpg|png|svg|webp|css|js)' checklists r cards | sort -u); do
      [ -f "$WEB$a" ] || { mkdir -p "$WEB$(dirname "$a")"; cp "$NEW$a" "$WEB$a" && echo "ASSET_ADDED $a" || echo "ASSET_MISSING $a"; }
    done
    # версии стилей и скриптов берём те, что стоят на живом сайте
    for n in site.js pages.css; do
      V=$(cat "$WEB/navigator/index.html" "$WEB/index.html" 2>/dev/null | grep -o "$n?v=[0-9a-z]*" | head -1)
      [ -n "$V" ] && for f in $(cd "$NEW" && find checklists r cards -name index.html); do sed -i "s/$n?v=[0-9a-z]*/$V/g" "$WEB/$f"; done
      echo "VERSION $V"
    done
    python3 -I "$SRC/service/patch_passport_links.py" "$WEB" || echo "APPLY_ERR"
    chmod -R a+rX "$WEB/checklists" "$WEB/r" "$WEB/cards" "$WEB/assets"
    for u in /checklists/ /checklists/en/ /checklists/ar/ /r/cards/ /r/en/cards/ /r/ar/cards/ /r/zagranpasport-vzroslyj/ /r/viza-rodstvenniku/ /checklists/zagranpasport-deti-do14/ /checklists/pdf/zagranpasport-vzroslyj.ru.pdf; do
      echo "$u -> $(curl -s -k -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u)"
    done
    echo "OLD_LOOK_LEFT: $(grep -rl '/styles.css' "$WEB/checklists" "$WEB/r" "$WEB/cards" | wc -l)"
    echo "INSTALL_DONE  откат: bash $ROLL"
  else
    echo "ERROR_BACKUP ничего не изменено"
  fi
fi
