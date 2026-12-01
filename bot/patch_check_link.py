import sys
path = sys.argv[1]
t = open(path, encoding="utf-8").read()
if "def cl_check(" in t:
    print("ALREADY_PATCHED"); sys.exit(0)
a = '[{"text": c["check"], "url": CL_BOT_MAIN}],'
if t.count(a) != 1:
    print("STOP: якорь кнопки найден", t.count(a), "раз"); print("PATCH_FAIL"); sys.exit(0)
t = t.replace(a, '[{"text": c["check"], "url": cl_check(lang)}],')
b = 'def cl_send_doc(chat_id, lang, idx):'
if t.count(b) != 1:
    print("STOP: якорь функции найден", t.count(b), "раз"); print("PATCH_FAIL"); sys.exit(0)
t = t.replace(b, 'def cl_check(lang):\n    return CL_SITE + "/anketa.html?service=situation_check&utm_source=checklist_bot&utm_medium=button&lang=" + lang\n\n\n' + b)
open(path, "w", encoding="utf-8").write(t)
print("CHECKLINK_OK")
