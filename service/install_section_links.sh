#!/bin/bash
# 26.12.2026: разделы «Визы» и «Загранпаспорт» на главной открывают свои страницы. Меняются только 3 файла главной.
export PYTHONIOENCODING=utf-8 LC_ALL=C.UTF-8
R=${PKG_ROOT:-/root/cl}; SITE=${SITE_ROOT:-/var/www/consulembassy}; BK=${BK_DIR:-/root/backups}; W=${WORK_DIR:-/root/sec-work}; TS=$(date +%Y%m%d-%H%M%S)
rm -rf "$W"; mkdir -p "$W" "$BK"; clear 2>/dev/null
if tar -czf $BK/sec-$TS.tar.gz -C $SITE index.html en/index.html ar/index.html visa/index.html en/visa/index.html ar/visa/index.html zagranpasport/index.html && tar -xzf $BK/sec-$TS.tar.gz -C $W && cmp -s $W/index.html $SITE/index.html; then
  if python3 -I $R/service/patch_section_links.py $W | tee $W/log | tail -n 5 && grep -q '^SEC_OK' $W/log; then
    for f in index.html en/index.html ar/index.html; do cat $W/$f > $SITE/$f; done
    cmp -s $W/index.html $SITE/index.html && cmp -s $W/en/index.html $SITE/en/index.html && cmp -s $W/ar/index.html $SITE/ar/index.html && echo "SECTIONS_INSTALL_OK" || echo "SECTIONS_FAIL выполните откат"
    echo "ОТКАТ: tar -xzf $BK/sec-$TS.tar.gz -C $SITE"
  else echo "SECTIONS_STOP сайт не изменён"; fi
else echo "SECTIONS_STOP копия не создана, сайт не изменён"; fi
rm -rf "$W"
