# Страница услуги «Проверка Вашей ситуации»: /proverka/ (RU), /proverka/en/, /proverka/ar/
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cp /var/www/consulembassy/sitemap.xml /root/backups/sitemap.xml.$TS-pv && echo BAK_OK
python3 /root/cl/site/build_proverka.py
for u in proverka/ proverka/en/ proverka/ar/; do
  test -f /var/www/consulembassy/$u/index.html && echo "FILE_OK $u" || echo "НЕТ ФАЙЛА $u"
done
grep -c "proverka" /var/www/consulembassy/sitemap.xml
echo "Откат: rm -rf /var/www/consulembassy/proverka; cp /root/backups/sitemap.xml.$TS-pv /var/www/consulembassy/sitemap.xml"
