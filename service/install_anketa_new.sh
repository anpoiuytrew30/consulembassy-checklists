#!/bin/bash
# Страница анкеты в новом оформлении (19.12.2026).
W=/var/www/consulembassy
S=/root/cl/service/anketa_new
TS=$(date +%Y%m%d-%H%M)
mkdir -p /root/backups /tmp/ax
echo "TS=$TS"
tar -czf /root/backups/anketa-old-$TS.tar.gz -C $W anketa.html anketa.js && echo BACKUP_OK
cp $W/anketa.js /tmp/ax/anketa.js
python3 - <<'PY'
import re
p='/tmp/ax/anketa.js'
s=open(p,encoding='utf-8').read()
if 'go=site' in s:
    print('JS_ALREADY')
else:
    pat=re.compile(r'if\s*\(requestedFlow\)\s*\{(\s*)renderChannelChoice\(requestedFlow\);')
    m=pat.findall(s)
    if len(m)!=1:
        print('JS_ANCHOR_FAIL',len(m))
    else:
        new='if (requestedFlow && /[?&]go=site(&|$)/.test(window.location.search)) {\\1chooseService(requestedFlow);\\1} else if (requestedFlow) {\\1renderChannelChoice(requestedFlow);'
        s=pat.sub(new,s,count=1)
        open(p,'w',encoding='utf-8').write(s)
        print('JS_PATCH_OK')
PY
grep -c 'go=site' /tmp/ax/anketa.js
if grep -q 'go=site' /tmp/ax/anketa.js && [ -s $S/anketa.html ] && [ -s $S/anketa-new.css ]; then
  cp /tmp/ax/anketa.js $W/anketa.js
  cp $S/anketa.html $W/anketa.html
  cp $S/anketa-new.css $W/anketa-new.css
  echo INSTALL_OK
else
  echo INSTALL_SKIPPED
fi
for u in anketa.html anketa-new.css anketa.js flows.json assets/pages.css assets/site.js "anketa.html?service=other&go=site&lang=ru"; do echo "$u $(curl -s -o /dev/null -w '%{http_code}' "https://consulembassy.ru/$u")"; done
echo "ax-lang-v1: $(curl -s https://consulembassy.ru/anketa.html | grep -c 'ax-lang-v1')"
echo "ОТКАТ: tar -xzf /root/backups/anketa-old-$TS.tar.gz -C $W && rm -f $W/anketa-new.css"
