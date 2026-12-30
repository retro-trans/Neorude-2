from dialogue import *
from build import encode
path=Path('work/translation/en/system.en.json')
def patch(clean,out):
    trans=json.loads(path.read_text('utf8'))
    log={}
    for r in records('/SLPS_011.12',clean):
        if r['id'] not in trans:continue
        v=trans[r['id']]
        assert v['source_sha256']==r['fingerprint']
        p=r['offset']
        n=clean.index(0,p)-p
        s=v['en']
        parts=[layout(t)[1] for t in s.split('|')]
        b='＠'.encode('cp932').join(parts)
        if p==0x3124:b=encode(s)
        if p==0x92d0c:b=b''.join(t.ljust(20,b'\x10') for t in parts)
        if p==0x92d6c:b=encode('  ')+b
        if 0x932d4<=p<=0x93358:b=b.ljust(20,b'\x10')
        if p in (0x3090,0x90334,0x90348):assert b.startswith(b'i000') and b'%' not in b
        if p==0x2abe:assert b'%' not in b
        assert len(b)<=n and out[p:p+n+1]==clean[p:p+n+1],(s,n,len(b))
        out[p:p+n]=b.ljust(n,b'\0')
        log[r['id']]=dict(offset=p,length=len(b),capacity=n)
    assert log.keys()==trans.keys()
    return log
