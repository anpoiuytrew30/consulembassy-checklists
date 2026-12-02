# Блок «Бесплатный чек-лист по этой теме» в статьях блога (RU, EN, AR)
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
tar -czf /root/backups/blog-cl-$TS.tar.gz -C /var/www/consulembassy blog && echo BAK_OK
python3 /root/cl/site/patch_blog_checklists.py
echo "в статьях блока: $(grep -rl 'article__checklist' /var/www/consulembassy/blog | wc -l)"
echo "INSTALL_OK"
echo "Откат: tar -xzf /root/backups/blog-cl-$TS.tar.gz -C /var/www/consulembassy"
