#!/bin/bash
# Паспортные карты (до 14 и 14-17, RU/EN/AR) с новым пунктом о фото. Меняются только PDF. Без set -e и exit.
R=${SRC:-/root/cl}; D=${DEST:-/opt/consul111bot/data/cards/files}; TS=$(date +%Y%m%d-%H%M%S); B=${BK:-/root/backups}/cards-foto-$TS
mkdir -p "$B" && cp "$D"/zagranpasport-deti-*.pdf "$B"/ && echo "BACKUP_OK $B" || echo "BACKUP_FAIL"
if [ "$(ls "$B"/*.pdf 2>/dev/null | wc -l)" != "6" ]; then echo "СТОП: копия неполная, ничего не изменено"
else
  if [ -z "$GH" ] && [ ! -f /root/.gh_read ]; then read -rsp "Вставьте токен GitHub и нажмите Enter (его не будет видно): " GH; echo; export GH; fi
  GH="$GH" DEST="$D" python3 "$R/service/fetch_cards_files.py"
  chmod a+r "$D"/zagranpasport-deti-*.pdf
  N=$(cd "$D" && grep '^zagranpasport-deti' "$R/service/cards_files.tsv" | awk -F'\t' '{print $2"  "$1}' | md5sum -c 2>/dev/null | grep -c ': OK')
  if [ "$N" = "6" ]; then echo "CARDS_FOTO_OK"; else echo "CARDS_FOTO_INCOMPLETE обновлено $N из 6"; fi
  echo "ОТКАТ: cp $B/*.pdf $D/"
  unset GH
fi
