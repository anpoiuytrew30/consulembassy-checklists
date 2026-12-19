import sys
p=sys.argv[1]
s=open(p,encoding='utf-8').read()
if 'plainSplit' in s:
    print('JS3_ALREADY'); sys.exit(0)
a='if (text.length < 160 || parts.length < 2) { node.textContent = text; return node; }'
assert s.count(a)==1, 'anchor'
new='''if (parts.length < 2 && text.length >= 120) {
            var plainSplit = text.split(/(?<=[.!?\\u061F])\\s+(?=\\S)/);
            if (plainSplit.length >= 3) {
                node.appendChild(make("span", "q__lead", plainSplit[0]));
                plainSplit.slice(1, 3).forEach(function (sentence) { node.appendChild(make("span", "q__note", sentence)); });
                if (plainSplit.length > 3) { node.appendChild(make("span", "q__tail", plainSplit.slice(3).join(" "))); }
                return node;
            }
        }
        if (text.length < 160 || parts.length < 2) { node.textContent = text; return node; }'''
s=s.replace(a,new,1)
open(p,'w',encoding='utf-8').write(s); print('JS3_PATCH_OK')
