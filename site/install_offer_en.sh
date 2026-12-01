# Английская оферта /offer-en.html + ссылки на неё с английских страниц
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/sitemap.xml /root/backups/sitemap.xml.$TS-oe && echo BAK_OK
tar -czf /root/backups/checklists-proverka-$TS-oe.tar.gz -C /var/www/consulembassy checklists proverka r && echo SITE_BAK_OK
python3 /root/cl/site/build_offer_en.py
python3 /root/cl/site/build_site.py | tail -1
python3 /root/cl/site/build_proverka.py
test -f /var/www/consulembassy/offer-en.html && echo FILE_OK
grep -c 'offer-en.html' /var/www/consulembassy/checklists/en/index.html /var/www/consulembassy/proverka/en/index.html
echo "Откат: rm /var/www/consulembassy/offer-en.html; tar -xzf /root/backups/checklists-proverka-$TS-oe.tar.gz -C /var/www/consulembassy; cp /root/backups/sitemap.xml.$TS-oe /var/www/consulembassy/sitemap.xml"
