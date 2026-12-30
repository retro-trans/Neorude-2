from dialogue import *
from batch import selected
from items import table
from books import books
def other(area):
 path=root/('OVR/AREA'+area.upper()+'.OVR')
 f=path.read_bytes()
 done={x['offset'] for x in selected(path.stem)}
 spans=[(p,p+len(b)) for k,q,p,b in table(f)]
 spans+=[(f.find(b),f.find(b)+len(b)) for k,b in books() if b in f]
 return f,[r for r in records('/OVR/'+path.name,f) if r['offset'] not in done and not any(p<=r['offset']<e for p,e in spans)]
def refs(f,p):
 return [(i,hex(m.start()),f[m.start()-4:m.start()].hex()) for i in (-2,0,2) for m in re.finditer(re.escape(struct.pack('<I',BASE+p+i)),f)]

def rows():
    fields=json.loads(Path('work/translation/en/field.en.json').read_text())
    for path in sorted((root/'OVR').glob('AREA*')):
        f,rs=other(path.stem[4:])
        for r in rs:
            if r['id'] in fields:continue
            if path.stem=='AREA1A' or (path.stem=='AREA4B' and r['offset']==0x422e) or (path.stem=='AREA1E' and r['offset']<0x6000):continue
            assert not any(q%4==0 for x,pos,_ in refs(f,r['offset']) for q in [int(pos,16)] if x in (-2,0))
            yield r
def linked():
    lookup={}
    for path in sorted((root/'OVR').glob('AREA*')):
        t=Path('work/translation/en/'+path.stem.lower()+'.en.json')
        if not t.exists():continue
        trans=json.loads(t.read_text('utf8'))
        for r in selected(path.stem):
            lookup.setdefault(r['jp'],trans[r['id']]['en'])
    return lookup
if __name__=='__main__':
    seen=linked()
    for r in rows():
        if r['jp'] not in seen:
            seen[r['jp']]=None
            print(r['id'][4:].replace('.OVR:00','.'),r['jp'][:22])

path=Path('work/translation/en/alternates.en.json')
def install(patches,table):
    entries=json.loads(path.read_text('utf8'))
    lookup={table[i:i+2]:144+i//2 for i in range(0,len(table),2)}
    result={}
    for r in rows():
        k=r['id']
        e=entries.pop(k)
        assert e['source_sha256']==r['fingerprint']
        assert r['tokens']==[t.replace('|','＠') for t in re.findall(r'[bi]\d{3}|[ws]\d|[|／％]',e['en'])],k
        h,raw=layout(e['en'])
        encoded=b'\xfe'+pack(raw,lookup)
        assert unpack(encoded[1:],table)==raw
        if len(raw)<=len(encoded):encoded=raw
        orig=r['jp'].encode('cp932')
        assert len(encoded)<=len(orig),(k,e['en'],len(encoded),len(orig))
        b=patches['/OVR/'+k.split(':')[0]]
        p=r['offset']
        assert b[p-2:p+len(orig)+1]==bytes.fromhex(r['header'])+orig+b'\0',k
        b[p-2:p+len(orig)]=h+encoded.ljust(len(orig),b'\0')
        result[k]=dict(offset=p,capacity=len(orig),length=len(encoded),packed=encoded[0]==254,old_header=r['header'],fingerprint=r['fingerprint'])
    assert not entries and len(result)==464
    return result
