# Оферта: электронная доверенность подаётся исполнителем (уточнение раздела 4 и цен)
TS=$(date +%Y%m%d-%H%M)
cp /var/www/consulembassy/offer.html /root/backups/offer.html.$TS-of2 && echo OFFER_BACKUP_OK
rm -rf /tmp/of2 && mkdir -p /tmp/of2 && cp /var/www/consulembassy/offer.html /tmp/of2/offer.html
OFFER=/tmp/of2/offer.html python3 /root/cl/service/patch_offer2.py | tee /tmp/of2/log
if grep -q OFFER2_OK /tmp/of2/log; then
  cp /tmp/of2/offer.html /var/www/consulembassy/offer.html && echo INSTALL_OK
  grep -n "Исключение — услуга" /var/www/consulembassy/offer.html | cut -c1-120
else
  echo "НЕ ИЗМЕНЕНО: $(cat /tmp/of2/log)"
fi
echo "Откат: cp /root/backups/offer.html.$TS-of2 /var/www/consulembassy/offer.html"
