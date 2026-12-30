from dialogue import *
trans_path=Path('work/translation/en/items.en.json')

def table(data):
    first=data.index('アックス'.encode('cp932')+b'\0')
    start=data.index(struct.pack('<I',BASE+first))
    for i in range(97):
        for j in range(4):
            q=start+24*i+j*4
            p=struct.unpack_from('<I',data,q)[0]-BASE
            assert 0<p<len(data)
            yield '%03d.%d'%(i,j),q,p,data[p:data.index(0,p)]

def segment(s):
    if not s:return b''
    parts=re.split(r'(\{qty\})',s)
    out=b''
    for part in parts:
        if part=='{qty}':out+='００'.encode('cp932')
        elif part:
            h,b=layout(part)
            assert h[1]==1
            out+=b
    return out

def render(s):
    lines=[]
    for part in s.split('|'):
        line=''
        for word in part.split():
            test=(line+' '+word).strip()
            try:b=segment(test)
            except AssertionError:b=b'x'*33
            if len(b)>32:
                lines.append(segment(line))
                line=word
            else:line=test
        lines.append(segment(line))
    assert len(lines)<=3 and all(0<len(v)<=32 for v in lines),(s,lines)
    raw=b''.join(v+(b'\n' if len(v)<32 and j+1<len(lines) else b'') for j,v in enumerate(lines))
    # Reproduce fixed-width inventory wrapping independently.
    pos=x=y=0
    while pos<len(raw):
        assert y<3,s
        if raw[pos]==10:
            x=0
            y+=1
            pos+=1
        else:
            size=4 if raw[pos]==105 else 2
            pos+=size
            x+=size
            assert x<=32
            if x==32:
                x=0
                y+=1
    assert pos==len(raw)
    return raw

def draft():
    rows=list(table((root/'OVR/AREA0A.OVR').read_bytes()))
    result={}
    seen={}
    for i,line in enumerate((root/'item.txt').read_text('utf8').splitlines()):
        pieces=line.split(' / ')
        assert len(pieces)==4,(i,line)
        for j,s in enumerate(pieces):
            key,q,p,src=rows[i*4+j]
            if s=='=':s=seen[p]
            assert p not in seen or seen[p]==s,(key,s,seen.get(p))
            seen[p]=s
            try:b=render(s)
            except Exception:
                print(key,s)
                raise
            assert re.findall(rb'[ib]\d{3}',b)==re.findall(rb'[ib]\d{3}',src),(key,s,src.decode('cp932'))
            qty='００'.encode('cp932')
            assert (src.find(qty) if i in (67,68,69,70,*range(78,87)) else -1)==b.find(qty),(key,s,b)
            result[key]=dict(en=s,source_sha256=hashlib.sha256(src).hexdigest(),status='draft')
    print(len(result),'entries',len(seen),'unique')
    if '--write' in sys.argv:
        assert len(result)==388
        dump(trans_path,result)
if __name__=='__main__':draft()

@functools.cache
def translations():
    return json.loads(trans_path.read_text('utf8'))

@functools.cache
def encoded(key,src):
    r=translations()[key]
    assert r['source_sha256']==hashlib.sha256(src).hexdigest()
    b=render(r['en'])
    assert len(b)<=98
    assert re.findall(rb'[ib]\d{3}',b)==re.findall(rb'[ib]\d{3}',src)
    if '{qty}' in r['en']:
        q='００'.encode('cp932')
        assert src.index(q)==b.index(q)
    return b+b'\0'

def insert(clean,out):
    rows=list(table(clean))
    ps=sorted(set(t[2] for t in rows))
    qs={t[1] for t in rows}
    assert len(ps)==344 and len(rows)==388
    assert all(((clean.index(0,p)+4)&~3)==v for p,v in zip(ps,ps[1:]))
    start=ps[0]
    end=clean.index(0,ps[-1])+1
    assert clean[start:end]==out[start:end]
    assert {i for i,(x,) in zip(range(0,len(clean),4),struct.iter_unpack('<I',clean)) if start<=x-BASE<end}==qs
    by_src={}
    for k,q,p,src in rows:
        b=encoded(k,src)
        assert by_src.setdefault(p,b)==b
    dest={}
    pos=start
    for p in ps:
        dest[p]=pos
        b=by_src[p]
        assert pos+len(b)<=end
        out[pos:pos+len(b)]=b
        pos=(pos+len(b)+3)&~3
    for k,q,p,src in rows:
        assert out[q:q+4]==clean[q:q+4]
        struct.pack_into('<I',out,q,BASE+dest[p])
        t=struct.unpack_from('<I',out,q)[0]-BASE
        assert out[t:out.index(0,t)+1]==encoded(k,src)
    return dict(table=rows[0][1],start=start,end=end,used=pos-start,refs=len(qs))
