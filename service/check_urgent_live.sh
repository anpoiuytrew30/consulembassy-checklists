#!/bin/bash
# Только чтение: закрыт ли срочный приём вне пн-пт 8-22 МСК на сервере (форма) и в боте. Ничего не меняет.
for c in consul111bot-intake-1 consul111bot-bot-1; do
  echo "== $c"
  docker exec -i $c python3 - <<'P'
import re, pathlib, datetime as D
from consulembassy import pricing as p
z = D.timezone(D.timedelta(hours=3))
cs = [((2026,12,28,7,59),0),((2026,12,28,8,0),1),((2027,1,1,21,59),1),((2027,1,1,22,0),0),((2026,12,26,12,0),0),((2026,12,27,12,0),0)]
print('ЧАСЫ', 'OK' if all(bool(p.urgent_open(D.datetime(*a, tzinfo=z))) == bool(b) for a, b in cs) else 'ОШИБКА', '| сейчас', 'открыто' if p.urgent_open() else 'закрыто')
r = pathlib.Path(p.__file__).parent
for f in sorted(r.rglob('*.py')):
    L = f.read_text(encoding='utf-8').split('\n')
    for i, l in enumerate(L):
        if 'urgent_open' in l and 'def ' not in l and 'import' not in l:
            print('ГДЕ', f.relative_to(r), i + 1)
            for k in range(max(0, i - 3), min(len(L), i + 5)): print('  ', L[k].strip()[:110])
P
done
echo URGENT_CHECK_DONE
