# Ссылка «Оферта» на главной и в анкете ведёт на английскую оферту при английском интерфейсе
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/index.html /root/backups/index.html.$TS-ol && cp /var/www/consulembassy/anketa.html /root/backups/anketa.html.$TS-ol && echo BAK_OK
cp /root/cl/site/offerlink.js /var/www/consulembassy/offerlink.js && echo JS_OK
rm -rf /tmp/olk && mkdir -p /tmp/olk && cp /var/www/consulembassy/index.html /var/www/consulembassy/anketa.html /tmp/olk/
SITE=/tmp/olk python3 /root/cl/site/patch_offerlink.py | tee /tmp/olk/log
if grep -q OFFERLINK_OK /tmp/olk/log; then
  cp /tmp/olk/index.html /tmp/olk/anketa.html /var/www/consulembassy/ && echo INSTALL_OK
  grep -c offerlink.js /var/www/consulembassy/index.html /var/www/consulembassy/anketa.html
else
  echo "НЕ ИЗМЕНЕНО: $(cat /tmp/olk/log)"
fi
echo "Откат: cp /root/backups/index.html.$TS-ol /var/www/consulembassy/index.html; cp /root/backups/anketa.html.$TS-ol /var/www/consulembassy/anketa.html"
