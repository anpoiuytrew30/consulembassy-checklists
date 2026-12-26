# Оферта: маршрутная карта 790 ₽, язык, срок скачивания 24 часа, скидки на второй и третий язык (RU + EN) и цена в навигаторе
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/offer.html /root/backups/offer.html.$TS-of3 && echo OFFER_BACKUP_OK
cp /var/www/consulembassy/offer-en.html /root/backups/offer-en.html.$TS-of3 && echo OFFER_EN_BACKUP_OK
tar -czf /root/backups/navigator-$TS-of3.tar.gz -C /var/www/consulembassy navigator && echo NAV_BACKUP_OK
rm -rf /tmp/of3 && mkdir -p /tmp/of3 && cp /var/www/consulembassy/offer.html /tmp/of3/offer.html
OFFER=/tmp/of3/offer.html python3 /root/cl/service/patch_offer3.py | tee /tmp/of3/log
if grep -q "OFFER3_OK\|ALREADY_PATCHED" /tmp/of3/log; then
  cp /tmp/of3/offer.html /var/www/consulembassy/offer.html && echo RU_INSTALL_OK
  OUT=/var/www/consulembassy python3 /root/cl/site/build_offer_en.py
  OUT=/var/www/consulembassy python3 /root/cl/site/build_navigator.py | tail -1
  grep -c "790" /var/www/consulembassy/offer.html /var/www/consulembassy/offer-en.html
  echo INSTALL_OK
else
  echo "НЕ ИЗМЕНЕНО: $(cat /tmp/of3/log)"
fi
echo "Откат: cp /root/backups/offer.html.$TS-of3 /var/www/consulembassy/offer.html; cp /root/backups/offer-en.html.$TS-of3 /var/www/consulembassy/offer-en.html; tar -xzf /root/backups/navigator-$TS-of3.tar.gz -C /var/www/consulembassy"
