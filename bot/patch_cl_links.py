#!/usr/bin/env python3
"""@Consul3_bot: вместо PDF-файла чек-листа (и архива) бот присылает ссылку на сайт."""
import os, sys
SRC = sys.argv[1]
t = open(SRC, encoding="utf-8").read()
if "cl_links_v1" in t:
    print("ALREADY_PATCHED"); sys.exit(0)

def sub1(t, old, new, label):
    if t.count(old) != 1:
        print("STOP anchor", label, t.count(old)); sys.exit(1)
    return t.replace(old, new, 1)

old_doc = '''    r = call("sendDocument", {"chat_id": chat_id, "document": cl_pdf(slug, lang),
                              "caption": "%s\\n%s" % (titles[lang], c["doc_cap"]),
                              "reply_markup": {"inline_keyboard": kb}})
    stat_inc("cl_doc", slug)
    if not r.get("ok"):
        log("sendDocument failed", slug, lang, r.get("description"))
        send(chat_id, esc(c["fail"]) + cl_pdf(slug, lang), kb)
'''
new_doc = '''    # cl_links_v1: файл не присылаем, человек скачивает его на сайте
    kb = [[{"text": CL_OPEN[lang], "url": cl_page(slug, lang)}]] + kb
    stat_inc("cl_doc", slug)
    send(chat_id, "%s\\n%s" % (esc(titles[lang]), esc(c["doc_cap"])), kb)
'''
old_arch = '''        r = call("sendDocument", {"chat_id": chat_id, "document": url, "caption": c["arch_cap"]})
        if not r.get("ok"):
            send(chat_id, esc(c["fail"]) + url)
'''
new_arch = '''        send(chat_id, esc(c["arch_cap"]), [[{"text": CL_GET[lang], "url": url}]])
'''
consts = '''CL_OPEN = {"ru": "Открыть чек-лист на сайте", "en": "Open the checklist on the website", "ar": "افتح قائمة التحقق على الموقع"}
CL_GET = {"ru": "Скачать архив с сайта", "en": "Download the archive from the website", "ar": "حمّل الأرشيف من الموقع"}


'''
t = sub1(t, old_doc, new_doc, "doc")
t = sub1(t, old_arch, new_arch, "archive")
t = sub1(t, "def cl_send_doc(chat_id, lang, idx):", consts + "def cl_send_doc(chat_id, lang, idx):", "consts")
compile(t, SRC, "exec")
open(SRC + ".new", "w", encoding="utf-8").write(t)
os.replace(SRC + ".new", SRC)
print("PATCH_OK")
