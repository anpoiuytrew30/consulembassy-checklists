#!/bin/bash
# Оферта, соглашение, политика, возврат в новом оформлении (19.12.2026)
W=/var/www/consulembassy; TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
cd $W && tar -czf /root/backups/legal-$TS.tar.gz $(ls offer.html terms.html privacy.html refund.html offer-en.html 2>/dev/null) && echo BACKUP_OK
cp /root/cl/service/legal-new.css $W/legal-new.css
python3 /root/cl/service/legal_new.py
for u in offer.html terms.html privacy.html refund.html offer-en.html legal-new.css; do echo "$u $(curl -s -o /dev/null -w '%{http_code}' "https://consulembassy.ru/$u")"; done
for u in offer terms privacy refund offer-en; do echo "$u marker=$(grep -c 'legal-new-v1' $W/$u.html) sections=$(grep -c '<section' $W/$u.html) was=$(grep -c '<section' /root/backups/legal-old/$u.html)"; done
echo "ОТКАТ: tar -xzf /root/backups/legal-$TS.tar.gz -C $W"
