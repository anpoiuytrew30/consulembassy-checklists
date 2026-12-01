# Оферта (RU, EN) и страница /proverka/: цена в долларах ориентировочная, зависит от курса банка
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/offer.html /root/backups/offer.html.$TS-usd && cp /var/www/consulembassy/offer-en.html /root/backups/offer-en.html.$TS-usd && echo BAK_OK
rm -rf /tmp/usd && mkdir -p /tmp/usd && cp /var/www/consulembassy/offer.html /tmp/usd/offer.html
OFFER=/tmp/usd/offer.html python3 /root/cl/site/patch_offer_usd.py | tee /tmp/usd/log
if grep -q USD_OK /tmp/usd/log; then
  cp /tmp/usd/offer.html /var/www/consulembassy/offer.html && echo OFFER_RU_OK
else
  echo "РУССКАЯ ОФЕРТА НЕ ИЗМЕНЕНА: $(cat /tmp/usd/log)"
fi
python3 /root/cl/site/build_offer_en.py
python3 /root/cl/site/build_proverka.py
grep -c "ориентировочной" /var/www/consulembassy/offer.html
grep -c "approximate" /var/www/consulembassy/offer-en.html /var/www/consulembassy/proverka/en/index.html
echo "Откат: cp /root/backups/offer.html.$TS-usd /var/www/consulembassy/offer.html; cp /root/backups/offer-en.html.$TS-usd /var/www/consulembassy/offer-en.html"
