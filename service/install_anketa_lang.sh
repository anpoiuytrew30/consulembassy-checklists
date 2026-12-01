# Анкета понимает ?lang=ru|en|ar в ссылке (язык из чек-листов)
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/anketa.html /root/backups/anketa.html.$TS-lg && echo BAK_OK
grep -n 'localStorage' /var/www/consulembassy/script.js /var/www/consulembassy/anketa.js | grep -i "language" | cut -c1-150 | head -4
rm -rf /tmp/lg && mkdir -p /tmp/lg && cp /var/www/consulembassy/anketa.html /tmp/lg/anketa.html
ANK=/tmp/lg/anketa.html python3 /root/cl/service/patch_anketa_lang.py | tee /tmp/lg/log
if grep -q LANGPARAM_OK /tmp/lg/log; then
  cp /tmp/lg/anketa.html /var/www/consulembassy/anketa.html && echo INSTALL_OK
  grep -c "ce-lang-param" /var/www/consulembassy/anketa.html
else
  echo "НЕ ИЗМЕНЕНО: $(cat /tmp/lg/log)"
fi
echo "Откат: cp /root/backups/anketa.html.$TS-lg /var/www/consulembassy/anketa.html"
