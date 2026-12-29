#!/bin/bash
# Паспортные карты взрослого и 14-17 (RU/EN/AR): правка о 5-летнем паспорте (29.12.2026). Меняются только PDF. Без set -e и exit.
R=${SRC:-/root/cl}; D=${DEST:-/opt/consul111bot/data/cards/files}; TS=$(date +%Y%m%d-%H%M%S); B=${BK:-/root/backups}/cards-5let-$TS
F="zagranpasport-vzroslyj zagranpasport-deti-14-18"
mkdir -p "$B" && for s in $F; do cp "$D"/$s.*.pdf "$B"/; done
if [ "$(ls "$B"/*.pdf 2>/dev/null | wc -l)" != "6" ]; then echo "СТОП: копия неполная, ничего не изменено"
else
  echo "BACKUP_OK $B"
  if [ -z "$GH" ] && [ ! -f /root/.gh_read ]; then read -rsp "Вставьте токен GitHub и нажмите Enter (его не будет видно): " GH; echo; export GH; fi
  GH="$GH" DEST="$D" python3 "$R/service/fetch_cards_files.py" | tail -n 8
  for s in $F; do chmod a+r "$D"/$s.*.pdf; done
  N=$(cd "$D" && grep -E '^zagranpasport-(vzroslyj|deti-14-18)' "$R/service/cards_files.tsv" | awk -F'\t' '{print $2"  "$1}' | md5sum -c 2>/dev/null | grep -c ': OK')
  if [ "$N" = "6" ]; then echo "CARDS_5LET_OK"; else echo "CARDS_5LET_INCOMPLETE обновлено $N из 6"; fi
  echo "ОТКАТ: cp $B/*.pdf $D/"
  unset GH
fi
