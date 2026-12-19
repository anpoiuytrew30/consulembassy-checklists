#!/bin/bash
# Анкета: разбивка длинных вопросов без значков (19.12.2026)
W=/var/www/consulembassy; TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups /tmp/ax
tar -czf /root/backups/anketa-js-$TS.tar.gz -C $W anketa.js && echo BACKUP_OK
cp $W/anketa.js /tmp/ax/anketa3.js
python3 /root/cl/service/anketa_fix_js2.py /tmp/ax/anketa3.js
if grep -q plainSplit /tmp/ax/anketa3.js && grep -q promptNode /tmp/ax/anketa3.js && grep -q 'go=site' /tmp/ax/anketa3.js; then
  cp /tmp/ax/anketa3.js $W/anketa.js
  sed -i 's/anketa.js?v=ax2/anketa.js?v=ax3/' $W/anketa.html && echo INSTALL_OK
else echo INSTALL_SKIPPED; fi
echo "anketa.js $(curl -s -o /dev/null -w '%{http_code}' https://consulembassy.ru/anketa.js) plainSplit=$(curl -s https://consulembassy.ru/anketa.js | grep -c plainSplit) ver=$(grep -c 'anketa.js?v=ax3' $W/anketa.html)"
echo "ОТКАТ: tar -xzf /root/backups/anketa-js-$TS.tar.gz -C $W && sed -i 's/anketa.js?v=ax3/anketa.js?v=ax2/' $W/anketa.html"
