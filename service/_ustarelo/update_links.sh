#!/bin/bash
# Кликабельные ссылки в PDF: чек-листы (из репозитория) и маршрутные карты (правка на месте). Бэкап, проверка, откат ниже.
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups
tar -czf /root/backups/checklists-pdf-$TS.tar.gz -C /var/www/consulembassy checklists/pdf && echo BACKUP_CHECKLISTS_OK
tar -czf /root/backups/cards-files-$TS.tar.gz -C /opt/consul111bot/data/cards files && echo BACKUP_CARDS_OK
OUT=/var/www/consulembassy python3 /root/cl/site/build_site.py | tail -1
OUT=/var/www/consulembassy python3 /root/cl/site/build_cards.py | tail -1
python3 -c "import pikepdf" 2>/dev/null || pip install pikepdf --break-system-packages -q 2>&1 | tail -1
python3 -c "import pikepdf" 2>/dev/null || apt-get install -y -q python3-pikepdf 2>&1 | tail -1
python3 /root/cl/service/fix_cards_links.py
python3 - <<'PY'
import glob, pikepdf, logging
logging.disable(logging.CRITICAL)
nl = gh = 0
for f in glob.glob('/var/www/consulembassy/checklists/pdf/*.pdf'):
    for pg in pikepdf.open(f).pages:
        for a in pg.get('/Annots', []):
            if a.get('/Subtype') == '/Link': nl += 1
for f in glob.glob('/opt/consul111bot/data/cards/files/*.pdf'):
    for pg in pikepdf.open(f).pages:
        for a in pg.get('/Annots', []):
            if '/A' in a and '/URI' in a.A and 'github' in str(a.A.URI): gh += 1
print('CHECKLIST_LINKS', nl, 'CARDS_GITHUB_LEFT', gh)
PY
echo "откат: tar -xzf /root/backups/checklists-pdf-$TS.tar.gz -C /var/www/consulembassy; tar -xzf /root/backups/cards-files-$TS.tar.gz -C /opt/consul111bot/data/cards"
echo UPDATE_LINKS_OK
