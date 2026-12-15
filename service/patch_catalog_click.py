# Вставляет стиль «вся строка нажимается» в живые страницы каталогов (без пересборки остальных страниц). Идемпотентно.
import sys,os
root=sys.argv[1]
OLD=".cl-item a.cl-name:hover{color:var(--accent)}\n"
ADD=(".cl-item{position:relative;transition:border-color .15s,box-shadow .15s}.cl-item:hover{border-color:var(--accent);box-shadow:0 2px 10px rgba(0,0,0,.08)}\n"
 ".cl-item a.cl-name::after{content:\"\";position:absolute;inset:0;border-radius:inherit}.cl-item a.cl-name:focus-visible::after{outline:2px solid var(--accent);outline-offset:2px}\n"
 ".cl-badges a.cl-badge{position:relative;z-index:1}\n")
files=[]
for sub in ("checklists","checklists/en","checklists/ar","r/cards","r/en/cards","r/ar/cards","cards","cards/en","cards/ar"):
    p=os.path.join(root,sub,"index.html")
    if os.path.isfile(p): files.append(p)
ok=0;skip=0;bad=0
for p in files:
    s=open(p,encoding="utf-8").read()
    if "cl-name::after" in s: skip+=1; continue
    if s.count(OLD)!=1 or 'class="cl-item"' not in s: print("ПРОПУСК (нет якоря/строк):",p); bad+=1; continue
    open(p,"w",encoding="utf-8").write(s.replace(OLD,OLD+ADD,1)); ok+=1; print("ПРАВКА:",p)
print("PATCH_DONE изменено=%d уже было=%d пропущено=%d"%(ok,skip,bad))
