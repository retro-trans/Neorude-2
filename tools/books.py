from dialogue import *

def books():
    src=(root/'OVR/AREA0A.OVR').read_bytes()
    town=(root/'OVR/AREA6.OVR').read_bytes()
    yield 'rimfire',src[0x386:0x2e14]
    for n,pos in enumerate([0x6f52,0x74b6]):
        yield 'legend'+str(n+1),town[pos:town.index(0,pos)]

    for area,offsets,names in [
        ('1E',[0x67ee,0x6afa],['chaos','awakening']),
        ('5A',[0x3732,0x37ea,0x3962,0x39da,0x3a8a],['error',*['memory%d'%i for i in range(1,5)]]),
        ('5B',[0x37d6,0x3926,0x39a6,0x3a46,0x3b4a],['calling',*['memory%d'%i for i in range(5,9)]])]:
        f=(root/('OVR/AREA'+area+'.OVR')).read_bytes()
        for k,pos in zip(names,offsets):
            yield k,f[pos:f.index(0,pos)]

def convert(text):
    pages=[]
    for page in text:
        out=bytearray()
        for word in re.split('([%#|])',page):
            if not word:continue
            if word in '%#|':
                out.extend({'%':'％','#':'＃','|':'＠'}[word].encode('cp932'))
                continue
            lines=list(wrap_rows(word,46))
            for i,b in enumerate(lines):
                if i<len(lines)-1:b.extend(bytes([16])*(48-len(b)))
                out.extend(b)
        assert len(out)<0x400
        pages.append(bytes(out))
    return '／'.encode('cp932').join(pages)

def load(key,data,writing=False):
    path=Path('work/translation/en/'+key+'.en.json')
    source=data.decode('cp932').split('／')
    if writing:
        text=(root/('legend.txt' if key.startswith('legend') else key+'.txt')).read_text('utf8').splitlines()
        if key=='legend1':text=text[:6]
        if key=='legend2':text=text[6:]
        rows={f'{key}.{n:02}':dict(en=t,source_sha256=hashlib.sha256(s.encode('cp932')).hexdigest(),status='draft') for n,(s,t) in enumerate(zip(source,text,strict=True))}
    else:rows=json.loads(path.read_text('utf8'))
    text=[]
    for n,s in enumerate(source):
        row=rows[f'{key}.{n:02}']
        assert hashlib.sha256(s.encode('cp932')).hexdigest()==row['source_sha256']
        t=row['en']
        assert re.findall('[%#|]',t)==re.findall('[%#|]',s.translate(str.maketrans('％＃＠','%#|'))),(key,n,t)
        text.append(t)
    b=convert(text)
    assert len(b)<=len(data),(key,len(b),len(data))
    if writing:dump(path,rows)
    return b

if __name__=='__main__':
    for key,data in books():
        print(key,len(load(key,data,'--write' in sys.argv)),len(data))

def insert(name,clean,out):
    log={}
    for key,src in books():
        pos=clean.find(src)
        if pos<0:continue
        assert clean.count(src)==1
        assert out[pos:pos+len(src)]==src
        b=load(key,src)
        assert clean[pos+len(src)]==0
        out[pos:pos+len(src)]=b.ljust(len(src),b'\0')
        log[key]=dict(offset=pos,bytes=len(b),capacity=len(src),pages=len(b.split('／'.encode('cp932'))))
    return log
