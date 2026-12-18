#!/bin/bash
# ПЕРЕНОС нового сайта на основной адрес consulembassy.ru (запускать только по слову «ок» Александра).
# Делает: полный бэкап -> копирует новые страницы поверх (ничего не удаляя) -> старые адреса статей блога
# превращает в переходы на новые -> переносит счётчик Метрики -> проверяет ответы. Откат: bash /root/rollback_new_site.sh
WEB=${WEB:-/var/www/consulembassy}
TS=$(date +%Y%m%d-%H%M)
echo "START_SWITCH $TS"
mkdir -p /root/backups
rm -rf /root/cl && mkdir -p /root/cl
curl -sL https://codeload.github.com/anpoiuytrew30/consulembassy-checklists/tar.gz/refs/heads/main -o /root/cl.tgz && tar -xzf /root/cl.tgz -C /root/cl --strip-components=1 && echo "DOWNLOAD_OK"
if [ -f /root/cl/preview/newlive/index.html ]; then
  tar -czf /root/backups/pre-switch-$TS.tar.gz -C "$(dirname $WEB)" "$(basename $WEB)" && echo "BACKUP_OK /root/backups/pre-switch-$TS.tar.gz"
  cp /etc/nginx/sites-available/consulembassy /root/backups/nginx-consulembassy-$TS.conf 2>/dev/null
  # откат одной командой
  printf '#!/bin/bash\necho ROLLBACK_START\ntar -xzf /root/backups/pre-switch-%s.tar.gz -C %s && echo ROLLBACK_FILES_OK\nchmod -R a+rX %s\ncurl -s -o /dev/null -w "HOME %%{http_code}\\n" https://consulembassy.ru/\n' "$TS" "$(dirname $WEB)" "$WEB" > /root/rollback_new_site.sh
  # счётчик Метрики берём со старой главной блога (до замены)
  python3 - "$WEB" <<'PY'
import sys,re
web=sys.argv[1]
t=open(web+'/blog/index.html',encoding='utf-8').read() if __import__('os').path.exists(web+'/blog/index.html') else ''
i=t.find('mc.yandex.ru/metrika/tag.js'); j=t.find('mc.yandex.ru/watch')
if i<0 or j<0:
    print('METRIKA_SNIPPET_NOT_FOUND'); open('/root/metrika_snip.html','w').write('')
else:
    a=t.rfind('<script',0,i); b=t.find('</script>',i)+9; c=t.rfind('<noscript',0,j); d=t.find('</noscript>',j)+11
    open('/root/metrika_snip.html','w',encoding='utf-8').write('\n'+t[a:b]+'\n'+t[c:d]+'\n'); print('METRIKA_SNIPPET_OK')
PY
  # старые адреса статей /blog/<slug>/ -> переходы на новые страницы (до копирования новых файлов)
  python3 - "$WEB" /root/cl/preview/newlive <<'PY'
import os,sys
web,new=sys.argv[1],sys.argv[2]
n=0
for lg in ('ru','en','ar'):
    nd=new+'/blog/'+lg
    if not os.path.isdir(nd): continue
    base=web+'/blog' if lg=='ru' else web+'/blog/'+lg
    for f in os.listdir(nd):
        if not f.endswith('.html') or f=='index.html': continue
        slug=f[:-5]; od=base+'/'+slug
        if os.path.isdir(od) and os.path.exists(od+'/index.html'):
            url='/blog/%s/%s.html'%(lg,slug)
            open(od+'/index.html','w',encoding='utf-8').write('<!doctype html><html><head><meta charset="utf-8"><title>Переход</title><link rel="canonical" href="https://consulembassy.ru%s"><meta http-equiv="refresh" content="0;url=%s"><script>location.replace("%s")</script></head><body><a href="%s">Перейти к статье</a></body></html>'%(url,url,url,url)); n+=1
print('OLD_ARTICLE_REDIRECTS',n)
PY
  # новая версия поверх старой (ничего не удаляем)
  cp -rf /root/cl/preview/newlive/. "$WEB"/ && chmod -R a+rX "$WEB" && echo "COPY_OK"
  # старый раздел блога /blog/ -> новая лента
  [ -f "$WEB/blog/ru/index.html" ] && printf '<!doctype html><html><head><meta charset="utf-8"><title>Блог</title><link rel="canonical" href="https://consulembassy.ru/blog/ru/"><meta http-equiv="refresh" content="0;url=/blog/ru/"><script>location.replace("/blog/ru/")</script></head><body><a href="/blog/ru/">Блог</a></body></html>' > "$WEB/blog/index.html"
  # счётчик Метрики на новые страницы
  python3 - "$WEB" <<'PY'
import os,sys
web=sys.argv[1]; snip=open('/root/metrika_snip.html',encoding='utf-8').read()
n=0
if snip.strip():
    for dp,dn,fn in os.walk(web):
        if '/new-home' in dp or '/backups' in dp: continue
        for f in fn:
            if f.endswith('.html'):
                p=os.path.join(dp,f); t=open(p,encoding='utf-8').read()
                if 'mc.yandex.ru' not in t and t.count('</body>')==1 and '<html' in t and 'http-equiv="refresh"' not in t:
                    open(p,'w',encoding='utf-8').write(t.replace('</body>',snip+'</body>')); n+=1
print('METRIKA_PAGES',n)
PY
  echo "FILES: $(find $WEB -type f | wc -l)"
  for u in / /en/ /ar/ /visa/ /checklists/ /navigator/ /r/cards/ /proverka/ /reviews/ /support/ /blog/ /blog/ru/ /blog/en/ /blog/ar/ /anketa.html /offer.html /flows.json /services.json; do echo "$u -> $(curl -s -o /dev/null -w '%{http_code}' -H 'Host: consulembassy.ru' https://127.0.0.1$u -k)"; done
  echo "SWITCH_DONE  откат: bash /root/rollback_new_site.sh"
else
  echo "DOWNLOAD_FAIL: нет preview/newlive"
fi
