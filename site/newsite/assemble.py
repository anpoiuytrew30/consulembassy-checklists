import os,shutil,subprocess,sys
R='/home/claude/anpoiuytrew30/consulembassy-checklists'
PRE='/new-home'; ROOT='/home/claude/newsite/all'; OUT=ROOT+PRE
shutil.rmtree(ROOT,ignore_errors=True); os.makedirs(OUT)
env=dict(os.environ,OUT=OUT,NEWPRE=PRE)
for g in ['build_site','build_cards','build_navigator','build_proverka','build_feedback']:
    r=subprocess.run([sys.executable,R+'/site/'+g+'.py'],env=env,capture_output=True,text=True,cwd=R+'/site'); print(g,r.stdout.strip()[-80:],r.stderr.strip()[-200:])
# PDF на пробной папке не нужны: ссылки ведут на живые файлы
shutil.rmtree(OUT+'/checklists/pdf',ignore_errors=True)
# главная и «Виза»
subprocess.run([sys.executable,'build.py',PRE],check=True,capture_output=True)
shutil.copytree('out'+PRE,OUT,dirs_exist_ok=True)
for f in ['pages.css']: shutil.copy(f,OUT+'/assets/'+f)
print('files',sum(len(f) for _,_,f in os.walk(OUT)))

# --- блог в новом виде кладём внутрь пробной папки и переводим ссылки на пробные страницы ---
import re
B=OUT+'/blog'; shutil.copytree(R+'/preview/newblog',B)
import json as _json
BL='/home/claude/blogx/blog'
SLUGMAP={}
for d in os.listdir(BL):
    p=f'{BL}/{d}/index.html'
    if os.path.isfile(p) and d not in('en','ar'):
        t=open(p,encoding='utf-8').read()
        for l in ('en','ar'):
            m=re.search(r'hreflang="%s" href="https://consulembassy.ru/blog/%s/([a-z0-9-]+)/"'%(l,l),t)
            if m: SLUGMAP[(l,d)]=m.group(1)
M13={'chego-konsul-ne-udostoverit':'what-a-consul-will-not-certify','doverennost-peredacha-v-rossiyu':'sending-a-power-of-attorney-to-russia','doverennost-v-konsulstve':'power-of-attorney-at-the-consulate','kak-ustroeno-konsulstvo-iznutri':'how-a-consulate-works-inside','konsulskiy-uchet-chem-ne-pomozhet':'consular-registration-what-it-wont-do','konsulskiy-uchet-kak-podat-pravilno':'consular-registration-how-to-apply','konsulskiy-uchet-vzglyad-iznutri':'consular-registration-inside-view','otkaz-v-prieme-dokumentov-na-zagranpasport':'passport-application-refused-what-to-do','pismo-v-konsulstvo-deti-za-rubezhom':'letter-to-consulate-children-abroad','rukoprikladchik-doverennost-v-konsulstve':'signatory-on-power-of-attorney-consulate','skolko-stoit-doverennost-v-konsulstve':'power-of-attorney-cost-at-consulate','svidetelstvo-na-vozvrashchenie':'certificate-of-return-lost-passport','zagranpasport-vzglyad-iznutri':'passport-expired-abroad-inside-view'}
for k,v in M13.items():
    for l in ('en','ar'): SLUGMAP.setdefault((l,k),v)
def fix(text,lang):
    def art(m):
        slug=m.group(1)
        if slug in('en','ar') or slug=='': return m.group(0)
        tgt=slug if lang=='ru' else SLUGMAP.get((lang,slug),slug)
        return '%s/blog/%s/%s.html'%(PRE,lang,tgt)
    text=re.sub(r'https://consulembassy\.ru/blog/([a-z0-9-]+)/',art,text)
    text=re.sub(r'(["\'=(])/(checklists|r|navigator|proverka|reviews|support)/(?!pdf/)',lambda m:m.group(1)+PRE+'/'+m.group(2)+'/',text)
    text=re.sub(r'https://consulembassy\.ru/(checklists|r|navigator|proverka|reviews|support)/(?!pdf/)',PRE+r'/\1/',text)
    text=re.sub(r'https://consulembassy\.ru/blog/(en|ar)/',PRE+r'/blog/\1/',text)
    text=text.replace('https://consulembassy.ru/blog/',PRE+'/blog/'+lang+'/').replace('href="/blog/"','href="%s/blog/%s/"'%(PRE,lang))
    text=text.replace('href="/#uslugi"','href="%s/"'%(PRE+('' if lang=='ru' else '/'+lang))).replace('href="/"','href="%s/%s"'%(PRE,'' if lang=='ru' else lang+'/'))
    return text
for dp,_,fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); t=open(p,encoding='utf-8').read()
        m=re.search(r'<html[^>]*lang="(ru|en|ar)"',t); lang=m.group(1) if m else 'ru'
        if '/blog/' in p.replace(OUT,'') or p.startswith(OUT+'/index') or True:
            n=fix(t,lang)
            if n!=t: open(p,'w',encoding='utf-8').write(n)
# проверка внутренних ссылок
bad=set(); tot=0
for dp,_,fs in os.walk(OUT):
    for f in fs:
        if not f.endswith('.html'): continue
        t=open(os.path.join(dp,f),encoding='utf-8').read()
        for h in re.findall(r'(?:href|src)="([^"#?]+)',t):
            if h.startswith(PRE+'/'):
                tot+=1; q=ROOT+h.split('?')[0]
                if q.endswith('/'): q+='index.html'
                if not os.path.exists(q): bad.add(h)
print('внутренних ссылок',tot,'битых',len(bad),sorted(bad)[:25])
