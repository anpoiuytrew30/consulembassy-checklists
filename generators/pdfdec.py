import re, pikepdf, logging
logging.disable(logging.CRITICAL)
def cmap(font):
    m={}
    tu=font.get('/ToUnicode')
    if tu is None: return m
    s=tu.read_bytes().decode('latin1')
    for blk in re.findall(r'beginbfchar(.*?)endbfchar',s,re.S):
        for a,b in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',blk):
            m[int(a,16)]=bytes.fromhex(b).decode('utf-16-be','replace')
    for blk in re.findall(r'beginbfrange(.*?)endbfrange',s,re.S):
        for a,b,c in re.findall(r'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>',blk):
            a,b=int(a,16),int(b,16); base=bytes.fromhex(c).decode('utf-16-be','replace')
            for k in range(a,b+1): m[k]=chr(ord(base[0])+k-a)
    return m
def blocks(pg):
    """список блоков BT..ET: dict(start,end,font,tm,glyphs=[(code,text,td_before_index)])"""
    ops=pikepdf.parse_content_stream(pg)
    fonts={n:cmap(f) for n,f in pg.Resources.Font.items()}
    out=[];i=0
    while i<len(ops):
        if str(ops[i][1])=='BT':
            j=i
            while str(ops[j][1])!='ET': j+=1
            font=None;tm=None;gl=[]
            for k in range(i,j):
                o,op=ops[k];op=str(op)
                if op=='Tf': font=str(o[0])
                elif op=='Tm': tm=[float(x) for x in o]
                elif op=='Tj':
                    b=bytes(o[0]); 
                    code=int.from_bytes(b,'big') if b else 0
                    gl.append((k,code,fonts.get(font,{}).get(code,'?')))
            out.append(dict(s=i,e=j,font=font,tm=tm,gl=gl)); i=j
        i+=1
    return ops,out
