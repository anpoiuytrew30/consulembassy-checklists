# Каталог чек-листов: добавлены «Приглашение» (priglashenie) и «Консульский учёт» (konsulskiy-uchet), RU/EN/AR
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
S=/var/www/consulembassy
tar -czf /root/backups/site-cl-$TS.tar.gz -C $S checklists r proverka navigator sitemap.xml && echo BAK_OK
python3 /root/cl/site/build_site.py
python3 /root/cl/site/build_proverka.py
python3 /root/cl/site/build_navigator.py
python3 /root/cl/site/install_extras.py
for l in "" en/ ar/; do
  for s in priglashenie konsulskiy-uchet; do
    test -f $S/checklists/${l}$s/index.html && echo "FILE_OK checklists/${l}$s" || echo "НЕТ checklists/${l}$s"
    test -f $S/r/${l}$s/index.html && echo "FILE_OK r/${l}$s" || echo "НЕТ r/${l}$s"
  done
done
for f in priglashenie konsulskiy-uchet; do for l in ru en ar; do test -f $S/checklists/pdf/$f.$l.pdf && echo "PDF_OK $f.$l" || echo "НЕТ PDF $f.$l"; done; done
echo "sitemap: $(grep -c 'priglashenie\|konsulskiy-uchet' $S/sitemap.xml) строк"
echo "INSTALL_OK"
echo "Откат: tar -xzf /root/backups/site-cl-$TS.tar.gz -C $S"
