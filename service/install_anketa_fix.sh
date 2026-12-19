#!/bin/bash
# Анкета: заголовок по смыслу, разбивка длинных вопросов, без абзаца про сервер (19.12.2026)
W=/var/www/consulembassy; S=/root/cl/service
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups /tmp/ax
tar -czf /root/backups/anketa-fix-$TS.tar.gz -C $W anketa.html anketa.js anketa-new.css && echo BACKUP_OK
cp $W/anketa.js /tmp/ax/anketa2.js
python3 $S/anketa_fix_js.py /tmp/ax/anketa2.js
if grep -q promptNode /tmp/ax/anketa2.js && grep -q 'go=site' /tmp/ax/anketa2.js && [ -s $S/anketa_new/anketa.html ]; then
  cp /tmp/ax/anketa2.js $W/anketa.js; cp $S/anketa_new/anketa.html $W/anketa.html; cp $S/anketa_new/anketa-new.css $W/anketa-new.css; echo INSTALL_OK
else echo INSTALL_SKIPPED; fi
for u in anketa.html anketa-new.css anketa.js; do echo "$u $(curl -s -o /dev/null -w '%{http_code}' "https://consulembassy.ru/$u")"; done
echo "promptNode: $(curl -s https://consulembassy.ru/anketa.js | grep -c promptNode)  notice: $(curl -s https://consulembassy.ru/anketa.html | grep -c 'class="notice"')"
echo "ОТКАТ: tar -xzf /root/backups/anketa-fix-$TS.tar.gz -C $W"
