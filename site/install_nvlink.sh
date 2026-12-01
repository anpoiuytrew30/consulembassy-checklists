# Главная страница: пункт меню «Какая виза нужна?» (RU/EN/AR) и подпись «Чек-листы» по языку
TS=$(date +%Y%m%d-%H%M); mkdir -p /root/backups
S=/var/www/consulembassy
cp $S/index.html /root/backups/index.html.$TS-nvl && echo BAK_OK
cp /root/cl/site/nvlink.js $S/nvlink.js && echo JS_OK
SITE=$S python3 /root/cl/site/patch_nvlink.py
grep -c 'data-nvlink' $S/index.html || true
grep -c 'nvlink.js' $S/index.html || true
echo "Откат: cp /root/backups/index.html.$TS-nvl $S/index.html; rm -f $S/nvlink.js"
