#!/bin/bash
# Только чтение: нет ли на сайте страниц старого вида или без счётчика Метрики. Без set -e и exit.
W=${1:-/var/www/consulembassy}; D=""
for d in checklists r cards proverka-pasporta status-pasporta zagranpasport navigator; do [ -d "$W/$d" ] && D="$D $W/$d"; done
if [ -z "$D" ]; then echo "NEWLOOK_FAIL не найдены разделы сайта в $W"
else
  OLD=$(grep -rl --include='*.html' '/styles\.css' $D | head -20)
  NOM=$(grep -rL --include='*.html' -E '113812211|http-equiv="refresh"' $D | head -20)
  if [ -z "$OLD$NOM" ]; then echo "NEWLOOK_OK"; else
    [ -n "$OLD" ] && echo "СТАРЫЙ ВИД:" && echo "$OLD"
    [ -n "$NOM" ] && echo "БЕЗ МЕТРИКИ:" && echo "$NOM"
    echo "NEWLOOK_FAIL"
  fi
fi
