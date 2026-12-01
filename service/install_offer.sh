# Оферта: цифровые материалы, срочный тариф, новые цены
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/offer.html /root/backups/offer.html.$TS-of && echo OFFER_BACKUP_OK
rm -rf /tmp/of && mkdir -p /tmp/of && cp /var/www/consulembassy/offer.html /tmp/of/offer.html
OFFER=/tmp/of/offer.html python3 /root/cl/service/patch_offer.py | tee /tmp/of/log
if grep -q OFFER_OK /tmp/of/log; then
  cp /tmp/of/offer.html /var/www/consulembassy/offer.html && echo INSTALL_OK
  grep -c 'id="s16"' /var/www/consulembassy/offer.html
  grep -n "Редакция от" /var/www/consulembassy/offer.html
else
  echo "НЕ ИЗМЕНЕНО: $(cat /tmp/of/log)"
fi
echo "Откат: cp /root/backups/offer.html.$TS-of /var/www/consulembassy/offer.html"
