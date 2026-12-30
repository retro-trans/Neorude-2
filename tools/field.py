from dialogue import *
path=Path('work/translation/en/field.en.json')
bounds={'AREA1A':(0xdfac,0xe178,21),'AREA2A':(0x3a3c,0x3aa4,5),
        'AREA4A':(0x7911,0x793a,2),'AREA5B':(0x99d8,0x9a78,6)}

def patch(name,data,out,trans):
    area=Path(name).stem
    if area not in bounds:return {}
    lo,hi,n=bounds[area]
    rows=[r for r in records(name,data) if lo<=r['offset']<=hi]
    assert len(rows)==n
    log={}
    for r in rows:
        k=r['id']
        p=r['offset']
        entry=trans[k]
        assert r['fingerprint']==entry['source_sha256']
        s=entry['en']
        assert s.count('|')==r['jp'].count('＠')
        parts=[]
        for line in s.split('|'):
            h,b=layout(line)
            assert h[1]==1
            parts.append(b)
        raw='＠'.encode('cp932').join(parts)
        end=data.index(0,p)
        assert len(raw)<=end-p,(k,s,len(raw),end-p)
        assert data[p:end+1]==out[p:end+1]
        out[p:end+1]=raw.ljust(end+1-p,b'\0')
        log[k]=dict(offset=p,size=len(raw))
    return log

if __name__=='__main__':
    draft=iter((root/'field.txt').read_text('utf8').splitlines())
    trans={}
    for area,(lo,hi,n) in bounds.items():
        name='/OVR/'+area+'.OVR'
        data=(root/name[1:]).read_bytes()
        for r in records(name,data):
            if lo<=r['offset']<=hi:trans[r['id']]=dict(en=next(draft),source_sha256=r['fingerprint'],status='draft')
        print(area,len(patch(name,data,bytearray(data),trans)))
    assert not list(draft)
    if '--write' in sys.argv:dump(path,trans)
