# Реквизиты в подвале мельче (10px, светло-серый). Версия styles.css поднимается, чтобы кэш обновился.
import sys,re,glob,os
root=sys.argv[1]
p=os.path.join(root,'styles.css'); s=open(p,encoding='utf-8').read()
old=re.compile(r'\.requisites\s*\{\s*font-size:\s*12px;\s*line-height:\s*1\.65;\s*color:\s*var\(--muted\);\s*max-width:\s*62ch;\s*\}')
if 'req10-v1' in s: print('ALREADY_OK')
else:
    n=len(old.findall(s))
    if n!=1: print('PATCH_FAIL requisites css matches',n)
    else:
        s=old.sub('.requisites {\n    font-size: 10px; /* req10-v1 */\n    line-height: 1.4;\n    color: #8d97b2;\n    max-width: 62ch;\n}',s)
        open(p,'w',encoding='utf-8').write(s); print('CSS_PATCH_OK')
c=0
for f in glob.glob(root+'/*.html')+glob.glob(root+'/blog/**/*.html',recursive=True)+glob.glob(root+'/checklists/**/*.html',recursive=True)+glob.glob(root+'/r/**/*.html',recursive=True):
    t=open(f,encoding='utf-8',errors='ignore').read()
    if 'styles.css' not in t: continue
    u=re.sub(r'(styles\.css)(\?v=[A-Za-z0-9_.-]+)?',r'\1?v=req10',t)
    if u!=t: open(f,'w',encoding='utf-8').write(u); c+=1
print('VERSION_BUMPED_FILES',c)
