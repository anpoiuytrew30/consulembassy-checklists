#!/bin/bash
# Каталог бесплатных чек-листов: добавлены 3 чек-листа по загранпаспорту (взрослый, ребёнок до 14, подростки 14–17), RU/EN/AR.
# Платёжный код не меняется. Меняются только страницы /checklists/ и карта сайта; страницы /r/ маршрутных карт пересобираются теми же генераторами.
R=/root/cl
S=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
echo "TS=$TS"
MISS=0
for X in vzroslyj deti-do14 deti-14-18; do for L in ru en ar; do [ -f $R/pdf/zagranpasport-$X.$L.pdf ] || { echo "НЕТ pdf zagranpasport-$X.$L"; MISS=$((MISS+1)); }; done; done
echo "MISS=$MISS"
if [ "$MISS" != "0" ]; then echo "СТОП: не хватает PDF. Ничего не изменено."; else
  tar -czf /root/backups/site-chpass-$TS.tar.gz -C $S checklists r sitemap.xml && echo BAK_OK
  rm -rf /tmp/chp && mkdir -p /tmp/chp
  cp -r $S/sitemap.xml /tmp/chp/sitemap.xml
  OUT=/tmp/chp python3 $R/site/build_site.py | tail -1
  OUT=/tmp/chp python3 $R/site/build_cards.py | tail -1
  OK=1
  for L in "" en/ ar/; do for X in vzroslyj deti-do14 deti-14-18; do
    test -f /tmp/chp/checklists/${L}zagranpasport-$X/index.html || { echo "НЕТ checklists/${L}zagranpasport-$X"; OK=0; }
    grep -q "<title>.*Консул-бот\|<title>.*Konsul-Bot\|<title>.*Consul-Bot" /tmp/chp/r/${L}zagranpasport-$X/index.html 2>/dev/null && [ $(wc -c < /tmp/chp/r/${L}zagranpasport-$X/index.html) -gt 5000 ] || { echo "карта r/${L}zagranpasport-$X не на месте"; OK=0; }
  done; done
  grep -c 'cl-item' /tmp/chp/checklists/index.html
  if [ "$OK" = "1" ]; then echo CHECK_OK; else echo CHECK_FAIL; fi
  if [ "$OK" = "1" ]; then
    python3 $R/site/build_site.py | tail -1
    python3 $R/site/build_cards.py | tail -1
    python3 $R/site/install_extras.py | tail -2
    for L in "" en/ ar/; do for X in vzroslyj deti-do14 deti-14-18; do
      echo "$L$X: checklist $(curl -s -o /dev/null -w '%{http_code}' -k -H 'Host: consulembassy.ru' https://127.0.0.1/checklists/${L}zagranpasport-$X/) card $(curl -s -o /dev/null -w '%{http_code}' -k -H 'Host: consulembassy.ru' https://127.0.0.1/r/${L}zagranpasport-$X/)"
    done; done
    for L in ru en ar; do for X in vzroslyj deti-do14 deti-14-18; do echo "pdf $X.$L $(curl -s -o /dev/null -w '%{http_code}' -k -H 'Host: consulembassy.ru' https://127.0.0.1/checklists/pdf/zagranpasport-$X.$L.pdf)"; done; done
    echo INSTALL_OK
    echo "Откат: tar -xzf /root/backups/site-chpass-$TS.tar.gz -C $S"
  else echo "СТОП: проверка не прошла, сайт не изменён."; fi
fi
