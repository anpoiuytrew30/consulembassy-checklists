#!/bin/bash
# Каталоги /checklists/ и /r/cards/: вся строка нажимается (CSS-расширение ссылки). Меняются только страницы, сгенерированные build_site/build_cards.
R=/root/cl
WEBROOT=/var/www/consulembassy
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/site-catalog-click-$TS.tar.gz -C /var/www consulembassy && echo BACKUP_OK
rm -rf /tmp/clk && mkdir -p /tmp/clk/out
OUT=/tmp/clk/out python3 $R/site/build_site.py | tail -1
OUT=/tmp/clk/out python3 $R/site/build_cards.py | tail -1
OUT=/tmp/clk/out python3 $R/site/build_proverka.py | tail -1
OUT=/tmp/clk/out python3 $R/site/build_navigator.py | tail -1
# сверка: чем новые страницы отличаются от живых (должны отличаться только строками со стилем cl-)
N_DIFF=0; N_BAD=0
for f in $(cd /tmp/clk/out && find . -name '*.html' | sort); do
  if [ -f "$WEBROOT/$f" ]; then
    if ! cmp -s "/tmp/clk/out/$f" "$WEBROOT/$f"; then
      N_DIFF=$((N_DIFF+1))
      OTHER=$(diff "$WEBROOT/$f" "/tmp/clk/out/$f" | grep '^[<>]' | grep -v 'cl-item\|cl-name\|cl-badges' | wc -l)
      if [ "$OTHER" != "0" ]; then N_BAD=$((N_BAD+1)); echo "ДРУГИЕ ОТЛИЧИЯ: $f ($OTHER строк)"; fi
    fi
  fi
done
echo "ОТЛИЧАЕТСЯ СТРАНИЦ: $N_DIFF, С ЛИШНИМИ ОТЛИЧИЯМИ: $N_BAD"
if [ "$N_BAD" = "0" ] && grep -q "cl-name::after" /tmp/clk/out/checklists/index.html && grep -q "cl-name::after" /tmp/clk/out/r/cards/index.html; then
  echo CHECK_OK
  for f in $(cd /tmp/clk/out && find . -name '*.html' | sort); do
    if [ -f "$WEBROOT/$f" ] && ! cmp -s "/tmp/clk/out/$f" "$WEBROOT/$f"; then cp "/tmp/clk/out/$f" "$WEBROOT/$f"; fi
  done
  echo COPY_OK
  for u in /checklists/ /r/cards/ /checklists/en/ /r/en/cards/ /; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
  echo "ЕСТЬ НОВЫЙ СТИЛЬ: $(curl -sk -H 'Host: consulembassy.ru' https://127.0.0.1/r/cards/ | grep -c 'cl-name::after')"
  echo INSTALL_OK
  echo "Откат: tar -xzf /root/backups/site-catalog-click-$TS.tar.gz -C /var/www"
else
  echo "НЕ УСТАНОВЛЕНО, ничего не изменено"
fi
