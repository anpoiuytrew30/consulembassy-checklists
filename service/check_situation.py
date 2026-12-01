import json, sys
d = json.load(open(sys.argv[1]))
def find(o):
    if isinstance(o, dict):
        if o.get("name") == "situation_check" and "steps" in o:
            return o
        for v in o.values():
            r = find(v)
            if r: return r
    elif isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
flow = find(d)
errs = []
if not flow:
    errs.append("нет situation_check в flows.json")
else:
    if not flow.get("payment"): errs.append("payment=false")
    if flow["start"] != "speed_choice": errs.append("start=" + flow["start"])
    for need in ("mode", "q_topic", "q_docs", "d_topic", "contact"):
        if need not in flow["steps"]: errs.append("нет шага " + need)
    for lang in ("ru", "en", "ar"):
        if not flow["title"].get(lang): errs.append("title " + lang)
        if not flow["menuLabel"].get(lang): errs.append("menu " + lang)
    pr = flow.get("pricing") or {}
    if pr.get("base", {}).get("RUB") != 1499: errs.append("цена " + str(pr.get("base")))
site = d.get("site", {})
for k in ("card.situation_check.desc", "card.situation_check.link", "done.subtitle_urgent_5h"):
    v = site.get(k) or {}
    for lang in ("ru", "en", "ar"):
        if not v.get(lang): errs.append(f"site[{k}][{lang}]")
print("ERRS:", errs)
print("CHECK_OK" if not errs else "CHECK_FAIL")
