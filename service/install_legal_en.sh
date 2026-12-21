#!/bin/bash
# Английские версии соглашения, политики, возврата + переключатель RU/EN и автопереход для EN/AR (21.12.2026)
W=/var/www/consulembassy; TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cd $W && tar -czf /root/backups/legal-en-$TS.tar.gz $(ls offer.html terms.html privacy.html refund.html offer-en.html terms-en.html privacy-en.html refund-en.html sitemap.xml 2>/dev/null) && echo BACKUP_OK
ls /root/backups/legal-old/ 2>/dev/null | tr '\n' ' '; echo
cp /root/cl/service/legal-new.css $W/legal-new.css
python3 /root/cl/service/legal_new.py
python3 - <<'PY'
import re, datetime
p = '/var/www/consulembassy/sitemap.xml'
try:
    s = open(p, encoding='utf-8').read()
    add = ''
    for n in ('terms-en', 'privacy-en', 'refund-en'):
        loc = 'https://consulembassy.ru/%s.html' % n
        if '<loc>%s</loc>' % loc not in s:
            add += '  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (loc, datetime.date.today().isoformat())
    if add:
        open(p, 'w', encoding='utf-8').write(s.replace('</urlset>', add + '</urlset>'))
    print('SITEMAP_OK', bool(add))
except Exception as e:
    print('SITEMAP_SKIP', e)
PY
for u in offer terms privacy refund offer-en terms-en privacy-en refund-en; do echo "$u http=$(curl -s -o /dev/null -w '%{http_code}' "https://consulembassy.ru/$u.html") marker=$(grep -c 'legal-new-v1' $W/$u.html) redirect=$(grep -c 'location.replace' $W/$u.html) sections=$(grep -c '<section' $W/$u.html)"; done
echo INSTALL_OK
echo "ОТКАТ: cd $W && rm -f terms-en.html privacy-en.html refund-en.html && tar -xzf /root/backups/legal-en-$TS.tar.gz -C $W"
