import re,sys
p=sys.argv[1]
s=open(p,encoding='utf-8').read()
if 'promptNode' in s:
    print('JS2_ALREADY'); sys.exit(0)
FN = r'''
    /* Длинный текст шага: заголовок отдельно, варианты с пометками отдельными блоками */
    function promptNode(tag, text) {
        var node = make(tag, "q__title");
        text = String(text);
        var parts = [];
        try { parts = text.split(/\s+(?=\p{Extended_Pictographic})/u); } catch (e) { parts = [text]; }
        if (text.length < 160 || parts.length < 2) { node.textContent = text; return node; }
        node.appendChild(make("span", "q__lead", parts[0]));
        parts.slice(1).forEach(function (part, index) {
            var last = index === parts.length - 2;
            var tail = "";
            if (last) {
                var sentences = part.split(/(?<=[.!?\u061F])\s+/);
                if (sentences.length > 2) { part = sentences.slice(0, 2).join(" "); tail = sentences.slice(2).join(" "); }
            }
            var note = make("span", "q__note");
            var cut = part.indexOf(":");
            if (cut > 0 && cut < 40) {
                note.appendChild(make("b", null, part.slice(0, cut + 1)));
                note.appendChild(document.createTextNode(part.slice(cut + 1)));
            } else { note.textContent = part; }
            node.appendChild(note);
            if (tail) { node.appendChild(make("span", "q__tail", tail)); }
        });
        return node;
    }
'''
a='function label(dict) {'
assert s.count(a)==1
s=s.replace(a, FN.lstrip('\n')+'\n    '+a,1)
b='var legend = make("legend", "q__title", prompt);'
assert s.count(b)==1
s=s.replace(b,'var legend = promptNode("legend", prompt);')
n=len(re.findall(r'make\("h2", "q__title", prompt\)',s))
s=re.sub(r'make\("h2", "q__title", prompt\)','promptNode("h2", prompt)',s)
open(p,'w',encoding='utf-8').write(s)
print('JS2_PATCH_OK',n)
