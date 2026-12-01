import os, re, sys
path = os.environ["OFFER"]
t = open(path, encoding="utf-8").read()
if "ориентировочной и приведена для удобства" in t:
    print("ALREADY_PATCHED"); sys.exit(0)
pat = re.compile(r'(<p>\s*Комиссии\s+банков\s+и\s+платёжных\s+сервисов.*?</p>)', re.S)
if len(pat.findall(t)) != 1:
    print("STOP: абзац про комиссии найден", len(pat.findall(t)), "раз"); print("PATCH_FAIL"); sys.exit(0)
new = ('\n            <p>Стоимость услуг установлена в рублях. Цена, указанная на сайте или в боте в долларах США, '
       'является ориентировочной и приведена для удобства: сумма списания в иной валюте зависит от курса '
       'конвертации, который применяет банк плательщика.</p>')
t = pat.sub(lambda m: m.group(1) + new, t)
open(path, "w", encoding="utf-8").write(t)
print("USD_OK")
